#!/usr/bin/env python3
"""The case runner and judge of misc/rocqchk_crafted.sh: run each row of cases.tsv and print
`ok <id>`, `FAIL <id> (path <paths>): <what differs>` or `skipped <id>`, then
`cases: <run> run, <ok> ok, <seconds> s`. Exit 2 for setup failure, 1 for a failed predicate, else 0.

  runner.py --cases FILE --trees DIR --work DIR --out DIR --repro DIR --rc ROCQCHK --rq ROCQ --coqlib DIR
            --ocaml-version V --native yes|no --start EPOCH --max-int N

Unset ROCQCHK_CRAFTED_PROFILE keeps every strict candidate predicate. `baseline-b` keeps the common
source-derived predicates in judge_baseline; empty and unknown values are usage errors. `--select` validates
the profile without creating fixtures or running commands. `--init-output DIR` prepares retention before setup.
ROCQCHK_CRAFTED_NO_SKIP=1 or ROCQCHK_CRAFTED_STRICT_ENV=1 forbids native/sparse skips in strict mode.
The baseline always forbids them and prints `SETUP <id>: <reason>` for setup errors.

cases.tsv: one row per line, `#` lines are comments; tab-separated fields
  id  paths  template  expect  what
paths are the decision paths (W1-W13, H). The template is the command, split on spaces:
  @RC@ @RQ@                   rocqchk and rocq
  @TREE:<t>@                  the directory of tree <t> (misc/rocqchk_crafted.sh makes the trees)
  @TFILE:<t>:<file>@          a file of tree <t>
  @REQ:<constant>@            a -statement-report request file, its one line `req <constant> -`
  @CMP:<t>:<theorem>:<f>,...@ -compare <config> -challenge <case>/challenge -compare-out <case>/out.json: the
                              challenge holds the listed files of tree <t>, the config names <theorem>, pins each
                              file's sha256, pre-checks Corelib.Init.Prelude at its sha256 and tolerates
                              indices-not-mattering on Corelib.Init.Logic.eq (as misc/compare.sh writes it)
and leading tokens that set how it runs: @AS:fit+1@ (an address-space limit: the smallest whole GiB in which the
row's honest control, expect's `control`, checks, plus 1 GiB, searched as misc/rocqchk_lazyopaque.sh case (v)
searches it), @CWD:<t>@ (run in tree <t>; default the case's own directory).

expect is a JSON object; every key it holds is a check (texts may hold @TREE:<t>@, @CHAL@ (the case's challenge
directory), @CASE@, @REPRO@ (where repro/make_inputs.py built the reproducer's inputs, whose source paths
Validate's dump prints), @OCAMLV@ (the build's OCaml version), and @MAXINT@ and @MININT@ (max_int and min_int of
the OCaml that runs edit.ml: --max-int N, and -N - 1)):
  exit        the exit status
  last        the last `Fatal Error:` line, exactly
  worker      a `Fatal Error:` line that is exactly this (the worker's refusal at -j 2), and the last one is the
              main process's `Worker process PID exited with code 1` (pid masked, the code followed by a space or
              the line's end, as misc/rocqchk_lazyopaque.sh compares it)
  while       a line of a worker's block that is exactly `while checking the opaque proof of ...` (one line)
  block       the last fatal block (its `Fatal Error:` line and the indented lines after it), every run of
              spaces and newlines read as one space, is exactly this
  nofatal     no `Fatal Error:` line
  notices     the progress notices (`Ordered list:` and its names, `Checking library:`, `Admitting library:`,
              `Modules were successfully checked`, then the CONTEXT SUMMARY) are exactly these lines
  output      the whole output is exactly this
  verdict     the -compare-out file is exactly this; noverdict: there is none
  noreport    no `Warning: Statement report` line and no `END STATEMENT REPORT` line
  contains    the output (spaces and newlines read as above) holds this; noanomaly: no `Anomaly` in it;
              noerror: no line that begins `Error`
  scan        {"on": "ref"|"last"|"output", "drop": [paths]}: the message (the block of the refusal line, the
              last fatal block, or the whole output) holds only 0x0A and 0x20-0x7E once the paths are removed;
              "ref" scans the last fatal block when no block is the expected refusal, and nothing when the run
              prints no fatal line
  context     the lines from `Context:` to the one before the next `Fatal Error:` are these, digests masked
              and spaces and newlines left out (Validate's dump; where its Format boxes break lines follows
              the width of the paths it prints)
  native      the row needs the native compiler (an optional skip only in non-release strict mode)
  large_file  near-maximum sparse-file rows need tmpfs and sparse extension (the same skip policy)
  control     the honest control of an @AS:fit+1@ row

A FAIL reason names what differs in words: no exit code, signal, time, pid or address, so a run repeats it.
Every run: timeout --foreground 60 (seconds), stack 8 MiB, stdin /dev/null, stdout and stderr together into
<out>/<id>.out, none of OCAMLRUNPARAM and the ROCQCHK_* debug variables (the graders' form). Beside the output,
<out>/<id>.exit holds its exit status (the number, the signal's name or `timeout`) and <out>/<id>.verdict the
-compare-out file when the run wrote one. Actual argv (including timeout), cwd, PID, limits, elapsed time and
numeric status are in <id>.argv.json, <id>.cwd and <id>.status.json. Calibration attempts use
fit-control-<n>-g<GiB> in the same layout. The shell retains W14 argv as NUL-separated <id>.argv, cwd, exit,
raw output, window and result/reason files. runs.tsv includes both W14 and table runs; profile.txt and
summary.json record the selected profile, counts, and every row's kind, outcome, setup flag and reasons.
An interrupted setup leaves the initial summary's uncompleted rows marked as setup failures, never passes.
"""
import argparse
import hashlib
import json
import os
import re
import resource
import shutil
import signal
import subprocess
import sys
import time

