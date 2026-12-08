#!/usr/bin/env python3
"""The runner of misc/rocqchk_cyclic.sh.

  python3 misc/rocqchk_cyclic/run.py WORK_DIR INVENTORY

runs from test-suite/ with $BIN and $coqc as the misc rule of test-suite/Makefile exports them. By default it
compiles the honest fixtures, forges every tree and runs every case of the case table (cases.py). With
ROCQCHK_CYCLIC_PROFILE=behavior-s1-s15 it builds and runs only the 31 selected S rows and their fixture closure.
It judges the selected ids of INVENTORY with judges.py and prints one line per id, in INVENTORY's order:
`ok <id>` or
`FAIL <id> (path <W>): <reason>`. A reason is fixed for each kind of failure: it holds no exit code, signal, time,
pid, path or placement, so a run that fails the same way prints the same line. An id with a run that could not be
made (its fixture or forge failed, or the case table has no run for it) is `FAIL <id> (path <W>): not run`.
Nothing else goes to stdout. It exits 1 when an id failed, 0 otherwise. With ROCQCHK_CYCLIC_DETAILS set, each
failed id's runs (command, outcome, reason, the last lines of output) follow on stderr.

  python3 -B misc/rocqchk_cyclic/run.py --select INVENTORY

only validates the profile and literal inventory and prints the selected TSV rows; it starts no build or checker.
An unset ROCQCHK_CYCLIC_PROFILE selects the complete inventory; empty or unknown values are usage errors (exit 2).

ROCQCHK_CYCLIC_CAPTURE_DIR retains a fresh capture bundle, including cyclic-placements.json, per-Spec
runs/<name>/placement.json, references, raw outputs and fixture/readback logs. It must name an empty writable
directory, or a new directory whose parent exists and is writable; empty values and symlink paths are usage errors.
--select validates this directory before any builds. With the variable unset, no bundle is copied outside WORK_DIR.
The runner retains the selected rows, after runtime-tag filtering, in WORK_DIR/selected-inventory.tsv.

ROCQCHK_RECORD_WRAP optionally names an absolute executable recorder, with fresh absolute output directory
ROCQCHK_RECORD_DIR. Every checker Spec and reference then uses its stdout-then-stderr replay, not the original
stream interleaving. Only the primary S1-S15 Specs declare a BEHAVIOR/<id> key; references have no case key.

Every rocqchk run is `rocqchk -o -bytecode-compiler yes -d checker-scan -Q <tree> T` and the row's arguments,
under `timeout --foreground 60`, `ulimit -s 8192` and an address-space limit of 24 GiB, or the inherited one where
the hard limit is lower (so a huge allocation fails at that limit instead of exhausting the machine's memory),
with stdin /dev/null, stdout and stderr together, and ROCQCHK_CHECK_AT=before:<the row's library>:<dir>
whose `go` file is already there, so the hook only leaves a before-<pid> mark when the check of that library
begins. The window rows (T1a, T1b, T2a-*, T2b-*) add ROCQCHK_OPAQUE_AT and drive its stop points. DIFF-corpus's
differential program, which decodes what the scanner admits, runs under the same stack and address-space limits.
"""
import concurrent.futures
import copy
import hashlib
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import time
import tempfile
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True  # no __pycache__ in the source tree
import vobytes  # noqa: E402
from cases import C6_RUNS, CONTROLS, PLACE_SEG, SEGMENT, case_table, u_items  # noqa: E402
from judges import Accept, c6_linear  # noqa: E402

LIMIT = 60
# The stack and the guard of every rocqchk run and of the differential program; exit 125 when one cannot be set.
LIMITS = ('ulimit -s 8192 || exit 125; '
          'ulimit -v 25165824 2>/dev/null || [ "$(ulimit -H -v)" != unlimited ] || exit 125; ')
WRAP = LIMITS + 'echo $$ > "$0" || exit 125; exec "$@"'
SAFE_PATH = re.compile(r"^[A-Za-z0-9_./+-]+$")


