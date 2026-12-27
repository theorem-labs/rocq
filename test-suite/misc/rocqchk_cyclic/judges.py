"""The judges of misc/rocqchk_cyclic.sh: each is one function from a rocqchk run's record (cases.Spec's run,
run.Result) to the reason the run fails its row, or None. run.py runs the case table of cases.py and calls them."""
import os
import re
import struct

import vobytes

CRASHES = [("Anomaly", re.compile(r"Anomaly")), ("Stack overflow", re.compile(r"Stack overflow"))]
REPORT_STOPPED = [("Statement report stopped", re.compile(r"Statement report stopped"))]
FORBIDDEN = CRASHES + REPORT_STOPPED + [("Worker process", re.compile(r"Worker process")),
                                       ("Out of memory", re.compile(r"Out of memory"))]
DEBUG = re.compile(r"^((intern|scan|opaques) \S+ |challenge load (begin|end)$)")
INTERN = re.compile(r"^intern (\S+) (.+) mode=(\w+) validated=(\w+)$")


def same_file(printed, expected, rdir):
    return os.path.realpath(os.path.join(rdir, printed)) == os.path.realpath(expected)


def lib_file(res, lib, side):
    return os.path.join(res.chal if side == "challenge" else res.tree, lib.split(".")[-1] + ".vo")


def status_reason(res, code):
    if res.status == "timeout":
        return "did not end within 60 s"
    if res.status == "nostart":
        return "could not start under its limits"
    if res.status != code:
        return "exit status is not %d" % code
    return None


def forbidden_reason(res, which):
    for name, pat in which:
        if any(pat.search(l) for l in res.lines):
            return "the output holds a '%s' line" % name
    return None


def matches(res, pat):
    """[(index, match)] of the lines of res that pat matches, in order."""
    return [(i, m) for i, m in ((i, pat.match(l)) for i, l in enumerate(res.lines)) if m]


def t3(lib, seg):
    return re.compile(r'^Fatal Error: User error: Corrupted file "([^"]*)": library %s, segment %s: '
                      % (re.escape(lib), re.escape(seg)))


# The end of every refusal's text (MarshalScan.refusal_text), after its reason.
TRY = ". Try to rebuild it."


def first(*reasons):
    for r in reasons:
        if r:
            return r
    return None


def refused_reason(res, lib, f, side, at, forbid=(), intern=None):
    """What every refused run must also show, in this order, after its refusal line at index `at` for `lib`'s
    file `f`: exit 1 within 60 s, no Anomaly, Stack overflow, Statement report stopped, Worker process or Out of
    memory line (nor one of `forbid`), no verdict file; with `intern` = (mode, validated), the matching `intern`
    trace line for f; on the answer side no CHECK_AT mark, on the challenge side the refusal between
    `challenge load begin` and a `challenge load end` the run never prints."""
    r = first(status_reason(res, 1), forbidden_reason(res, FORBIDDEN + list(forbid)))
    if r:
        return r
    if res.verdict is not None:
        return "a -compare verdict file was written"
    if intern is not None and not any(
            m and m.group(1) == lib and same_file(m.group(2), f, res.rdir) and (m.group(3), m.group(4)) == intern
            for m in map(INTERN.match, res.lines)):
        return "no intern line for %s's file with mode=%s validated=%s" % ((lib,) + intern)
    if side == "answer" and res.marks:
        return "the check of %s began before the refusal" % lib
    if side == "challenge":
        return bracket_reason(res, at)
    return None


class Refuse:
    """The inventory's "Refuse" for a loader refusal: a fatal line that holds the start of MarshalScan.refusal_text for
    the row's library and segment (naming the file of that library the run read), then `refused_reason` with the
    row's mode and validated. `scanning`: the Hashed scan refused the table (a `scanning at intern` line for its
    file before the refusal, no `scanned at intern` line for it). `reason`: a compiled regex that the first such
    line's reason (its text after `segment <seg>: `, without `. Try to rebuild it.`) must match whole, for a row
    judged on the text of one rule rather than on any loader refusal. `context`: require Validate's preceding
    `Context: ` line, without changing or replacing its context/object dump."""

    def __init__(self, lib, seg, mode, valid, side="answer", scanning=False, forbid=(), reason=None, context=False):
        self.lib, self.seg, self.mode, self.valid, self.side = lib, seg, mode, valid, side
        self.scanning, self.forbid, self.reason = scanning, list(forbid), reason
        self.context = context

    def __call__(self, res, refs):
        f = lib_file(res, self.lib, self.side)
        pat = t3(self.lib, self.seg)
        hits = matches(res, pat)
        if not hits:
            return "not refused with the loader's diagnostic for %s, segment %s" % (self.lib, self.seg)
        at = hits[0][0]
        if not any(same_file(m.group(1), f, res.rdir) for _, m in hits):
            return "the loader's diagnostic names another file than %s's" % self.lib
        if self.reason is not None:
            rest = res.lines[at][hits[0][1].end():]
            if not (rest.endswith(TRY) and self.reason.fullmatch(rest[:-len(TRY)])):
                return "refused for %s, segment %s, with another reason than the row's rule" % (self.lib, self.seg)
        if self.context and not any(l.startswith("Context: ") for l in res.lines[:at]):
            return "no Context line before the loader's diagnostic"
        r = refused_reason(res, self.lib, f, self.side, at, forbid=self.forbid, intern=(self.mode, self.valid))
        if r:
            return r
        if self.scanning:
            return scanning_reason(res, self.lib, f, at)
        return None