GIB = 1048576  # KiB, the unit of ulimit -v
STACK_KIB = 8192
LIMIT = 60  # seconds, the time limit of every run
UNSET = ("OCAMLRUNPARAM", "ROCQCHK_OPAQUE_AT", "ROCQCHK_INTERN_AT", "ROCQCHK_CHECK_AT",
         "ROCQCHK_COOK_CROSS_CHECK", "ROCQCHK_INDMERGE_CROSS_CHECK")
FATAL = "Fatal Error:"
WORKER_PID = re.compile(r"Worker process [0-9]+")
WORKER_LAST = re.compile(r"^Fatal Error: Worker process PID exited with code 1( |$)")
WHITE = re.compile(r"[ \n]+")
STRING = re.compile(r'"(?:[^"\\]|\\(?:[0-9]{3}|.))*"')
TOKEN = re.compile(r"@(TREE:[A-Za-z0-9_.+-]+|CHAL|CASE|REPRO|OCAMLV|MAXINT|MININT)@")
USER_ERROR = "Fatal Error: User error: "
W14_IDS = ("W14-worker-seek-error-j2", "W14-worker-read-error-j2")


class UsageError(ValueError):
    pass


class SetupError(RuntimeError):
    pass


def select_profile(value):
    """The only profile decision table. None means unset, not an empty value."""
    if value is None:
        return "strict"
    if value == "baseline-b":
        return value
    raise UsageError("invalid ROCQCHK_CRAFTED_PROFILE value %r; unset it for strict mode or use 'baseline-b'"
                     % value)


# --- text helpers

def normalize(s):
    """s with every run of spaces and newlines one space, and none at either end."""
    return WHITE.sub(" ", s).strip(" ")


def fatal_blocks(lines):
    """Each `Fatal Error:` line with the indented lines after it."""
    out = []
    for i, ln in enumerate(lines):
        if ln.startswith(FATAL):
            j = i + 1
            while j < len(lines) and lines[j].startswith(" "):
                j += 1
            out.append(lines[i:j])
    return out


def context_lines(lines):
    """The lines from the first `Context:` line to the one before the next `Fatal Error:` line, or None."""
    for i, ln in enumerate(lines):
        if ln.startswith("Context:"):
            j = i
            while j < len(lines) and not lines[j].startswith(FATAL):
                j += 1
            return lines[i:j]
    return None


