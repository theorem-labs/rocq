#!/usr/bin/env bash
# rocqchk checks an opaque proof made inside sections in its discharged form,
# and first tries it with some applications of section constants bound
# (checker/checkDischarged.ml). When that try does not accept, rocqchk runs
# the stock check, whose verdict and error stand. The try must print nothing
# of its own: rocqchk's output on a file must be the output of rocqchk
# without the try.
#
# Typing a native cast (<<:) whose two types are not syntactically equal
# prints the warning "Native compiler is disabled, falling back to VM
# conversion test." (kernel/nativeconv.ml: native_conv_gen), once each time
# it is typed. The try types no native cast of the body or of the statement
# under the named block: CheckDischargedKeys.find_keys falls back on one
# before any key is bound. It still types those of the named block, which
# CheckDischarged.prepare types before the chain gate decides
# (Typeops.infer_type of the block, checkDischarged.ml:1007), and that is
# the one place where the try types a native cast, so the one place where it
# can print the warning. The honest file and the forged pair below hold such
# a cast there, in the type of a section hypothesis. When the try then falls
# back, or is abandoned for printing, the stock check types the same casts
# again. Without the capture of the try's output
# (CheckDischarged.accepted_silently), the warning would be printed once
# more than rocqchk without the try prints it; the cases below hold that it
# is not.
#
# - Honest file: Hypothesis H holds such a cast in its type, k0 := n, and
#   L1 : True, using n and H, proved with let _ : k0 = k0 := eq_refl in I.
#   Its body has a key, k0 n, and no chain, so the try types the block and
#   falls back. L0 is the same lemma proved with I alone: no key, no try.
#   rocqchk must print the warning as often while checking L1 as while
#   checking L0.
# - Forged pair: Good and Bad both declare that Hypothesis H, and L : True
#   uses n and H. Good has a chain (k2 := k0 + k0) and proves L with
#   let _ : k2 = k2 := eq_refl in I; Bad has b := n instead of b := S n, and
#   proves L with let _ : k2 = k2 := eq_refl in let _ : a = b := eq_refl in
#   I. R is Good with Bad's table of opaque proofs
#   (misc/rocqchk-section-lets/forge.ml splice). R's try prints where it
#   types H's type and then refuses, which the honest file does not show: a
#   try that refuses after printing. rocqchk refuses R (ActualType); it must
#   print the warning as often while checking R's L as while checking Bad's
#   L, which it accepts. The cast is in H, which both files declare, and not
#   in L's body: the splice puts Bad's body in Good's file, and with the cast
#   in that body R's try would fall back on it (a native cast in a root)
#   before it printed anything.
#
# A check of L is the lines between "checking cst:<L>" and the next
# "checking cst:" line, or the end, in rocqchk -j 1's output.
set -eu

# The cache case below reads what the VM's compilation of a global prints, and
# ROCQ_VM_INLINE=0 makes Vmsymtable.compile_again return before it compiles
# one, so the case would fail on correct code. The sibling tests clear the
# variables they depend on the same way.
# rocqchk takes the stock check at once, so the fast path this test
# exercises does not run, with ROCQ_VM_BINNUM_STATS set to anything but 0
# or ROCQ_VMZNATIVE_DUMP set (checker/checkDischarged.ml:
# vm_writes_outside_capture), and the Makefile hands a test the caller's
# environment, so the test clears both.
unset ROCQ_VM_INLINE ROCQ_VM_BINNUM_STATS ROCQ_VMZNATIVE_DUMP

. misc/rocqchk_forge_common.bash

d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

gen_honest() {
  cat <<'EOF'
Section S.
Variable n : nat.
Hypothesis H : (fun _ : 2 = 2 => True) (@eq_refl nat 2 <<: 1 + 1 = 2).
Definition k0 : nat := n.
Lemma L0 : True. Proof using n H. exact I. Qed.
Lemma L1 : True. Proof using n H. exact (let _ : k0 = k0 := eq_refl in I). Qed.
End S.
EOF
}

