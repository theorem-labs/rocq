"""The case table of misc/rocqchk_cyclic.sh: every rocqchk run of the test, with its tree, its arguments and its
judge (judges.py), and the placements of the U1-U5 items. run.py builds the trees these runs read, runs them and
prints one line per id of the inventory."""
import re

import vobytes
from judges import (Accept, ChalUnused, Deep, Hashed, Parsed, Refuse, Stock, WindowAccept, WindowRefuse)

# C6's runs: (label, n), the label naming the run "C6-<label>" and n the size of its library T.C6_<n>.
C6_RUNS = (("N", 2000), ("2N", 4000), ("4N", 8000))

# The sixteen placements of the U1-U5 items, each item on all or some of them (u_items): (suffix, segment, form,
# -j). sum-* and lib-* at -j 1.
PLACES = [("sum-rec", "sum", "rec", 1), ("sum-depval", "sum", "depval", 1), ("sum-dep", "sum", "dep", 1),
          ("sum-chal", "sum", "chal", 1),
          ("lib-rec", "lib", "rec", 1), ("lib-depval", "lib", "depval", 1), ("lib-dep", "lib", "dep", 1),
          ("lib-chal", "lib", "chal", 1),
          ("opq-rec-j1", "opq", "rec", 1), ("opq-depval-j1", "opq", "depval", 1), ("opq-dep-j1", "opq", "dep", 1),
          ("opq-chal-j1", "opq", "chal", 1),
          ("opq-rec-j2", "opq", "rec", 2), ("opq-depval-j2", "opq", "depval", 2), ("opq-dep-j2", "opq", "dep", 2),
          ("opq-chal-j2", "opq", "chal", 2)]
DEP_PLACES = ("sum-dep", "sum-chal", "lib-dep", "lib-chal", "opq-dep-j1", "opq-chal-j1", "opq-dep-j2", "opq-chal-j2")
CONTROL_PLACES = ("sum-rec", "sum-depval", "sum-dep", "sum-chal", "lib-rec", "lib-depval", "lib-dep", "lib-chal",
                  "opq-dep-j1", "opq-chal-j1", "opq-dep-j2", "opq-chal-j2")
EDGE_PLACES = ("sum-rec", "sum-dep")
SEGMENT = {"sum": "summary", "lib": "library", "opq": "opaques"}
CONTROLS = ("U1-fwd-double", "U1-fwd-fwd-double")


def u_items(limit):
    """{id: (placements, accepted, item or U4 kind)} of every U1-U5 id this run holds."""
    out = {}
    for k, item in vobytes.UITEMS.items():
        if k == "U1-fwd0":
            out[k] = (EDGE_PLACES, False, item)
        elif k in CONTROLS:
            out[k] = (CONTROL_PLACES, True, item)
        else:
            out[k] = ([p[0] for p in PLACES], False, item)
    for k in vobytes.U4KINDS:
        out[k] = (DEP_PLACES, False, k)
    if limit is not None:
        out["U1-tag-limit"] = (EDGE_PLACES, True, vobytes.tag_item(limit))
        for t in range(limit + 1, 246):
            out["U1-tag-%d" % t] = ([p[0] for p in PLACES], False, vobytes.tag_item(t))
    return out


PLACE_SEG = {p[0]: p[1] for p in PLACES}


class Spec:
    """One rocqchk run: the answer tree, its arguments, its hook library and its judge."""

    def __init__(self, id, name, tree, sel, j=None, budget=False, sr=None, cmp=None, hook="T.X", judge=None,
                 window=None):
        self.id, self.name, self.tree, self.sel = id, name, tree, sel
        self.j, self.budget, self.sr, self.cmp, self.hook = j, budget, sr, cmp, hook
        self.judge, self.window = judge, window

    def key(self):
        return (self.tree, tuple(self.sel), self.j, self.budget, self.sr, self.cmp and repr(self.cmp))

    def trees(self):
        return [self.tree] + ([self.cmp[0]] if self.cmp else [])


def cmp(tree, files, theorem, extra=()):
    """-compare against the challenge files `files` (and `extra`, in the challenge directory but not in the
    config) of tree `tree`, the config naming `theorem`."""
    return (tree, tuple(files), theorem, tuple(extra))


FORMS = {"rec": (["-norec", "T.X"], "Root", "yes"), "depval": (["-norec", "T.X", "-norec", "T.ClX"], "Dep", "yes"),
         "dep": (["-norec", "T.ClX"], "Dep", "no"), "chal": (["-norec", "T.X"], "Dep", "no")}


