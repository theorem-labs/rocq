#!/usr/bin/env bash
# rocqchk must refuse a .vo file whose terms name a declaration by a name
# whose canonical part is not the one the environment gives.
# A constant, inductive or constructor leaf of a term carries a name with a
# user part, by which the checker's environment finds the declaration, and
# a canonical part, which the declaration stores; Typeops.check_constant
# and checked_mind_specif compare the two (Type error: IllFormedConstant,
# IllFormedInductive). Two paths kept a leaf from that comparison:
# HConstr.of_constr (kernel/hConstr.ml, eq_leaf) makes a leaf the earlier
# leaf of the same user part and universe instance in the same term, so a
# forged leaf after an honest one is typed as the honest one; and
# Mod_subst.subst_mps_list keys its caches on the user part, so a forged
# leaf under a module substitution (Include, a functor application) becomes
# the honest leaf's image. A leaf whose user part the environment does not
# hold, or whose index is past its block, ended in an anomaly.
#
# Each forged case is a library compiled by rocq compile, its honest twin,
# with one leaf forged by misc/rocqchk-name-parts/forge.ml (on
# misc/rocqchk_forge_lib.ml), which prints the leaf's name before and
# after; the script checks that name against the case's. The honest twin
# must be accepted. The rows:
#   A1  honest leaves of each kind, each twice in one term (the places
#       family: t's type, oi's and oc's proofs, pp's body): accepted.
#   A2  a leaf with another declared name's canonical part and no earlier
#       leaf of its user part and instance in its term: the first f
#       (canonical part g), in each of the eight places of R1: type (t's
#       declared type), body (b's transparent body), opaque (o's proof), ind
#       (the type of the constructor mkI of the inductive IP, in mind_user_lc
#       and mind_nf_lc both), modtype (the field t of the module type MT),
#       fbody (the field t of the body of the functor F), fparam (the field
#       t of the type of FP's parameter X), sealed (the field t of the
#       implementation of M : MT); and in the opaque proofs oi and oc, an Ind
#       and a Construct leaf of C with the canonical part D; these two cases
#       are A2-opaque-ind and A2-opaque-construct.
#   A3  the same leaf after an honest leaf of the same user part and
#       instance in the same term: the second f (C, c1), the same places
#       and ids.
#   A3i as A3 in oi3's proof, the honest pid at the instance Set and the
#       forged one (canonical part pid2) at v.
#   A3s as A3 in an opaque proof that a library gets from the library
#       NP.Src under a non-empty stored substitution. Only Src's table of
#       opaque proofs is forged, so the record of Src's library segment in
#       the library checked holds; rocqchk -norec of that library admits
#       NP.Src (and NP.Dep). A3s-include and A3s-functor: the second
#       NP.Dep.h of the proof oh of the functor Fn, given the canonical part
#       of NP.Dep.h2, a library that the substitution does not touch, so
#       that the leaf reaches the typing as it is stored (at the base the
#       cache of the substitution gave it the first h's image, and the
#       typing's sharing the first h's entry: accepted). NP.LibI gets the
#       proof as Inc.oh by Include NP.Src.Fn NP.Src.N (A3s-include, run
#       with -norec NP.LibI), and NP.Lib as Inst.oh by the functor
#       application Inst := NP.Src.Fn NP.Src.N (A3s-functor, -norec
#       NP.Lib): each stores the proof as Src's, under two substitutions.
#       A3s-touched-include and A3s-touched-functor: the second f of the
#       proof o of the module Sm and of the functor Fn given g's canonical
#       part. NP.Lib's Inc, Include NP.Src.Sm, stores Inc.o as a definition,
#       not as Src's proof, so no forged term is read there; the
#       substitution of Inst.o maps the module of the leaf, and rebuilds the
#       canonical part of every name it maps from the user part's label
#       (kernel/mod_subst.ml, subst_con0_flat), so the term typed for Inst.o
#       is honest: rocqchk -norec NP.Lib accepts both, at the base too. The
#       -src cases run the same files with NP.Src checked as well (-norec
#       NP.Src -norec NP.Lib in grader mode, and default mode, which checks
#       every library): NP.Src's own check of Sm.o and Fn.o refuses the
#       stored leaf as A3 does; the base accepts them.
#   A3f BET-1602's fixture (hconstr-C3m.v, the user command of
#       hconstr-forge.ml, the steps of forge-after-d.sh, copied into
#       misc/rocqchk-name-parts/ with their origin and sha256, which the
#       script checks): good, the honest file; before, the c number 2 of
#       A3m's proof given the user part d (before any d); after, the c
#       number 3 (after the d of d = d). Run as a grader runs rocqchk
#       (-o -bytecode-compiler yes -norec) and with no option but -j.
#   A4  the one f of t1's type, after t, whose type holds an honest f.
#   A5  a match's (cb, ca) or a projection's (pb, pa) inductive with
#       another canonical part (J, R2), and a projection's inductive with
#       another record's user part (R2, canonical part R kept, proving
#       False: A5-proj-other-record-before in pb, -after in pa): before
#       any other match or projection of its inductive in its term, and
#       after one.
#   A7  a leaf whose user part the environment does not hold (nosuch,
#       NoInd, which a donor library compiled at the same path declares), in
#       an opaque proof and (A7-transparent) in a transparent body;
#       (A7-alias-canonical) a transparent whole-body alias ta := f whose f
#       leaf keeps its known user part and gets a canonical part the
#       environment does not hold (nosuch), which check_bytecode_names
#       (Vmbytegen.alias_target) reads first; a
#       projection of an inductive that is no record (NR) and with another
#       number of parameters; inductive index n-1 (honest), n, n+1 and -1 in
#       the block of n = 2 (E1, E2); constructor k (honest), k+1 and 0 of
#       k = 2; projection field m-1 (honest), m and -1 of m = 2; a forged
#       longer PrimRecord projections array (A7-proj-array in tp's body,
#       A7-proj-array-record in up's opaque proof) and one relabelled at its
#       own length (A7-proj-relabel); a stored hash plus 1 in
#       the user part and in the canonical part.
#   A8  rocqchk -compare: the challenge f x := x, g x := S x,
#       t : forall x, f x = g x; the answer proves forall x, f x = f x,
#       and the second f of t's stored type gets g's canonical part. The
#       sources are the a8 answer and challenge fixtures. Refused, no verdict
#       file.
#   A9  A3's leaf in the opaque proof of a lemma that two sections discharge
#       (it uses a variable of each), where misc/rocqchk_section_lets.sh's
#       chain k0, k2 makes rocqchk try the check with bindings
#       (checker/checkDischarged.ml), with ROCQCHK_DISCHARGED_TRACE=1. The
#       forged leaf is one of the global constant gf, given gg's canonical
#       part: gf is no key, so only the leaf gate reads it (a forged leaf of
#       the section constant c, a key, makes the base fall back before the
#       leaf gate). A9-gate, C3m's shape and gf m = gf m: the second gf of
#       A3m's proof, after the first, so the leaf gate falls back to the
#       stock check (trace "... (the leaf gate)", gate below). A9-chain:
#       the only gf of L's proof, so the body passes the leaf gate and the
#       chain gate, and the check with the bindings, which does not accept
#       it, falls back to the stock check (trace without "(the leaf gate)",
#       stock below). Each twin's trace must say that the check with the
#       bindings accepted it (rewritten), which shows its body passes both
#       gates.
#   A6  a name that another stored part holds (every stored
#       part that holds a name), forged by forge.ml recarg, rules or
#       register, or leaf for a projection's own name. The
#       recursive-argument tree (mind_recargs) of an inductive, which the
#       base's checker/checkInductive.ml compares with the tree it
#       rebuilds by user part only (eq_recarg_type), and which the guard
#       reads by canonical part (kernel/inductive.ml, match_inductive):
#       the label of the nested Lst in W's tree with the
#       canonical part Lst2 (A6-recarg-other); T's own label with the
#       canonical part T2, the library alone (A6-recarg-own) and with an
#       honest client whose fixpoint over T the guard checks against the
#       stored tree (A6-recarg-client); honest, include.v's shape
#       (A6-recarg-include) and its recursive variant with a fixpoint over
#       the included type (A6-recarg-include-fix); the RecArgPrim label of
#       AT := anode : array AT -> AT with the canonical part make
#       (A6-recprim). A Proj node's own name: r1 with the canonical part r2
#       (A6-proj-name), and r2 in both parts (A6-proj-label). A stored
#       Register_ind: of the library's own B, with the canonical part of
#       N.B, which has the label B too (A6-register-own), and of an earlier
#       library's B, with that of its N.B (A6-register-other); both
#       libraries compiled with -noinit. A rewrite rule (the library
#       compiled with -allow-rewrite-rules): the symbol add of the first
#       rule with the canonical part add2 (A6-rules-symbol), the inductive
#       of its pattern head uz with the canonical part U2 (A6-rules-head),
#       and the add of the second rule's right-hand side with the
#       canonical part add2 (A6-rules-rhs). Stored terms of an inductive
#       block (mind_nf_lc, mind_user_lc, mind_arity_ctxt, mind_user_arity,
#       mind_params_ctxt, PrimRecord tys: A6-block-*) with one leaf's user
#       part forged to A.g (canonical part g), and A6-block-boom, the
#       end-to-end exploit proving boom : False from T's forged mind_nf_lc.
#
# Each case runs in grader mode (mode_args) with j1 (-j 1) and j2 (-j 2
# -worker-budget 20); the A3 cases (A3-*, A3f-*) and the A9 cases in default
# mode too. A run is read by refused_as_grader
# (misc/rocqchk_forge_common.bash), and through nothing else. With j2, where
# the forged leaf is in an opaque proof, a worker checks it, so the refusal
# must be a worker's: G4, its block "... while checking the opaque proof of
# <c>." and then the main process's "Worker process <pid> exited with code
# <n>" block. Where it is elsewhere (a declared type, a transparent body,
# an inductive, a module type, a functor body, a parameter's type, a sealed
# implementation's field), the main process refuses it and the run reads by
# G3, as every j1 refusal does. The table's row column is the row a j2 run
# reads by. Each forged case's first fatal block must hold, as fixed
# substrings, the message this file gives for the head,
# with the library and both name parts quoted as CheckNames.quote quotes
# them. The base (P) prints no names in these messages, so there the script
# reports those cases as mismatches and exits 1.
#
# The fixed-log cases (G*) read hand-written logs, one or more per row of
# refused_as_grader's table, so that each rule of the reading is exercised.
#
# For every run the script prints one line
#   CASE <id> <mode> <j1|j2> observed=<accepted|refused|not-refused> exit=<n>
#     verdict=<present|absent> first-fatal=<text> last-fatal=<text> trace=<path|->
# (TWIN for an honest twin), where a fatal block's text is its lines
# without the "Fatal Error: " prefix, joined by a space (- when the run has
# none), and trace is A9's path for the case's constant. It ends with one
# RESULT line per case, mode and worker mode, which checks that the case
# ran once and gave the table's outcome (row, message and trace included),
# and exits 1 when one did not, when a twin was not accepted, or when a
# case's setup (compile or forge) failed. With ROCQCHK_FIXTURES_OUT set,
# each forged .vo is copied, with the honest sources it was made from, to
# $ROCQCHK_FIXTURES_OUT/<case>/ (keep_fixture); A3s's with the .vo of NP.Dep,
# NP.Lib and NP.LibI, which it is checked with, and A8's with the config
# and, in challenge/, the challenge.