def bracket_reason(res, at):
    if "challenge load end" in res.lines or "challenge load begin" not in res.lines[:at]:
        return "the refusal is not inside the challenge load"
    return None


def opaques_line(res, lib, f, rest):
    """Indices of the lines `opaques <lib> <file>: <rest>` whose file is f."""
    pat = re.compile(r"^opaques %s (.+): %s" % (re.escape(lib), rest))
    return [(i, m) for i, m in matches(res, pat) if same_file(m.group(1), f, res.rdir)]


def scanning_reason(res, lib, f, at):
    if not [i for i, _ in opaques_line(res, lib, f, r"scanning at intern by pid \d+ main$") if i < at]:
        return "no 'scanning at intern' line for %s's table before the refusal" % lib
    if opaques_line(res, lib, f, r"scanned at intern "):
        return "a 'scanned at intern' line for %s's refused table" % lib
    return None


class Stock:
    """The inventory's "Refuse" for a row that keeps a stock refusal text (header checks 1-3, intern's own texts):
    the validated route's `Corrupted file "<f>"` (text None) or the Dep route's `<f>: <text>. Try to rebuild it.`,
    f the file of the row's library, then `refused_reason`; the `intern` line is not read."""

    def __init__(self, lib, text, side="answer"):
        self.lib, self.text, self.side = lib, text, side

    def __call__(self, res, refs):
        f = lib_file(res, self.lib, self.side)
        if self.text is None:
            pat, what = re.compile(r'^Fatal Error: User error: Corrupted file "(.*)"$'), "Corrupted file"
        else:
            pat = re.compile(r"^Fatal Error: User error: (.*): %s\. Try to rebuild it\.$" % re.escape(self.text))
            what = self.text
        hits = [i for i, m in matches(res, pat) if same_file(m.group(1), f, res.rdir)]
        if not hits:
            return "not refused with stock's text '%s' for %s" % (what, self.lib)
        return refused_reason(res, self.lib, f, self.side, hits[0])


def normalized(res):
    subst = []
    for path, token in ((res.rdir, "@RUN@"), (res.tree, "@TREE@"), (res.chal, "@CHAL@")):
        if path:
            subst += [(os.path.realpath(path), token), (path, token)]
    subst.sort(key=lambda pt: -len(pt[0]))
    out = []
    for l in res.lines:
        if DEBUG.match(l):
            continue
        for path, token in subst:
            l = l.replace(path, token)
        out.append(re.sub(r"Worker process \d+", "Worker process PID", l))
    return out


def verdict_pairs(v):
    return sorted((t.get("name"), t.get("verdict")) for t in v.get("theorems", []))


def accept_reason(res, ref, refs):
    """exit 0, no Fatal Error, Anomaly, Stack overflow, Statement report stopped, Worker process or Out of memory
    line, a readable verdict file on a -compare run; with a reference run (the same command on the file without
    the edit), its output and verdict."""
    r = first(status_reason(res, 0),
              forbidden_reason(res, [("Fatal Error", re.compile(r"^Fatal Error"))] + FORBIDDEN))
    if r:
        return r
    if res.spec.cmp and not isinstance(res.verdict, dict):
        return "no readable -compare verdict file"
    if ref is not None:
        rr = refs.get(ref.key())
        if rr is None or rr.status != 0:
            return "the run on the file without the edit failed"
        if normalized(res) != normalized(rr):
            return "the output differs from the output on the file without the edit"
        if res.spec.cmp and (not isinstance(rr.verdict, dict)
                             or verdict_pairs(res.verdict) != verdict_pairs(rr.verdict)):
            return "the verdict differs from the verdict on the file without the edit"
    return None


class Accept:
    def __init__(self, ref=None):
        self.ref = ref

    def __call__(self, res, refs):
        return accept_reason(res, self.ref, refs)