def mask_digests(line):
    """A string literal of Validate's dump that stands for 16 bytes, one of them outside 0x20-0x7E (an MD5, which
    differs from one build to another), becomes "<digest>"."""
    def one(m):
        body, n, odd, k = m.group(0)[1:-1], 0, False, 0
        while k < len(body):
            if body[k] == "\\":
                if body[k + 1:k + 4].isdigit() and len(body[k + 1:k + 4]) == 3:
                    v = int(body[k + 1:k + 4])
                    odd = odd or not 0x20 <= v <= 0x7E
                    k += 4
                else:
                    odd = odd or body[k + 1] in "ntrb"
                    k += 2
            else:
                k += 1
            n += 1
        return '"<digest>"' if n == 16 and odd else m.group(0)
    return STRING.sub(one, line)


def notices(lines):
    """The progress notices of a run and the CONTEXT SUMMARY that ends it."""
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("Ordered list:"):
            out.append(ln)
            i += 1
            while i < len(lines) and lines[i].startswith("  ") and lines[i].strip():
                out.append(lines[i])
                i += 1
            continue
        if ln.startswith(("Checking library: ", "Admitting library: ", "Modules were successfully checked")):
            out.append(ln)
        elif ln.startswith("CONTEXT SUMMARY"):
            rest = lines[i:]
            while rest and not rest[-1].strip():
                rest = rest[:-1]
            return out + rest
        i += 1
    return out


def outside(s):
    """Whether s holds a character outside 0x0A and 0x20-0x7E."""
    return any(not (c == "\n" or " " <= c <= "~") for c in s)


# --- running a case

def lat(path):
    """A path as it reads in an output decoded as latin-1."""
    return os.fsencode(path).decode("latin-1")


class Ctx:
    def __init__(self, a, cid):
        self.a = a
        self.cdir = os.path.join(a.work, cid)
        self.chal = os.path.join(self.cdir, "challenge")
        self.verdict = os.path.join(self.cdir, "out.json")

    def tree(self, t):
        return os.path.realpath(os.path.join(self.a.trees, t))

    def expand(self, s):
        def one(m):
            k = m.group(1)
            if k.startswith("TREE:"):
                return lat(self.tree(k[5:]))
            return {"CHAL": lat(self.chal), "CASE": lat(self.cdir), "REPRO": lat(self.a.repro),
                    "OCAMLV": self.a.ocaml_version, "MAXINT": str(self.a.max_int),
                    "MININT": str(-self.a.max_int - 1)}[k]
        return TOKEN.sub(one, s)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def prelude(coqlib):
    for p in ("theories/Corelib/Init/Prelude.vo", "theories/Init/Prelude.vo"):
        if os.path.isfile(os.path.join(coqlib, p)):
            return os.path.join(coqlib, p)
    return None


def trees_of(template):
    return re.findall(r"@(?:TREE|TFILE|CMP):([A-Za-z0-9_.+-]+)[:@]", template)


def tree_problems(a, template):
    """[(tree, status)] for every unmade tree the template reads; missing status is a failure, not a skip."""
    problems = []
    for t in dict.fromkeys(trees_of(template)):
        try:
            with open(os.path.join(a.trees, t, "forge.status")) as f:
                st = f.read().strip()
        except OSError:
            st = ""
        if not (st == "honest" or st.startswith("ok:")):
            problems.append((t, st))
    return problems