class Env:
    """What every step reads: the work directory, the binaries, the environment of the rocqchk runs."""

    def __init__(self, work):
        self.work = work
        self.bin = os.environ.get("BIN", "")
        self.coqc = os.environ.get("coqc", "")
        self.rocqchk = self.bin + "rocqchk"
        self.log = open(os.path.join(work, "steps.log"), "a")
        env = dict(os.environ)
        for k in ("ROCQCHK_OPAQUE_AT", "ROCQCHK_INTERN_AT", "ROCQCHK_CHECK_AT",
                  "COQ_TEST_SUITE_STATEMENT_REPORT_UNREADABLE"):
            env.pop(k, None)
        self.env = env
        wrapper = env.get("ROCQCHK_RECORD_WRAP")
        if wrapper is not None:
            if not os.path.isabs(wrapper) or not os.path.isfile(wrapper) or not os.access(wrapper, os.X_OK):
                raise UsageError("ROCQCHK_RECORD_WRAP must be an absolute executable path")
            if not os.path.isabs(env.get("ROCQCHK_RECORD_DIR", "")):
                raise UsageError("ROCQCHK_RECORD_DIR must be absolute when recording")

    def say(self, text):
        self.log.write(text.rstrip("\n") + "\n")
        self.log.flush()

    def step(self, argv, cwd=None, limit=900, record=None, output_path=None):
        """Run a build step (coqc, a forger, ocamlfind) under timeout --foreground; (exit code, output)."""
        command = ["timeout", "--foreground", str(limit)] + argv
        if record is not None:
            record.update(argv=argv, command_argv=command, cwd=os.path.realpath(cwd or os.getcwd()),
                          executed=False, status=None)
        p = subprocess.run(command, cwd=cwd, env=self.env,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if record is not None:
            record.update(executed=True, status="timeout" if p.returncode == 124 else
                          "nostart" if p.returncode in (125, 126, 127) else p.returncode,
                          returncode=p.returncode)
        if output_path is not None:
            with open(output_path, "wb") as f:
                f.write(p.stdout)
        out = p.stdout.decode("utf-8", "replace")
        self.say("$ %s\n%s[exit %d]" % (" ".join(shlex.quote(a) for a in argv), out, p.returncode))
        return p.returncode, out


# ------------------------------------------------------------------------------------------------ fixtures, trees

SRC = ("X", "ClX", "C4", "ClC4", "C2", "ClC2", "C5", "ClC5", "C5s", "ClC5s", "Swap", "UseSwap")


class Trees:
    """Each tree is a directory of .vo files that a run binds with -Q <tree> T; self.dirs[name] is its path, or
    the tree is missing (self.failed[name] says why)."""

    def __init__(self, E, needed=None):
        self.E, self.needed = E, needed
        self.root = os.path.join(E.work, "trees")
        os.makedirs(self.root)
        self.dirs, self.failed = {}, {}

    def needs(self, name):
        return self.needed is None or name in self.needed

    def make(self, name, files, edit=None, base=None):
        """Tree `name` from `files` (basenames) of tree `base` (default honest), then edit(dir) (it raises
        vobytes.ForgeError or ForgeFailed when an edit or its read-back fails)."""
        if not self.needs(name):
            return
        base = base or "honest"
        if base not in self.dirs:
            self.failed[name] = "its base tree %s is missing" % base
            return
        d = os.path.join(self.root, name)
        os.makedirs(d)
        try:
            for f in files:
                shutil.copyfile(os.path.join(self.dirs[base], f), os.path.join(d, f))
            if edit:
                line = edit(d)
                if line:
                    self.E.say("tree %s: %s" % (name, line))
            self.dirs[name] = d
        except (vobytes.ForgeError, ForgeFailed, OSError) as e:
            self.failed[name] = str(e)
            self.E.say("tree %s FAILED: %s" % (name, e))


class ForgeFailed(Exception):
    pass


def coqc(E, d, root, f):
    """$coqc (the misc rule's `eval rocq c -q -R prerequisite TestSuite ...`) on d/f, d bound to root."""
    return E.step(["bash", "-c", '$coqc -native-compiler no -R "$1" "$2" "$1/$3"', "_", d, root, f])[0] == 0


def build_fixtures(E, T):
    """Compile the honest fixture trees needed by the selected cases; all trees in a default strict run."""
    def compiled(name, srcdir, files, root="T"):
        if not T.needs(name):
            return None
        d = os.path.join(E.work, "fx", name)
        if T.needed is None:
            shutil.copytree(os.path.join(HERE, srcdir), d)
        else:
            os.makedirs(d)
            for f in files:
                shutil.copyfile(os.path.join(HERE, srcdir, f + ".v"), os.path.join(d, f + ".v"))
        for f in files:
            if not coqc(E, d, root, f + ".v"):
                T.failed[name] = "%s.v does not compile" % f
                return None
        T.dirs[name] = d
        return d

    sources = SRC if T.needs("swap") else tuple(f for f in SRC if f not in ("Swap", "UseSwap"))
    compiled("honest", "src", sources)
    compiled("swapj", "swapj", ["Swap"])
    compiled("chaldep", "chaldep", ["ClC4"])
    # lazyopaque's Dep, compiled as misc/rocqchk_lazyopaque.sh compiles it: rocq c, the empty root (which $coqc's
    # eval cannot pass), so that its (u) edit lands on the same bytes
    if T.needs("lazyu"):
        d = os.path.join(E.work, "fx", "lazyu")
        shutil.copytree(os.path.join(HERE, "lazyu"), d)
        if E.step([E.bin + "rocq", "c", "-native-compiler", "no", "-R", d, "", os.path.join(d, "Dep.v")])[0] == 0:
            T.dirs["lazyu"] = d
        else:
            T.failed["lazyu"] = "Dep.v does not compile"
    # C6: N = 2,000 physically distinct, structurally equal MEident aliases, then 2N and 4N
    if T.needs("c6"):
        d = os.path.join(E.work, "fx", "c6")
        os.makedirs(d)
        ok = True
        for _, n in C6_RUNS:
            with open(os.path.join(d, "C6_%d.v" % n), "w") as f:
                f.write("Module M. Definition a := Prop. End M.\n")
                f.write("".join("Module A%d := M.\n" % i for i in range(1, n + 1)))
            ok = coqc(E, d, "T", "C6_%d.v" % n) and ok
        if ok:
            T.dirs["c6"] = d
        else:
            T.failed["c6"] = "a C6 fixture does not compile"


def forge(E, *args):
    """ocaml misc/rocqchk_cyclic/forge.ml ARGS...; its last line must be a "verified" one."""
    rc, out = E.step(["ocaml", "misc/rocqchk_cyclic/forge.ml"] + list(args))
    lines = out.strip().splitlines()
    if rc != 0 or not lines or not lines[-1].startswith("verified"):
        raise ForgeFailed("forge.ml %s: %s" % (args[0], lines[-1] if lines else "no output"))
    return lines[-1]


def tag_limit(E, T):
    """Obj.last_non_constant_constructor_tag of the runtime under test, or None."""
    if "honest" not in T.dirs:
        return None
    rc, out = E.step(["ocaml", "misc/rocqchk_cyclic/forge.ml", "taglimit", os.path.join(T.dirs["honest"], "X.vo")])
    m = re.match(r"^(\d+)$", out.strip().splitlines()[-1] if out.strip() else "")
    return int(m.group(1)) if rc == 0 and m else None


def build_trees(E, T, limit):
    def x_size(d):
        return os.path.getsize(os.path.join(d, "X.vo"))

    def ocaml_lib(kind, lib, client):
        def edit(d):
            src = T.dirs["honest"]
            return forge(E, kind, os.path.join(src, lib + ".vo"), os.path.join(src, client + ".vo"), "T." + lib,
                         os.path.join(d, lib + ".vo"), os.path.join(d, client + ".vo"))
        return edit

    def ocaml_x(*cmd, lib="X"):
        def edit(d):
            return forge(E, *(list(cmd) + [os.path.join(T.dirs["honest"], lib + ".vo"), os.path.join(d, lib + ".vo")]))
        return edit

    def byte(fn, *args):
        return lambda d: fn(os.path.join(d, "X.vo"), *args)

    XC = ["X.vo", "ClX.vo"]
    T.make("c4f", [], ocaml_lib("c4", "C4", "ClC4"))
    T.make("c2f", [], ocaml_lib("c2", "C2", "ClC2"))
    T.make("c5f", ["ClC5.vo"], ocaml_x("c5", lib="C5"))
    T.make("c5sf", ["ClC5s.vo"], ocaml_x("c5", lib="C5s"))
    for m in ("m5", "m6", "m7", "m8"):
        T.make(m, ["ClX.vo"], ocaml_x("summary", m))
    T.make("vm", XC, byte(vobytes.corrupt, "vmlibrary"))
    T.make("m1-past", XC, lambda d: vobytes.set_length(os.path.join(d, "X.vo"), "opaques", x_size(d) + 128))
    T.make("m1-zero", XC, byte(vobytes.set_length, "opaques", 0))
    T.make("m1-neg", XC, byte(vobytes.set_length, "opaques", -17))
    T.make("m1b-digest", XC, byte(vobytes.zero_digest, "opaques"))
    T.make("m1b-nodigest", XC, byte(vobytes.remove_digest, "opaques"))
    for k in (1, 7, 19):
        T.make("m2-cut%d" % k, XC, byte(vobytes.set_position_from_end, "opaques", k))
    for s in ("empty", "badmagic", "datalen-small", "datalen-big", "past", "nobj", "nobj1", "block32", "block64",
              "string32", "dblarr8", "code1a", "shared8-zero", "shared8-far", "noobj"):
        T.make("s-" + s, XC, byte(vobytes.stream, "opaques", s))
    T.make("m2b-plus1", XC, byte(vobytes.whsize, "opaques", "plus1"))
    T.make("m2b-big", XC, byte(vobytes.whsize, "opaques", "big"))
    T.make("m4", XC, byte(vobytes.wrongtype, "opaques", "library"))
    T.make("lazyu-poke", ["Dep.vo"], lambda d: vobytes.poke(os.path.join(d, "Dep.vo"), "opaques", 24,
                                                           bytes.fromhex("deadbeefdeadbeef")), base="lazyu")
    # The U1-U5 trees: the placeholder trees u-ph-<seg> (forge.ml place), then u-<id>-<seg> (vobytes.place; the
    # accepted controls in an extra opaques entry, u-ph-opqx, instead of opq), and for U4 u-<kind>-<seg> from the
    # honest X (vobytes.uheader). A library-segment change is followed by vobytes.redigest of ClX.vo.
    for seg in ("sum", "lib", "opq", "opqx"):
        T.make("u-ph-" + seg, XC, ocaml_x("place", seg))
    honest_x = os.path.join(T.dirs["honest"], "X.vo") if "honest" in T.dirs else None
    for uid, (places, _, item) in sorted(u_items(limit).items()):
        for seg in sorted({PLACE_SEG[p] for p in places}):
            def edit(d, seg=seg, uid=uid, item=item):
                x = os.path.join(d, "X.vo")
                if uid.startswith("U4-"):
                    line = vobytes.uheader(x, SEGMENT[seg], item)
                else:
                    line = vobytes.place(x, SEGMENT[seg], uid, item)
                if seg == "lib":
                    line += "; " + vobytes.redigest(os.path.join(d, "ClX.vo"), honest_x, x)
                return line
            base = None if uid.startswith("U4-") else "u-ph-" + ("opqx" if seg == "opq" and uid in CONTROLS else seg)
            T.make("u-%s-%s" % (uid, seg), XC, edit, base=base)
    # the window rows' two tables must be as long as each other (lazyopaque's (j))
    if "honest" in T.dirs and "swapj" in T.dirs:
        a = vobytes.segment_range(os.path.join(T.dirs["honest"], "Swap.vo"), "opaques")[1]
        b = vobytes.segment_range(os.path.join(T.dirs["swapj"], "Swap.vo"), "opaques")[1]
        if a == b:
            T.dirs["swap"] = T.dirs["honest"]
        else:
            T.failed["swap"] = "the two Swap tables are %d and %d bytes long" % (a, b)


# ------------------------------------------------------------------------------------------------ running

class Result:
    def __init__(self, spec, rdir, tree, chal):
        self.spec, self.rdir, self.tree, self.chal = spec, rdir, tree, chal
        self.status, self.lines, self.marks, self.verdict = None, [], [], None
        self.main_pid, self.window = None, None
        self.argv = []
        self.executed, self.finished = False, False
        self.environment, self.command_argv = {}, []


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


class Runner:
    def __init__(self, E, T):
        self.E, self.T = E, T
        self.records = {}
        with open(os.path.join(HERE, "compare-config.json")) as f:
            self.config = json.load(f)
        self.prelude = None
        rc, out = E.step([E.bin + "rocq", "-where"])
        where = out.strip().splitlines()[-1] if rc == 0 and out.strip() else ""
        for p in ("theories/Corelib/Init/Prelude.vo", "theories/Init/Prelude.vo"):
            if where and os.path.isfile(os.path.join(where, p)):
                self.prelude = sha256(os.path.join(where, p))
                break

    def runnable(self, spec):
        return all(t in self.T.dirs for t in spec.trees()) and (not spec.cmp or self.prelude)

    def prepare(self, spec):
        rdir = os.path.join(self.E.work, "refs" if spec.id is None else "runs", spec.name)
        os.makedirs(os.path.join(rdir, "hooks"))
        open(os.path.join(rdir, "hooks", "go"), "w").close()
        tree = self.T.dirs[spec.tree]
        if spec.window:
            # the window rows change Swap.vo in place: a copy of their own
            tree = os.path.join(rdir, "tree")
            os.makedirs(tree)
            for f in ("Swap.vo", "UseSwap.vo"):
                shutil.copyfile(os.path.join(self.T.dirs["swap"], f), os.path.join(tree, f))
        argv = [self.E.rocqchk, "-o", "-bytecode-compiler", "yes", "-d", "checker-scan", "-Q", tree, "T"]
        if spec.j is not None:
            argv += ["-j", str(spec.j)]
        if spec.budget:
            argv += ["-worker-budget", "60"]
        if spec.sr:
            req = os.path.join(rdir, "req.txt")
            with open(req, "w") as f:
                f.write("req %s -\n" % spec.sr)
            argv += ["-statement-report", req]
        chal = None
        if spec.cmp:
            ctree, files, theorem, extra = spec.cmp
            chal = os.path.join(rdir, "challenge")
            os.makedirs(chal)
            for f in files + extra:
                shutil.copyfile(os.path.join(self.T.dirs[ctree], f), os.path.join(chal, f))
            cfg = copy.deepcopy(self.config)
            cfg["theorems"][0]["name"] = theorem
            cfg["prechecked"][0]["sha256"] = self.prelude
            cfg["challenge_files"] = [{"path": f, "sha256": sha256(os.path.join(chal, f))} for f in files]
            with open(os.path.join(rdir, "config.json"), "w") as f:
                json.dump(cfg, f)
            argv += ["-compare", os.path.join(rdir, "config.json"), "-challenge", chal,
                     "-compare-out", os.path.join(rdir, "out.json")]
        argv += spec.sel
        env = dict(self.E.env, ROCQCHK_CHECK_AT="before:%s:%s" % (spec.hook, os.path.join(rdir, "hooks")))
        res = Result(spec, rdir, tree, chal)
        res.argv = argv
        self.records[spec.name] = res
        return res, env

    def spawn(self, res, env):
        out = open(os.path.join(res.rdir, "output.txt"), "wb")
        res.command_argv = ["timeout", "--foreground", str(LIMIT), "bash", "-c", WRAP,
                            os.path.join(res.rdir, "pid")] + res.argv
        res.environment = {k: env[k] for k in ("ROCQCHK_CHECK_AT", "ROCQCHK_OPAQUE_AT", "ROCQCHK_INTERN_AT",
                                             "OCAMLRUNPARAM") if k in env}
        command = res.command_argv
        wrapper = env.get("ROCQCHK_RECORD_WRAP")
        if wrapper is not None:
            prefix = [wrapper, "--name", "cyclic-" + res.spec.name]
            if res.spec.id is not None and re.fullmatch(r"S(?:[1-9]|1[0-5]|3b|7b|8b)-.*", res.spec.id):
                prefix += ["--key", "BEHAVIOR/" + res.spec.id]
            command = prefix + ["--"] + command
        p = subprocess.Popen(command,
                             cwd=res.rdir, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT)
        res.executed = True
        return p, out

    def finish(self, res, p, out):
        rc = p.wait()
        out.close()
        res.status = "timeout" if rc == 124 else "nostart" if rc in (125, 126, 127) else rc
        with open(os.path.join(res.rdir, "output.txt"), "rb") as f:
            res.lines = f.read().decode("utf-8", "replace").splitlines()
        res.marks = sorted(n for n in os.listdir(os.path.join(res.rdir, "hooks")) if re.match(r"^before-\d+$", n))
        res.main_pid = read_pid(res.rdir)
        vf = os.path.join(res.rdir, "out.json")
        if os.path.exists(vf):
            try:
                with open(vf) as f:
                    res.verdict = json.load(f)
            except ValueError:
                res.verdict = "unreadable"
        res.finished = True
        return res

    def run(self, spec):
        res, env = self.prepare(spec)
        if spec.window:
            return Window(self, res, env).run()
        p, out = self.spawn(res, env)
        return self.finish(res, p, out)


def read_pid(rdir):
    try:
        with open(os.path.join(rdir, "pid")) as f:
            return int(f.read().strip())
    except (OSError, ValueError):
        return None


MARK = re.compile(r"^(before|captured|decoded)-(\d+)$")


class Window:
    """Drives ROCQCHK_OPAQUE_AT's stop points for one window row: a process stops at <point> of its read of
    T.Swap's table, creates <dir>/<point>-<pid> and goes on when <dir>/go or <dir>/go-<point>-<pid> exists.
    Nothing here signals a process; every wait ends when the run ends or 60 s after it started."""

    def __init__(self, runner, res, env):
        self.R, self.res, self.env = runner, res, env
        self.dir = os.path.join(res.rdir, "w")
        os.makedirs(self.dir)
        self.vo = os.path.join(res.tree, "Swap.vo")
        self.pos, self.len = vobytes.segment_range(self.vo, "opaques")
        with open(self.vo, "rb") as f:
            self.full_vo = f.read()
        swapj = os.path.join(runner.T.dirs["swapj"], "Swap.vo")
        with open(swapj, "rb") as f:
            f.seek(vobytes.segment_range(swapj, "opaques")[0])
            self.swapped = f.read(self.len)
        self.seen, self.queue = set(), []

    def overwrite(self, data):
        with open(self.vo, "r+b") as f:
            f.seek(self.pos)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())

    # The fixture edits below change only self.vo, the run's own copy of Swap.vo; restore_file undoes each of them.
    def restore_file(self):
        if os.path.isdir(self.vo) and not os.path.islink(self.vo):
            os.rmdir(self.vo)
        with open(self.vo, "wb") as f:
            f.write(self.full_vo)
            f.flush()
            os.fsync(f.fileno())

    def replace_with_dir(self):
        """Swap.vo made an empty directory, which opens read-only but cannot be read."""
        os.unlink(self.vo)
        os.mkdir(self.vo)
        try:
            fd = os.open(self.vo, os.O_RDONLY)
        except OSError:
            return "the directory that replaced Swap.vo does not open read-only"
        try:
            os.read(fd, 1)
        except OSError:
            return None
        finally:
            os.close(fd)
        return "reading the directory that replaced Swap.vo did not fail"

    def remove_file(self):
        os.unlink(self.vo)

    def truncate_short(self):
        """Swap.vo cut to one byte of its table: the table's start is in the file, its end is not."""
        if not (self.pos > 0 and self.len > 1):
            return "T.Swap's table is too short to cut inside its range"
        with open(self.vo, "r+b") as f:
            f.truncate(self.pos + 1)
            f.flush()
            os.fsync(f.fileno())
        return None

    def touch(self, name):
        open(os.path.join(self.dir, name), "w").close()

    def poll(self):
        for n in sorted(os.listdir(self.dir)):
            m = MARK.match(n)
            if m and n not in self.seen:
                self.seen.add(n)
                self.queue.append((m.group(1), int(m.group(2))))

    def wait(self, pred, other):
        """The first new mark pred takes; other(mark) for each other new mark meanwhile; None when the run ended
        or 60 s passed first."""
        while True:
            self.poll()
            while self.queue:
                mk = self.queue.pop(0)
                if pred(mk):
                    return mk
                other(mk)
            if self.p.poll() is not None:
                self.poll()
                if not self.queue:
                    return None
            elif time.monotonic() > self.deadline:
                return None
            else:
                time.sleep(0.02)

    def run(self):
        points = "before,captured,decoded" if self.res.spec.window == "T1b" else "before"
        env = dict(self.env, ROCQCHK_OPAQUE_AT="%s:T.Swap:%s" % (points, self.dir))
        self.deadline = time.monotonic() + LIMIT
        self.p, out = self.R.spawn(self.res, env)
        main = None
        while main is None and self.p.poll() is None and time.monotonic() < self.deadline:
            main = read_pid(self.res.rdir)
            time.sleep(0.01)
        main = main or read_pid(self.res.rdir)
        try:
            self.res.window = getattr(self, self.res.spec.window)(main)
        finally:
            if self.p.poll() is None:
                self.touch("go")
            self.R.finish(self.res, self.p, out)
            self.restore_file()
        return self.res

    def hold(self, mk):
        pass

    def release(self, mk):
        self.touch("go-%s-%d" % mk)

    def T1a(self, main):
        # lazyopaque's (j): the table replaced, at `before`, by the other Swap's (as long, well formed, acyclic)
        if not self.wait(lambda m: m[0] == "before", self.hold):
            return "no process stopped at 'before' to read T.Swap's table"
        self.overwrite(self.swapped)
        self.touch("go")
        return None

    def T1b(self, main):
        b = self.wait(lambda m: m[0] == "before", self.hold)
        if not b:
            return "no process stopped at 'before' to read T.Swap's table"
        self.release(b)
        if not self.wait(lambda m: m == ("captured", b[1]), self.hold):
            return "the released process did not stop at 'captured'"
        self.overwrite(b"\x7f" * self.len)
        self.release(("captured", b[1]))
        others = []
        d = self.wait(lambda m: m == ("decoded", b[1]), lambda m: others.append(m) if m[0] != "before" else None)
        self.restore_file()
        self.touch("go")
        if not d:
            return "the released process did not stop at 'decoded'"
        if others:
            return "another process read T.Swap's table while its bytes were overwritten"
        return None

    def worker_window(self, main, edit):
        """A worker's read of T.Swap's table stopped at `before`, edit(), the worker released; the main process's
        read of the table again stopped at `before`, Swap.vo restored, the main process released. edit returns a
        reason it failed, or None."""
        w = self.wait(lambda m: m[0] == "before", self.hold)
        if not w:
            return "no worker stopped at 'before' to read T.Swap's table"
        if w[1] == main:
            return "the main process read T.Swap's table before any worker"
        r = edit()
        if r:
            return r
        self.release(w)
        m = self.wait(lambda m: m == ("before", main), self.release)
        self.restore_file()
        if not m:
            return "the main process did not stop at 'before' to read T.Swap's table again"
        self.release(m)
        self.touch("go")
        return None

    def late_window(self, main, edit):
        """Every worker released with Swap.vo untouched; the main process's late read of T.Swap's table stopped at
        `before`, edit(), the main process released. edit returns a reason it failed, or None."""
        m = self.wait(lambda m: m == ("before", main), self.release)
        if not m:
            return "the main process did not stop at 'before' in its late read of T.Swap's table"
        r = edit()
        if r:
            return r
        self.release(m)
        self.touch("go")
        return None

    def T2a(self, main):
        return self.worker_window(main, lambda: self.overwrite(self.swapped))

    def T2a_dir(self, main):
        return self.worker_window(main, self.replace_with_dir)

    def T2b(self, main):
        return self.late_window(main, lambda: self.overwrite(self.swapped))

    def T2b_dir(self, main):
        return self.late_window(main, self.replace_with_dir)

    def T2b_remove(self, main):
        return self.late_window(main, self.remove_file)

    def T2b_truncate(self, main):
        return self.late_window(main, self.truncate_short)