. misc/rocqchk_forge_common.bash
. misc/rocqchk_names/lib.sh --release-capture-only

src=misc/rocqchk-name-parts
d=$(mktemp -d)
trap rocqchk_capture_cleanup EXIT
mkdir -p "$d/log" "$d/forge"

# The case table: id, the reading at the head ("At R": accepted, refused or
# not-refused), the row (a forged or honest case's j2 row; j1 reads by G1 or
# G3), and the modes (grader, grader+default, or fixed:<j1|j2> for a
# fixed-log case).
case_table='
# id                    At R         row   modes
G1                      accepted     G1    fixed:j1
G1-verdict              accepted     G1    fixed:j1
G2                      not-refused  G2    fixed:j1
G2-empty                not-refused  G2    fixed:j2
G3                      refused      G3    fixed:j1
G3-error                refused      G3    fixed:j1
G3-j2                   refused      G3    fixed:j2
G4                      refused      G4    fixed:j2
G4-anomaly-first        refused      G4    fixed:j2
G4b                     refused      G4b   fixed:j2
G4b-stray               refused      G4b   fixed:j2
G5-anomaly              not-refused  G5    fixed:j1
G5-user                 not-refused  G5    fixed:j1
G5-corrupted            not-refused  G5    fixed:j1
G5-failure              not-refused  G5    fixed:j1
G5-related              not-refused  G5    fixed:j1
G5-error-nospace        not-refused  G5    fixed:j1
G5-type-nospace         not-refused  G5    fixed:j1
G5-name                 not-refused  G5    fixed:j1
G5-last                 not-refused  G5    fixed:j1
G5-worker               not-refused  G5    fixed:j2
G5-worker-killed        not-refused  G5    fixed:j2
G5b-absent              not-refused  G5b   fixed:j1
G5b-binary              not-refused  G5b   fixed:j1
G5b-exit0               not-refused  G5b   fixed:j1
G6                      not-refused  G6    fixed:j1
G6-progress             not-refused  G6    fixed:j2
A1-const                accepted     G1    grader
A1-ind                  accepted     G1    grader
A1-construct            accepted     G1    grader
A1-proj                 accepted     G1    grader
A2-type                 refused      G3    grader
A2-body                 refused      G3    grader
A2-opaque               refused      G4    grader
A2-ind                  refused      G3    grader
A2-modtype              refused      G3    grader
A2-fbody                refused      G3    grader
A2-fparam               refused      G3    grader
A2-sealed               refused      G3    grader
A2-opaque-ind           refused      G4    grader
A2-opaque-construct     refused      G4    grader
A3-type                 refused      G3    grader+default
A3-body                 refused      G3    grader+default
A3-opaque               refused      G4    grader+default
A3-ind                  refused      G3    grader+default
A3-modtype              refused      G3    grader+default
A3-fbody                refused      G3    grader+default
A3-fparam               refused      G3    grader+default
A3-sealed               refused      G3    grader+default
A3-opaque-ind           refused      G4    grader+default
A3-opaque-construct     refused      G4    grader+default
A3i-opaque              refused      G4    grader
A3s-include             refused      G4    grader
A3s-functor             refused      G4    grader
A3s-touched-include     accepted     G1    grader
A3s-touched-functor     accepted     G1    grader
A3s-touched-include-src refused      G4    grader+default
A3s-touched-functor-src refused      G4    grader+default
A3f-good                accepted     G1    grader+default
A3f-before              refused      G4    grader+default
A3f-after               refused      G4    grader+default
A4-otherdecl            refused      G3    grader
A5-case-before               refused      G3    grader
A5-case-after                refused      G3    grader
A5-proj-before               refused      G3    grader
A5-proj-after                refused      G3    grader
A5-proj-other-record-before  refused      G3    grader
A5-proj-other-record-after   refused      G3    grader
A6-recarg-other              refused      G3    grader
A6-recarg-own           refused      G3    grader
A6-recarg-client        refused      G3    grader
A6-recarg-include       accepted     G1    grader
A6-recarg-include-fix   accepted     G1    grader
A6-recprim              refused      G3    grader
A6-proj-name            refused      G3    grader
A6-proj-label           refused      G3    grader
A6-register-own         refused      G3    grader
A6-register-other       refused      G3    grader
A6-rules-symbol         refused      G3    grader
A6-rules-head           refused      G3    grader
A6-rules-rhs            refused      G3    grader
A6-block-nf-lc          refused      G3    grader
A6-block-user-lc        refused      G3    grader
A6-block-arity-ctxt     refused      G3    grader
A6-block-user-arity     refused      G3    grader
A6-block-params         refused      G3    grader
A6-block-record-tys     refused      G3    grader
A6-block-boom           refused      G3    grader
A7-const                refused      G4    grader
A7-ind                  refused      G4    grader
A7-construct            refused      G4    grader
A7-case                 refused      G4    grader
A7-transparent          refused      G3    grader
A7-alias-canonical      refused      G3    grader
A7-proj-norecord        refused      G4    grader
A7-proj-npars           refused      G4    grader
A7-ind-last             accepted     G1    grader
A7-ind-n                refused      G4    grader
A7-ind-n1               refused      G4    grader
A7-ind-neg              refused      G4    grader
A7-cons-k               accepted     G1    grader
A7-cons-k1              refused      G4    grader
A7-cons-0               refused      G4    grader
A7-proj-m1              accepted     G1    grader
A7-proj-m               refused      G4    grader
A7-proj-neg             refused      G4    grader
A7-proj-array           refused      G3    grader
A7-proj-array-record    refused      G3    grader
A7-proj-relabel         refused      G3    grader
A7-hash-user            refused      G4    grader
A7-hash-can             refused      G4    grader
A8-compare              refused      G3    grader
A9-gate                 refused      G4    grader+default
A9-chain                refused      G4    grader+default
'