def expand_template(template, ctx):
    """(argv, whether the row runs under @AS:fit+1@, cwd); writes the request and challenge files in the case dir."""
    a, toks = ctx.a, template.split()
    fit1, cwd = False, ctx.cdir
    while toks and re.match(r"^@(AS:fit\+1|CWD:[^@]*)@$", toks[0]):
        k, v = toks.pop(0)[1:-1].split(":", 1)
        if k == "AS":
            fit1 = True
        else:
            cwd = ctx.tree(v)
    argv = []
    for t in toks:
        if t == "@RC@":
            argv.append(a.rc)
        elif t == "@RQ@":
            argv.append(a.rq)
        elif re.match(r"^@TREE:[^@]+@$", t):
            argv.append(ctx.tree(t[6:-1]))
        elif re.match(r"^@TFILE:[^@]+@$", t):
            tree, fn = t[7:-1].split(":", 1)
            argv.append(os.path.join(ctx.tree(tree), fn))
        elif re.match(r"^@REQ:[^@]+@$", t):
            req = os.path.join(ctx.cdir, "req.txt")
            with open(req, "w") as f:
                f.write("req %s -\n" % t[5:-1])
            argv.append(req)
        elif re.match(r"^@CMP:[^@]+@$", t):
            tree, theorem, files = t[5:-1].split(":")
            os.makedirs(ctx.chal, exist_ok=True)
            entries = []
            for fn in files.split(","):
                src = os.path.join(ctx.tree(tree), fn)
                shutil.copyfile(src, os.path.join(ctx.chal, fn))
                entries.append({"path": fn, "sha256": sha256(os.path.join(ctx.chal, fn))})
            cfg = {"theorems": [{"name": theorem}], "permitted_axioms": [],
                   "tolerated_flags": [{"kind": "indices-not-mattering", "object": "Corelib.Init.Logic.eq"}],
                   "rewrite_rules": False,
                   "prechecked": [{"library": "Corelib.Init.Prelude", "sha256": a.prelude_sha256}],
                   "challenge_files": entries}
            cp = os.path.join(ctx.cdir, "config.json")
            with open(cp, "w") as f:
                json.dump(cfg, f)
            argv += ["-compare", cp, "-challenge", ctx.chal, "-compare-out", ctx.verdict]
        elif "@" in t:
            raise SystemExit("unknown token %s" % t)
        else:
            argv.append(t)
    return argv, fit1, cwd


def limits(as_kib):
    def pre():
        hard = resource.getrlimit(resource.RLIMIT_STACK)[1]
        s = STACK_KIB * 1024
        if hard != resource.RLIM_INFINITY:
            s = min(s, hard)
        resource.setrlimit(resource.RLIMIT_STACK, (s, s))
        if as_kib is not None:
            resource.setrlimit(resource.RLIMIT_AS, (as_kib * 1024, as_kib * 1024))
    return pre


def clean_env():
    env = dict(os.environ)
    for k in UNSET:
        env.pop(k, None)
    return env


def run(argv, as_kib, cwd, out_path):
    """Run and retain the actual command under timeout --foreground; (return code, seconds)."""
    stem = os.path.splitext(out_path)[0]
    command = ["timeout", "--foreground", str(LIMIT)] + argv
    with open(stem + ".argv.json", "w") as f:
        json.dump(command, f)
        f.write("\n")
    with open(stem + ".cwd", "w") as f:
        f.write(os.path.abspath(cwd) + "\n")
    with open(out_path, "wb") as out:
        t0 = time.monotonic()
        p = subprocess.Popen(command, cwd=cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                             env=clean_env(), preexec_fn=limits(as_kib))
        rc = p.wait()
    secs = time.monotonic() - t0
    with open(stem + ".status.json", "w") as f:
        json.dump({"pid": p.pid, "exit": rc, "seconds": secs, "address_space_kib": as_kib,
                   "stack_kib": STACK_KIB, "timeout_seconds": LIMIT}, f)
        f.write("\n")
    keep_status(os.path.dirname(out_path), os.path.basename(stem), rc, None)
    return rc, secs


def keep_status(out, cid, rc, verdict_path):
    """<out>/<id>.exit: the exit status, the name of the signal that ended the run, or `timeout` (timeout's 124);
    <out>/<id>.verdict: a copy of the -compare-out file, only when the run wrote one."""
    if rc < 0:
        try:
            st = signal.Signals(-rc).name
        except ValueError:
            st = "signal %d" % -rc
    else:
        st = "timeout" if rc == 124 else str(rc)
    with open(os.path.join(out, cid + ".exit"), "w") as f:
        f.write(st + "\n")
    if verdict_path is not None and os.path.isfile(verdict_path):
        shutil.copyfile(verdict_path, os.path.join(out, cid + ".verdict"))


FITS = {}