def diff_corpus(E, T, record):
    """DIFF-corpus: diff.ml, compiled against the build's rocq-runtime.checklib, over every .vo of the trees."""
    d = os.path.join(E.work, "diff")
    output_dir = os.path.join(E.work, "runs", "DIFF-corpus")
    os.makedirs(output_dir)
    record.update(compile={}, run={}, inputs=[])
    os.makedirs(d)
    shutil.copyfile(os.path.join(HERE, "diff.ml"), os.path.join(d, "diff.ml"))
    if shutil.which("ocamlfind") is None:
        return "ocamlfind is not available"
    comp = "ocamlopt" if E.step(["ocamlfind", "ocamlopt", "-version"])[0] == 0 else "ocamlc"
    rc, out = E.step(["ocamlfind", comp, "-thread", "-w", "-a", "-package", "rocq-runtime.checklib", "-linkpkg",
                      "diff.ml", "-o", "diff.exe"], cwd=d, record=record["compile"],
                     output_path=os.path.join(d, "compile-output.txt"))
    if rc != 0:
        if re.search(r"Unbound module \S*MarshalScan", out):
            return "the build has no module MarshalScan (Coq_checklib.MarshalScan)"
        return "the differential program does not compile against the build"
    # the honest trees first, so that a forged tree's copy of an honest file is read under its honest label
    honest_trees = ("honest", "lazyu", "c6", "swapj", "chaldep")
    seen, inputs = set(), []
    for name in [t for t in honest_trees if t in T.dirs] + sorted(set(T.dirs) - set(honest_trees)):
        for f in sorted(os.listdir(T.dirs[name])):
            p = os.path.join(T.dirs[name], f)
            if f.endswith(".vo") and os.path.isfile(p):
                h = sha256(p)
                if h not in seen:
                    seen.add(h)
                    inputs.append(("%s/%s" % (name, f), p))
    with open(os.path.join(d, "list"), "w") as f:
        f.write("".join("%s\t%s\n" % i for i in inputs))
    record["inputs"] = [{"label": label, "path": os.path.relpath(path, E.work), "sha256": sha256(path)}
                        for label, path in inputs]
    rc, out = E.step(["bash", "-c", LIMITS + 'exec "$@"', "_", "./diff.exe", "list"], cwd=d, limit=600,
                     record=record["run"], output_path=os.path.join(output_dir, "output.txt"))
    if rc == 124:
        return "the differential program did not end within its limit"
    if rc in (125, 126, 127):
        return "the differential program could not start under its limits"
    if rc != 0:
        return "the differential program did not complete"
    rows = {}
    for l in out.splitlines():
        parts = l.split("\t")
        if len(parts) >= 3 and parts[0] in ("accepted", "refused", "mismatch"):
            rows.setdefault((parts[1], parts[2]), []).append(parts[0])
    want = {(label, s) for label, _ in inputs for s in ("summary", "library", "opaques")}
    if set(rows) != want or any(len(v) != 1 for v in rows.values()):
        return "the differential program did not report every segment once"
    if any(v == ["mismatch"] for v in rows.values()):
        return "a decode differs from the other decode or from the scanner's counts"
    if rows.get(("lazyu-poke/Dep.vo", "opaques")) != ["refused"]:
        return "lazyopaque (u)'s damaged table was not refused"
    honest = [k for k in rows if k[0].split("/")[0] in honest_trees]
    if not honest or any(rows[k] != ["accepted"] for k in honest):
        return "an honest segment was refused"
    return None