declare -A at_r row modes expect_text expect_first expect_forged expect_trace
declare -A setup_failed forged_bad ran obs_reading obs_row obs_first obs_trace twin_seen
ids=()
twin_failures=()
while read -r id a r m; do
  { [ -z "$id" ] || [ "${id:0:1}" = "#" ]; } && continue
  if [ -n "${at_r[$id]-}" ]; then
    echo "FAILURE: the case table lists $id twice"
    exit 1
  fi
  ids+=("$id")
  at_r[$id]=$a row[$id]=$r modes[$id]=$m
done <<< "$case_table"

# unknown <user> <canonical> <library> and noitem <user> <canonical> <item>
# <i> <library>: the messages of an unknown name and of an index or a field
# out of range at the head, from the quoted user part
# on (the kind before it is not fixed there).
unknown() {
  printf '"%s" (canonical part "%s") is not in the environment, in library "%s".' "$@"
}
noitem() {
  printf '"%s" (canonical part "%s") has no %s %s, in library "%s".' "$@"
}

# The names each forgery must print after "-> ", and the messages.
lib=NP.Lib
for p in type body opaque ind; do
  for r in A2 A3; do
    expect_forged[$r-$p]="user=\"$lib.f\" canonical=\"$lib.g\""
    expect "$r-$p" "$(ill Constant $lib.f $lib.g $lib.f $lib)"
  done
