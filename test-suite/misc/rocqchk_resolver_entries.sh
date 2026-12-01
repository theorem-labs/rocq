#!/usr/bin/env bash
# rocqchk must justify every entry of every delta resolver a .vo file
# stores, or refuse the file. An entry K.l -> V.l (a kn
# Equiv) makes the constant or inductive K.l the name V.l for conversion
# (Mod_subst.kn_of_delta); a module-path entry K -> V does the same for
# every name below K that has no entry of its own (Mod_subst.find_prefix).
# The alias checks (Subtyping.check_constant_alias, check_inductive_alias,
# Mod_checking.check_nested_resolver) read the entries keyed at a declared
# field of the owner or of a nested non-functor module. The resolver walk
# judges the others by the rule of rows B7, B8 and B8m: an entry whose key
# no declaration holds (a
# name in a nested functor's body or module type, B7; a name no structure
# declares, B8; a module path no module is at, or a nested functor's or
# module type's own path, B8m) is accepted when its target is declared:
# for a kernel name, with the same label; for a module path, whatever its
# last label, as a module, functor or module type path, a functor's
# parameter, or the root of this library or of a library of the
# environment. It is refused when a kernel name's label differs or nothing
# declares the target. By rows W5, W6, W10 and W11, the walk
# also refuses a key with another stored hash, a key outside its owner
# (whatever its target: another structure may declare it, or a later
# library give it a declaration through a substitution), a module-path key
# at a strict prefix of its owner, a
# rewrite-rules key whose target is no rewrite-rules field of its label,
# and a resolver whose root is not its owner's path. And it refuses a
# module-path entry keyed at its owner or at a module nested in it through
# modules that are no functors (row B9's form), whose target is another
# path that nothing declares (row B9m).
#
# Each honest case is a library compiled by rocq compile ($coqc, with
# -noinit; rules also with -allow-rewrite-rules; b3, reasonleaf and h7
# import Corelib.Init.Ltac, and h7 requires Corelib.Init.Peano); each
# forged case is a copy of one of them with one resolver entry added or
# changed (a kn Equiv, a module-path entry or an Inline hint), a resolver's
# root, a module alias's target or a functor application's argument changed,
# a term leaf given other name parts, the recursive-argument tree of an
# inductive relabelled, a parameter's type made Omega, an inductive's stored
# check_positive flag set to true (row IndError, which refuses a checked
# library's content through Type_errors.InductiveError), a constant given a
# forged type whose relevance no longer matches its stored one (row BadConst,
# Mod_checking.BadConstant), or, in the cases of row BS, a term leaf given
# other name parts and, in all but the -ctl cases, a resolver entry added, by
# misc/rocqchk-resolver-entries/forge.ml.
# The rows (names
# relative to the library RE.Lib, or, after a /, in full):
#   B1  honest Equiv entries at a declared field, same label, converting:
#       B.x -> A.x for an axiom A.x that coqc strengthened (B1-alias) and a
#       definition (B1-include), C.x -> A.x from Include F A
#       (B1-functor-app), S2.c -> Q.c from XT with Definition d
#       (B1-with), B.I -> A.I for an inductive (B1-ind); and B.own ->
#       B.own, an entry to itself (B1-self, forged).
#   B2  another label: B.x -> A.y, B.I -> A.J.
#   B3  a key whose body is no definition: N.ax -> A.ax (an axiom), N.op
#       -> A.op (an opaque proof).
#   B4  a body that does not convert, N.x -> A.x; an inductive block not
#       equal, N.I -> A.I. Mod_checking.check_structure_field checks an
#       inductive alias in two parts: before the check of the block
#       (CheckInductive.check_inductive), only the labels and the presence
#       of the target (Subtyping.check_inductive_alias_name), which run no
#       conversion; after it, the comparison of the block with its target,
#       which converts their terms. So the check of the block refuses
#       B4-ind first, by row A6's refusal of a recursive-argument tree's
#       label (CheckInductive.RecargLabel): N.I's stored tree names N.I
#       with the canonical part N.I, where the block is checked as N.I with
#       the canonical part A.I. B4-ind-alias adds the entry N.I -> A.I
#       and relabels N.I's stored recursive-argument tree so it names N.I
#       with the canonical part A.I, which passes the recarg-label and name
#       checks (N.I has no constructor), so only the inductive alias
#       comparison refuses it (N.I has no constructor where A.I has one).
#       And B.K, which B's entry B.K -> A.K from the
#       Include makes an alias of A.K, with the type T of the argument of
#       its constructor made Z.T, a constant that nothing declares, in the
#       stored field mind_nf_lc alone (B4-ind-leaf): the check of the
#       block, which types it from mind_user_lc, refuses the field
#       (CheckInductive.InductiveMismatch). And B.P, which B's entry B.P ->
#       A.P from the Include makes an alias of A.P, with the type of its
#       parameter made (fun x : bool => x x) (fun x : bool => x x), Omega,
#       in the stored field mind_params_ctxt (B4-ind-omega): the typing of
#       the block refuses Omega at once (Type error:
#       CantApplyNonFunctional), where a conversion of it with A.P's bool
#       would never end.
#   B5  a target not in the environment: absent (N.x -> Z.x, N.I -> Z.I),
#       declared later (N.x -> L.x, N.I -> L.I).
#   B5m the alias K := V made an alias of W, a module path nothing declares
#       (B5m-alias); and the functor application R := G A2 made R := G Nope,
#       a module path no library holds (B5m-apply): the argument lookup
#       refuses it before Subtyping.check_subtypes, which would assert false.
#   B6  an enclosing module's entry for a field of a nested module: honest
#       M.X.c -> Q.c in M : S with Module X := Bm (B6-ok); A.X.d -> A.X.c,
#       another label (B6-label); A.X.d -> A.Y.d, declared after A.X
#       (B6-target-later).
#   B7  honest T'.F.x -> B.x in T' := T with Module F := G (H3b); its twins
#       with the target bool, another label (H3b-label), and Z.x, which
#       nothing declares (H3b-none); A.F.x -> A.Z.y, a name of the nested
#       functor A.F with a target of another label (B7-functor); A.T.x ->
#       A.W.x, a name of the nested module type A.T with a target nothing
#       declares (B7-modtype).
#   B7m the module-path entry A.F -> A.G at the functor A.F's own path, to
#       a declared functor of another last label: accepted by row B8m's
#       rule, which accepts a declared target whatever its last label.
#   B8  honest M.E.extra -> B.extra from M := F A, F's body E := X (H2);
#       its twins with the target B.t, another label (H2-label), and
#       Z.extra, which nothing declares (H2-none). Keys that no structure
#       declares, with a target nothing declares: in A's resolver, A.v ->
#       B.v (no field v, B8-label); in the library's, a1 -> B.a1 (a
#       constructor, B8-constructor), I2 -> B.I2 (the second packet of I1,
#       B8-packet). Keys that rows W5 and W10 refuse whatever their target,
#       here one nothing declares: B.x -> Z.x in A's resolver (outside A,
#       declared by B; B8-outside), A.x -> Z.x with a stored hash that is
#       not A.x's (B8-hash). And module-path entries: Nope -> B in the
#       library's resolver (no module Nope; B is declared, with another
#       last label: accepted since the decision above, refused before it;
#       B8-mp), RE.Lib -> C in A's, at a strict prefix of A (B8-mp-prefix),
#       C.A -> A in A's, a key outside A that C declares, whose target is
#       declared with the same last label (B8-mp-outside).
#       And keys outside A that nothing declares, whose target is declared,
#       which the walk refuses as keys outside the owner whatever their
#       target: Z.x -> A.x in A's resolver (B8-outside-owner), and the
#       module-path entry Z -> A in A's (B8-mp-outside-owner).
#   B8m honest N2.U -> N.U and N2.F -> N.F from N2 := N, N := M, M holding
#       a module type U and a functor F (H1); its twins with N2.U's target
#       N.F, a declared functor of another last label (H1-label: accepted
#       since the decision above, refused before it), and Z.U, which
#       nothing declares (H1-none). Honest M.E.K -> Q from M := F A, F's
#       body E := X, A holding K := Q, at a path no module is at (H4); its
#       twins, in the library's resolver, with the target Z, which nothing
#       declares (H4-none), the root of RE.Nope, a library that the
#       environment does not hold (H4-root-none), and the library's own
#       root (H4-root-self, accepted). Honest M.E.K -> /Corelib.Init.Peano,
#       the same with K := Corelib.Init.Peano, the root of a library of the
#       environment (H7); its twins with the target Z (H7-none), and with
#       the added entry /Corelib.Init.Peano -> A, keyed at that root,
#       outside the library (W10, refused whatever its target;
#       H7-key-root).
#   B8r B.r -> A.r at the label of a rewrite-rules field, from Include
#       (B8r-include, honest); retargeted to Z.r, which nothing declares
#       (B8r-forged), and to D.r, a definition (B8r-rules).
#   B9  honest K := V, the module-path entry K -> V (B9-ok); K's entry
#       made K -> V2, where V2.x does not convert with K.x (B9-forged);
#       KS -> V3 for KS sealed by T, whose p is a Parameter (B9-abstract);
#       honest K := V for a Parameter V.x, with a client that uses K.x as
#       V.x (B9-strengthen).
#   B9i identity module-path entries: K.F -> K.F that K := V writes for
#       V's functor F (B9i-identity, honest), V -> V at the owner V
#       (B9i-root, forged).
#   B9m a module-path entry keyed at a module that the structure declares,
#       to another path, renames the names in that module's functors and
#       module types too, which no alias check reads: its target must be
#       declared. Outer2 holds a module type only. In the library's
#       resolver, Outer2 -> Nowhere, which nothing declares (B9-modtype,
#       refused), and Outer2 -> Outer3, a declared module
#       (B9-modtype-declared, accepted: row BS's binding keeps every
#       reader from the names that it renames).
#   B10 an Inline entry with a term, R.x for R := F A through T's
#       Parameter Inline x (honest).
#   B11 an Inline entry with no term, T.x for T's Parameter Inline x
#       (honest).
#   B12 the stored resolver of an Algebraic module: RS : XT := G A, whose
#       stored entry RS.c -> Q.c the computed resolver lacks (B12-sealed),
#       R := F A with R.x -> A.x (B12-unsealed), and R.x retargeted to
#       A2.x, which does not convert (B12-forged).
#   BP  P.y -> A.y in the resolver of the type of F's parameter P, which
#       declares no y (F's body does), with a target nothing declares.
#   BR  a resolver with no entry, A's (BR-empty); A's root set to RE.Lib
#       (BR-root).
#   BK  one resolver of each kind the walk visits, each with an honest
#       entry (the twin, BK-<kind>-twin) and forged with an entry for a
#       label its owner does not declare, to a target nothing declares: the
#       library's own (zz -> A.zz), a nested module's (O.B.zz -> A.zz), a
#       module type's (T.zz -> A.zz), a functor's (F.zz -> A.zz), a functor
#       parameter type's (P.zz -> A.zz), a sealed module's Struct
#       implementation's (M.zz -> A.zz).
#   BS  Subtyping.check_subtypes renames the names of a stored module type
#       with the resolver of the module that it compares it with, and
#       binds the path of each functor and module type nested in that type
#       exactly, with the own resolver of the functor or module type that
#       it compares it with (Subtyping.bind_path_exactly), so that an entry
#       of the module's resolver keyed below such a path, which rows B7 and
#       B8m accept, renames nothing there.
#       Each forged case changes one leaf of a stored term, and all but
#       the -ctl cases add the entry that would rename that leaf into the
#       name it replaced:
#       - N2 := N, N := M, M's functor F holding G (x := true), H (x :=
#         false) and z := G.x (A2-twin); N2.F.z's stored body made H.x
#         (A2-ctl), with N.F.H.x -> N2.F.G.x (A2-kn) or N.F.H -> N2.F.G
#         (A2-mp) in N's resolver, or with N.F.H.x -> N.F.G.x (A2-own-kn)
#         or N.F.H -> N.F.G (A2-own-mp) in the functor N.F's own resolver;
#       - M : S, sealed, holding a module type T with N (y := true), y :=
#         false and q : eq y y (B-twin); the first y of q's type in M's
#         stored type made N.y (B-ctl), with M.T.N.y -> M.T.y (B-kn) or
#         M.T.N -> M.T (B-mp) in the resolver of M's implementation, or
#         with the same entries in the own resolver of the
#         implementation's module type T (B-own-kn, B-own-mp);
#       - N2 := N, N := M, M's functor F holding G (x := true) and z :=
#         G.x, and Other.x := false (A-twin); N2.F.z's stored body made
#         Other.x, with N.F.G.x -> Other.x (A-kn) or N.F.G -> Other (A-mp)
#         in N's resolver: the alias N2 := N reads neither
#         (Mod_declarations.subst_module_body binds the functor's own
#         path), so P refuses them too.
#       The entries of the -own- cases are in that own resolver, keyed at
#       a field of a module that their owner declares: the alias checks
#       read them. An entry of that own resolver that no alias check
#       reads is keyed below a functor or a module type nested deeper,
#       whose path is bound with its own resolver in turn: M : S holding
#       a module type T that holds a module type U with N, y and q as
#       above (B-deep-twin); the first y of q's type in M's stored type
#       made N.y, with M.T.U.N.y -> M.T.U.y (B-deep-kn) or M.T.U.N ->
#       M.T.U (B-deep-mp) in the own resolver of the implementation's T.
#       And two honest libraries. BS-with: T' := T with Module F := G,
#       where the functor G includes B's inductive type I and d : I; A :
#       T' holds F := G, and L A is checked against L's parameter type,
#       which declares a functor F with an I of its own and d : I: the
#       binding's own resolver, A.F's, gives that I the name B.I, where
#       with an empty resolver coqc refuses to compile the library.
#       BS-alias: N2 := N, N := M, M's functor F holding an
#       inductive type I and d : I: without the binding, N2's entry N2.F
#       -> N.F (row B8m, H1) renames I in N2's stored type and not in the
#       module that rocqchk computes, and rocqchk refuses the library,
#       which coqc wrote (P, and the head without the binding).
#   T1  the subtyping check Subtyping.check_subtypes runs for a functor
#       application F A, against F's parameter type, binds the path of a
#       module type nested in that parameter type with the own resolver of
#       the argument's module type of the same name
#       (checker/mod_checking.ml's check_mexpr), as the module-type rows
#       above bind a stored module type's path: F (X : T), T declaring a
#       module type U with N (y := true), y := false and q : eq y y; A, a
#       module with its own module type U of the same shape; R := F A
#       (T1-twin). The first y of q's type in T made the bound parameter's
#       U.N.y, with A.U.N.y -> A.U.y (T1-kn, row B7) or A.U.N -> A.U (T1-mp,
#       row B8m) in A's resolver. P renames the leaf back through the whole
#       argument's resolver and accepts the forged library.
#   w3, w4, w6  three more honest libraries, in which the base's rocq
#       compile refuses what the head accepts, because the head's
#       Subtyping.check_subtypes no longer reads them through the whole
#       module's resolver. Their "Today at P" is compile-refused, not a rocqchk reading. w3:
#       M <: S, S declaring a functor F with its own inductive I and d : I,
#       M's F including B (its own I and d : I); Subtyping.check_subtypes
#       binds M.F's own resolver (M.F.I -> B.I, row B7). w4: N2 := N,
#       N := M, M holding a module type U, N2 given to a functor L whose
#       parameter type declares its own U (N2.U -> N.U, row B8m). w6: M : S
#       sealed, S holding a module type T with an alias N' := N and a
#       functor G with an inductive, M2 := M, M3 := M2, M3 given to L
#       (M3.T -> M2.T, row B8m). The base refuses each at rocq compile;
#       the head compiles and accepts each.
#   IndError, IndError-ok, BadConst, NotCtor, NotCtor-ok  forgeries that
#       refuse a checked library's content, not a resolver entry, and name
#       the library. IndError sets an inductive's stored check_positive flag
#       back on, so the stored block fails positivity
#       (Type_errors.InductiveError); IndError-ok is its honest twin,
#       compiled with positivity off and accepted. BadConst gives the
#       constant cc an SProp inductive type through a leaf forge, so its
#       stored relevance no longer matches (Mod_checking.BadConstant).
#       NotCtor renames, through a leaf forge of user_lc1, the inductive in
#       its constructor c's stored type to the second inductive other, so the
#       stored block's constructor no longer ends in its inductive type
#       (Type_errors.InductiveError (NotConstructor)); NotCtor-ok is its
#       honest twin, whose constructor still ends in its inductive type. The
#       entry count.ml lists is each family's honest B.x -> A.x.
#   Reason twins (why rows B7, B8 and B8m accept): a library holding an
#   accepted entry of each row, as coqc
#   writes them (TG.F.x -> BX.x, M2.E.extra -> B.extra, N2.F -> N.F), in
#   which the leaf of one opaque proof gets the entry's key as its user
#   part (TG.F.x, M2.E.extra, N2.F.y) and its target as its canonical part:
#   refused as row A7 refuses a name the environment does not hold
#   (B7-reason-leaf, B8-reason-leaf, B8m-reason-leaf), also with -j 2; and
#   H2's library where R := G A2 is made G M.E, G's parameter type
#   declaring extra : unit, which would give the key M.E.extra (target
#   B.extra : bool) a declaration: refused by Subtyping.check_subtypes, as
#   M.E declares no extra (B8-reason-subtypes). And, for the module-path
#   entries whose target has another last label, a leaf that names a
#   constant below the key M.E.K,
#   with the target's constant as its canonical part: Q.q in d4's body
#   made M.E.K.q (canonical part Q.q) in H4's library (H4-leaf), and
#   Corelib.Init.Peano.lt in l7's opaque proof made M.E.K.lt (canonical
#   part /Corelib.Init.Peano.lt) in H7's (H7-leaf, also with -j 2). The
#   walk accepts the honest entries keyed at M.E.K, and row A7's refusal of
#   a name the environment does not hold refuses the leaf.
#
# Before a case runs, misc/rocqchk-resolver-entries/count.ml -entries reads
# its library and must list the case's entry (the honest one, or the forged
# one) in the row, the classes and with the verdict the case names, count
# no entry the walk refuses but the forged one, which it must count once,
# and count no entry it cannot judge; otherwise the case's setup fails.
# After the runs, count.ml reads every honest library together and must
# count at least one entry of each of the classes B1, B6, B9, B12, B7, B8
# and B8m, no entry the walk refuses and none it cannot judge.
#
# Each case runs as a grader runs rocqchk and with the default options
# (mode_args_libs grader and default), with -j 1, and the cases that forge
# a leaf of an opaque proof (the reason-leaf cases and H7-leaf) also as a
# grader with -j 2 -worker-budget 20 (mode grader-j2; jargs_of j1 and j2),
# read by refused_as_grader
# (misc/rocqchk_forge_common.bash) as a run of one process (j1) or with
# workers (j2), and through nothing else. A run that has not ended after
# 120 s is stopped (timeout --foreground, which signals rocqchk alone) and
# counts as not refused: it exits 124 with no fatal block (G6). For every
# run the script prints one line (record_run)
#   CASE <id> <mode> <j1|j2> observed=<accepted|refused|not-refused>
#     exit=<n> verdict=absent first-fatal=<text> last-fatal=<text>
# (a fatal block's text is its lines without the "Fatal Error: " prefix,
# joined by a space; - when the run has none). It ends with one RESULT line
# per case and mode, which checks that the case ran once and gave the
# table's "At R" outcome: accepted (G1), or refused (G3; G4 in mode
# grader-j2, a worker's refusal of the opaque proof) with a first fatal
# block that holds the case's expected message, with
# the library and the entry or the names quoted as CheckNames.quote quotes
# them; and one AT-P line per case and mode, which compares the run with
# the table's "Today at P" column (accepted; refused, as a grader reads the
# run; anomaly, a first fatal block that starts "Anomaly"; failure, one
# that starts "Failure: Unknown module"; mismatch, one that ends "is
# incorrect.", which P prints with no prefix; related, one that starts
# "Error related to"; relevance, one that ends "incorrect const_relevance";
# compile-refused, the row's
# honest library does not compile at P), for the record only. The
# base (P) prints none of these messages but B4-ind-omega's, so there the
# script reports the other refused cases as mismatches and exits 1. It
# exits 1 when a RESULT line is a mismatch, when a case's setup
# (compile, forge or count) failed, or when the count of the honest
# libraries is not as above. With ROCQCHK_FIXTURES_OUT set, each forged .vo
# is copied, with the honest sources it was made from, to
# $ROCQCHK_FIXTURES_OUT/<case>/ (keep_fixture).