# ------------------------------------------------------------------------------------------------ main

class UsageError(ValueError):
    pass


def capture_directory():
    """Validate before selection or builds; leave an accepted directory empty until collection."""
    value = os.environ.get("ROCQCHK_CYCLIC_CAPTURE_DIR")
    if value is None:
        return None
    try:
        if value == "":
            raise ValueError("is empty")
        path = os.path.abspath(value)
        if os.path.realpath(value) != path:
            raise ValueError("must not traverse symlinks")
        parent = path
        while True:
            if os.path.islink(parent):
                raise ValueError("must not traverse symlinks")
            above = os.path.dirname(parent)
            if above == parent:
                break
            parent = above
        if not os.path.exists(path):
            parent = os.path.dirname(path)
            mode = os.stat(parent).st_mode
            if (not stat.S_ISDIR(mode) or not mode & 0o222 or not mode & 0o111
                    or not os.access(parent, os.W_OK | os.X_OK)):
                raise ValueError("parent is not a writable directory")
            os.mkdir(path)
        mode = os.stat(path).st_mode
        if not stat.S_ISDIR(mode):
            raise ValueError("is not a directory")
        if not mode & 0o222 or not mode & 0o111 or not os.access(path, os.W_OK | os.X_OK):
            raise ValueError("is not writable")
        with os.scandir(path) as entries:
            if next(entries, None) is not None:
                raise ValueError("is not empty")
        with tempfile.TemporaryFile(dir=path) as f:
            f.write(b"capture\n")
            f.flush()
        return path
    except (OSError, ValueError) as e:
        raise UsageError("ROCQCHK_CYCLIC_CAPTURE_DIR %r: %s" % (value, e)) from e