# The forged pair. H's cast is in the type of a hypothesis that Good and Bad
# both declare, so that it is in the named block of R's L too, where R's try
# still types it: forge.ml splice gives R Bad's body, and a native cast in
# that body would make R's try fall back before it typed any cast.
gen_pair() {
  local B='S n' X='I'
  if [ "$1" = bad ]; then B='n' X='let _ : a = b := eq_refl in I'; fi
  cat <<EOF
Section S.
Variable n : nat.
Hypothesis H : (fun _ : 2 = 2 => True) (@eq_refl nat 2 <<: 1 + 1 = 2).
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Definition a : nat := n.
Definition b : nat := $B.
Lemma L : True. Proof using n H. exact (let _ : k2 = k2 := eq_refl in $X). Qed.
End S.
EOF
}

compile() { # <dir> <root>
  if ! "$BIN"rocq c -native-compiler no -R "$1" "$2" "$1/Lib.v" > "$1/compile.log" 2>&1; then
    echo "FAILURE: compile failed: $1:"
    cat "$1/compile.log"
    exit 1
  fi
}

# warnings <log> <constant>: the number of native-compiler warnings in the
# check of <constant> in <log>
warnings() {
  awk -v c="  checking cst:$2" '
    index($0, "  checking cst:") == 1 { p = ($0 == c) }
    p && /Native compiler is disabled/ { n++ }
    END { print n + 0 }' "$1"
}

mkdir -p "$d/H" "$d/G" "$d/B" "$d/R"
gen_honest > "$d/H/Lib.v"
gen_pair good > "$d/G/Lib.v"
gen_pair bad > "$d/B/Lib.v"
compile "$d/H" H
compile "$d/G" G
compile "$d/B" G
ocaml misc/rocqchk-section-lets/forge.ml splice "$d/G/Lib.vo" "$d/B/Lib.vo" L "$d/R/Lib.vo" > "$d/forge.log" 2>&1 \
  || { echo "FAILURE: forge.ml splice failed:"; cat "$d/forge.log"; exit 1; }

status=0
for mode in grader default; do
  mode_args "$mode" "$d/H" H
  must_accept "$d/h.log" "FAILURE: rocqchk ($mode) refused the honest file: rocqchk ${mode_argv[*]}" -j 1 "${mode_argv[@]}"
  w0=$(warnings "$d/h.log" H.Lib.L0)
  w1=$(warnings "$d/h.log" H.Lib.L1)
  if [ "$w0" != "$w1" ]; then
    echo "FAILURE: rocqchk ($mode) printed the native-compiler warning $w1 times checking H.Lib.L1, and $w0 times checking H.Lib.L0:"
    cat "$d/h.log"
    status=1
  else
    echo "  honest file ($mode): $w1 warnings for L1, as for L0"
  fi
  mode_args "$mode" "$d/B" G
  must_accept "$d/b.log" "FAILURE: rocqchk ($mode) refused Bad: rocqchk ${mode_argv[*]}" -j 1 "${mode_argv[@]}"
  wb=$(warnings "$d/b.log" G.Lib.L)
  mode_args "$mode" "$d/R" G
  must_refuse "$d/r.log" 'Type error: ActualType' \
    "FAILURE: rocqchk ($mode) accepted the forgery: rocqchk ${mode_argv[*]}" \
    "FAILURE: rocqchk ($mode) refused the forgery without ActualType: rocqchk ${mode_argv[*]}" -j 1 "${mode_argv[@]}"
  wr=$(warnings "$d/r.log" G.Lib.L)
  if [ "$wb" != "$wr" ]; then
    echo "FAILURE: rocqchk ($mode) printed the native-compiler warning $wr times checking the forged G.Lib.L, and $wb times checking Bad's G.Lib.L:"
    cat "$d/r.log"
    status=1
  else
    echo "  forged file ($mode): $wr warnings for L, as for Bad's L"
  fi
done