def fit(a, control, cid):
    """The smallest whole GiB in which the honest control exits 0 (1 to 64), or None."""
    if control in FITS:
        return FITS[control]
    ctx = Ctx(a, "control-%d" % len(FITS))
    os.makedirs(ctx.cdir, exist_ok=True)
    argv, _, cwd = expand_template(control, ctx)
    k, found = 1, None
    while k <= 64:
        out_path = os.path.join(a.out, "%s-g%d.out" % (os.path.basename(ctx.cdir).replace("control-", "fit-control-"),
                                                    k))
        rc, _ = run(argv, k * GIB, cwd, out_path)
        if rc in (126, 127):
            raise SetupError("its honest-control command could not be executed")
        if rc == 0:
            found = k
            break
        k += 1
    with open(os.path.join(a.out, "fit.log"), "a") as f:
        f.write("%s\t%s GiB\t%s\n" % (cid, found, control))
    FITS[control] = found
    return found


# --- the judge

def kind(line):
    """What a fatal line is, in words."""
    if line is None:
        return "absent"
    if "Anomaly" in line:
        return "an anomaly"
    if line.startswith("Fatal Error: Failure"):
        return "a Failure"
    if "Out of memory" in line:
        return "out of memory"
    if "Stack overflow" in line:
        return "a stack overflow"
    if WORKER_PID.search(line):
        return "the main process's account of a failed worker"
    if "Corrupted file" in line:
        return "a refusal of other words"
    if line.startswith("Fatal Error: User error:"):
        return "a user error of other words"
    return "of other words"


def judge(e, data, rc, ctx, common=False):
    """The native checks, with only the baseline field semantics changed when common is true."""
    why = []
    text = data.decode("latin-1")
    lines = text.split("\n")
    blocks = fatal_blocks(lines)
    last = blocks[-1] if blocks else None
    last_line = last[0] if last else None
    x = ctx.expand

    if rc < 0:
        why.append("it was ended by a signal")
    elif rc == 124:
        why.append("it timed out")
    elif rc != e.get("exit", 0):
        why.append("its exit status is not the expected one")

    ref_block = None
    if common and ("last" in e or "block" in e):
        if last_line is None or not last_line.startswith(USER_ERROR):
            why.append("its last fatal block is not a controlled user error")
    if "last" in e and not common:
        want = x(e["last"])
        if last_line != want:
            why.append("its last fatal line is %s, not the expected one" % kind(last_line)
                       if last_line is not None else "it prints no fatal line")
        else:
            ref_block = last
    if "worker" in e:
        if common:
            mine = [b for b in blocks[:-1] if b[0].startswith(USER_ERROR)]
        else:
            want = x(e["worker"])
            mine = [b for b in blocks if b[0] == want]
        if mine:
            ref_block = mine[0]
        else:
            others = [b[0] for b in blocks[:-1]]
            why.append("no fatal line is the worker's refusal (the worker's is %s)"
                       % kind(others[0] if others else None))
        masked = WORKER_PID.sub("Worker process PID", last_line) if last_line else None
        if masked is None or not WORKER_LAST.match(masked):
            why.append("its last fatal line is not the main process's `Worker process PID exited with code 1` "
                       "(it is %s)" % (kind(last_line) if last_line else "absent"))
    if "while" in e:
        want = x(e["while"])
        cont = [ln.strip() for b in blocks[:-1] for ln in b[1:]]
        if want not in cont:
            why.append("no worker's block goes on with the expected `while checking the opaque proof of` line")
    if "block" in e and not common:
        if last is None:
            why.append("it prints no fatal line")
        else:
            wants = e["block"] if isinstance(e["block"], list) else [e["block"]]
            if normalize("\n".join(last)) not in [normalize(x(w)) for w in wants]:
                why.append("its last fatal message is not the expected text (it is %s)" % kind(last_line))
    if e.get("nofatal") and blocks:
        why.append("it prints a fatal line (%s)" % kind(blocks[-1][0]))
    if "notices" in e and notices(lines) != [x(n) for n in e["notices"]]:
        why.append("its progress notices and context summary are not the expected ones")
    if "output" in e and text != x(e["output"]):
        why.append("its output is not the expected text")
    if "verdict" in e:
        if not os.path.isfile(ctx.verdict):
            why.append("it writes no verdict file")
        else:
            with open(ctx.verdict, "rb") as f:
                verdict = f.read()
            if common:
                want = theorem_verdicts(json.loads(e["verdict"]))
                try:
                    got = theorem_verdicts(json.loads(verdict))
                except (ValueError, TypeError, KeyError):
                    why.append("its verdict file is not a JSON theorem verdict document")
                else:
                    if got != want:
                        why.append("its theorem names and verdicts are not the expected ones")
            elif verdict.decode("latin-1").rstrip("\n") != e["verdict"].rstrip("\n"):
                why.append("its verdict file is not the expected one")
    if e.get("noverdict") and os.path.exists(ctx.verdict):
        why.append("it writes a verdict file")
    if e.get("noreport"):
        if any(ln.startswith("Warning: Statement report") for ln in lines):
            why.append("it prints a `Statement report` warning")
        if any(ln.strip() == "END STATEMENT REPORT" for ln in lines):
            why.append("it prints `END STATEMENT REPORT`")
    if "contains" in e and normalize(x(e["contains"])) not in normalize(text):
        why.append("its output does not hold the expected refusal")
    if e.get("noanomaly") and "Anomaly" in text:
        why.append("its output holds `Anomaly`")
    if e.get("noerror") and any(ln.startswith("Error") for ln in lines):
        why.append("its output holds an error")
    if "scan" in e:
        on = e["scan"]["on"]
        ref = ref_block if ref_block is not None else last
        msg = {"ref": ref and "\n".join(ref), "last": last and "\n".join(last), "output": text}[on]
        if msg is not None:
            for p in e["scan"]["drop"]:
                msg = msg.replace(x(p), "")
            if outside(msg):
                why.append("its fatal message holds bytes outside 0x0A and 0x20-0x7E")
    if "context" in e:
        if common:
            fatal_at = [i for i, ln in enumerate(lines) if ln.startswith(FATAL)]
            if not fatal_at or not any(ln.startswith("Context:") for ln in lines[:fatal_at[-1]]):
                why.append("it prints no `Context:` line before its last fatal line")
        else:
            got = context_lines(lines)
            if got is None:
                why.append("it prints no `Context:` line")
            elif (WHITE.sub("", "".join(mask_digests(ln) for ln in got))
                  != WHITE.sub("", "".join(x(ln) for ln in e["context"]))):
                why.append("the `Context:` line and the dump before its fatal line are not the expected ones")
    return why