class PlacementCapture:
    """Serialize native records, not the aggregate output; copy only regular files and directories."""

    def __init__(self, work, inventory_path, inventory, profile, target):
        self.work, self.target = os.path.abspath(work), target
        if target is not None and os.path.commonpath((self.work, target)) in (self.work, target):
            raise UsageError("ROCQCHK_CYCLIC_CAPTURE_DIR must not overlap WORK_DIR")
        self.enabled = target is not None or bool(os.environ.get("ROCQCHK_CYCLIC_KEEP"))
        self.inventory, self.held, self.profile = inventory, inventory, profile
        self.limit, self.runner, self.trees = None, None, None
        self.results, self.refs, self.judgments, self.aggregates, self.run_errors = {}, {}, {}, {}, {}
        self.not_run_reason = "the runner stopped before this Spec could run"
        self.set_table(None)
        if self.enabled:
            dest = os.path.join(work, "inventory.tsv")
            if os.path.realpath(dest) != os.path.realpath(inventory_path):
                shutil.copyfile(inventory_path, dest)

    def set_table(self, limit):
        self.limit = limit
        wanted = {entry[0] for entry in self.inventory}
        self.table = [(i, s) for i, s in enumerate(case_table(limit))
                      if self.profile is None or s.id in wanted]
        self.diff = ({"completed": False, "exception": False, "reason": "not run",
                      "compile": {}, "run": {}, "inputs": []}
                     if any(s.id == "DIFF-corpus" for _, s in self.table) else None)
        self.refs_specs = {}
        for _, s in self.table:
            ref = getattr(s.judge, "ref", None)
            if ref is not None and ref.key() not in self.refs_specs:
                ref.name = "ref-%d" % (len(self.refs_specs) + 1)
                self.refs_specs[ref.key()] = ref

    def file(self, relative):
        path = os.path.join(self.work, relative)
        if not os.path.lexists(path):
            return None
        if (os.path.islink(path) or not stat.S_ISREG(os.stat(path).st_mode)
                or os.path.commonpath((self.work, os.path.realpath(path))) != self.work):
            raise ValueError("capture file is not a contained regular file: %s" % relative)
        return {"path": relative, "bytes": os.path.getsize(path), "sha256": sha256(path)}

    def files(self, relative):
        path = os.path.join(self.work, relative)
        if not os.path.isdir(path):
            return []
        return [self.file(os.path.join(relative, name)) for name in sorted(os.listdir(path))]

    def save(self, relative, value):
        path = os.path.join(self.work, relative)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(value, f, indent=2, sort_keys=True, allow_nan=False)
            f.write("\n")

    def outcome(self, s):
        directory = os.path.join("refs" if s.id is None else "runs", s.name)
        res = self.runner.records.get(s.name) if self.runner is not None else None
        missing = [t for t in s.trees() if self.trees is None or t not in self.trees.dirs]
        executed = res is not None and res.executed
        why = None
        if res is None or not res.finished:
            if s.name in self.run_errors:
                why = "the run raised an exception"
            elif missing:
                why = "required trees are missing"
            elif s.cmp and self.runner is not None and self.runner.prelude is None:
                why = "the comparison prelude is unavailable"
            else:
                why = self.not_run_reason
        record = {
            "executed": executed, "missing_trees": missing, "not_run_reason": why,
            "run_exception": self.run_errors.get(s.name),
            "argv": res.argv if res is not None else [],
            "command_argv": res.command_argv if res is not None else [],
            "cwd": os.path.realpath(res.rdir) if res is not None else None,
            "environment": res.environment if res is not None else {},
            "limits": {"LIMIT": LIMIT, "LIMITS": LIMITS},
            "status": res.status if res is not None else None,
            "main_pid": res.main_pid if res is not None else None,
            "marks": res.marks if res is not None else [],
            "window_error": res.window if res is not None else None,
            "verdict": res.verdict if res is not None else None,
            "output_file": self.file(os.path.join(directory, "output.txt")),
            "pid_file": self.file(os.path.join(directory, "pid")),
            "config_file": self.file(os.path.join(directory, "config.json")),
            "verdict_file": self.file(os.path.join(directory, "out.json")),
            "req_file": self.file(os.path.join(directory, "req.txt")),
            "hook_files": self.files(os.path.join(directory, "hooks")),
            "window_files": self.files(os.path.join(directory, "w")),
        }
        return record

    def persist(self):
        if not self.enabled:
            return
        # Also produce complete not-run records when fixture construction or scheduling stopped early.
        open(os.path.join(self.work, "steps.log"), "a").close()
        with open(os.path.join(self.work, "selected-inventory.tsv"), "w") as f:
            write_inventory(f, self.held)
        oracle = {name.replace(".", "_") + "_sha256": sha256(os.path.join(HERE, name))
                  for name in ("cases.py", "judges.py", "run.py")}
        oracle["inventory_tsv_sha256"] = sha256(os.path.join(self.work, "inventory.tsv"))
        placements = []
        for index, s in self.table:
            record = {
                "schema_version": 1, "limit": self.limit, "index": index, "id": s.id, "name": s.name,
                "placement": "-" if s.name == s.id else s.name[len(s.id):],
                "tree": s.tree, "j": s.j, "judge": type(s.judge).__name__ if s.judge is not None else None,
                "oracle_source": oracle, "sel": s.sel, "budget": s.budget, "sr": s.sr, "cmp": s.cmp,
                "hook": s.hook, "window": s.window,
            }
            if s.id == "DIFF-corpus":
                diff = self.diff if self.diff is not None else {}
                run = diff.get("run", {})
                record.update(
                    executed=run.get("executed", False), missing_trees=[],
                    not_run_reason=None if run.get("executed") else diff.get("reason", self.not_run_reason),
                    argv=run.get("argv", []), command_argv=run.get("command_argv", []), cwd=run.get("cwd"),
                    environment={}, limits={"LIMIT": 600, "LIMITS": LIMITS}, status=run.get("status"),
                    main_pid=None, marks=[], window_error=None, verdict=None, pid_file=None,
                    config_file=None, verdict_file=None, req_file=None, hook_files=[], window_files=[],
                    output_file=self.file("runs/DIFF-corpus/output.txt"),
                    judge_ran=diff.get("completed", False), judge_exception=diff.get("exception", False),
                    judge_reason=diff.get("reason"), run_exception=diff.get("run_exception"),
                )
            else:
                record.update(self.outcome(s))
                record.update(self.judgments.get(s.name, {
                    "judge_ran": False, "judge_exception": False, "judge_reason": None,
                }))
                ref = getattr(s.judge, "ref", None)
                if ref is not None:
                    record.update(ref_key=ref.key(), ref_name=self.refs_specs[ref.key()].name)
            if not record["executed"] or not record["judge_ran"]:
                record["judge_verdict"] = "not_run"
            elif record["judge_exception"] or record["judge_reason"] is not None:
                record["judge_verdict"] = "fail"
            else:
                record["judge_verdict"] = "ok"
            placements.append(record)
            self.save("runs/%s/placement.json" % s.name, record)
        references = []
        for key, s in self.refs_specs.items():
            record = {"schema_version": 1, "name": s.name, "ref_key": key}
            record.update(self.outcome(s))
            references.append(record)
            self.save("refs/%s/reference.json" % s.name, record)
        aggregates = {iid: self.aggregates.get(iid, "not run") for iid, _, _ in self.held}
        if self.diff is not None:
            self.diff.update(output_file=self.file("runs/DIFF-corpus/output.txt"),
                             compile_output_file=self.file("diff/compile-output.txt"),
                             input_list=self.file("diff/list"), source_file=self.file("diff/diff.ml"))
        self.save("cyclic-placements.json", {
            "schema_version": 1, "profile": self.profile, "limit": self.limit,
            "placements": placements, "references": references, "aggregates": aggregates,
            "steps_log": self.file("steps.log"), "inventory_tsv": self.file("inventory.tsv"),
            "selected_inventory_tsv": self.file("selected-inventory.tsv"),
            "trees_failed": self.trees.failed if self.trees is not None else {},
            "diff_corpus": self.diff,
        })
        if self.target is not None:
            capture_directory()
            for root, dirs, files in os.walk(self.work, followlinks=False):
                for name in dirs + files:
                    path = os.path.join(root, name)
                    mode = os.lstat(path).st_mode
                    if not (stat.S_ISREG(mode) or stat.S_ISDIR(mode)):
                        raise ValueError("capture contains a symlink or special file: %s" % path)
            # Copy the index last, so its presence does not precede the files it names.
            shutil.copytree(self.work, self.target, dirs_exist_ok=True,
                            ignore=lambda directory, names: ["cyclic-placements.json"]
                            if directory == self.work else [])
            shutil.copyfile(os.path.join(self.work, "cyclic-placements.json"),
                            os.path.join(self.target, "cyclic-placements.json"))