. misc/rocqchk_forge_common.bash

src=misc/rocqchk-resolver-entries
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
mkdir -p "$d/log" "$d/forge" "$d/count"

# The case table: id, the reading at the head ("At R"), the outcome at P
# ("Today at P": accepted, refused, anomaly, failure, mismatch or
# compile-refused), and the
# modes, joined by +.
case_table='
# id                  At R      P         modes
B1-alias              accepted  accepted  grader+default
B1-include            accepted  accepted  grader+default
B1-functor-app        accepted  accepted  grader+default
B1-with               accepted  accepted  grader+default
B1-ind                accepted  accepted  grader+default
B1-self               accepted  accepted  grader+default
B2-const              refused   anomaly   grader+default
B2-ind                refused   anomaly   grader+default
B3-axiom              refused   anomaly   grader+default
B3-opaque             refused   anomaly   grader+default
B4-const              refused   anomaly   grader+default
B4-ind                refused   anomaly   grader+default
B4-ind-leaf           refused   mismatch  grader+default
B4-ind-alias          refused   anomaly   grader+default
B4-ind-omega          refused   refused   grader+default
B5-const              refused   anomaly   grader+default
B5-ind                refused   anomaly   grader+default
B5-const-later        refused   anomaly   grader+default
B5-ind-later          refused   anomaly   grader+default
B5m-alias             refused   failure   grader+default
B6-ok                 accepted  accepted  grader+default
B6-label              refused   anomaly   grader+default
B6-target-later       refused   anomaly   grader+default
B7-functor            refused   accepted  grader+default
B7-modtype            refused   accepted  grader+default
B7m-functor-path      accepted  accepted  grader+default
H3b                   accepted  accepted  grader+default
H3b-label             refused   accepted  grader+default
H3b-none              refused   accepted  grader+default
B8-label              refused   accepted  grader+default
B8-constructor        refused   accepted  grader+default
B8-packet             refused   accepted  grader+default
B8-outside            refused   accepted  grader+default
B8-outside-owner      refused   accepted  grader+default
B8-mp                 accepted  accepted  grader+default
B8-mp-prefix          refused   accepted  grader+default
B8-mp-outside         refused   accepted  grader+default
B8-mp-outside-owner   refused   accepted  grader+default
B8-hash               refused   accepted  grader+default
H2                    accepted  accepted  grader+default
H2-label              refused   accepted  grader+default
H2-none               refused   accepted  grader+default
H1                    accepted  accepted  grader+default
H1-label              accepted  accepted  grader+default
H1-none               refused   accepted  grader+default
H4                    accepted  accepted  grader+default
H4-none               refused   accepted  grader+default
H4-root-none          refused   accepted  grader+default
H4-root-self          accepted  accepted  grader+default
H4-leaf               refused   anomaly   grader+default
H7                    accepted  accepted  grader+default
H7-none               refused   accepted  grader+default
H7-key-root           refused   accepted  grader+default
H7-leaf               refused   anomaly   grader+grader-j2+default
B7-reason-leaf        refused   anomaly   grader+grader-j2+default
B8-reason-leaf        refused   anomaly   grader+grader-j2+default
B8m-reason-leaf       refused   anomaly   grader+grader-j2+default
B8-reason-subtypes    refused   anomaly   grader+default
B5m-apply             refused   anomaly   grader+default
B8r-include           accepted  accepted  grader+default
B8r-forged            refused   accepted  grader+default
B8r-rules             refused   accepted  grader+default
B9-ok                 accepted  accepted  grader+default
B9-forged             refused   anomaly   grader+default
B9-abstract           refused   anomaly   grader+default
B9-strengthen         accepted  accepted  grader+default
B9i-identity          accepted  accepted  grader+default
B9i-root              accepted  accepted  grader+default
B9-modtype            refused   accepted  grader+default
B9-modtype-declared   accepted  accepted  grader+default
B10-inline-term       accepted  accepted  grader+default
B11-inline-none       accepted  accepted  grader+default
B11-inline-outside    refused   anomaly   grader+default
B11-inline-above      refused   anomaly   grader+default
B12-sealed            accepted  accepted  grader+default
B12-unsealed          accepted  accepted  grader+default
B12-forged            refused   anomaly   grader+default
BP-param              refused   accepted  grader+default
BR-empty              accepted  accepted  grader+default
BR-root               refused   accepted  grader+default
BK-root               refused   accepted  grader+default
BK-root-twin          accepted  accepted  grader+default
BK-nested             refused   accepted  grader+default
BK-nested-twin        accepted  accepted  grader+default
BK-modtype            refused   accepted  grader+default
BK-modtype-twin       accepted  accepted  grader+default
BK-functor            refused   accepted  grader+default
BK-functor-twin       accepted  accepted  grader+default
BK-param              refused   accepted  grader+default
BK-param-twin         accepted  accepted  grader+default
BK-impl               refused   accepted  grader+default
BK-impl-twin          accepted  accepted  grader+default
A2-twin               accepted  accepted  grader+default
A2-ctl                refused   anomaly   grader+default
A2-kn                 refused   accepted  grader+default
A2-mp                 refused   accepted  grader+default
A2-own-kn             refused   anomaly   grader+default
A2-own-mp             refused   anomaly   grader+default
B-twin                accepted  accepted  grader+default
B-ctl                 refused   anomaly   grader+default
B-kn                  refused   accepted  grader+default
B-mp                  refused   accepted  grader+default
B-own-kn              refused   anomaly   grader+default
B-own-mp              refused   anomaly   grader+default
B-deep-twin           accepted  accepted  grader+default
B-deep-kn             refused   anomaly   grader+default
B-deep-mp             refused   anomaly   grader+default
A-twin                accepted  accepted  grader+default
A-kn                  refused   anomaly   grader+default
A-mp                  refused   anomaly   grader+default
BS-with               accepted  accepted  grader+default
BS-alias              accepted  anomaly   grader+default
T1-twin               accepted  accepted  grader+default
T1-kn                 refused   accepted  grader+default
T1-mp                 refused   accepted  grader+default
w3                    accepted  compile-refused  grader+default
w4                    accepted  compile-refused  grader+default
w6                    accepted  compile-refused  grader+default
w7                    accepted  accepted  grader+default
w8                    accepted  accepted  grader+default
w9                    accepted  accepted  grader+default
w10                   accepted  accepted  grader+default
w11                   accepted  accepted  grader+default
IndError-ok           accepted  accepted  grader+default
IndError              refused   related   grader+default
BadConst              refused   relevance grader+default
NotCtor-ok            accepted  accepted  grader+default
NotCtor               refused   related   grader+default
'