class Parsed:
    """B1: accept; `opaques T.X <X.vo>: parsed at intern by pid <p> main` and no `scanned` line for X."""

    def __call__(self, res, refs):
        f = lib_file(res, "T.X", "answer")
        return first(accept_reason(res, None, refs),
                     None if opaques_line(res, "T.X", f, r"parsed at intern by pid \d+ main$")
                     else "no 'parsed at intern' line for T.X's table",
                     "a 'scanned' line for T.X's table" if opaques_line(res, "T.X", f, r"scanned ") else None)


class Hashed:
    """B2, B3: accept; `scanned at intern by pid <main> main, range <r>` for X's file and a `read by pid <p>
    worker, range <r>, digest ok` line for it, p not the main process."""

    def __call__(self, res, refs):
        r = accept_reason(res, None, refs)
        if r:
            return r
        f = lib_file(res, "T.X", "answer")
        scanned = opaques_line(res, "T.X", f, r"scanned at intern by pid (\d+) main, range (\d+\+\d+)$")
        if not scanned:
            return "no 'scanned at intern' line for T.X's table"
        if int(scanned[0][1].group(2)) != res.main_pid:
            return "the 'scanned at intern' line of T.X's table is not the main process's"
        rng = scanned[0][1].group(3)
        if not [m for _, m in opaques_line(res, "T.X", f, r"read by pid (\d+) worker, range (\d+\+\d+), digest ok$")
                if int(m.group(2)) != res.main_pid and m.group(3) == rng]:
            return "no 'read by pid <p> worker' line for T.X's table at its scanned range"
        return None


class ChalUnused:
    """B4: accept with the honest verdict; the challenge's X.vo has a `scanned at intern` line between the
    `challenge load` lines and no `read by` line."""

    def __call__(self, res, refs):
        r = accept_reason(res, None, refs)
        if r:
            return r
        if verdict_pairs(res.verdict) != [("T.X.q", "pass")]:
            return "not the honest verdict"
        f = lib_file(res, "T.X", "challenge")
        if "challenge load begin" not in res.lines or "challenge load end" not in res.lines:
            return "no 'challenge load begin' and 'challenge load end' lines"
        b, e = res.lines.index("challenge load begin"), res.lines.index("challenge load end")
        if not [i for i, _ in opaques_line(res, "T.X", f, r"scanned at intern ") if b < i < e]:
            return "no 'scanned at intern' line for the challenge's table inside the challenge load"
        if opaques_line(res, "T.X", f, r"read by "):
            return "a 'read by' line for the challenge's table"
        return None


class Deep:
    """M5: accept; the `scan T.X <X.vo> summary` line of the intern counts at least 1,000,000 objects."""

    def __call__(self, res, refs):
        r = accept_reason(res, None, refs)
        if r:
            return r
        f = lib_file(res, "T.X", "answer")
        objs = [int(m.group("objects")) for m in map(SCAN.match, res.lines)
                if m and m.group("lib") == "T.X" and m.group("seg") == "summary"
                and same_file(m.group("file"), f, res.rdir)]
        if not objs:
            return "no scan line for T.X's summary"
        if max(objs) < 1000000:
            return "the scan line of T.X's summary counts fewer than 1000000 objects"
        return None


SCAN = re.compile(r"^scan (?P<lib>\S+) (?P<file>.+) (?P<seg>summary|library|opaques) mode=\S+ validated=\S+ "
                  r"grammar=\S+ by=main at=intern bytes=(?P<bytes>\d+) objects=(?P<objects>\d+) edges=(?P<edges>\d+) "
                  r"lookups=(?P<lookups>\d+)$")


CHANGED = re.compile(r'^Fatal Error: User error: Corrupted file "[^"]*": library T\.Swap, segment opaques: its opaque '
                     r'proofs changed while it was being checked\. Try to rebuild it\.$')
# Check_closure's warning for an opaque body it could not read, which it then reports as an axiom.
UNREADABLE_WARNING = [("unreadable opaque warning", re.compile(r"Statement report: the opaque body of "))]