def select_inventory(path, profile):
    """Read the frozen literal TSV and select its rows. None means unset; no other value means default."""
    if profile is None:
        selected = None
    elif profile == "":
        raise UsageError("ROCQCHK_CYCLIC_PROFILE is empty; unset it for the complete strict run")
    elif profile == "behavior-s1-s15":
        selected = (
            "S1-sum-rec", "S2-sum-depval", "S3-sum-dep", "S3b-sum-admit", "S4-sum-chal",
            "S5-lib-rec-c4", "S5-lib-rec-c2", "S6-lib-depval-c4", "S6-lib-depval-c2",
            "S7-lib-dep-c4", "S7-lib-dep-c2", "S7b-lib-admit-c4", "S7b-lib-admit-c2",
            "S8b-lib-chaldep-c4", "S8-lib-chal-c4", "S8-lib-chal-c2",
            "S9-opaq-rec-j1-o", "S9-opaq-rec-j1-sr", "S9-opaq-rec-j1-cmp", "S10-opaq-rec-j2",
            "S11-opaq-depval-j1", "S11-opaq-depval-j2",
            "S12-opaq-dep-j1-sr", "S12-opaq-dep-j1-cmp", "S12-opaq-dep-j1-o",
            "S13-opaq-dep-j2-sr", "S13-opaq-dep-j2-cmp", "S13-opaq-dep-j2-o",
            "S14-opaq-chal-j1", "S15-opaq-chal-j2", "S15-opaq-chal-j4",
        )
    else:
        raise UsageError("unknown ROCQCHK_CYCLIC_PROFILE value %r" % profile)
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except (OSError, UnicodeError) as e:
        raise UsageError("cannot read literal inventory %s: %s" % (path, e)) from e
    inventory, seen = [], set()
    for index, line in enumerate(lines, 1):
        parts = line.split("\t")
        if (len(parts) not in (2, 3) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", parts[0])
                or not re.fullmatch(r"W(?:10|[1-9])(?:, W(?:10|[1-9]))*", parts[1])
                or (len(parts) == 3 and (parts[2] != "tag-above-limit"
                                        or parts[0] not in ("U1-tag-244", "U1-tag-245")))):
            raise UsageError("malformed literal inventory %s at line %d" % (path, index))
        iid, paths = parts[:2]
        if iid in seen:
            raise UsageError("duplicate ID %s in literal inventory %s" % (iid, path))
        seen.add(iid)
        inventory.append((iid, paths, parts[2] if len(parts) == 3 else ""))
    if selected is not None:
        missing = [iid for iid in selected if iid not in seen]
        if missing:
            raise UsageError("selected IDs missing from literal inventory: %s" % ", ".join(missing))
    if len(inventory) != 139:
        raise UsageError("literal inventory must hold 139 rows, found %d" % len(inventory))
    if selected is None:
        return inventory
    wanted = set(selected)
    return [entry for entry in inventory if entry[0] in wanted]