declare -A at_r at_p modes expect_text want_entry want_refused
declare -A setup_failed ran obs_reading obs_row obs_first
ids=()
while read -r id a p m; do
  { [ -z "$id" ] || [ "${id:0:1}" = "#" ]; } && continue
  if [ -n "${at_r[$id]-}" ]; then
    echo "FAILURE: the case table lists $id twice"
    exit 1
  fi
  ids+=("$id")
  at_r[$id]=$a at_p[$id]=$p modes[$id]=$m
done <<< "$case_table"

lib=RE.Lib

# full <name>: a name relative to the library, as rocqchk prints it in full
# (. for the library itself; /<name>, a name given in full).
full() {
  case $1 in
    .) echo "$lib" ;;
    /*) echo "${1#/}" ;;
    *) echo "$lib.$1" ;;
  esac
}

# {1 What each case must show}

# The line count.ml -entries prints for the case's entry: ekn and emp
# <row> <classes> <verdict> <kind> <owner> <key> <target> (a kn or a
# module-path entry), eki <row> <classes> <verdict> <kind> <owner> <key>
# <inline|inline-term>.
ekn() {
  printf 'entry "%s" %s %s %s %s "%s" kn "%s" -> "%s"' "$lib" "$1" "$2" "$3" "$4" "$(full "$5")" "$(full "$6")" "$(full "$7")"
}
emp() {
  printf 'entry "%s" %s %s %s %s "%s" mp "%s" -> "%s"' "$lib" "$1" "$2" "$3" "$4" "$(full "$5")" "$(full "$6")" "$(full "$7")"
}
eki() {
  printf 'entry "%s" %s %s %s %s "%s" kn "%s" -> %s' "$lib" "$1" "$2" "$3" "$4" "$(full "$5")" "$(full "$6")" "$7"
}

# want <id> <entries refused, 0 or 1> <entry line>
want() {
  want_refused[$1]=$2 want_entry[$1]=$3
}

# The messages at the head: alias_text <user> <canonical>, a
# ModuleTypingError of an alias check, which names the entry and the
# library, up to its reason; subtypes_text <field> <reason>, a
# ModuleTypingError of Subtyping.check_subtypes, which names the library,
# the field and the reason; unjustified <owner> <key> <target> <reason>,
# the walk's UnjustifiedEntry, with one of the reasons below; unknown_text
# <user> <canonical>, row A7's refusal of a name the environment does not
# hold, from the quoted user part on (the kind before it is not fixed
# there).
alias_text() {
  printf 'Error: Module typing error: the entry "%s" -> "%s" of library "%s": ' "$(full "$1")" "$(full "$2")" "$lib"
}
subtypes_text() {
  printf 'Error: Module typing error: in library "%s": signature components for field "%s" do not match: %s.' "$lib" "$1" "$2"
}
unjustified() {
  printf 'Error: Module typing error: the resolver of "%s" in library "%s" has the entry "%s" -> "%s", which %s.' \
    "$(full "$1")" "$lib" "$(full "$2")" "$(full "$3")" "$4"
}
unjustified_inline() {
  printf 'Error: Module typing error: the resolver of "%s" in library "%s" has the Inline hint "%s", which %s.' \
    "$(full "$1")" "$lib" "$(full "$2")" "$3"
}
unknown_text() {
  printf '"%s" (canonical part "%s") is not in the environment, in library "%s".' "$(full "$1")" "$(full "$2")" "$lib"
}
# The walk's reasons, one for each verdict of count.ml: refused:hash,
# refused:outside-owner, refused:prefix, refused:label, refused:undeclared,
# refused:rules, refused:module-target.
why_hash="has a key whose stored hash is not its name's"
why_prefix="has a key that is a strict prefix of the resolver's owner"
why_label="no alias check reads, and has a target with another label"
why_undeclared="no alias check reads, and has a target that nothing declares"
why_rules="is keyed at a rewrite-rules field, and has a target that is not one"
why_module="has a target that nothing declares"
why_outside_owner="has a key outside the resolver's owner"

want B1-alias 0 "$(ekn W2 B1 - nested B B.x A.x)"
want B1-include 0 "$(ekn W2 B1 - nested B B.x A.x)"
want B1-functor-app 0 "$(ekn W2 B1 - nested C C.x A.x)"
want B1-with 0 "$(ekn W2 B1 - modtype S2 S2.c Q.c)"
want B1-ind 0 "$(ekn W2 B1 - nested B B.I A.I)"
want B1-self 0 "$(ekn W2 - - nested B B.own B.own)"
want B2-const 0 "$(ekn W2 B1 - nested B B.x A.y)"
expect B2-const "$(alias_text B.x A.y)"
want B2-ind 0 "$(ekn W2 B1 - nested B B.I A.J)"
expect B2-ind "$(alias_text B.I A.J)"
for c in axiom:ax opaque:op; do
  want "B3-${c%:*}" 0 "$(ekn W2 B1 - nested N "N.${c#*:}" "A.${c#*:}")"
  expect "B3-${c%:*}" "$(alias_text "N.${c#*:}" "A.${c#*:}")"
done
for c in B4-const:N.x:A.x B5-const:N.x:Z.x B5-ind:N.I:Z.I \
         B5-const-later:N.x:L.x B5-ind-later:N.I:L.I; do
  IFS=: read -r id k t <<< "$c"
  want "$id" 0 "$(ekn W2 B1 - nested N "$k" "$t")"
  expect "$id" "$(alias_text "$k" "$t")"
done
# The labels are equal and the target is there, so the alias check of B4-ind
# compares the blocks only after the check of the block, which refuses it
# first (B4 in the header).
want B4-ind 0 "$(ekn W2 B1 - nested N N.I A.I)"
expect B4-ind "$(recarg_text "$(full N.I)" "$(full N.I)" "$(full N.I)" "$(full A.I)" "$lib" "$(full A.I)")"
# B4-ind-alias: the stored recursive-argument tree of N.I is relabelled so it
# names N.I with the canonical part A.I. That passes check_recarg_labels and
# check_names (N.I has no constructor), so only the inductive alias
# comparison refuses it: N.I has no constructor where A.I has one.
want B4-ind-alias 0 "$(ekn W2 B1 - nested N N.I A.I)"
expect B4-ind-alias "$(alias_text N.I A.I)" 'signature components for field "I" do not match: constructor names differ.'
want B4-ind-leaf 0 "$(ekn W2 B1 - nested B B.K A.K)"
expect B4-ind-leaf "Error: \"$(full B.K)\": field mind_nf_lc is incorrect, in library \"$lib\"."
want B4-ind-omega 0 "$(ekn W2 B1 - nested B B.P A.P)"
expect B4-ind-omega "Type error: CantApplyNonFunctional"
want B5m-alias 0 "$(emp W8 B9 ok nested K K V)"
expect B5m-alias "Error: Module typing error: module \"$(full W)\" is not in the environment, in library \"$lib\"."
want B6-ok 0 "$(ekn W3 B6 - nested M M.X.c Q.c)"
want B6-label 0 "$(ekn W3 B6 - nested A A.X.d A.X.c)"
expect B6-label "$(alias_text A.X.d A.X.c)"
want B6-target-later 0 "$(ekn W3 B6 - nested A A.X.d A.Y.d)"
expect B6-target-later "$(alias_text A.X.d A.Y.d)"
want B7-functor 1 "$(ekn W4:functor B7 refused:label nested A A.F.x A.Z.y)"
expect B7-functor "$(unjustified A A.F.x A.Z.y "$why_label")"
want B7-modtype 1 "$(ekn W4:modtype B7 refused:undeclared nested A A.T.x A.W.x)"
expect B7-modtype "$(unjustified A A.T.x A.W.x "$why_undeclared")"
# Accepted since the decision for B8m (A.G is a declared functor).
want B7m-functor-path 0 "$(emp W9 B8m ok nested A A.F A.G)"
want H3b 0 "$(ekn W4:functor B7 ok modtype "T'" "T'.F.x" B.x)"
want H3b-label 1 "$(ekn W4:functor B7 refused:label modtype "T'" "T'.F.x" bool)"
expect H3b-label "$(unjustified "T'" "T'.F.x" bool "$why_label")"
want H3b-none 1 "$(ekn W4:functor B7 refused:undeclared modtype "T'" "T'.F.x" Z.x)"
expect H3b-none "$(unjustified "T'" "T'.F.x" Z.x "$why_undeclared")"
want B8-label 1 "$(ekn W5:label B8 refused:undeclared nested A A.v B.v)"
expect B8-label "$(unjustified A A.v B.v "$why_undeclared")"
want B8-constructor 1 "$(ekn W5:constructor B8 refused:undeclared root . a1 B.a1)"
expect B8-constructor "$(unjustified . a1 B.a1 "$why_undeclared")"
want B8-packet 1 "$(ekn W5:packet B8 refused:undeclared root . I2 B.I2)"
expect B8-packet "$(unjustified . I2 B.I2 "$why_undeclared")"
# B.x is declared, by B, but a key outside the owner is refused whatever
# declares it.
want B8-outside 1 "$(ekn W5:outside - refused:outside-owner nested A B.x Z.x)"
expect B8-outside "$(unjustified A B.x Z.x "$why_outside_owner")"
# A key outside the owner is refused whatever its target: Z.x is not under
# A and nothing declares it, where A.x is declared with the same label.
want B8-outside-owner 1 "$(ekn W5:outside - refused:outside-owner nested A Z.x A.x)"
expect B8-outside-owner "$(unjustified A Z.x A.x "$why_outside_owner")"
# Accepted since the decision for B8m (B is a declared module).
want B8-mp 0 "$(emp W10:undeclared B8m ok root . Nope B)"
want B8-mp-prefix 1 "$(emp W10:prefix - refused:prefix nested A . C)"
expect B8-mp-prefix "$(unjustified A . C "$why_prefix")"
want B8-mp-outside 1 "$(emp W10:outside - refused:outside-owner nested A C.A A)"
expect B8-mp-outside "$(unjustified A C.A A "$why_outside_owner")"
want B8-mp-outside-owner 1 "$(emp W10:outside - refused:outside-owner nested A Z A)"
expect B8-mp-outside-owner "$(unjustified A Z A "$why_outside_owner")"
want B8-hash 1 "$(ekn W5:hash - refused:hash nested A A.x Z.x)"
expect B8-hash "$(unjustified A A.x Z.x "$why_hash")"
want H2 0 "$(ekn W5:label B8 ok nested M.E M.E.extra B.extra)"
want H2-label 1 "$(ekn W5:label B8 refused:label nested M.E M.E.extra B.t)"
expect H2-label "$(unjustified M.E M.E.extra B.t "$why_label")"
want H2-none 1 "$(ekn W5:label B8 refused:undeclared nested M.E M.E.extra Z.extra)"
expect H2-none "$(unjustified M.E M.E.extra Z.extra "$why_undeclared")"
want H1 0 "$(emp W9 B8m ok nested N2 N2.U N.U)"
# Accepted since the decision for B8m (N.F is a declared functor).
want H1-label 0 "$(emp W9 B8m ok nested N2 N2.U N.F)"
want H1-none 1 "$(emp W9 B8m refused:undeclared nested N2 N2.U Z.U)"
expect H1-none "$(unjustified N2 N2.U Z.U "$why_undeclared")"
want H4 0 "$(emp W10:undeclared B8m ok root . M.E.K Q)"
want H4-none 1 "$(emp W10:undeclared B8m refused:undeclared root . M.E.K Z)"
expect H4-none "$(unjustified . M.E.K Z "$why_undeclared")"
want H4-root-none 1 "$(emp W10:undeclared B8m refused:undeclared root . M.E.K /RE.Nope)"
expect H4-root-none "$(unjustified . M.E.K /RE.Nope "$why_undeclared")"
want H4-root-self 0 "$(emp W10:undeclared B8m ok root . M.E.K .)"
want H4-leaf 0 "$(emp W10:undeclared B8m ok root . M.E.K Q)"
expect H4-leaf "Error: " "$(unknown_text M.E.K.q Q.q)"
want H7 0 "$(emp W10:undeclared B8m ok root . M.E.K /Corelib.Init.Peano)"
want H7-none 1 "$(emp W10:undeclared B8m refused:undeclared root . M.E.K Z)"
expect H7-none "$(unjustified . M.E.K Z "$why_undeclared")"
want H7-key-root 1 "$(emp W10:outside - refused:outside-owner root . /Corelib.Init.Peano A)"
expect H7-key-root "$(unjustified . /Corelib.Init.Peano A "$why_outside_owner")"
want H7-leaf 0 "$(emp W10:undeclared B8m ok root . M.E.K /Corelib.Init.Peano)"
expect H7-leaf "Error: " "$(unknown_text M.E.K.lt /Corelib.Init.Peano.lt)"
want B7-reason-leaf 0 "$(ekn W4:functor B7 ok modtype TG TG.F.x BX.x)"
expect B7-reason-leaf "Error: " "$(unknown_text TG.F.x BX.x)"
want B8-reason-leaf 0 "$(ekn W5:label B8 ok nested M2.E M2.E.extra B.extra)"
expect B8-reason-leaf "Error: " "$(unknown_text M2.E.extra B.extra)"
want B8m-reason-leaf 0 "$(emp W9 B8m ok nested N2 N2.F N.F)"
expect B8m-reason-leaf "Error: " "$(unknown_text N2.F.y N.F.y)"
# Subtyping's refusal through check_mexpr names no entry: the library, and
# no more of its reason.
want B8-reason-subtypes 0 "$(ekn W5:label B8 ok nested M.E M.E.extra B.extra)"
expect B8-reason-subtypes "Error: Module typing error: in library \"$lib\": "
# B5m-apply: R := G Nope, Nope a module path no library holds.
# Mod_checking.check_mexpr looks the argument up before check_subtypes.
want B5m-apply 0 "$(ekn W5:label B8 ok nested M.E M.E.extra B.extra)"
expect B5m-apply "Error: Module typing error: module \"$(full Nope)\" is not in the environment, in library \"$lib\"."
want B8r-include 0 "$(ekn W6 - ok nested B B.r A.r)"
want B8r-forged 1 "$(ekn W6 - refused:undeclared nested B B.r Z.r)"
expect B8r-forged "$(unjustified B B.r Z.r "$why_undeclared")"
want B8r-rules 1 "$(ekn W6 - refused:rules nested B B.r D.r)"
expect B8r-rules "$(unjustified B B.r D.r "$why_rules")"
want B9-ok 0 "$(emp W8 B9 ok root . K V)"
want B9-forged 0 "$(emp W8 B9 ok nested K K V2)"
expect B9-forged "$(alias_text K.x V2.x)"
want B9-abstract 0 "$(emp W8 B9 ok nested KS KS V3)"
expect B9-abstract "$(alias_text KS.p V3.p)"
want B9-strengthen 0 "$(emp W8 B9 ok root . K V)"
want B9-modtype 1 "$(emp W8 B9 refused:module-target root . Outer2 Nowhere)"
expect B9-modtype "$(unjustified . Outer2 Nowhere "$why_module")"
want B9-modtype-declared 0 "$(emp W8 B9 ok root . Outer2 Outer3)"
want B9i-identity 0 "$(emp W7 - - nested K K.F K.F)"
want B9i-root 0 "$(emp W7 - - nested V V V)"
want B10-inline-term 0 "$(eki W1 - - nested R R.x inline-term)"
want B11-inline-none 0 "$(eki W1 - - modtype T T.x inline)"
# An Inline hint renames nothing, so the walk leaves it alone below the
# owner (B11-inline-none), but refuses it outside the owner (above the owner
# included), where at P it reaches Modops.strengthen's add_delta_resolver
# assertion (anomaly).
want B11-inline-outside 1 "$(eki W1 - refused:outside-owner impl M A.x inline)"
expect B11-inline-outside "$(unjustified_inline M A.x "$why_outside_owner")"
want B11-inline-above 1 "$(eki W1 - refused:outside-owner impl M zz inline)"
expect B11-inline-above "$(unjustified_inline M zz "$why_outside_owner")"
want B12-sealed 0 "$(ekn W2 B1,B12 - nested RS RS.c Q.c)"
want B12-unsealed 0 "$(ekn W2 B1,B12 - nested R R.x A.x)"
want B12-forged 0 "$(ekn W2 B1,B12 - nested R R.x A2.x)"
expect B12-forged "$(alias_text R.x A2.x)"
# P is the bound module of F's parameter: rocqchk prints it as its
# dirpath, the library's, a dot and its name.
want BP-param 1 "$(ekn W5:label B8 refused:undeclared param P P.y A.y)"
expect BP-param "$(unjustified P P.y A.y "$why_undeclared")"
want BR-empty 0 "resolver \"$lib\" W11-empty nested \"$(full A)\""
want BR-root 1 "refused W11-root refused:root library \"$lib\" owner \"$(full A)\" root \"$lib\""
expect BR-root "Error: Module typing error: the resolver of \"$(full A)\" in library \"$lib\" has a root that is not \"$(full A)\"."
for k in root:.:root nested:O.B:nested modtype:T:modtype functor:F:functor param:P:param impl:M:impl; do
  IFS=: read -r kind owner ckind <<< "$k"
  if [ "$owner" = . ]; then key=zz; else key=$owner.zz; fi
  want "BK-$kind" 1 "$(ekn W5:label B8 refused:undeclared "$ckind" "$owner" "$key" A.zz)"
  expect "BK-$kind" "$(unjustified "$owner" "$key" A.zz "$why_undeclared")"
done
want BK-root-twin 0 "$(ekn W2 B1 - root . x A.x)"
want BK-nested-twin 0 "$(ekn W2 B1 - nested O.B O.B.x A.x)"
want BK-modtype-twin 0 "$(ekn W2 B1 - modtype T T.x A.x)"
want BK-functor-twin 0 "$(ekn W2 B1 - functor F F.x P.x)"
want BK-param-twin 0 "$(ekn W2 B1 - param P P.c Q.c)"
want BK-impl-twin 0 "$(ekn W2 B1 - impl M M.x A.x)"
# Row BS. The honest libraries and the -ctl cases hold no forged entry:
# they name an entry, or a resolver with none, of the honest library.
want A2-twin 0 "$(emp W9 B8m ok nested N2 N2.F N.F)"
want A2-ctl 0 "$(emp W9 B8m ok nested N2 N2.F N.F)"
want A2-kn 0 "$(ekn W4:functor B7 ok nested N N.F.H.x N2.F.G.x)"
want A2-mp 0 "$(emp W10:under-functor B8m ok nested N N.F.H N2.F.G)"
for c in A2-ctl A2-kn A2-mp; do
  expect "$c" "$(subtypes_text F.z "the body of definitions differs")"
done
want A2-own-kn 0 "$(ekn W3 B6 - functor N.F N.F.H.x N.F.G.x)"
want A2-own-mp 0 "$(emp W8 B9 ok functor N.F N.F.H N.F.G)"
for c in A2-own-kn A2-own-mp; do
  expect "$c" "$(alias_text N.F.H.x N.F.G.x)"
done
want B-twin 0 "resolver \"$lib\" W11-empty impl \"$(full M)\""
want B-ctl 0 "resolver \"$lib\" W11-empty impl \"$(full M)\""
want B-kn 0 "$(ekn W4:modtype B7 ok impl M M.T.N.y M.T.y)"
want B-mp 0 "$(emp W10:under-modtype B8m ok impl M M.T.N M.T)"
for c in B-ctl B-kn B-mp; do
  expect "$c" "$(subtypes_text T.q "the types differ")"
done
want B-own-kn 0 "$(ekn W3 B6 - modtype M.T M.T.N.y M.T.y)"
want B-own-mp 0 "$(emp W8 B9 ok modtype M.T M.T.N M.T)"
for c in B-own-kn B-own-mp; do
  expect "$c" "$(alias_text M.T.N.y M.T.y)"
done
want B-deep-twin 0 "resolver \"$lib\" W11-empty impl \"$(full M)\""
want B-deep-kn 0 "$(ekn W4:modtype B7 ok modtype M.T M.T.U.N.y M.T.U.y)"
want B-deep-mp 0 "$(emp W10:under-modtype B8m ok modtype M.T M.T.U.N M.T.U)"
for c in B-deep-kn B-deep-mp; do
  expect "$c" "$(subtypes_text T.U.q "the types differ")"
done
want A-twin 0 "$(emp W9 B8m ok nested N2 N2.F N.F)"
want A-kn 0 "$(ekn W4:functor B7 ok nested N N.F.G.x Other.x)"
want A-mp 0 "$(emp W10:under-functor B8m ok nested N N.F.G Other)"
for c in A-kn A-mp; do
  expect "$c" "$(subtypes_text F.z "the body of definitions differs")"
done
want BS-with 0 "$(ekn W4:functor B7 ok nested A A.F.I B.I)"
want BS-alias 0 "$(emp W9 B8m ok nested N2 N2.F N.F)"
want T1-twin 0 "resolver \"$lib\" W11-empty nested \"$(full A)\""
want T1-kn 0 "$(ekn W4:modtype B7 ok nested A A.U.N.y A.U.y)"
want T1-mp 0 "$(emp W10:under-modtype B8m ok nested A A.U.N A.U)"
for c in T1-kn T1-mp; do
  expect "$c" "$(subtypes_text U.q "the types differ")"
done
# Rows w3, w4 and w6: honest libraries the base's
# rocq compile refuses and the head compiles and accepts. At the head the
# count lists the entry below; at P the library does not compile and the
# count is not run (the row's outcome is compile-refused, not a setup
# failure).
want w3 0 "$(ekn W2 B1 - functor M.F M.F.I B.I)"
want w4 0 "$(emp W9 B8m ok root . N2.U N.U)"
want w6 0 "$(emp W9 B8m ok root . M3.T M2.T)"
# Rows w7 to w11: honest libraries that compile and are accepted at the head
# and at P. They exercise bind_path_exactly (kernel/subtyping.ml). The
# Include in the nested module type N gives N's own resolver the alias of the
# included field at N's own field (row W2, class B1); w10 has no Include.
want w7 0 "$(ekn W2 B1 - modtype F.N F.N.t X.t)"
want w8 0 "$(ekn W2 B1 - modtype F.N F.N.t X.t)"
want w9 0 "$(ekn W2 B1 - modtype F.N F.N.t X.t)"
want w10 0 "resolver \"$lib\" W11-empty modtype \"$(full F.N)\""
want w11 0 "$(ekn W2 B1 - modtype F.N F.N.t X.t)"

# Rows IndError, BadConst and NotCtor: the forged libraries that refuse a
# checked library's content through Type_errors.InductiveError (positivity,
# forced on by the stored typing flag), Mod_checking.BadConstant (a constant
# whose stored relevance no longer matches its forged type), and
# Type_errors.InductiveError (NotConstructor) (a constructor's stored type
# renamed so it no longer ends in its inductive type). All name the library.
# IndError-ok is the honest twin accepted with positivity off, NotCtor-ok the
# honest twin whose constructor still ends in its inductive type. The honest
# entry B.x -> A.x of each family is the one count.ml lists.
want IndError-ok 0 "$(ekn W2 B1 - nested B B.x A.x)"
want IndError 0 "$(ekn W2 B1 - nested B B.x A.x)"
expect IndError "Error: a constructor has a non-strictly-positive occurrence of the inductive type, in library \"$lib\"."
want BadConst 0 "$(ekn W2 B1 - nested B B.x A.x)"
expect BadConst "Error: \"$(full cc)\" incorrect const_relevance, in library \"$lib\"."
want NotCtor-ok 0 "$(ekn W2 B1 - nested B B.x A.x)"
want NotCtor 0 "$(ekn W2 B1 - nested B B.x A.x)"
expect NotCtor "Error: the type of the constructor \"c\" does not end in its inductive type, in library \"$lib\"."

# {1 Compiling, forging, counting}

# compile_files (misc/rocqchk_forge_common.bash) runs $coqc per file; coqc_flags
# starts -noinit (rules also -allow-rewrite-rules).
# shellcheck disable=SC2206
compile_cmd=($coqc)
coqc_flags=(-noinit)

# counted <id> <file.vo>...: count.ml -entries on the files must list the
# case's entry line (want_entry), count as many entries the walk refuses
# as want_refused says, and count no entry it cannot judge. A failure is
# the case's setup failure.
counted() {
  local id=$1 log="$d/count/$1.log" n
  shift
  if ! ocaml "$src/count.ml" -entries "$@" > "$log" 2>&1; then
    sed "s/^/  count $id: /" "$log"
    fail_setup "$id" "count.ml -entries $* failed"
    return 1
  fi
  grep -E '^(entry|resolver|refused|unknown) ' "$log" | sed "s/^/  count $id: /"
  if ! grep -Fxq -- "${want_entry[$id]}" "$log"; then
    fail_setup "$id" "count.ml lists no line: ${want_entry[$id]}"
    return 1
  fi
  n=$(sed -n 's/^count refused //p' "$log")
  if [ "$n" != "${want_refused[$id]}" ]; then
    fail_setup "$id" "count.ml counts '$n' entries the walk refuses, not ${want_refused[$id]}"
    return 1
  fi
  n=$(sed -n 's/^count unknown //p' "$log")
  if [ "$n" != 0 ]; then
    fail_setup "$id" "count.ml counts '$n' entries it cannot judge, not 0"
    return 1
  fi
}

# honest <id> <fam> [<libraries>]: the case is the family's honest
# library (and the others named, in order); count it and run it.
honest_vo=()
honest() {
  local id=$1 fam=$2 libs=${3:-RE.Lib} l
  if [ -z "${fam_ok[$fam]-}" ]; then
    fail_setup "$id" "the sources of $fam do not compile"
  else
    local vos=()
    for l in $libs; do vos+=("$d/$fam/good/${l#RE.}.vo"); done
    honest_vo+=("${vos[@]}")
    counted "$id" "${vos[@]}"
  fi
  run "$id" "$d/$fam/good" "$libs"
}

# honest_or_compile_refused <id> <fam>: an honest library of the head's
# Subtyping.check_subtypes change to what rocq compile accepts. At the
# head the family's sources compile and the row is an honest library,
# counted and run (honest), and accepted. At the base (P) the sources do not
# compile: that is the row's outcome, compile-refused, not a setup failure,
# so each mode's run is recorded as compile-refused, with the compiler's
# first error line, and the AT-P line matches the table's compile-refused
# column. The compile is the family's, with the whole prelude (the caller
# sets coqc_flags to compile these families with it); its failure at P
# leaves fam_ok[<fam>] empty.
honest_or_compile_refused() {
  local id=$1 fam=$2 mode err
  if [ -n "${fam_ok[$fam]-}" ]; then
    honest "$id" "$fam"
  else
    err=$(grep -m1 -E 'Error:|Anomaly' "$d/$fam/good/compile.log" 2>/dev/null \
          | sed 's/^[[:space:]]*//' | cut -c1-300)
    for mode in ${modes[$id]//+/ }; do
      grader_reading=compile-refused grader_row=- grader_first_fatal=${err:--}
      record_obs "$id $mode"
      echo "CASE $id $mode j1 observed=compile-refused exit=- verdict=absent first-fatal=${err:--} last-fatal=-"
    done
  fi
}