def theorem_verdicts(doc):
    """The exact sorted theorem pairs; malformed documents are not empty verdicts."""
    if not isinstance(doc, dict) or not isinstance(doc["theorems"], list):
        raise ValueError("no theorem list")
    pairs = []
    for theorem in doc["theorems"]:
        if (not isinstance(theorem, dict) or not isinstance(theorem["name"], str)
                or not isinstance(theorem["verdict"], str)):
            raise ValueError("invalid theorem verdict")
        pairs.append((theorem["name"], theorem["verdict"]))
    return sorted(pairs)


def judge_baseline(e, data, rc, ctx):
    """B's common oracle, derived only from the native expected fields, never an observed output."""
    common = {k: v for k, v in e.items() if k not in ("while", "contains", "notices", "output")}
    return judge(common, data, rc, ctx, common=True)


def read_cases(path):
    out = []
    with open(path, encoding="utf-8") as source:
        for n, line in enumerate(source, 1):
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            f = line.split("\t")
            if len(f) != 5:
                raise SetupError("%s line %d has %d fields, not 5" % (path, n, len(f)))
            out.append({"id": f[0], "paths": f[1], "template": f[2], "expect": json.loads(f[3]), "what": f[4]})
    return out


def result(cid, paths, outcome, reasons, rc=None):
    """Classification follows the native path column, not an ID prefix or a measured result."""
    return {"id": cid, "paths": paths, "kind": "regression" if paths == "H" else "behavior",
            "outcome": outcome, "setup": outcome in ("setup", "skipped"), "reasons": reasons, "exit": rc}