def write_inventory(out, inventory):
    for iid, paths, cond in inventory:
        out.write("%s\t%s%s\n" % (iid, paths, "\t" + cond if cond else ""))


def in_this_run(entry, limit):
    """An id marked tag-above-limit (U1-tag-244, U1-tag-245) is held only where its tag is above the runtime's
    limit (OCaml 5); where the limit could not be read it is held, and fails as not run."""
    iid, _, cond = entry
    if cond != "tag-above-limit":
        return True
    return limit is None or int(iid.rsplit("-", 1)[1]) > limit


def judge_runs(specs, results, refs):
    """Keep each native judge's reason and exception state, including judgments that could not run."""
    out = {}
    for s in specs:
        judgment = {"judge_ran": False, "judge_exception": False, "judge_reason": None}
        out[s.name] = judgment
        res = results.get(s.name)
        if res is None:
            continue
        judgment["judge_ran"] = True
        try:
            judgment["judge_reason"] = s.judge(res, refs)
        except Exception:
            traceback.print_exc(file=sys.stderr)
            judgment.update(judge_exception=True, judge_reason="the judge could not read the run")
    return out


def judge_all(specs, results, reasons, diff_reason, run_diff):
    """Aggregate native reasons, including a selected DIFF's success or failure; missing runs are "not run"."""
    by_id = {}
    for s in specs:
        by_id.setdefault(s.id, []).append(s)
    out = {}
    for iid, ss in by_id.items():
        if any(results.get(s.name) is None for s in ss):
            out[iid] = "not run"
            continue
        bad = [reasons[s.name]["judge_reason"] for s in ss if reasons[s.name]["judge_reason"]]
        if not bad:
            out[iid] = None
        elif iid.startswith("U"):
            accepted = isinstance(ss[0].judge, Accept)
            out[iid] = "not accepted on every placement" if accepted else \
                "not refused with the loader's diagnostic on every placement"
        else:
            out[iid] = bad[0]
    c6 = {k: [results.get(s.name) for s in v] for k, v in by_id.items() if k.startswith("C6-")}
    if c6:
        out["C6-linear"] = c6_linear(c6, C6_RUNS)
    if run_diff:
        out["DIFF-corpus"] = diff_reason
    return out