# The same honest file with both compiled conversions off (mode grader-novm:
# -bytecode-compiler no, and the native compiler is disabled in the checker),
# so that the warning comes from the native conversion alone and no compiled
# conversion of the VM can raise one. prepare types the named block before
# find_keys runs any gate, so in every mode the try types H's type, where the
# cast is, before falling back: this case adds the mode, not another path.
#
# Here the counts are pinned, not only compared with each other. Each lemma
# gets the warning exactly twice: once where rocqchk types the constant's own
# statement (Mod_checking.check_constant_declaration, outside the discharged
# check) and once where it types the body. The cases above compare one lemma
# with another, so they cannot see a loss that takes the same line from both:
# holding the fallback's output back as well as the try's leaves 1 and 1,
# which passes every comparison. The pin fails it, and it fails just as well
# if the warning stops printing at all.
mode_args grader-novm "$d/H" H
must_accept "$d/hn.log" "FAILURE: rocqchk (grader-novm) refused the honest file: rocqchk ${mode_argv[*]}" -j 1 "${mode_argv[@]}"
w0=$(warnings "$d/hn.log" H.Lib.L0)
w1=$(warnings "$d/hn.log" H.Lib.L1)
if [ "$w0" != 2 ] || [ "$w1" != 2 ]; then
  echo "FAILURE: rocqchk (grader-novm) printed the native-compiler warning $w1 times checking H.Lib.L1 and $w0 times checking H.Lib.L0, where each must print it twice (the statement and the body):"
  cat "$d/hn.log"
  status=1
else
  echo "  honest file (grader-novm): 2 warnings for L1 and 2 for L0, the statement's and the body's"
fi

# A body with a cast that the try accepts, and one with a native cast, which
# the try leaves to the stock check. M1 has a key and a chain, so the try
# decides it, and its cast (I <: True) is a VM cast that reaches no key, so
# the cast gate passes (mode grader: the VM on); a VM cast never reaches the
# native compiler's warning, so nothing is printed, and the try keeps the
# body. M2 is M1 with the native cast (I <<: True) in place of the VM cast.
# Its two types are syntactically equal, which conversion answers before the
# native compiler is reached, so typing it prints nothing either; but
# find_keys falls back on it before any key is bound, and the trace says so
# with "(a native cast)". M0 is M2 without its let _ : k2 = k2 := eq_refl, so
# it has no key and no try runs for it. Three things must hold: the counts
# are nil for all three, as rocqchk without the try prints them (the stock
# check types these casts as silently); the try still accepted M1; and M2
# took the stock check for its native cast. Without the second, a fix that
# abandoned every try would pass this case while losing the fast path;
# without the third, a try that typed a native cast of the body again would
# pass it too.
gen_accept() {
  cat <<'EOF'
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma M0 : True. Proof using n. exact (let _ := (I <<: True) in I). Qed.
Lemma M1 : True. Proof using n. exact (let _ : k2 = k2 := eq_refl in let _ := (I <: True) in I). Qed.
Lemma M2 : True. Proof using n. exact (let _ : k2 = k2 := eq_refl in let _ := (I <<: True) in I). Qed.
End S.
EOF
}
mkdir -p "$d/A"
gen_accept > "$d/A/Lib.v"
compile "$d/A" A
mode_args grader "$d/A" A
must_accept "$d/a.log" "FAILURE: rocqchk refused the file whose try accepts: rocqchk ${mode_argv[*]}" -j 1 "${mode_argv[@]}"
m0=$(warnings "$d/a.log" A.Lib.M0)
m1=$(warnings "$d/a.log" A.Lib.M1)
m2=$(warnings "$d/a.log" A.Lib.M2)
if [ "$m0" != 0 ] || [ "$m1" != 0 ] || [ "$m2" != 0 ]; then
  echo "FAILURE: rocqchk printed the native-compiler warning $m1 times checking A.Lib.M1, $m2 times checking A.Lib.M2 and $m0 times checking A.Lib.M0, where each must be 0:"
  cat "$d/a.log"
  status=1
else
  echo "  accepted try: no warning for M1 or M2, as for M0"
fi
ROCQCHK_DISCHARGED_TRACE=1 "$BIN"rocqchk -j 1 "${mode_argv[@]}" > "$d/a-trace.log" 2>&1 \
  || { echo "FAILURE: rocqchk refused the file whose try accepts, with the trace on:"; cat "$d/a-trace.log"; exit 1; }
if ! grep -q 'the rewritten check accepted A.Lib.M1' "$d/a-trace.log"; then
  echo "FAILURE: the try did not accept A.Lib.M1, so the fast path no longer decides a body that holds a silent cast:"
  cat "$d/a-trace.log"
  status=1
else
  echo "  accepted try: the trace names A.Lib.M1 as accepted by the rewritten check"