def write_summary(out, profile, rows, complete):
    counts = {"setup_errors": 0, "behavior_failures": 0, "regression_failures": 0, "ok": 0, "skipped": 0}
    for row in rows:
        outcome = row["outcome"]
        if outcome == "fail":
            counts[row["kind"] + "_failures"] += 1
        else:
            counts[{"setup": "setup_errors", "ok": "ok", "skipped": "skipped"}[outcome]] += 1
    with open(os.path.join(out, "summary.json.tmp"), "w") as f:
        json.dump({"profile": profile, "complete": complete, "counts": counts, "rows": rows}, f, indent=2)
        f.write("\n")
    os.replace(os.path.join(out, "summary.json.tmp"), os.path.join(out, "summary.json"))
    return counts


def initial_results(cases):
    pending = ["no completed run record"]
    return ([result(cid, "W14", "setup", pending) for cid in W14_IDS]
            + [result(c["id"], c["paths"], "setup", pending) for c in cases])


def initialize_output(path, profile, cases):
    """Clear only this harness's records, retaining unrelated files in a caller-supplied directory."""
    if not path:
        raise SetupError("ROCQCHK_CRAFTED_OUT is empty")
    path = os.path.abspath(path)
    os.makedirs(path, exist_ok=True)
    suffixes = (".argv", ".argv.json", ".cwd", ".status.json", ".out", ".exit", ".verdict", ".window",
                ".result", ".reason")
    for row in initial_results(cases):
        for suffix in suffixes:
            p = os.path.join(path, row["id"] + suffix)
            if os.path.lexists(p):
                os.unlink(p)
    with os.scandir(path) as entries:
        for entry in entries:
            if re.fullmatch(r"fit-control-[0-9]+-g[0-9]+\.(out|exit|argv\.json|cwd|status\.json)", entry.name):
                os.unlink(entry.path)
    with open(os.path.join(path, "profile.txt"), "w") as f:
        f.write(profile + "\n")
    for name in ("trees.log", "runs.tsv", "fit.log"):
        with open(os.path.join(path, name), "w"):
            pass
    write_summary(path, profile, initial_results(cases), False)


def read_w14(out, cid):
    def read(suffix):
        with open(os.path.join(out, cid + suffix), "rb") as f:
            return f.read()
    try:
        outcome = read(".result").decode("ascii").strip()
        reasons = read(".reason").decode("utf-8").splitlines()
        if outcome not in ("ok", "fail", "setup"):
            raise SetupError("malformed W14 outcome")
        status = read(".exit").decode("ascii").strip()
        rc = None if status == "not-run" else int(status)
        if outcome == "setup":
            return result(cid, "W14", outcome, reasons or ["W14 setup did not complete"], rc)
        if rc is None:
            raise SetupError("W14 has no process exit status")
        for suffix in (".out", ".window", ".argv", ".cwd"):
            data = read(suffix)
            if suffix != ".out" and not data:
                raise SetupError("empty W14 %s record" % suffix)
        if rc in (126, 127):
            raise SetupError("its command could not be executed")
        return result(cid, "W14", outcome, reasons, rc)
    except (OSError, UnicodeError, ValueError, SetupError) as e:
        why = "cannot read W14 run records: %s" % e
        print("SETUP %s: %s" % (cid, why), file=sys.stderr)
        return result(cid, "W14", "setup", [why])


def run_case(a, c, baseline, no_skip, runs):
    cid, e = c["id"], c["expect"]
    rc = None
    try:
        if e.get("native") and a.native != "yes":
            return result(cid, c["paths"], "setup" if no_skip else "skipped", ["native compiler unavailable"])
        bad = tree_problems(a, c["template"] + " " + e.get("control", ""))
        if bad:
            optional = e.get("large_file") and all(st.startswith("skipped: ") for _, st in bad)
            why = ["its tree %s was not made: %s" % (t, st or "missing/unreadable forge.status") for t, st in bad]
            return result(cid, c["paths"], "skipped" if optional and not no_skip else "setup", why)
        ctx = Ctx(a, cid)
        if os.path.exists(ctx.cdir):
            shutil.rmtree(ctx.cdir)
        os.makedirs(ctx.cdir)
        argv, fit1, cwd = expand_template(c["template"], ctx)
        as_kib = None
        if fit1:
            k = fit(a, e["control"], cid)
            if k is None:
                raise SetupError("its honest control does not check under 64 GiB of address space")
            as_kib = (k + 1) * GIB
        out_path = os.path.join(a.out, cid + ".out")
        rc, secs = run(argv, as_kib, cwd, out_path)
        runs.write("%s\t%s\t%.3f\t%s\t%s\n" % (cid, rc, secs, as_kib or "-", " ".join(argv)))
        runs.flush()
        keep_status(a.out, cid, rc, ctx.verdict)
        if rc in (126, 127):
            raise SetupError("its command could not be executed")
        with open(out_path, "rb") as f:
            data = f.read()
        why = (judge_baseline if baseline else judge)(e, data, rc, ctx)
        return result(cid, c["paths"], "fail" if why else "ok", why, rc)
    except (OSError, UnicodeError, ValueError, SetupError, subprocess.SubprocessError) as e:
        return result(cid, c["paths"], "setup", [str(e)], rc)