class WindowRefuse:
    """T1a, T2a-*, T2b-*: the window reached as the row says, then exit 1 with the changed-table refusal text for
    T.Swap, opaques, and no Anomaly, Stack overflow or unreadable-opaque-body warning line. T2a-* (worker): also
    `Worker process PID exited with code 1`, and the main process's `read by pid <main> main, range <r>, digest ok`
    line for T.Swap's table, so its own read of the restored file succeeded and the worker's refusal ended the run.
    T2b-*-sr (report): no `Statement report stopped` and no `END STATEMENT REPORT` line. On -compare, no verdict
    file."""

    def __init__(self, worker=False, report=False):
        self.worker, self.report = worker, report

    def __call__(self, res, refs):
        if res.window:
            return res.window
        if not any(CHANGED.match(l) for l in res.lines):
            return "not refused with the changed-table diagnostic for T.Swap, segment opaques"
        r = first(status_reason(res, 1), forbidden_reason(res, CRASHES + UNREADABLE_WARNING))
        if r:
            return r
        if self.worker and not any(re.search(r"Worker process \d+ exited with code 1(?!\d)", l) for l in res.lines):
            return "no 'Worker process PID exited with code 1' line"
        if self.worker and (res.main_pid is None or not opaques_line(
                res, "T.Swap", lib_file(res, "T.Swap", "answer"),
                r"read by pid %d main, range \d+\+\d+, digest ok$" % res.main_pid)):
            return "no 'read by pid <main> main' line for T.Swap's restored table"
        if self.report and (forbidden_reason(res, REPORT_STOPPED) or "END STATEMENT REPORT" in res.lines):
            return "the statement report was completed or stopped with a warning"
        if res.spec.cmp and res.verdict is not None:
            return "a -compare verdict file was written"
        return None


class WindowAccept:
    """T1b: the window reached at each point, then the output of the untouched run."""

    def __init__(self, ref):
        self.ref = ref

    def __call__(self, res, refs):
        return res.window or accept_reason(res, self.ref, refs)


def library_value_length(vo):
    """The length of the marshalled value of vo's library segment: its marshal header (20 bytes small, 32 big)
    plus the data length that header declares; None when the segment or its header cannot be read."""
    try:
        pos, _ = vobytes.segment_range(vo, "library")
        with open(vo, "rb") as f:
            f.seek(pos)
            h = vobytes.header_fields(f.read(32))
    except (OSError, vobytes.ForgeError, struct.error):
        return None
    return h["hlen"] + h["data_len"] if "hlen" in h else None


def c6_bytes_rule(lib, c, length):
    """C6-linear's rule for one run (see c6_linear), which c6_linear checks on each run as soon as it has read it:
    the bytes of the run's scan line (`c`, that line's counters) equal `length`, the library value's length of
    `lib`. None when they do."""
    if c["bytes"] != length:
        return "bytes is not the library value's length for %s" % lib
    return None


def c6_growth_rule(runs, counts):
    """C6-linear's rule across the runs (see c6_linear), which c6_linear checks once it has read every run: `runs`
    the (label, n) of each run, in order; `counts` the counters (bytes, objects, edges, lookups) of each run's scan
    line. The first check that fails gives the reason, in this order: the growth of objects, then edges, then
    lookups, each from N to 2N then from 2N to 4N; lookups <= edges, in run order. None when every check passes."""
    for k in ("objects", "edges", "lookups"):
        for (la, _), (lb, _), a, b in zip(runs, runs[1:], counts, counts[1:]):
            if 4 * b[k] > 9 * a[k]:
                return "%s grows by more than 2.25 times from %s to %s" % (k, la, lb)
    for (label, _), c in zip(runs, counts):
        if c["lookups"] > c["edges"]:
            return "lookups exceed edges at %s" % label
    return None


def c6_linear(results, runs):
    """C6-linear: at each of N, 2N and 4N (`runs`, cases.C6_RUNS: (label, n) of each, in that order) the `bytes`
    of the `scan T.C6_<n> ... library` line equals the library value's own length, read from that run's .vo (the
    segment grows faster than 2.25 times once shared offsets need CODE_SHARED32); each of objects, edges and
    lookups grows by at most 2.25 times from each run to the next; and lookups <= edges. This function reads the
    runs in order and gives the reason a run cannot be read; it checks each run's bytes with c6_bytes_rule as soon
    as it has read the run, then, once every run is read, the growth and lookups with c6_growth_rule. The first
    failure gives the reason. test_judges.py tests the two rules."""
    counts = []
    for label, n in runs:
        rs = results.get("C6-" + label)
        if not rs or rs[0] is None:
            return "not run"
        lib = "T.C6_%d" % n
        lines = [m for m in map(SCAN.match, rs[0].lines) if m and m.group("lib") == lib and m.group("seg") == "library"]
        if len(lines) != 1:
            return "not one scan line for %s's library segment" % lib
        c = {k: int(lines[0].group(k)) for k in ("bytes", "objects", "edges", "lookups")}
        length = library_value_length(lib_file(rs[0], lib, "answer"))
        if length is None:
            return "the library value's length of %s cannot be read" % lib
        r = c6_bytes_rule(lib, c, length)
        if r:
            return r
        counts.append(c)
    return c6_growth_rule(runs, counts)