def details(specs, results, reasons, verdicts):
    """On stderr, for each failed id: one line per run (its outcome and its judge's reason from `reasons`), then the
    command and the last lines of output of its first failed run."""
    shown = set()
    for s in specs:
        if verdicts.get(s.id) is None:
            continue
        res = results.get(s.name)
        if res is None:
            sys.stderr.write("--- %s: not run (trees %s)\n" % (s.name, ", ".join(s.trees())))
            continue
        reason = reasons[s.name]["judge_reason"]
        sys.stderr.write("--- %s: status %s, window %s, marks %d, verdict file %s: %s\n"
                         % (s.name, res.status, res.window, len(res.marks),
                            "yes" if res.verdict is not None else "no", reason or "ok"))
        if reason and s.id not in shown:
            shown.add(s.id)
            sys.stderr.write("    $ %s\n" % " ".join(res.argv))
            for l in res.lines[-15:]:
                sys.stderr.write("    | %s\n" % l)


def main(work, inventory_path):
    profile = os.environ.get("ROCQCHK_CYCLIC_PROFILE")
    target = capture_directory()
    inventory = select_inventory(inventory_path, profile)
    capture = PlacementCapture(work, inventory_path, inventory, profile, target)
    E = Env(work)
    try:
        return run_cases(E, capture)
    finally:
        E.log.flush()
        capture.persist()
        E.log.close()


def run_cases(E, capture):
    work, inventory, profile = E.work, capture.inventory, capture.profile
    specs, needed = None, None
    if profile is not None:
        by_id = {}
        for _, s in capture.table:
            by_id.setdefault(s.id, []).append(s)
        specs = []
        for iid, _, _ in inventory:
            rows = by_id.get(iid, [])
            if len(rows) != 1:
                raise UsageError("selected ID %s must have exactly one primary run, found %d" % (iid, len(rows)))
            specs.append(rows[0])
        needed = {t for s in specs for t in s.trees()}
    selected_path = os.path.join(work, "selected-inventory.tsv")
    with open(selected_path, "w") as f:
        write_inventory(f, inventory)
    if not (SAFE_PATH.match(work) and E.bin and E.coqc):
        sys.stderr.write("rocqchk_cyclic: $BIN, $coqc or the work directory %s is unusable\n" % work)
        return not_run(inventory, None)
    T = capture.trees = Trees(E, needed)
    build_fixtures(E, T)
    limit = tag_limit(E, T)
    capture.set_table(limit)
    build_trees(E, T, limit)
    if specs is None:
        specs = [s for _, s in capture.table]
    else:
        native = {s.name: s for _, s in capture.table}
        specs = [native[s.name] for s in specs]
    held = capture.held = [e for e in inventory if in_this_run(e, limit)]
    with open(selected_path, "w") as f:
        write_inventory(f, held)
    # DIFF-corpus's entry holds no rocqchk run: it says whether the differential program runs
    run_diff = any(s.id == "DIFF-corpus" for s in specs)
    specs = [s for s in specs if s.id != "DIFF-corpus"]
    R = capture.runner = Runner(E, T)
    refs_specs = capture.refs_specs
    todo = [s for s in specs if R.runnable(s)] + [r for r in refs_specs.values() if R.runnable(r)]
    results, refs = capture.results, capture.refs
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        diff_fut = pool.submit(diff_corpus, E, T, capture.diff) if run_diff else None
        futs = {pool.submit(R.run, s): s for s in todo}
        for fut in concurrent.futures.as_completed(list(futs)):
            s = futs[fut]
            try:
                res = fut.result()
            except Exception as e:
                traceback.print_exc(file=sys.stderr)
                capture.run_errors[s.name] = "%s: %s" % (type(e).__name__, e)
                continue
            if s.id is None:
                refs[s.key()] = res
            else:
                results[s.name] = res
        diff_reason = "not run" if run_diff else None
        if diff_fut is not None:
            try:
                diff_reason = diff_fut.result()
                capture.diff.update(completed=True, reason=diff_reason)
            except Exception as e:
                traceback.print_exc(file=sys.stderr)
                capture.diff.update(exception=True, run_exception="%s: %s" % (type(e).__name__, e))
    reasons = capture.judgments = judge_runs(specs, results, refs)
    verdicts = capture.aggregates = judge_all(specs, results, reasons, diff_reason, run_diff)
    known = {e[0] for e in held}
    for iid in sorted(set(verdicts) - known):
        sys.stderr.write("rocqchk_cyclic: the case table has %s, which the inventory does not hold\n" % iid)
    failed = False
    for iid, paths, _ in held:
        reason = verdicts.get(iid, "not run")
        if reason is None:
            print("ok %s" % iid)
        else:
            failed = True
            print("FAIL %s (path %s): %s" % (iid, paths, reason))
    sys.stdout.flush()
    if os.environ.get("ROCQCHK_CYCLIC_DETAILS"):
        details(specs, results, reasons, verdicts)
        for name, why in sorted(T.failed.items()):
            sys.stderr.write("--- tree %s missing: %s\n" % (name, why))
    return 1 if failed else 0


def not_run(inventory, limit):
    """Every id of the inventory as not run: what the run prints when it could not get as far as its cases."""
    for iid, paths, cond in inventory:
        if in_this_run((iid, paths, cond), limit):
            print("FAIL %s (path %s): not run" % (iid, paths))
    return 1


if __name__ == "__main__":
    try:
        if not ((len(sys.argv) == 3 and sys.argv[1] != "--not-run")
                or (len(sys.argv) == 4 and sys.argv[1] == "--not-run")):
            raise UsageError("usage: run.py WORK_DIR INVENTORY | run.py --select INVENTORY | "
                             "run.py --not-run WORK_DIR INVENTORY")
        if sys.argv[1] == "--select":
            capture_directory()
            write_inventory(sys.stdout, select_inventory(sys.argv[2], os.environ.get("ROCQCHK_CYCLIC_PROFILE")))
            code = 0
        elif sys.argv[1] == "--not-run":
            target = capture_directory()
            profile = os.environ.get("ROCQCHK_CYCLIC_PROFILE")
            inventory = select_inventory(sys.argv[3], profile)
            capture = PlacementCapture(sys.argv[2], sys.argv[3], inventory, profile, target)
            capture.not_run_reason = "the runner was not started because the judge unit tests failed"
            capture.persist()
            code = 0
        else:
            code = main(sys.argv[1], sys.argv[2])
    except UsageError as e:
        sys.stderr.write("rocqchk_cyclic: %s\n" % e)
        code = 2
    except Exception:
        traceback.print_exc(file=sys.stderr)
        inventory_path = sys.argv[3] if sys.argv[1] == "--not-run" else sys.argv[2]
        code = not_run(select_inventory(inventory_path, os.environ.get("ROCQCHK_CYCLIC_PROFILE")), None)
    sys.exit(code)