fi
if ! grep -Fxq 'rocqchk: the stock check ran for A.Lib.M2 (a native cast)' "$d/a-trace.log"; then
  echo "FAILURE: the trace does not say that A.Lib.M2 took the stock check for its native cast:"
  cat "$d/a-trace.log"
  status=1
else
  echo "  native cast: the trace names A.Lib.M2 as taking the stock check for its native cast"
fi

# Each name of the rule, not one of them. With vmbytecode, vmlambda or
# vmznative on, the try must not run at all. Holding the try's output back is
# sound only where its copy of a message is not the only one the run would
# print, and the VM breaks that: a conversion of the try can be the first to
# evaluate a global, whose compilation prints under those three components,
# and the slot it caches then stops the stock check printing the same lines.
# M1 is the body the try accepts above, so under each of the three its trace
# line must say the stock check ran, and a rule that lost one of the names
# fails here. -debug is not among them: it turns on every component, so the
# rule stops the try at the "all" entry of CDebug.get_flags before it reads a
# name, but the try would also be abandoned for printing there (hconstr prints
# inside it) with no rule at all, so such a run proves nothing.
for c in vmbytecode vmlambda vmznative; do
  ROCQCHK_DISCHARGED_TRACE=1 "$BIN"rocqchk -d "$c" -j 1 "${mode_argv[@]}" > "$d/a-debug.log" 2>&1 \
    || { echo "FAILURE: rocqchk refused the file whose try accepts, with -d $c:"; cat "$d/a-debug.log"; exit 1; }
  if ! grep -q 'the stock check ran for A.Lib.M1' "$d/a-debug.log"; then
    echo "FAILURE: with -d $c the try still decided A.Lib.M1, so a line the VM's compilation printed inside the try can be the only one the run made:"
    grep 'rocqchk: the' "$d/a-debug.log" || true
    status=1
  else
    echo "  -d $c: the trace names A.Lib.M1 as taking the stock check"
  fi
done

# A worker's output. The grader runs rocqchk -j 16, where the deferred checks
# run in forked workers, and every case above runs at -j 1, in the main
# process. The count here is of the whole run, not of one constant's part of
# it: a constant's statement is typed in the main process and its body in a
# worker, whose output CheckWorkers holds and replays, so a line can be
# printed after the "checking cst:" line of another constant. What cannot
# move is how many lines the run prints. The honest file's two lemmas print
# the warning twice each, so the run prints it four times, at -j 1 as at
# -j 2, and as a run without the try does.
# all_warnings <log>: every native-compiler warning of the run
all_warnings() { grep -c 'Native compiler is disabled' "$1" || true; }
mode_args grader "$d/H" H
must_accept "$d/h1.log" "FAILURE: rocqchk (-j 1) refused the honest file: rocqchk ${mode_argv[*]}" -j 1 "${mode_argv[@]}"
must_accept "$d/hj.log" "FAILURE: rocqchk (-j 2) refused the honest file: rocqchk ${mode_argv[*]}" -j 2 "${mode_argv[@]}"
a1=$(all_warnings "$d/h1.log"); aj=$(all_warnings "$d/hj.log")
if [ "$a1" != 4 ] || [ "$aj" != 4 ]; then
  echo "FAILURE: the honest file's run printed the native-compiler warning $a1 times at -j 1 and $aj times at -j 2, where each run must print it four times, twice for each lemma:"
  cat "$d/hj.log"
  status=1
else
  echo "  a worker (-j 2): the run prints the warning 4 times, as at -j 1"
fi
# The forged pair at -j 2, counted the same way, by the run. L's statement
# holds H's cast in each of those files, and rocqchk types the statement in
# the main process (Mod_checking.check_constant_declaration, outside the
# discharged check); L's body holds it in its named block, which the stock
# check types in a worker. So each run prints the warning twice, the
# statement's and the body's, and none of the try's.
mode_args grader "$d/B" G
must_accept "$d/bj.log" "FAILURE: rocqchk (-j 2) refused Bad: rocqchk ${mode_argv[*]}" -j 2 "${mode_argv[@]}"
wb=$(all_warnings "$d/bj.log")
mode_args grader "$d/R" G
must_refuse "$d/rj.log" 'Type error: ActualType' \
  "FAILURE: rocqchk (-j 2) accepted the forgery: rocqchk ${mode_argv[*]}" \
  "FAILURE: rocqchk (-j 2) refused the forgery without ActualType: rocqchk ${mode_argv[*]}" -j 2 "${mode_argv[@]}"