def print_result(row, explicit_setup):
    cid, outcome = row["id"], row["outcome"]
    if outcome == "ok":
        print("ok %s" % cid, flush=True)
    elif outcome == "skipped":
        print("skipped %s" % cid, flush=True)
    elif outcome == "setup" and explicit_setup:
        print("SETUP %s: %s" % (cid, "; ".join(row["reasons"])), flush=True)
    else:
        print("FAIL %s (path %s): %s" % (cid, row["paths"], "; ".join(row["reasons"])), flush=True)


def main():
    profile = select_profile(os.environ.get("ROCQCHK_CRAFTED_PROFILE"))
    if sys.argv[1:] == ["--select"]:
        print(profile)
        return 0
    if len(sys.argv) == 3 and sys.argv[1] == "--init-output":
        cases = read_cases(os.path.join(os.path.dirname(__file__), "cases.tsv"))
        initialize_output(sys.argv[2], profile, cases)
        return 0
    ap = argparse.ArgumentParser()
    for k in ("cases", "trees", "work", "out", "repro", "rc", "rq", "coqlib", "ocaml-version", "native", "start"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--max-int", type=int, required=True)
    a = ap.parse_args()
    if not a.out:
        raise SetupError("ROCQCHK_CRAFTED_OUT / --out is empty")
    a.trees, a.work, a.out, a.repro = (os.path.abspath(p) for p in (a.trees, a.work, a.out, a.repro))
    cases = read_cases(a.cases)
    pre = prelude(a.coqlib)
    if pre is None:
        raise SetupError("Corelib.Init.Prelude.vo is missing")
    a.prelude_sha256 = sha256(pre)
    baseline = profile == "baseline-b"
    no_skip = (baseline or os.environ.get("ROCQCHK_CRAFTED_NO_SKIP") == "1"
               or os.environ.get("ROCQCHK_CRAFTED_STRICT_ENV") == "1")
    rows = [read_w14(a.out, cid) for cid in W14_IDS] + initial_results(cases)[len(W14_IDS):]
    with open(os.path.join(a.out, "runs.tsv"), "w") as runs:
        for row in rows[:len(W14_IDS)]:
            runs.write("%s\t%s\t-\t-\t%s.argv\n" % (row["id"], row["exit"], row["id"]))
        for index, c in enumerate(cases, len(W14_IDS)):
            row = run_case(a, c, baseline, no_skip, runs)
            rows[index] = row
            print_result(row, no_skip)
            write_summary(a.out, profile, rows, False)
    counts = write_summary(a.out, profile, rows, True)
    table = rows[len(W14_IDS):]
    ran = sum(row["outcome"] != "skipped" for row in table)
    ok = sum(row["outcome"] == "ok" for row in table)
    print("cases: %d run, %d ok, %d s" % (ran, ok, int(time.time()) - int(a.start)), flush=True)
    if counts["setup_errors"]:
        return 2
    return 1 if counts["behavior_failures"] or counts["regression_failures"] else 0


if __name__ == "__main__":
    try:
        code = main()
    except UsageError as e:
        print("rocqchk_crafted: %s" % e, file=sys.stderr)
        code = 2
    except (OSError, UnicodeError, ValueError, SetupError) as e:
        print("rocqchk_crafted: SETUP FAILURE: %s" % e, file=sys.stderr)
        code = 2
    sys.exit(code)