done
for p in modtype:MT fbody:F fparam:X sealed:M; do
  for r in A2 A3; do
    m=$lib.${p#*:}
    expect_forged[$r-${p%%:*}]="user=\"$m.f\" canonical=\"$m.g\""
    expect "$r-${p%%:*}" "$(ill Constant "$m.f" "$m.g" "$m.f" $lib)"
  done
done
for r in A2 A3; do
  for k in ind construct; do
    expect_forged[$r-opaque-$k]="user=\"$lib.C\" canonical=\"$lib.D\""
    expect "$r-opaque-$k" "$(ill Inductive $lib.C $lib.D $lib.C $lib)"
  done
done
expect_forged[A3i-opaque]="user=\"$lib.pid\" canonical=\"$lib.pid2\""
expect A3i-opaque "$(ill Constant $lib.pid $lib.pid2 $lib.pid $lib)"
expect_forged[A4-otherdecl]="user=\"$lib.f\" canonical=\"$lib.g\""
expect A4-otherdecl "$(ill Constant $lib.f $lib.g $lib.f $lib)"
# A3s: the forged leaf is Src's. Where the substitution does not touch it,
# the message names it as stored, in the library checked (NP.LibI for
# A3s-include, NP.Lib for A3s-functor); NP.Src's own check names the
# touched one as stored, in NP.Src.
for v in include:NP.LibI functor:$lib; do
  expect_forged[A3s-${v%%:*}]='user="NP.Dep.h" canonical="NP.Dep.h2"'
  expect "A3s-${v%%:*}" "$(ill Constant NP.Dep.h NP.Dep.h2 NP.Dep.h "${v#*:}")"
done
# The -src cases run the files that A3s-touched-<v> forges.
for v in include:Sm functor:Fn; do
  m=NP.Src.${v#*:}
  expect_forged[A3s-touched-${v%:*}]="user=\"$m.f\" canonical=\"$m.g\""
  expect "A3s-touched-${v%:*}-src" "$(ill Constant "$m.f" "$m.g" "$m.f" NP.Src)"
done
for v in before after; do
  expect "A3f-$v" "$(ill Constant T.C3m.d T.C3m.c T.C3m.d T.C3m)"
done
for v in before after; do
  expect_forged[A5-case-$v]="user=\"$lib.I\" canonical=\"$lib.J\""
  expect "A5-case-$v" "$(ill Inductive $lib.I $lib.J $lib.I $lib)"
  expect_forged[A5-proj-$v]="user=\"$lib.R\" canonical=\"$lib.R2\""
  expect "A5-proj-$v" "$(ill Inductive $lib.R $lib.R2 $lib.R $lib)"
  expect_forged[A5-proj-other-record-$v]="user=\"$lib.R2\" canonical=\"$lib.R\""
  expect "A5-proj-other-record-$v" "$(ill Inductive $lib.R2 $lib.R $lib.R2 $lib)"
done
expect_forged[A7-const]="user=\"$lib.nosuch\" canonical=\"$lib.nosuch\""
expect A7-const "$(unknown $lib.nosuch $lib.nosuch $lib)"
expect_forged[A7-transparent]=${expect_forged[A7-const]}
expect A7-transparent "$(unknown $lib.nosuch $lib.nosuch $lib)"
expect_forged[A7-alias-canonical]="user=\"$lib.f\" canonical=\"$lib.nosuch\""
expect A7-alias-canonical "$(ill Constant $lib.f $lib.nosuch $lib.f $lib)"
for k in ind construct case; do
  expect_forged[A7-$k]="user=\"$lib.NoInd\" canonical=\"$lib.NoInd\""
  expect "A7-$k" "$(unknown $lib.NoInd $lib.NoInd $lib)"
done
expect_forged[A7-proj-norecord]="user=\"$lib.NR\" canonical=\"$lib.NR\""
expect A7-proj-norecord "\"$lib.NR\" (canonical part \"$lib.NR\")" "in library \"$lib\"."
expect_forged[A7-proj-npars]="user=\"$lib.p2\" canonical=\"$lib.p2\" npars=1"
expect A7-proj-npars "\"$lib.P\" (canonical part \"$lib.P\")" "in library \"$lib\"."
for v in last:1 n:2 n1:3 neg:-1; do
  expect_forged[A7-ind-${v%:*}]="user=\"$lib.E1\" canonical=\"$lib.E1\" index=${v#*:}"
done
for v in n:2 n1:3 neg:-1; do
  expect "A7-ind-${v%:*}" "$(noitem $lib.E1 $lib.E1 packet "${v#*:}" $lib)"
done
for v in k:2 k1:3 0:0; do
  expect_forged[A7-cons-${v%:*}]="user=\"$lib.C\" canonical=\"$lib.C\" constructor=${v#*:}"
done
for v in k1:3 0:0; do
  expect "A7-cons-${v%:*}" "$(noitem $lib.C $lib.C constructor "${v#*:}" $lib)"
done
for v in m1:1 m:2 neg:-1; do
  expect_forged[A7-proj-${v%:*}]="user=\"$lib.p2\" canonical=\"$lib.p2\" arg=${v#*:}"
done
for v in m:2 neg:-1; do
  expect "A7-proj-${v%:*}" "$(noitem $lib.P $lib.P field "${v#*:}" $lib)"
done
expect_forged[A7-proj-array]="user=\"$lib.p2\" canonical=\"$lib.p2\" arg=2 projections=3"
expect A7-proj-array "$(noitem $lib.P $lib.P field 2 $lib)"
expect_forged[A7-proj-array-record]="user=\"$lib.p2\" canonical=\"$lib.p2\" arg=2 projections=3"
expect A7-proj-array-record "Error: \"$lib.P\": field mind_record is incorrect, in library \"$lib\"."
expect_forged[A7-proj-relabel]='"pX"'
expect A7-proj-relabel "Error: \"$lib.P\": field mind_record is incorrect, in library \"$lib\"."
for v in user can; do
  expect_forged[A7-hash-$v]="user=\"$lib.f\" canonical=\"$lib.f\" hashes="
  expect "A7-hash-$v" "\"$lib.f\"" "in library \"$lib\"."
done
expect_forged[A8-compare]='user="Top.Ch.f" canonical="Top.Ch.g"'
expect A8-compare "$(ill Constant Top.Ch.f Top.Ch.g Top.Ch.f Top.Ch)"
expect_forged[A9-gate]="user=\"$lib.gf\" canonical=\"$lib.gg\""
expect A9-gate "$(ill Constant $lib.gf $lib.gg $lib.gf $lib)"
expect_trace[A9-gate]=gate
expect_forged[A9-chain]=${expect_forged[A9-gate]}
expect A9-chain "$(ill Constant $lib.gf $lib.gg $lib.gf $lib)"
expect_trace[A9-chain]=stock
# proj_text <user> <canonical> <field> <label> <record> <library>: the
# message of a projection's name at the head, for a record whose canonical
# part is its user part; <field> as the Proj node stores it, from 0.
proj_text() {
  printf 'Error: the projection "%s" (canonical part "%s") in library "%s" is not field %s "%s" of "%s" (canonical part "%s").' \
    "$1" "$2" "$6" "$3" "$4" "$5" "$5"
}
expect_forged[A6-recarg-other]="user=\"$lib.Lst\" canonical=\"$lib.Lst2\""
expect A6-recarg-other "$(recarg_text $lib.W $lib.Lst $lib.Lst2 $lib.Lst $lib)"
for id in A6-recarg-own A6-recarg-client; do
  expect_forged[$id]="user=\"$lib.T\" canonical=\"$lib.T2\""
  expect "$id" "$(recarg_text $lib.T $lib.T $lib.T2 $lib.T $lib)"
done
pa=Corelib.Array.PrimArray
expect_forged[A6-recprim]="user=\"$pa.array\" canonical=\"$pa.make\""
expect A6-recprim "$(recarg_text $lib.AT $pa.array $pa.make $pa.array $lib)"
expect_forged[A6-proj-name]="user=\"$lib.r1\" canonical=\"$lib.r2\""
expect A6-proj-name "$(proj_text $lib.r1 $lib.r2 0 r1 $lib.R $lib)"
expect_forged[A6-proj-label]="user=\"$lib.r2\" canonical=\"$lib.r2\""
expect A6-proj-label "$(proj_text $lib.r2 $lib.r2 0 r1 $lib.R $lib)"
# The registration refusal, with Error: and the names and the library quoted.
expect_forged[A6-register-own]="user=\"$lib.B\" canonical=\"$lib.N.B\""
expect A6-register-own \
  "Error: \"$lib.B\" is registered as the primitive inductive type bool, but the registration gives it the canonical name \"$lib.N.B\", not \"$lib.B\"" \
  "in library \"$lib\""
# Safe_typing.check_register_ind's words, printed with Error:.
expect_forged[A6-register-other]='user="NP.Dep.B" canonical="NP.Dep.N.B"'
expect A6-register-other 'Error: the 1th constructor does not have the expected type'
for id in A6-rules-symbol A6-rules-rhs; do
  expect_forged[$id]="user=\"$lib.add\" canonical=\"$lib.add2\""
  expect "$id" "$(ill Constant $lib.add $lib.add2 $lib.add $lib)"
done
expect_forged[A6-rules-head]="user=\"$lib.U\" canonical=\"$lib.U2\""
expect A6-rules-head "$(ill Inductive $lib.U $lib.U2 $lib.U $lib)"
for id in A6-block-nf-lc A6-block-user-lc A6-block-arity-ctxt A6-block-user-arity \
          A6-block-params A6-block-record-tys A6-block-boom; do
  expect_forged[$id]="user=\"$lib.A.g\" canonical=\"$lib.g\""
  expect "$id" "$(ill Constant $lib.A.g $lib.g $lib.A.g $lib)"
done

# The first fatal block of these fixed-log cases must be this text.
expect_first[G3-error]='Error: the occurrence "T.Lib.f" (canonical part "T.Lib.g") is not in the environment, in library "T.Lib".'
expect_first[G4]='Type error: IllFormedConstant while checking the opaque proof of T.C3m.A3m.'
expect_first[G4b-stray]='Type error: IllFormedConstant while checking the opaque proof of T.Lib.a.'

# record <CASE|TWIN> <id> <mode> <j1|j2> <log> <exit> <verdict-file>
# [<trace constant>]: read the run, print its line, and keep a case's
# reading.
record() {
  local what=$1 id=$2 mode=$3 j=$4 log=$5 rc=$6 vf=$7 cst=${8-} key="$2 $3 $4"
  if [ "$mode" = fixed ]; then
    rocqchk_capture_record "$key" 'fixed-log policy assertion' "$rc" "$log" "$vf" "$PWD"
  else
    local kind='checker target assertion'
    if [ "$what" = TWIN ]; then kind=honest-twin; fi
    rocqchk_capture_record "$key" "$kind" "$rc" "$log" "$vf" "${capture_cwd:-$PWD}" "${capture_argv[@]}"
  fi
  last_trace=-
  if [ -n "$cst" ] && [ -f "$log" ]; then last_trace=$(trace_path "$log" "$cst"); fi
  record_run "$what" "$id" "$mode" "$j" "$log" "$rc" "$vf" " trace=$last_trace"
  if [ "$what" = CASE ]; then
    record_obs "$key"
    obs_trace[$key]=$last_trace
  fi
}
# {1 The fixed-log cases}

# fixed <id> <exit> <absent|present|empty> <log>: a hand-written log
# (printf %b), with a verdict file when the third argument says so, read in
# the case's worker mode.
fixed() {
  local id=$1 rc=$2 vf=- log="$d/fixed/$1.log"
  mkdir -p "$d/fixed"
  printf '%b' "$4" > "$log"
  case $3 in
    present) vf="$d/fixed/$id.json"; printf '{"theorems": []}\n' > "$vf" ;;
    empty) vf="$d/fixed/$id.json"; : > "$vf" ;;
  esac
  record CASE "$id" fixed "${modes[$id]#fixed:}" "$log" "$rc" "$vf"
}

W='             ' # a fatal block's continuation: 13 spaces
progress='Checking library: T.Lib\n  checking module: T.Lib\n  checking cst:T.Lib.t\n'
fixed G1 0 absent "${progress}Modules were successfully checked\n"
fixed G1-verdict 0 present "${progress}"
fixed G2 129 present "${progress}Fatal Error: Type error: IllFormedConstant\n"
fixed G2-empty 129 empty "${progress}Fatal Error: Type error: IllFormedConstant\n${W}while checking the opaque proof of T.Lib.a.\nFatal Error: Worker process 12 exited with code 129\n"
fixed G3 129 absent "${progress}Fatal Error: Type error: IllFormedConstant\n"
fixed G3-error 129 absent "${progress}Fatal Error: Error: the occurrence \"T.Lib.f\" (canonical part \"T.Lib.g\")\n${W}is not in the environment, in library \"T.Lib\".\n"
fixed G3-j2 129 absent "${progress}Fatal Error: Type error: IllFormedConstant\n"
fixed G4 129 absent "${progress}Fatal Error: Type error: IllFormedConstant\n${W}while checking the opaque proof of T.C3m.A3m.\nFatal Error: Worker process 6867 exited with code 129\n${W}while checking 1 opaque proof (the first is T.C3m.A3m,\n${W}the last T.C3m.A3m).\n"
fixed G4-anomaly-first 129 absent "${progress}Fatal Error: Anomaly \"Uncaught exception Not_found.\"\n${W}while checking the opaque proof of T.Lib.a.\nFatal Error: Type error: IllFormedConstant\n${W}while checking the opaque proof of T.Lib.b.\nFatal Error: Worker process 12 exited with code 129\n"
fixed G4b 129 absent "${progress}Fatal Error: Type error: IllFormedConstant\n${W}while checking the opaque proof of T.Lib.a.\n"
fixed G4b-stray 129 absent "${progress}Fatal Error: Type error: IllFormedConstant\n${W}while checking the opaque proof of\n${W}T.Lib.a.\n${W}  an indented line after the block\n"
fixed G5-anomaly 129 absent "${progress}Fatal Error: Anomaly \"Uncaught exception Not_found.\"\n${W}Please report at https://rocq-prover.org/bugs/.\n"
fixed G5-user 1 absent "${progress}Fatal Error: User error: Not enough constructors\n"
fixed G5-corrupted 1 absent "${progress}Fatal Error: User error: Corrupted file \"/w/T/Lib.vo\"\n"
fixed G5-failure 129 absent "${progress}Fatal Error: Failure: Unknown module: T.Lib.M\n"
fixed G5-related 129 absent "${progress}Fatal Error: Error related to T.Lib.t\n"
fixed G5-error-nospace 129 absent "${progress}Fatal Error: Error:T.Lib.t\n"
fixed G5-type-nospace 129 absent "${progress}Fatal Error: Type error:IllFormedConstant\n"
fixed G5-name 129 absent "${progress}Fatal Error: T.Lib.IP: field mind_nf_lc is incorrect.\n"
fixed G5-last 129 absent "${progress}Fatal Error: Type error: IllFormedConstant\nFatal Error: Anomaly \"Uncaught exception Not_found.\"\n"
fixed G5-worker 129 absent "${progress}Fatal Error: Anomaly \"Uncaught exception Not_found.\"\n${W}while checking the opaque proof of T.Lib.a.\nFatal Error: Worker process 12 exited with code 129\n${W}while checking 1 opaque proof (the first is T.Lib.a,\n${W}the last T.Lib.a).\n"
fixed G5-worker-killed 1 absent "${progress}Fatal Error: Worker process 12 was killed by SIGKILL\n${W}while checking 1 opaque proof (the first is T.Lib.a,\n${W}the last T.Lib.a).\n"
record CASE G5b-absent fixed j1 "$d/fixed/no-such.log" 129 -
fixed G5b-binary 129 absent "${progress}Fatal Error: Type error: IllFormedConstant\n\0\n"
fixed G5b-exit0 0 absent "${progress}\0Modules were successfully checked\n"
fixed G6 137 absent ''
fixed G6-progress 1 absent "${progress}"

# {1 Compiling and forging}

# compile_files (misc/rocqchk_forge_common.bash) runs this command per file.
compile_cmd=("${BIN}rocq" c -native-compiler no)

# forge <id> <fam> <out file> <command> <argument>...: run forge.ml
# <command> <in> <out> <argument>..., where <in> is $forge_in, or by
# default the family's $d/<fam>/good/Lib.vo; print its forging lines, each
# of which must contain the case's names (expect_forged), and keep the
# fixture (keep_fixture) with the sources beside <in>. A failure is the
# case's setup failure.
forge() {
  local id=$1 fam=$2 out=$3 cmd=$4 in log="$d/forge/$1.log"
  shift 4
  in=${forge_in:-$d/$fam/good/Lib.vo}
  if [ -z "${fam_ok[$fam]-}" ]; then fail_setup "$id" "the sources of $fam do not compile"; return 1; fi
  mkdir -p "$(dirname "$out")"
  if ! ocaml "$src/forge.ml" "$cmd" "$in" "$out" "$@" > "$log" 2>&1; then
    sed "s/^/  forge $id: /" "$log"
    fail_setup "$id" "forge.ml $cmd $in $out $* failed"
    return 1
  fi
  grep '^forging ' "$log" | sed "s/^/  forge $id: /"
  local want="-> ${expect_forged[$id]-}"
  if [ -z "${expect_forged[$id]-}" ] || ! grep -q '^forging ' "$log" \
     || grep '^forging ' "$log" | grep -vqF -- "$want"; then
    forged_bad[$id]="a forging line does not contain: $want"
    echo "FORGED NAMES DIFFER $id: ${forged_bad[$id]}"
  fi
  if ! keep_fixture "$id" "$out" "$(dirname "$in")"/*.v; then fail_setup "$id" "keep_fixture failed"; return 1; fi
}

# count <id> <fam> <decl> <where> <kind> <label>: an A1 case's term holds at
# least two leaves of <kind> labelled <label>.
count() {
  local id=$1 fam=$2 n
  shift 2
  if [ -z "${fam_ok[$fam]-}" ]; then fail_setup "$id" "the sources of $fam do not compile"; return; fi
  n=$(ocaml "$src/forge.ml" count "$d/$fam/good/Lib.vo" "$@" 2> "$d/forge/$id.log")
  echo "  count $id ($*): $n"
  [ "${n#leaves: }" -ge 2 ] 2> /dev/null || fail_setup "$id" "forge.ml count $* gave '$n', not 2 or more"
}

# {1 Running}
# twin <dir> <mode> <j> <root> <libraries> [<trace constant>]: the honest
# twin, run once per mode, worker mode and libraries; it must be accepted,
# and with a trace constant the check with the bindings must have accepted
# it.
# <libraries> is one library or several, separated by spaces, checked in
# that order.
twin() {
  local dir=$1 mode=$2 j=$3 root=$4 l=$5 cst=${6-} key="$1 $2 $3 $5" log
  local -a capture_argv
  [ -n "${twin_seen[$key]-}" ] && return
  twin_seen[$key]=1
  jargs_of "$j"
  mode_args_libs "$mode" "$dir" "$root" $l
  log="$d/log/twin.$(echo "${dir#$d/}" | tr / _).$mode.$j.log"
  capture_argv=("$BIN"rocqchk "${jargs[@]}" "${mode_argv[@]}")
  ROCQCHK_DISCHARGED_TRACE=${cst:+1} rocqchk_capture_invoke "TWIN ${dir#$d/} $mode $j" "${capture_argv[@]}" > "$log" 2>&1
  record TWIN "${dir#$d/}" "$mode" "$j" "$log" $? - "$cst"
  if [ "$grader_reading" != accepted ] || { [ -n "$cst" ] && [ "$last_trace" != rewritten ]; }; then
    twin_failures+=("${dir#$d/} $mode $j: $grader_reading ($grader_row), trace $last_trace")
  fi
}

# run <id> <dir> <twin dir or -> <root> <libraries> [<trace constant>]:
# run the case on <dir>, and its twin, in each of its modes, with j1 and
# j2.
run() {
  local id=$1 dir=$2 tw=$3 root=$4 l=$5 cst=${6-} mode j log
  local -a capture_argv
  if [ -n "${setup_failed[$id]-}" ]; then
    echo "CASE $id - - observed=not-run setup failed: ${setup_failed[$id]}"
    return
  fi
  for mode in ${modes[$id]//+/ }; do
    for j in j1 j2; do
      [ "$tw" = - ] || twin "$tw" "$mode" "$j" "$root" "$l" "$cst"
      jargs_of "$j"
      mode_args_libs "$mode" "$dir" "$root" $l
      log="$d/log/$id.$mode.$j.log"
      capture_argv=("$BIN"rocqchk "${jargs[@]}" "${mode_argv[@]}")
      ROCQCHK_DISCHARGED_TRACE=${cst:+1} rocqchk_capture_invoke "$id $mode $j" "${capture_argv[@]}" > "$log" 2>&1
      record CASE "$id" "$mode" "$j" "$log" $? - "$cst"
    done
  done
}

# forged <id> <fam> <command> <argument>...: forge the case into
# $d/<fam>/<id>/Lib.vo and run it beside the twin $d/<fam>/good.
forged() {
  local id=$1 fam=$2
  shift 2
  forge "$id" "$fam" "$d/$fam/$id/Lib.vo" "$@"
  run "$id" "$d/$fam/$id" "$d/$fam/good" NP NP.Lib
}

# {1 A1 to A4: the places family}

family places NP Lib.v
count A1-const places t type const f
count A1-ind places oi opaque ind C
count A1-construct places oc opaque construct C
count A1-proj places pp body projname r1
for id in A1-const A1-ind A1-construct A1-proj; do run "$id" "$d/places/good" - NP NP.Lib; done

for p in type:t:type body:b:body opaque:o:opaque ind:IP:lc1 modtype:T:MT/t:type \
         fbody:F:F/t:type fparam:P:FP/t:type sealed:S:M/t:type; do
  place=${p%%:*} rest=${p#*:}
  decl=${rest%:*} where=${rest##*:}
  forged "A2-$place" places leaf "$decl" "$where" const f 1 = g
  forged "A3-$place" places leaf "$decl" "$where" const f 2 = g
done
for k in ind:oi construct:oc; do
  forged "A2-opaque-${k%:*}" places leaf "${k#*:}" opaque "${k%:*}" C 1 = D
  forged "A3-opaque-${k%:*}" places leaf "${k#*:}" opaque "${k%:*}" C 2 = D
done
forged A3i-opaque places leaf oi3 opaque const pid 2 = pid2
forged A4-otherdecl places leaf t1 type const f 1 = g

# {1 A3s: a substitution}

family a3s NP Dep.v Src.v Lib.v LibI.v
# a3s_forge <id> <decl> <label> <forged label>: $d/a3s/<id>/Src.vo, the
# second <label> of <decl>'s proof given the canonical part of <forged
# label>, beside the honest Dep.vo, Lib.vo and LibI.vo.
a3s_forge() {
  local honest=("$d/a3s/good/Dep.vo" "$d/a3s/good/Lib.vo" "$d/a3s/good/LibI.vo")
  forge_in=$d/a3s/good/Src.vo forge "$1" a3s "$d/a3s/$1/Src.vo" leaf "$2" opaque const "$3" 2 = "$4" \
    && { { cp "${honest[@]}" "$d/a3s/$1/" && keep_fixture "$1" "${honest[@]}"; } \
         || fail_setup "$1" "copying the honest libraries or keeping the fixture failed"; }
}
# id, the library checked, the forged proof's declaration, the label and
# the forged label.
for c in A3s-include:NP.LibI:F:Fn/oh:h:h2 A3s-functor:NP.Lib:F:Fn/oh:h:h2 \
         A3s-touched-include:NP.Lib:M:Sm/o:f:g A3s-touched-functor:NP.Lib:F:Fn/o:f:g; do
  IFS=: read -r id lib_checked kind decl label forged_label <<< "$c"
  a3s_forge "$id" "$kind:$decl" "$label" "$forged_label"
  run "$id" "$d/a3s/$id" "$d/a3s/good" NP "$lib_checked"
done
for v in include functor; do
  if [ -n "${setup_failed[A3s-touched-$v]-}" ]; then
    fail_setup "A3s-touched-$v-src" "the setup of A3s-touched-$v failed"
  fi
  run "A3s-touched-$v-src" "$d/a3s/A3s-touched-$v" "$d/a3s/good" NP "NP.Src NP.Lib"
done

# {1 A3f: BET-1602's fixture}

# copy_body <file> <out>: the lines of a copied file after its header;
# their sha256 must be the one that BET-1602's README gives.
declare -A bet1602_sha=(
  [hconstr-C3m.v]=660e1210ad21facc68800e6136ff59c351a531c7ff01ac5449fb4b18b17b87ae
  [hconstr-forge.ml]=526bc8b7562988debb34363b286e884da22b4408af3ca9ec15b958e04cf9408d
  [forge-after-d.sh]=af379a640a968a0daceda42bbe1c1503ac77d1db08630981d277f208689927bc
)
copy_body() {
  local sum
  sed "1,/end of the copy's header/d" "$src/$1" > "$2" || return 1
  sum=$(sha256sum < "$2") || return 1
  if [ "${sum%% *}" != "${bet1602_sha[$1]}" ]; then
    echo "the copy of $1 has sha256 ${sum%% *}, not ${bet1602_sha[$1]}"
    return 1
  fi
}

a3f=$d/a3f
mkdir -p "$a3f/good" "$a3f/after" "$a3f/before"
a3f_setup() {
  copy_body hconstr-C3m.v "$a3f/good/C3m.v" && copy_body hconstr-forge.ml "$a3f/forge.ml" \
    && copy_body forge-after-d.sh "$a3f/forge-after-d.sh" || return 1
  compile_files "$a3f/good" T C3m.v || return 1
  local v n
  for v in after:3 before:2; do
    n=${v#*:} v=${v%:*}
    if ! ocaml "$a3f/forge.ml" user "$a3f/good/C3m.vo" A3m "$n" c d "$a3f/$v/C3m.vo" > "$d/forge/A3f-$v.log" 2>&1; then
      cat "$d/forge/A3f-$v.log"
      return 1
    fi
    sed "s/^/  forge A3f-$v: /" "$d/forge/A3f-$v.log"
    grep -qx 'the constants of the proof of A3m, in the walk: c c d d c d' "$d/forge/A3f-$v.log" || return 1
    grep -qx "forging: in the proof of A3m (entry 0), c number $n of 3 has the user name T.C3m.d" \
      "$d/forge/A3f-$v.log" || return 1
    keep_fixture "A3f-$v" "$a3f/$v/C3m.vo" "$a3f/good/C3m.v" "$a3f/forge.ml" || return 1
  done
}
if ! a3f_setup; then
  for id in A3f-good A3f-before A3f-after; do fail_setup "$id" "BET-1602's fixture: copy, compile or forge failed"; done
fi
run A3f-good "$a3f/good" - T T.C3m
run A3f-before "$a3f/before" "$a3f/good" T T.C3m
run A3f-after "$a3f/after" "$a3f/good" T T.C3m

# {1 A5: a match's and a projection's inductive}

family a5 NP Lib.v
forged A5-case-before a5 leaf cb body case I 1 = J
forged A5-case-after a5 leaf ca body case I 2 = J
forged A5-proj-before a5 leaf pb body projind R 1 = R2
forged A5-proj-after a5 leaf pa body projind R 2 = R2
family a5proj NP Lib.v
forged A5-proj-other-record-before a5proj proj_other_record pb 1
forged A5-proj-other-record-after a5proj proj_other_record pa 2

# {1 A6: names that other stored parts hold}

# relink <id> <client.vo> <dir>: the honest client <client.vo>, with the
# checksum of <dir>/Lib.vo recorded as NP.Lib's (forge.ml client), written
# to <dir> and kept with the case's fixture. A failure is the case's setup
# failure.
relink() {
  local out
  out=$3/$(basename "$2")
  if ! ocaml "$src/forge.ml" client "$2" "$3/Lib.vo" NP.Lib "$out" > "$d/forge/$1.client.log" 2>&1; then
    sed "s/^/  relink $1: /" "$d/forge/$1.client.log"
    fail_setup "$1" "forge.ml client $2 $3/Lib.vo NP.Lib $out failed"
    return 1
  fi
  grep '^forging' "$d/forge/$1.client.log" | sed "s/^/  relink $1: /"
  keep_fixture "$1" "$out" || { fail_setup "$1" "keep_fixture failed"; return 1; }
}

family a6rec NP Lib.v
forged A6-recarg-other a6rec recarg W ind Lst 1 = Lst2
forged A6-recarg-own a6rec recarg T ind T 1 = T2

# The forgery of A6-recarg-own, checked with the honest client, relinked
# to it: the library first, then the client.
family a6client NP Lib.v Client.v
cdir=$d/a6client/A6-recarg-client
forge A6-recarg-client a6client "$cdir/Lib.vo" recarg T ind T 1 = T2 \
  && relink A6-recarg-client "$d/a6client/good/Client.vo" "$cdir"
run A6-recarg-client "$cdir" "$d/a6client/good" NP "NP.Lib NP.Client"

family a6inc NP Lib.v
run A6-recarg-include "$d/a6inc/good" - NP NP.Lib
family a6incfix NP Lib.v
run A6-recarg-include-fix "$d/a6incfix/good" - NP NP.Lib

family a6prim NP Lib.v
forged A6-recprim a6prim recarg AT const array 1 = make

family a6proj NP Lib.v
forged A6-proj-name a6proj leaf pp body projname r1 1 = r2
forged A6-proj-label a6proj leaf pp body projname r1 1 r2 r2

coqc_flags=(-noinit)
family a6reg NP Lib.v
family a6regother NP Dep.v Lib.v
coqc_flags=()
forged A6-register-own a6reg register NP.Lib.B NP.Lib.N.B
# The forged NP.Lib beside the honest NP.Dep, which it requires.
rdir=$d/a6regother/A6-register-other
forge A6-register-other a6regother "$rdir/Lib.vo" register NP.Dep.B NP.Dep.N.B \
  && { { cp "$d/a6regother/good/Dep.vo" "$rdir/" && keep_fixture A6-register-other "$rdir/Dep.vo"; } \
         || fail_setup A6-register-other "copying Dep.vo failed"; }
run A6-register-other "$rdir" "$d/a6regother/good" NP NP.Lib

coqc_flags=(-allow-rewrite-rules)
family a6rules NP Lib.v
coqc_flags=()
forged A6-rules-symbol a6rules rules add_rew symbol const add 1 = add2
forged A6-rules-head a6rules rules add_rew lhs construct U 1 = U2
forged A6-rules-rhs a6rules rules add_rew rhs const add 1 = add2

family a6block NP Lib.v
forged A6-block-nf-lc a6block leaf TN nf_lc1 const g 1 "$lib.A.g" =
forged A6-block-user-lc a6block leaf TP user_lc1 const g 1 "$lib.A.g" =
forged A6-block-arity-ctxt a6block leaf TI arity_ctxt const g 1 "$lib.A.g" =
forged A6-block-user-arity a6block leaf TP user_arity const g 1 "$lib.A.g" =
forged A6-block-params a6block leaf TP params const g 1 "$lib.A.g" =
forged A6-block-record-tys a6block leaf Rec record_tys1 const g 1 "$lib.A.g" =
forged A6-block-boom a6block boom

# {1 A7: names the environment does not hold, indices, fields, hashes}

family a7 NP Lib.v
mkdir -p "$d/a7/donor"
if [ -n "${fam_ok[a7]-}" ]; then
  cat "$src/a7/Lib.v" "$src/a7/Donor.v" > "$d/a7/donor/Lib.v"
  cp "$src/a7/Donor.v" "$d/a7/good/"
  compile_files "$d/a7/donor" NP Lib.v || fam_ok[a7]=
fi
donor=$d/a7/donor/Lib.vo
forged A7-const a7 leaf uf opaque const f 1 nosuch nosuch "$donor"
forged A7-ind a7 leaf ui opaque ind C 1 NoInd NoInd "$donor"
forged A7-construct a7 leaf uc1 opaque construct C 1 NoInd NoInd "$donor"
forged A7-case a7 leaf ucase opaque case C 1 NoInd NoInd "$donor"
forged A7-transparent a7 leaf tf body const f 1 nosuch nosuch "$donor"
forged A7-alias-canonical a7 leaf ta body const f 1 = nosuch "$donor"
forged A7-proj-norecord a7 leaf up opaque projind P 1 NR NR
forged A7-proj-npars a7 int up opaque projname p2 1 npars 1
for v in last:1 n:2 n1:3 neg:-1; do forged "A7-ind-${v%:*}" a7 int ue opaque ind E1 1 index "${v#*:}"; done
for v in k:2 k1:3 0:0; do forged "A7-cons-${v%:*}" a7 int uc2 opaque construct C 1 constructor "${v#*:}"; done
for v in m1:1 m:2 neg:-1; do forged "A7-proj-${v%:*}" a7 int up opaque projname p2 1 arg "${v#*:}"; done
forged A7-proj-array a7 proj_array P tp body p2 1 p3 2
forged A7-proj-array-record a7 proj_array P up opaque p2 1 p3 2
forged A7-proj-relabel a7 relabel_proj P 2 pX
forged A7-hash-user a7 hash uf opaque const f 1 user 1
forged A7-hash-can a7 hash uf opaque const f 1 canonical 1

# {1 A8: rocqchk -compare}

# compare <id or TWIN> <answer dir> <j>: rocqchk -compare, as a grader runs
# it, on the answer in <dir>, against the challenge, in an empty directory.
compare() {
  local id=$1 ans=$2 j=$3 out="$d/a8/out.json" log
  local capture_cwd="$d/a8/cwd"
  local -a capture_argv
  jargs_of "$j"
  rm -f "$out"
  log="$d/log/$id.$(basename "$ans").$j.log"
  capture_argv=("$BIN"rocqchk -o -bytecode-compiler yes "${jargs[@]}" -Q "$ans" Top
    -compare "$d/a8/config.json" -challenge "$d/a8/challenge" -compare-out "$out" -norec Top.Ch)
  if [ "$id" = TWIN ]; then
    (cd "$capture_cwd" && rocqchk_capture_invoke "TWIN a8/answer grader $j" "${capture_argv[@]}") > "$log" 2>&1
  else
    (cd "$capture_cwd" && rocqchk_capture_invoke "$id grader $j" "${capture_argv[@]}") > "$log" 2>&1
  fi
  local rc=$?
  if [ "$id" = TWIN ]; then
    record TWIN a8/answer grader "$j" "$log" "$rc" "$out"
    [ "$grader_reading" = accepted ] || twin_failures+=("a8/answer grader $j: $grader_reading ($grader_row)")
  else
    record CASE "$id" grader "$j" "$log" "$rc" "$out"
  fi
  if [ -f "$out" ]; then echo "  verdict: $(cat "$out")"; fi
}

a8_setup() {
  local t pre
  mkdir -p "$d/a8/cwd"
  for t in challenge answer; do
    mkdir -p "$d/a8/$t"
    cp "$src/a8/$t/Ch.v" "$d/a8/$t/" && compile_files "$d/a8/$t" Top Ch.v || return 1
  done
  pre=$(prelude_vo) || { echo "no Prelude.vo under $("$BIN"rocq -where)"; return 1; }
  cat > "$d/a8/config.json" <<EOF
{"theorems": [{"name": "Top.Ch.t"}],
 "permitted_axioms": [],
 "tolerated_flags": [{"kind": "indices-not-mattering", "object": "Corelib.Init.Logic.eq"}],
 "rewrite_rules": false,
 "prechecked": [{"library": "Corelib.Init.Prelude", "sha256": "$("$BIN"rocqchk -sha256 "$pre")"}],
 "challenge_files": [{"path": "Ch.vo", "sha256": "$("$BIN"rocqchk -sha256 "$d/a8/challenge/Ch.vo")"}]}
EOF
  fam_ok[a8]=1
  forge_in=$d/a8/answer/Ch.vo forge A8-compare a8 "$d/a8/forged/Ch.vo" leaf t type const f 2 = g \
    "$d/a8/challenge/Ch.vo" || return 1
  keep_fixture A8-compare "$d/a8/config.json" \
    && keep_fixture A8-compare/challenge "$d/a8/challenge/Ch.v" "$d/a8/challenge/Ch.vo"
}
if a8_setup; then
  for j in j1 j2; do
    compare TWIN "$d/a8/answer" "$j"
    compare A8-compare "$d/a8/forged" "$j"
  done
else
  [ -n "${setup_failed[A8-compare]-}" ] || fail_setup A8-compare "the sources or the config of A8 failed"
  run A8-compare - - - -
fi

# {1 A9: the paths of CheckDischarged}

family a9gate NP Lib.v
forge A9-gate a9gate "$d/a9gate/A9-gate/Lib.vo" leaf A3m opaque const gf 2 = gg
run A9-gate "$d/a9gate/A9-gate" "$d/a9gate/good" NP NP.Lib NP.Lib.A3m
family a9chain NP Lib.v
forge A9-chain a9chain "$d/a9chain/A9-chain/Lib.vo" leaf L opaque const gf 1 = gg
run A9-chain "$d/a9chain/A9-chain" "$d/a9chain/good" NP NP.Lib NP.Lib.L

# {1 The check: each case ran once in each of its modes and gave the table's outcome}

mismatches=0
results=0
# check <id> <mode> <j>
check() {
  local id=$1 mode=$2 j=$3 key="$1 $2 $3" want=${at_r[$1]} why=() wrow p
  results=$((results + 1))
  if [ -n "${setup_failed[$id]-}" ]; then
    why+=("setup failed: ${setup_failed[$id]}")
  elif [ "${ran[$key]-0}" != 1 ]; then
    why+=("ran ${ran[$key]-0} times, not once")
  else
    [ -z "${forged_bad[$id]-}" ] || why+=("${forged_bad[$id]}")
    [ "${obs_reading[$key]}" = "$want" ] || why+=("read $want expected, ${obs_reading[$key]} observed")
    if [ "$mode" = fixed ] || [ "$j" = j2 ]; then wrow=${row[$id]}
    elif [ "$want" = refused ]; then wrow=G3
    else wrow=G1
    fi
    [ "${obs_row[$key]}" = "$wrow" ] || why+=("row $wrow expected, ${obs_row[$key]} observed")
    if [ "$want" = refused ] && [ -n "${expect_text[$id]-}" ]; then
      while IFS= read -r p; do
        [ -z "$p" ] || [[ ${obs_first[$key]} == *"$p"* ]] || why+=("the first fatal block lacks: $p")
      done <<< "${expect_text[$id]}"
    fi
    if [ -n "${expect_first[$id]-}" ] && [ "${obs_first[$key]}" != "${expect_first[$id]}" ]; then
      why+=("the first fatal block is not: ${expect_first[$id]}")
    fi
    if [ -n "${expect_trace[$id]-}" ] && [ "${obs_trace[$key]}" != "${expect_trace[$id]}" ]; then
      why+=("trace ${expect_trace[$id]} expected, ${obs_trace[$key]} observed")
    fi
  fi
  if [ ${#why[@]} = 0 ]; then
    echo "RESULT $id $mode $j ok"
  else
    mismatches=$((mismatches + 1))
    local IFS=';'
    echo "RESULT $id $mode $j MISMATCH: ${why[*]}"
  fi
}

echo "=== results (the table's At R column)"
for id in "${ids[@]}"; do
  case ${modes[$id]} in
    fixed:*) check "$id" fixed "${modes[$id]#fixed:}" ;;
    *) for mode in ${modes[$id]//+/ }; do for j in j1 j2; do check "$id" "$mode" "$j"; done; done ;;
  esac
done
for k in "${!ran[@]}"; do
  [ -n "${at_r[${k%% *}]-}" ] || { echo "FAILURE: a run of $k, which the case table does not list"; mismatches=$((mismatches + 1)); }
done
for t in "${twin_failures[@]}"; do echo "TWIN NOT ACCEPTED: $t"; done
echo "name_parts: ${#ids[@]} cases, $results results, $mismatches mismatches, ${#twin_failures[@]} twins not accepted, ${#setup_failed[@]} setups failed"
if [ "$mismatches" != 0 ] || [ "${#twin_failures[@]}" != 0 ] || [ "${#setup_failed[@]}" != 0 ]; then
  exit 1
fi