wr=$(all_warnings "$d/rj.log")
if [ "$wb" != 2 ] || [ "$wr" != 2 ]; then
  echo "FAILURE: at -j 2 the forged file's run printed the native-compiler warning $wr times and Bad's $wb times, where each run must print it twice (the statement and the body):"
  cat "$d/rj.log"
  status=1
else
  echo "  a worker (-j 2): the forged file's run prints the warning twice, as Bad's does"
fi

# The cache path itself: a
# try whose conversion is the first to compile a global for the VM. Each file
# holds a fixpoint g, which the VM compiles rather than inlines, and a lemma N
# whose body casts through g with a VM cast whose two types the conversion
# cannot answer by itself, so that checking N evaluates g and the VM compiles
# it there. K's lemma also has a chain, k2 := k0 + k0, so the try would decide
# it with no unvouched debug entry on; NK's has no key, so no try runs for it.
# Both runs below pass -d vmznative, which is unvouched, so neither file's N is
# decided by a try here: that is the point, since the count must be the same.
#
# The count is of the lines the VM's compilation prints inside N's own check.
# The cached path compiles with no name (compile_again calls
# compile_constant_body without ?name, kernel/vmsymtable.ml), so its line reads
# "<anonymous>", and g's own declaration-time compilation, which names g, is
# printed before N is reached and happens once per run whatever the try does:
# a count of the named line alone would be the same in every build and would
# prove nothing. Each run must print the same number of lines in N's segment,
# and not nil. Without the rule that turns the try off under vmznative, K's
# try compiles g, that line is held back, and the slot it cached stops the
# stock check compiling g again, so K's segment is empty where NK's is not.
gen_cache() { # <yes|no: with a key>
  local pre='' let=''
  if [ "$1" = yes ]; then
    pre='Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.'
    let='let _ : k2 = k2 := eq_refl in '
  fi
  cat <<EOF
Fixpoint g (x : nat) : nat := match x with O => O | S y => S (g y) end.
Section S.
Variable n : nat.
$pre
Lemma N : True. Proof using n. exact (${let}let _ := (I <: (fun x : nat => match x with O => True | S _ => True end) (g 3)) in I). Qed.
End S.
EOF
}
mkdir -p "$d/K" "$d/NK"
gen_cache yes > "$d/K/Lib.v"
gen_cache no > "$d/NK/Lib.v"
compile "$d/K" K
compile "$d/NK" K
# segment <log> <constant>: the lines of <constant>'s own check, by which the
# lines the VM's compilation printed there are both counted and shown, so that
# the evidence below is the evidence that was counted
segment() {
  awk -v c="  checking cst:$2" '
    index($0, "  checking cst:") == 1 { p = ($0 == c) }
    p { print }' "$1"
}
compiled() { segment "$1" K.Lib.N | grep -c '\[vmznative\]' || true; }
for t in K NK; do
  mode_args grader "$d/$t" K
  must_accept "$d/c-$t.log" "FAILURE: rocqchk refused the cache fixture $t: rocqchk ${mode_argv[*]}" -d vmznative -j 1 "${mode_argv[@]}"
done
ck=$(compiled "$d/c-K.log"); cnk=$(compiled "$d/c-NK.log")
if [ "$ck" != "$cnk" ] || [ "$cnk" = 0 ]; then
  echo "FAILURE: under vmznative the VM compiled $ck times while checking K.Lib.N in the file with a key, and $cnk times in the one with no key, where the two must be equal and not nil:"
  segment "$d/c-K.log" K.Lib.N | grep '\[vmznative\]' | head -5
  echo "--- the file with no key:"
  segment "$d/c-NK.log" K.Lib.N | grep '\[vmznative\]' | head -5
  status=1
else
  echo "  the cache path: the VM compiled $ck times inside K.Lib.N's own check in each run, as these lines show:"
  segment "$d/c-K.log" K.Lib.N | grep '\[vmznative\]' | sed 's/^/    with a key: /' | head -3
  segment "$d/c-NK.log" K.Lib.N | grep '\[vmznative\]' | sed 's/^/    with none:  /' | head -3
fi
exit $status