def case_table(limit):
    specs = []

    def add(id, tree, sel, judge, suffix="", **kw):
        specs.append(Spec(id, id + suffix, tree, sel, judge=judge, **kw))

    def ref(tree, sel, **kw):
        return Spec(None, None, tree, sel, **kw)

    # --- S: one cycle per segment, route and opaque-table mode
    X, ClX = ["-norec", "T.X"], ["-norec", "T.ClX"]
    add("S1-sum-rec", "m6", X, Refuse("T.X", "summary", "Root", "yes"))
    add("S2-sum-depval", "m6", X + ClX, Refuse("T.X", "summary", "Dep", "yes"))
    add("S3-sum-dep", "m6", ClX, Refuse("T.X", "summary", "Dep", "no"))
    add("S3b-sum-admit", "m6", ["-admit", "T.X"] + ClX, Refuse("T.X", "summary", "Dep", "no"))
    add("S4-sum-chal", "honest", X, Refuse("T.X", "summary", "Dep", "no", side="challenge"),
        cmp=cmp("m6", ["X.vo"], "T.X.q"))
    for c in ("c4", "c2"):
        L, Cl, t = "T." + c.upper(), "T.Cl" + c.upper(), c + "f"
        add("S5-lib-rec-" + c, t, ["-norec", L], Refuse(L, "library", "Root", "yes"), hook=L)
        add("S6-lib-depval-" + c, t, ["-norec", L, "-norec", Cl], Refuse(L, "library", "Dep", "yes"), hook=L)
        add("S7-lib-dep-" + c, t, ["-norec", Cl], Refuse(L, "library", "Dep", "no"), hook=L)
        add("S7b-lib-admit-" + c, t, ["-admit", L, "-norec", Cl], Refuse(L, "library", "Dep", "no"), hook=L)
        add("S8-lib-chal-" + c, "honest", ["-norec", L], Refuse(L, "library", "Dep", "no", side="challenge"),
            hook=L, cmp=cmp(t, [c.upper() + ".vo"], L + ".s"))
    add("S8b-lib-chaldep-c4", "chaldep", ["-norec", "T.ClC4"],
        Refuse("T.C4", "library", "Dep", "no", side="challenge"), hook="T.C4",
        cmp=cmp("c4f", ["ClC4.vo"], "T.ClC4.u", extra=["C4.vo"]))
    C5, ClC5 = ["-norec", "T.C5"], ["-norec", "T.ClC5"]
    add("S9-opaq-rec-j1-o", "c5f", C5, Refuse("T.C5", "opaques", "Root", "yes"), j=1, hook="T.C5")
    add("S9-opaq-rec-j1-sr", "c5f", C5, Refuse("T.C5", "opaques", "Root", "yes"), j=1, hook="T.C5", sr="T.C5.s")
    add("S9-opaq-rec-j1-cmp", "c5f", C5, Refuse("T.C5", "opaques", "Root", "yes"), j=1, hook="T.C5",
        cmp=cmp("honest", ["C5.vo"], "T.C5.q"))
    add("S10-opaq-rec-j2", "c5f", C5, Refuse("T.C5", "opaques", "Root", "yes", scanning=True), j=2, hook="T.C5")
    add("S11-opaq-depval-j1", "c5f", C5 + ClC5, Refuse("T.C5", "opaques", "Dep", "yes"), j=1, hook="T.C5")
    add("S11-opaq-depval-j2", "c5f", C5 + ClC5, Refuse("T.C5", "opaques", "Dep", "yes"), j=2, hook="T.C5")
    for s, j in (("S12", 1), ("S13", 2)):
        scan = j == 2
        add("%s-opaq-dep-j%d-sr" % (s, j), "c5f", ClC5, Refuse("T.C5", "opaques", "Dep", "no", scanning=scan),
            j=j, hook="T.C5", sr="T.ClC5.u")
        add("%s-opaq-dep-j%d-cmp" % (s, j), "c5f", ClC5, Refuse("T.C5", "opaques", "Dep", "no", scanning=scan),
            j=j, hook="T.C5", cmp=cmp("honest", ["ClC5.vo", "C5.vo"], "T.ClC5.u"))
        add("%s-opaq-dep-j%d-o" % (s, j), "c5sf", ["-admit", "T.C5s", "-norec", "T.ClC5s"],
            Refuse("T.C5s", "opaques", "Dep", "no", scanning=scan), j=j, hook="T.C5s")
    add("S14-opaq-chal-j1", "honest", C5, Refuse("T.C5", "opaques", "Dep", "no", side="challenge"), j=1,
        hook="T.C5", cmp=cmp("c5f", ["C5.vo"], "T.C5.q"))
    for j in (2, 4):
        add("S15-opaq-chal-j%d" % j, "honest", C5,
            Refuse("T.C5", "opaques", "Dep", "no", side="challenge", scanning=True), j=j, hook="T.C5",
            cmp=cmp("c5f", ["C5.vo"], "T.C5.q"))
    add("S16-vm", "vm", X, Accept(ref("honest", X)))

    # --- B: each opaque-table mode ran its branch, on honest files
    add("B1-parsed", "honest", X, Parsed(), j=1)
    add("B2-hashed-rec", "honest", X, Hashed(), j=2)
    add("B3-hashed-dep", "honest", ClX, Hashed(), j=2)
    add("B4-chal-unused", "honest", X, ChalUnused(), j=2, cmp=cmp("honest", ["X.vo"], "T.X.q"))

    # --- M: malformed inputs, X's opaques segment unless said
    for v, t in (("past", "m1-past"), ("zero", "m1-zero"), ("neg", "m1-neg")):
        for form, sel in (("rec", X), ("dep", ClX)):
            for j in (1, 2, 4):
                add("M1-len-%s-%s" % (v, form), t, sel, Accept(ref("honest", sel, j=j)), suffix=".j%d" % j, j=j)
    for v, t in (("digest", "m1b-digest"), ("nodigest", "m1b-nodigest")):
        for j in (1, 2):
            add("M1b-%s-dep" % v, t, ClX, Accept(ref("honest", ClX, j=j)), suffix=".j%d" % j, j=j)
    add("M2-empty-rec", "s-empty", X, Stock("T.X", None))
    add("M2-empty-dep", "s-empty", ClX, Stock("T.X", "input_value: bad object"))
    for k in (1, 7, 19):
        add("M2-short%d-dep" % k, "m2-cut%d" % k, ClX, Stock("T.X", "input_value: truncated object"))
    add("M2-short-rec", "m2-cut19", X, Stock("T.X", None))
    add("M2-magic-rec", "s-badmagic", X, Stock("T.X", None))
    add("M2-magic-dep", "s-badmagic", ClX, Stock("T.X", "input_value: bad object"))
    for v in ("small", "big"):
        add("M2-datalen-dep", "s-datalen-" + v, ClX, Refuse("T.X", "opaques", "Dep", "no"), suffix="." + v)
    add("M2-past-dep", "s-past", ClX, Refuse("T.X", "opaques", "Dep", "no"))
    add("M2-nobj-rec", "s-nobj", X, Refuse("T.X", "opaques", "Root", "yes"))
    add("M2-nobj-dep", "s-nobj", ClX, Refuse("T.X", "opaques", "Dep", "no"))
    add("M2-nobj1-dep", "s-nobj1", ClX, Refuse("T.X", "opaques", "Dep", "no"))
    # Per-item length bounds (bound_fields, bound_bytes): the item at byte 20, the first after the 20-byte header
    # (vobytes.py's layouts), declares more fields or bytes than the bytes left. The -rec rows read on the Analyze
    # grammar, where the bytes left run to the file's end (any number); the -dep rows on the Marshal grammar,
    # where they are the data's 4 after the item. These rows are judged on that text, not on any loader refusal.
    for i, t, text in (("arity32", "s-block32", "4194303 fields, more than the %s bytes left can hold"),
                       ("arity64", "s-block64", "1099511627776 fields, more than the %s bytes left can hold"),
                       ("str", "s-string32", "2147483648 bytes, more than the %s bytes left")):
        reason = "an item at byte 20 declares " + text
        add("M2-%s-rec" % i, t, X, Refuse("T.X", "opaques", "Root", "yes", reason=re.compile(reason % r"\d+")))
        add("M2-%s-dep" % i, t, ClX, Refuse("T.X", "opaques", "Dep", "no", reason=re.compile(reason % "4")))
    add("M2-code-rec", "s-dblarr8", X, Refuse("T.X", "opaques", "Root", "yes"))
    add("M2-code-dep", "s-code1a", ClX, Stock("T.X", "input_value: ill-formed message"))
    add("M2-chal-frame-j2", "honest", X, Stock("T.X", "input_value: bad object", side="challenge"), j=2,
        cmp=cmp("s-badmagic", ["X.vo"], "T.X.q"))
    add("M2-chal-schema-j2", "honest", X, Accept(ref("honest", X, j=2, cmp=cmp("honest", ["X.vo"], "T.X.q"))), j=2,
        cmp=cmp("m4", ["X.vo"], "T.X.q"))
    for v, t in (("whsize1", "m2b-plus1"), ("whsize-huge", "m2b-big")):
        for j in (1, 2):
            add("M2b-%s-dep-j%d" % (v, j), t, ClX, Refuse("T.X", "opaques", "Dep", "no"), j=j)
    for v, t in (("ref0", "s-shared8-zero"), ("refbig", "s-shared8-far")):
        add("M3-%s-rec" % v, t, X, Refuse("T.X", "opaques", "Root", "yes"))
        add("M3-%s-dep" % v, t, ClX, Refuse("T.X", "opaques", "Dep", "no"))
    add("M3-noobj-dep", "s-noobj", ClX, Refuse("T.X", "opaques", "Dep", "no"))
    add("M4-schema-rec", "m4", X,
        Refuse("T.X", "opaques", "Root", "yes", reason=re.compile(r"Validation failed: .*"), context=True))
    add("M4-schema-dep", "m4", ClX, Accept(ref("honest", ClX)))
    add("M5-deep-rec", "m5", X, Deep())
    add("M5-deep-dep", "m5", ClX, Deep())
    for i, t in (("M6-self", "m6"), ("M7-two", "m7")):
        add(i + "-rec", t, X, Refuse("T.X", "summary", "Root", "yes"))
        add(i + "-dep", t, ClX, Refuse("T.X", "summary", "Dep", "no"))
    add("M8-schema-cycle-rec", "m8", X,
        Refuse("T.X", "summary", "Root", "yes", forbid=[("Validation failed", re.compile(r"Validation failed"))]))

    # --- U: the U1-U5 items, each on its placements
    for uid, (places, accepted, _) in sorted(u_items(limit).items()):
        for suffix, seg, form, j in PLACES:
            if suffix not in places:
                continue
            sel, mode, valid = FORMS[form]
            tree = "u-%s-%s" % (uid, seg)
            chal = cmp(tree, ["X.vo"], "T.X.q") if form == "chal" else None
            answer = "honest" if form == "chal" else tree
            if accepted:
                honest_ref = ref("honest", sel, j=j, cmp=cmp("honest", ["X.vo"], "T.X.q") if chal else None)
                judge = Accept(honest_ref)
            else:
                judge = Refuse("T.X", SEGMENT[seg], mode, valid, side="challenge" if chal else "answer",
                               scanning=(seg == "opq" and j == 2))
            add(uid, answer, sel, judge, suffix="." + suffix, j=j, cmp=chal)

    # --- T: the worker and accessor windows on Swap's table
    Swap = ["-norec", "T.Swap"]
    UseSwap = ["-admit", "T.Swap", "-norec", "T.UseSwap"]

    add("T1a-swap", "swap", Swap, WindowRefuse(), j=2, budget=True, hook="T.Swap", window="T1a")
    add("T1b-captured", "swap", Swap, WindowAccept(ref("swap", Swap, j=2, budget=True, hook="T.Swap")), j=2,
        budget=True, hook="T.Swap", window="T1b")
    add("T2a-worker", "swap", Swap, WindowRefuse(worker=True), j=2, hook="T.Swap", window="T2a")
    # the snapshot capture's filesystem failures: Swap.vo made a directory (open succeeds, positioning or reading
    # fails), removed, or cut below the recorded range, at the worker's read or at the main process's late read
    add("T2a-io-dir", "swap", Swap, WindowRefuse(worker=True), j=2, hook="T.Swap", window="T2a_dir")
    # the main process's late read of the table, by a statement report and by -compare
    for id, window in (("T2b-sr", "T2b"), ("T2b-io-dir-sr", "T2b_dir"), ("T2b-io-open-sr", "T2b_remove")):
        add(id, "swap", UseSwap, WindowRefuse(report=True), j=2, hook="T.Swap", sr="T.UseSwap.use", window=window)
    for id, window in (("T2b-cmp", "T2b"), ("T2b-io-dir-cmp", "T2b_dir"), ("T2b-io-short-cmp", "T2b_truncate")):
        add(id, "swap", UseSwap, WindowRefuse(), j=2, hook="T.Swap", window=window,
            cmp=cmp("swap", ["UseSwap.vo", "Swap.vo"], "T.UseSwap.use"))

    # --- C6: wide sharing, and the counters' growth
    for label, n in C6_RUNS:
        add("C6-" + label, "c6", ["-norec", "T.C6_%d" % n], Accept(), j=1, hook="T.C6_%d" % n)

    # --- DIFF-corpus: no rocqchk run; run.py runs the differential program when this entry is in the table
    specs.append(Spec("DIFF-corpus", "DIFF-corpus", None, ()))
    return specs