# forge_steps <id> <fam> -- <forge.ml command and arguments> [-- ...]: run a
# sequence of forge.ml commands, the first on the family's honest Lib.vo and
# each next on the previous one's output; copy the last one's output to the
# case's Lib.vo, count it, keep it as the case's fixture with the family's
# sources, and run it. [forged], [forged_leaf] and [forged_recarg] use it.
forge_steps() {
  local id=$1 fam=$2 out=$d/$2/$1
  shift 2
  if [ -z "${fam_ok[$fam]-}" ]; then
    fail_setup "$id" "the sources of $fam do not compile"
  else
    mkdir -p "$out"
    : > "$d/forge/$id.log"
    # Run each forge.ml command, its arguments delimited by "--", on the
    # output of the one before.
    local -a cur=()
    local a from=$d/$fam/good/Lib.vo ok=1 k=0 step
    for a in "$@" --; do
      if [ "$a" = -- ]; then
        [ ${#cur[@]} = 0 ] && continue
        step=$d/forge/$id.step$k.vo
        if ! ocaml "$src/forge.ml" "${cur[0]}" "$from" "$step" "${cur[@]:1}" >> "$d/forge/$id.log" 2>&1; then
          sed "s/^/  forge $id: /" "$d/forge/$id.log"
          fail_setup "$id" "forge.ml ${cur[*]} failed"
          ok=0; break
        fi
        from=$step; cur=(); k=$((k + 1))
      else
        cur+=("$a")
      fi
    done
    if [ "$ok" = 1 ]; then
      cp "$from" "$out/Lib.vo"
      grep '^forging' "$d/forge/$id.log" | sed "s/^/  forge $id: /"
      if counted "$id" "$out/Lib.vo" && ! keep_fixture "$id" "$out/Lib.vo" "$d/$fam/good"/*.v; then
        fail_setup "$id" "keep_fixture failed"
      fi
    fi
  fi
  run "$id" "$out" RE.Lib
}

# forged <id> <fam> <forge.ml command> <argument>...: one forge.ml command on
# the family's honest Lib.vo, its result the case's Lib.vo.
forged() {
  local id=$1 fam=$2
  shift 2
  forge_steps "$id" "$fam" -- "$@"
}

# forged_leaf <id> <fam> <decl> <where> <label> <name> [<forge.ml command>
# <argument>...]: an optional forge.ml command, then forge.ml leaf <decl>
# <where> const <label> 1 <name> <name>, which gives the first constant leaf
# labelled <label> in <where> of <decl> the name <name>.
forged_leaf() {
  local id=$1 fam=$2 decl=$3 where=$4 label=$5 name=$6
  shift 6
  forge_steps "$id" "$fam" -- "$@" -- leaf "$decl" "$where" const "$label" 1 "$name" "$name"
}

# forged_recarg <id> <fam> <decl> <user> <canonical> <forge.ml command>
# <argument>...: a forge.ml command, then forge.ml recarg <decl> <user>
# <canonical>, which gives each self-reference to <user> in the stored
# recursive-argument tree of <decl> the canonical part <canonical>.
forged_recarg() {
  local id=$1 fam=$2 decl=$3 user=$4 canonical=$5
  shift 5
  forge_steps "$id" "$fam" -- "$@" -- recarg "$decl" "$user" "$canonical"
}

# {1 Running}

# run <id> <dir> <libraries>: rocqchk on the libraries of <dir>, bound to
# RE, in each of the case's modes, each run bounded at 120 s, then read,
# printed (record_run) and kept (record_obs).
run() {
  local id=$1 dir=$2 libs=$3 mode j jargs log rc
  if [ -n "${setup_failed[$id]-}" ]; then
    echo "CASE $id - observed=not-run setup failed: ${setup_failed[$id]}"
    return
  fi
  for mode in ${modes[$id]//+/ }; do
    j=j1
    if [ "$mode" = grader-j2 ]; then j=j2; fi
    jargs_of "$j"
    # $libs is one library or several, separated by spaces.
    # shellcheck disable=SC2086
    mode_args_libs "${mode%-j2}" "$dir" RE $libs
    log="$d/log/$id.$mode.log"
    rc=0
    timeout --foreground 120 "$BIN"rocqchk "${jargs[@]}" "${mode_argv[@]}" > "$log" 2>&1 || rc=$?
    if [ "$rc" = 124 ]; then echo "  $id $mode: rocqchk did not end within 120 s"; fi
    record_run CASE "$id" "$mode" "$j" "$log" "$rc" -
    record_obs "$id $mode"
  done
}

# {1 The cases}

family b1alias RE Lib.v
honest B1-alias b1alias
family b1include RE Lib.v
honest B1-include b1include
forged B1-self b1include add-kn mod:B B.own B.own
family b1fapp RE Lib.v
honest B1-functor-app b1fapp
family b1with RE Lib.v
honest B1-with b1with
family b1ind RE Lib.v
honest B1-ind b1ind

family alias RE Lib.v
forged B2-const alias set-kn mod:B B.x A.y
forged B2-ind alias set-kn mod:B B.I A.J
for c in B4-const:N.x:A.x B4-ind:N.I:A.I B5-const:N.x:Z.x B5-ind:N.I:Z.I \
         B5-const-later:N.x:L.x B5-ind-later:N.I:L.I; do
  IFS=: read -r id k t <<< "$c"
  forged "$id" alias add-kn mod:N "$k" "$t"
done
forged B4-ind-leaf alias leaf M:B/K lc1 const T 2 Z.T Z.T
forged_recarg B4-ind-alias alias M:N/I N.I A.I add-kn mod:N N.I A.I
family b4omega RE Lib.v
forged B4-ind-omega b4omega omega M:B/P params

family b3 RE Lib.v
forged B3-axiom b3 add-kn mod:N N.ax A.ax
forged B3-opaque b3 add-kn mod:N N.op A.op

family nested RE Lib.v
honest B6-ok nested
forged B6-label nested add-kn mod:A A.X.d A.X.c
forged B6-target-later nested add-kn mod:A A.X.d A.Y.d

family hidden RE Lib.v
forged B7-functor hidden add-kn mod:A A.F.x A.Z.y
forged B7-modtype hidden add-kn mod:A A.T.x A.W.x
forged B7m-functor-path hidden add-mp mod:A A.F A.G

family h3b RE Lib.v
honest H3b h3b
forged H3b-label h3b set-kn "mod:T'" "T'.F.x" bool
forged H3b-none h3b set-kn "mod:T'" "T'.F.x" Z.x

family undeclared RE Lib.v
forged B8-label undeclared add-kn mod:A A.v B.v
forged B8-constructor undeclared add-kn root a1 B.a1
forged B8-packet undeclared add-kn root I2 B.I2
forged B8-outside undeclared add-kn mod:A B.x Z.x
forged B8-outside-owner undeclared add-kn mod:A Z.x A.x
forged B8-mp undeclared add-mp root Nope B
forged B8-mp-prefix undeclared add-mp mod:A . C
forged B8-mp-outside undeclared add-mp mod:A C.A A
forged B8-mp-outside-owner undeclared add-mp mod:A Z A
forged B8-hash undeclared add-kn mod:A A.x Z.x 1

family h2 RE Lib.v
honest H2 h2
forged H2-label h2 set-kn mod:M.E M.E.extra B.t
forged H2-none h2 set-kn mod:M.E M.E.extra Z.extra

family h1 RE Lib.v
honest H1 h1
forged H1-label h1 set-mp mod:N2 N2.U N.F
forged H1-none h1 set-mp mod:N2 N2.U Z.U

family h4 RE Lib.v
honest H4 h4
forged H4-none h4 set-mp root M.E.K Z
forged H4-root-none h4 set-mp root M.E.K /RE.Nope
forged H4-root-self h4 set-mp root M.E.K .
forged H4-leaf h4 leaf d4 body const q 1 M.E.K.q Q.q

family h7 RE Lib.v
honest H7 h7
forged H7-none h7 set-mp root M.E.K Z
forged H7-key-root h7 add-mp root /Corelib.Init.Peano A
forged H7-leaf h7 leaf l7 opaque const lt 1 M.E.K.lt /Corelib.Init.Peano.lt

family reasonleaf RE Lib.v
forged B7-reason-leaf reasonleaf leaf l7 opaque const x 1 TG.F.x BX.x
forged B8-reason-leaf reasonleaf leaf l8 opaque const extra 1 M2.E.extra B.extra
forged B8m-reason-leaf reasonleaf leaf l8m opaque const yy 1 N2.F.y N.F.y
family reasonsub RE Lib.v
forged B8-reason-subtypes reasonsub apply R M.E
forged B5m-apply reasonsub apply R Nope

coqc_flags=(-noinit -allow-rewrite-rules)
family rules RE Lib.v
coqc_flags=(-noinit)
honest B8r-include rules
forged B8r-forged rules set-kn mod:B B.r Z.r
forged B8r-rules rules set-kn mod:B B.r D.r

family malias RE Lib.v
honest B9-ok malias
forged B9-forged malias set-mp mod:K K V2
forged B9-abstract malias add-mp mod:KS KS V3
forged B5m-alias malias alias K W
family strengthen RE Lib.v Client.v
honest B9-strengthen strengthen "RE.Lib RE.Client"

family identity RE Lib.v
honest B9i-identity identity
forged B9i-root identity add-mp mod:V V V
family b9modtype RE Lib.v
forged B9-modtype b9modtype add-mp root Outer2 Nowhere
forged B9-modtype-declared b9modtype add-mp root Outer2 Outer3

family inlineterm RE Lib.v
honest B10-inline-term inlineterm
family inlinenone RE Lib.v
honest B11-inline-none inlinenone

family algsealed RE Lib.v
honest B12-sealed algsealed
family algunsealed RE Lib.v
honest B12-unsealed algunsealed
forged B12-forged algunsealed set-kn mod:R R.x A2.x

family br RE Lib.v
honest BR-empty br
forged BR-root br root mod:A .

family bkroot RE Lib.v
honest BK-root-twin bkroot
forged BK-root bkroot add-kn root zz A.zz
family bknested RE Lib.v
honest BK-nested-twin bknested
forged BK-nested bknested add-kn mod:O.B O.B.zz A.zz
family bkmodtype RE Lib.v
honest BK-modtype-twin bkmodtype
forged BK-modtype bkmodtype add-kn mod:T T.zz A.zz
family bkfunctor RE Lib.v
honest BK-functor-twin bkfunctor
forged BK-functor bkfunctor add-kn mod:F F.zz A.zz
family bkparam RE Lib.v
honest BK-param-twin bkparam
forged BK-param bkparam add-kn param:F ^F:zz A.zz
forged BP-param bkparam add-kn param:F ^F:y A.y
family bkimpl RE Lib.v
honest BK-impl-twin bkimpl
forged BK-impl bkimpl add-kn impl:M M.zz A.zz
forged B11-inline-outside bkimpl add-inline impl:M A.x
forged B11-inline-above bkimpl add-inline impl:M zz

family subfunctor RE Lib.v
honest A2-twin subfunctor
forged_leaf A2-ctl subfunctor M:N2/F:F/z body x N2.F.H.x
forged_leaf A2-kn subfunctor M:N2/F:F/z body x N2.F.H.x add-kn mod:N N.F.H.x N2.F.G.x
forged_leaf A2-mp subfunctor M:N2/F:F/z body x N2.F.H.x add-mp mod:N N.F.H N2.F.G
forged_leaf A2-own-kn subfunctor M:N2/F:F/z body x N2.F.H.x add-kn mod:N.F N.F.H.x N.F.G.x
forged_leaf A2-own-mp subfunctor M:N2/F:F/z body x N2.F.H.x add-mp mod:N.F N.F.H N.F.G
family submodtype RE Lib.v
honest B-twin submodtype
forged_leaf B-ctl submodtype M:M/T:T/q type y M.T.N.y
forged_leaf B-kn submodtype M:M/T:T/q type y M.T.N.y add-kn impl:M M.T.N.y M.T.y
forged_leaf B-mp submodtype M:M/T:T/q type y M.T.N.y add-mp impl:M M.T.N M.T
forged_leaf B-own-kn submodtype M:M/T:T/q type y M.T.N.y add-kn mod:S:M/T M.T.N.y M.T.y
forged_leaf B-own-mp submodtype M:M/T:T/q type y M.T.N.y add-mp mod:S:M/T M.T.N M.T
family deepmodtype RE Lib.v
honest B-deep-twin deepmodtype
forged_leaf B-deep-kn deepmodtype M:M/T:T/T:U/q type y M.T.U.N.y add-kn mod:S:M/T M.T.U.N.y M.T.U.y
forged_leaf B-deep-mp deepmodtype M:M/T:T/T:U/q type y M.T.U.N.y add-mp mod:S:M/T M.T.U.N M.T.U
family aliasfunctor RE Lib.v
honest A-twin aliasfunctor
forged_leaf A-kn aliasfunctor M:N2/F:F/z body x Other.x add-kn mod:N N.F.G.x Other.x
forged_leaf A-mp aliasfunctor M:N2/F:F/z body x Other.x add-mp mod:N N.F.G Other
family withfunctor RE Lib.v
honest BS-with withfunctor
family aliasind RE Lib.v
honest BS-alias aliasind
family paramtype RE Lib.v
honest T1-twin paramtype
forged_leaf T1-kn paramtype P:F/T:U/q type y '^F:U.N.y' add-kn mod:A A.U.N.y A.U.y
forged_leaf T1-mp paramtype P:F/T:U/q type y '^F:U.N.y' add-mp mod:A A.U.N A.U

# Rows w3, w4 and w6: honest libraries the base's
# rocq compile refuses and the head compiles and accepts. w4 and w6 use
# nat and =, so all three compile with the whole prelude (no -noinit).
coqc_flags=()
family w3 RE Lib.v
honest_or_compile_refused w3 w3
family w4 RE Lib.v
honest_or_compile_refused w4 w4
family w6 RE Lib.v
honest_or_compile_refused w6 w6
coqc_flags=(-noinit)
# Rows w7 to w11: honest libraries that compile and are accepted at the head
# and at P. They use only Set and Parameter or Definition, so they compile
# with -noinit; each fixture's header describes its shape.
family w7 RE Lib.v
honest w7 w7
family w8 RE Lib.v
honest w8 w8
family w9 RE Lib.v
honest w9 w9
family w10 RE Lib.v
honest w10 w10
family w11 RE Lib.v
honest w11 w11

# Rows IndError and BadConst (and the honest twin IndError-ok). badpos is
# compiled with positivity checking off; setpos forces the stored flag back
# on. badrel holds an SProp inductive; the leaf forge gives the constant cc
# that SProp type, so its stored relevance no longer matches.
family badpos RE Lib.v
honest IndError-ok badpos
forged IndError badpos setpos bad
family badrel RE Lib.v
forged BadConst badrel leaf cc type ind relind 1 spind spind

# Row NotCtor (and the honest twin NotCtor-ok). notctor holds the inductive
# ind whose one constructor c ends in ind; the leaf forge renames ind in c's
# stored constructor type to the second inductive other, so the stored
# block's constructor no longer ends in its inductive type, and rocqchk
# refuses it with Type_errors.InductiveError (NotConstructor).
family notctor RE Lib.v
honest NotCtor-ok notctor
forged NotCtor notctor leaf ind user_lc1 ind ind 1 other other

# {1 The check: each case ran once in each mode and gave the table's outcome}

mismatches=0
results=0
# check <id> <mode>
check() {
  local id=$1 mode=$2 key="$1 $2" want=${at_r[$1]} why=() wrow p
  results=$((results + 1))
  if [ -n "${setup_failed[$id]-}" ]; then
    why+=("setup failed: ${setup_failed[$id]}")
  elif [ "${ran[$key]-0}" != 1 ]; then
    why+=("ran ${ran[$key]-0} times, not once")
  else
    [ "${obs_reading[$key]}" = "$want" ] || why+=("read $want expected, ${obs_reading[$key]} observed")
    if [ "$want" != refused ]; then wrow=G1
    elif [ "$mode" = grader-j2 ]; then wrow=G4
    else wrow=G3
    fi
    [ "${obs_row[$key]}" = "$wrow" ] || why+=("row $wrow expected, ${obs_row[$key]} observed")
    if [ "$want" = refused ]; then
      if [ -z "${expect_text[$id]-}" ]; then
        why+=("the case has no message to expect")
      else
        while IFS= read -r p; do
          [ -z "$p" ] || [[ ${obs_first[$key]} == *"$p"* ]] || why+=("the first fatal block lacks: $p")
        done <<< "${expect_text[$id]}"
      fi
    fi
  fi
  if [ ${#why[@]} = 0 ]; then
    echo "RESULT $id $mode ok"
  else
    mismatches=$((mismatches + 1))
    local IFS=';'
    echo "RESULT $id $mode MISMATCH: ${why[*]}"
  fi
}

# at_p_check <id> <mode>: the run against the table's "Today at P" column.
p_differ=0
at_p_check() {
  local id=$1 mode=$2 key="$1 $2" want=${at_p[$1]} ok=
  if [ "${ran[$key]-0}" = 1 ]; then
    case $want in
      accepted) [ "${obs_reading[$key]}" = accepted ] && ok=1 ;;
      refused) [ "${obs_reading[$key]}" = refused ] && ok=1 ;;
      anomaly) [ "${obs_reading[$key]}" = not-refused ] && [[ ${obs_first[$key]} == "Anomaly"* ]] && ok=1 ;;
      failure) [ "${obs_reading[$key]}" = not-refused ] && [[ ${obs_first[$key]} == "Failure: Unknown module"* ]] && ok=1 ;;
      mismatch) [ "${obs_reading[$key]}" = not-refused ] && [[ ${obs_first[$key]} == *"is incorrect." ]] && ok=1 ;;
      related) [ "${obs_reading[$key]}" = not-refused ] && [[ ${obs_first[$key]} == "Error related to"* ]] && ok=1 ;;
      relevance) [ "${obs_reading[$key]}" = not-refused ] && [[ ${obs_first[$key]} == *"incorrect const_relevance" ]] && ok=1 ;;
      compile-refused) [ "${obs_reading[$key]}" = compile-refused ] && ok=1 ;;
    esac
  fi
  if [ -n "$ok" ]; then
    echo "AT-P $id $mode ok ($want)"
  else
    p_differ=$((p_differ + 1))
    echo "AT-P $id $mode differs: $want at P, ${obs_reading[$key]-not run} observed (${obs_first[$key]-})"
  fi
}

echo "=== results (the table's At R column)"
for id in "${ids[@]}"; do
  for mode in ${modes[$id]//+/ }; do check "$id" "$mode"; done
done
echo "=== the table's Today at P column (for the record)"
for id in "${ids[@]}"; do
  for mode in ${modes[$id]//+/ }; do at_p_check "$id" "$mode"; done
done

# {1 The count of the honest libraries}

count_bad=0
echo "=== count.ml on the honest libraries"
if [ ${#honest_vo[@]} = 0 ] || ! ocaml "$src/count.ml" "${honest_vo[@]}" > "$d/count/honest.log" 2>&1; then
  echo "COUNT FAILED: count.ml ${honest_vo[*]}"
  cat "$d/count/honest.log" 2> /dev/null
  count_bad=1
else
  sed 's/^/  /' "$d/count/honest.log"
  for c in B1 B6 B9 B12 B7 B8 B8m; do
    n=$(sed -n "s/^count $c //p" "$d/count/honest.log")
    [ "${n:-0}" -ge 1 ] || { echo "COUNT MISMATCH: class $c counts '$n' on the honest libraries, not 1 or more"; count_bad=1; }
  done
  for c in refused unknown; do
    n=$(sed -n "s/^count $c //p" "$d/count/honest.log")
    [ "$n" = 0 ] || { echo "COUNT MISMATCH: $c counts '$n' on the honest libraries, not 0"; count_bad=1; }
  done
fi

echo "resolver_entries: ${#ids[@]} cases, $results results, $mismatches mismatches, ${#setup_failed[@]} setups failed, $p_differ runs differ from the Today at P column, count of the honest libraries $( [ $count_bad = 0 ] && echo ok || echo failed)"
if [ "$mismatches" != 0 ] || [ "${#setup_failed[@]}" != 0 ] || [ "$count_bad" != 0 ]; then
  exit 1
fi
