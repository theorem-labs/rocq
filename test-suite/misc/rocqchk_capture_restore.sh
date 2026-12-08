#!/usr/bin/env bash
# rocqchk first tries an opaque proof made inside sections in a rewritten
# form (checker/checkDischarged.ml), with the output functions of
# Format.err_formatter swapped so that what the try writes is held back
# (CheckDischarged.accepted_silently). The functions the capture found must
# be back on every exit from it: a formatter left swapped sends every later
# message of the run to the swapped functions, which drop it, the run's
# final error included.
#
# Nothing interrupts rocqchk on demand inside the capture, so the test-only
# switch ROCQCHK_CAPTURE_RAISE (checkDischarged.ml) raises, or writes, at a
# point of it. Its value is a comma-separated list of <point>:<kind>
# entries: the points entry, try, tried, flush and exit, in the order the
# capture meets them; the kinds break (Sys.Break), oom (Out_of_memory),
# failure (Failure "rocqchk capture test: <point>") and print (the text
# "rocqchk capture test: try" with no flush, at try alone).
#
# The libraries, none of which holds a native cast:
# - A: M1 has a key and a chain, so the try decides it and accepts; the
#   definition A.Lib.after comes after it, so its "checking cst:" line is a
#   message the run prints after the capture.
# - B: L1 has a key and no chain, so the try falls back and the stock check
#   runs.
# - R: Good's L with Bad's proof (misc/rocqchk-section-lets/forge.ml
#   splice). The try decides it and its rewritten check refuses, so the
#   stock check runs and refuses with ActualType.
#
# Each run is a grader's run (-norec, so the switch acts on the library's
# own capture alone) unless its row says default, with the trace of the
# fast path on (ROCQCHK_DISCHARGED_TRACE). The rows:
# - N: no switch: the try accepts, or falls back.
# - P: the try writes text with no flush, alone (P1) or before a later
#   raise: the text must never print.
# - I: an exception at entry, tried or exit, after the swap and outside the
#   handlers of the try and of the flush: the run must print the final error
#   of that exception.
# - E: an exception in the try, in the flush or in both: the try's wins over
#   the flush's, a later raise at tried replaces the try's (E10), and the
#   backtrace of the try's exception is kept (E7).
# - X: the output of the run with an exception at entry equals the output of
#   the run with the same exception in the try.
# - S: on R, the switch makes the run fail or fall back, never accept.
# - W: values of the switch that name nothing do nothing, and entries act in
#   their order.
# Each row prints one ROW line: the row, its exit code, the first fatal
# block, and PASS or FAIL (an X row names the two rows it compares); a
# failed row also prints why and its output. The inventory at the end
# prints one POINT line per point of the switch.
set -u

# rocqchk takes the stock check at once with ROCQ_VM_BINNUM_STATS set to
# anything but 0 or with ROCQ_VMZNATIVE_DUMP set (checkDischarged.ml:
# vm_writes_outside_capture), so the capture would not run, and
# ROCQ_VM_INLINE set to anything but 0 or 1 stops it (kernel/vmsymtable.ml:
# inline_limit); the Makefile hands a test the caller's environment, so the
# test clears them, as the sibling tests do, and the switch itself, which
# each row sets or leaves unset.
unset ROCQ_VM_INLINE ROCQ_VM_BINNUM_STATS ROCQ_VMZNATIVE_DUMP ROCQCHK_CAPTURE_RAISE
export ROCQCHK_DISCHARGED_TRACE=1

. misc/rocqchk_forge_common.bash
compile_cmd=("${BIN}rocq" c -native-compiler no)

d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

gen_a() {
  cat <<'EOF'
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma M1 : True. Proof using n. exact (let _ : k2 = k2 := eq_refl in I). Qed.
End S.
Definition after : nat := 0.
EOF
}

gen_b() {
  cat <<'EOF'
Section S.
Variable n : nat.
Definition k0 : nat := n.
Lemma L1 : True. Proof using n. exact (let _ : k0 = k0 := eq_refl in I). Qed.
End S.
EOF
}

gen_pair() { # <good|bad>
  local B='S n' X='I'
  if [ "$1" = bad ]; then B='n' X='let _ : a = b := eq_refl in I'; fi
  cat <<EOF
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Definition a : nat := n.
Definition b : nat := $B.
Lemma L : True. Proof using n. exact (let _ : k2 = k2 := eq_refl in $X). Qed.
End S.
EOF
}

mkdir -p "$d/A" "$d/B" "$d/G" "$d/Bad" "$d/R"
gen_a > "$d/A/Lib.v"
gen_b > "$d/B/Lib.v"
gen_pair good > "$d/G/Lib.v"
gen_pair bad > "$d/Bad/Lib.v"
compile_files "$d/A" A Lib.v || exit 1
compile_files "$d/B" B Lib.v || exit 1
compile_files "$d/G" G Lib.v || exit 1
compile_files "$d/Bad" G Lib.v || exit 1
ocaml misc/rocqchk-section-lets/forge.ml splice "$d/G/Lib.vo" "$d/Bad/Lib.vo" L "$d/R/Lib.vo" > "$d/forge.log" 2>&1 \
  || { echo "FAILURE: forge.ml splice failed:"; cat "$d/forge.log"; exit 1; }

# The points of the switch, which the inventory at the end reads.
points=(entry try tried flush exit)

# The fatal blocks of a run of A at -j 2 whose worker ends with Sys.Break:
# the worker's own error, then the main process's report of the worker's
# exit (checker/coqchk_main.ml: explain_exn, CheckError and WorkerFailed),
# as refused_as_grader reads them, with the worker's pid as <pid>.
worker_break_blocks='User interrupt. while checking the opaque proof of A.Lib.M1.
Worker process <pid> exited with code 129 while checking 1 opaque proof (the first is A.Lib.M1, the last A.Lib.M1).'

status=0
declare -A switch_of
extra=()

# row <row> <library>[:default] <j> <switch> <exit> <check>...: run rocqchk
# on <library> (A, B or R) at -j <j>, in grader mode, or default mode with
# :default, with the arguments in the array extra before the library's, and
# with ROCQCHK_CAPTURE_RAISE set to <switch>, where - leaves it unset; its
# output goes to $d/<row>.log. <exit> is the exit code it must end with, or
# !0 for any but 0. Each <check> must hold:
#   +<text>     the output holds <text>;
#   -<text>     it does not;
#   after       the line "  checking cst:A.Lib.after" comes after the trace
#               line of A.Lib.M1's accepted try;
#   notrefused  the grader's reading of the run (refused_as_grader) is not
#               "refused";
#   worker      at -j 2: the fatal blocks are worker_break_blocks;
#   backtrace   the first "Raised at" line of the printed backtrace names
#               CheckDischarged.capture_act, the function that raises for
#               the switch.
row() {
  local id=$1 lib=$2 j=$3 sw=$4 want=$5 mode=grader root log rc c a b why=() blocks
  shift 5
  case $lib in *:default) mode=default lib=${lib%:default} ;; esac
  case $lib in A) root=A ;; B) root=B ;; R) root=G ;; esac
  switch_of[$id]=$sw
  mode_args "$mode" "$d/$lib" "$root"
  log=$d/$id.log
  if [ "$sw" = - ]; then
    "$BIN"rocqchk -j "$j" ${extra[@]+"${extra[@]}"} "${mode_argv[@]}" > "$log" 2>&1
  else
    ROCQCHK_CAPTURE_RAISE=$sw "$BIN"rocqchk -j "$j" ${extra[@]+"${extra[@]}"} "${mode_argv[@]}" > "$log" 2>&1
  fi
  rc=$?
  if [ "$want" = '!0' ]; then
    [ "$rc" != 0 ] || why+=("exit $rc, want non-zero")
  else
    [ "$rc" = "$want" ] || why+=("exit $rc, want $want")
  fi
  refused_as_grader "$log" "$rc" - "j$j"
  for c in "$@"; do
    case $c in
      +*) grep -qF -- "${c#+}" "$log" || why+=("missing: ${c#+}") ;;
      -*) ! grep -qF -- "${c#-}" "$log" || why+=("present: ${c#-}") ;;
      after)
        a=$(grep -n -m1 -F 'rocqchk: the rewritten check accepted A.Lib.M1' "$log" | cut -d: -f1)
        b=$(grep -n -m1 -xF '  checking cst:A.Lib.after' "$log" | cut -d: -f1)
        if [ -z "$a" ] || [ -z "$b" ] || [ "$b" -le "$a" ]; then
          why+=("no accepted trace of A.Lib.M1 followed by the checking line of A.Lib.after")
        fi ;;
      notrefused)
        [ "$grader_reading" != refused ] || why+=("the grader reads it refused ($grader_row)") ;;
      worker)
        blocks=$(printf '%s\n' ${grader_blocks[@]+"${grader_blocks[@]}"} | pid_free)
        [ "$blocks" = "$worker_break_blocks" ] || why+=("fatal blocks: $blocks") ;;
      backtrace)
        b=$(grep -m1 '^Raised at ' "$log")
        [[ $b == *CheckDischarged.capture_act* ]] || why+=("first raise: ${b:-none}") ;;
      *) why+=("unknown check $c") ;;
    esac
  done
  if [ ${#why[@]} = 0 ]; then
    echo "ROW $id exit=$rc fatal=$grader_first_fatal PASS"
  else
    echo "ROW $id exit=$rc fatal=$grader_first_fatal FAIL"
    for c in "${why[@]}"; do echo "  $c"; done
    sed 's/^/  log: /' "$log"
    status=1
  fi
}

# pid_free: standard input with each worker's pid written <pid>.
pid_free() { sed -E 's/Worker process [0-9]+ /Worker process <pid> /'; }

# same <row> <row1> <row2> [pid]: the outputs of the two rows are equal
# byte for byte, or with pid once a worker's pid is written <pid> in each.
same() {
  local id=$1 x=$d/$2.log y=$d/$3.log
  if [ "${4-}" = pid ]; then
    pid_free < "$x" > "$d/$id.1"
    pid_free < "$y" > "$d/$id.2"
    x=$d/$id.1 y=$d/$id.2
  fi
  if [ -f "$x" ] && [ -f "$y" ] && cmp -s "$x" "$y"; then
    echo "ROW $id $2=$3 PASS"
  else
    echo "ROW $id $2=$3 FAIL"
    diff "$x" "$y" | sed 's/^/  diff: /'
    status=1
  fi
}

row N1 A 1 - 0 after
row N2 A:default 1 - 0 after
row N3 A 2 - 0 '+rocqchk: the rewritten check accepted A.Lib.M1'
row N4 B 1 - 0 '+rocqchk: the stock check ran for B.Lib.L1'

row P1 A 1 try:print 0 '+rocqchk: the stock check ran for A.Lib.M1' '-rocqchk capture test'
row P2 A 1 try:print,tried:break 129 '+User interrupt.' '-rocqchk capture test'
row P3 A 1 try:print,flush:failure 129 '+Failure: rocqchk capture test: flush' '-rocqchk capture test: try'

row I1 A 1 entry:break 129 '+Fatal Error:' '+User interrupt.' notrefused
row I2 A 1 entry:oom 129 '+Out of memory'
row I3 A 1 entry:failure 129 '+Failure: rocqchk capture test: entry'
row I4 A 2 entry:break 129 worker notrefused
row I5 A 1 tried:break 129 '+User interrupt.'
row I6 A 1 tried:oom 129 '+Out of memory'
row I7 A 1 exit:break 129 '+User interrupt.'
row I8 A 1 exit:oom 129 '+Out of memory'
row I9 A 2 exit:break 129 worker

row E1 A 1 try:break 129 '+User interrupt.'
row E2 A 1 try:oom 129 '+Out of memory'
row E3 A 1 try:failure 129 '+Failure: rocqchk capture test: try'
row E4 A 1 try:failure,flush:failure 129 '+rocqchk capture test: try' '-rocqchk capture test: flush'
row E5 A 1 flush:failure 129 '+Failure: rocqchk capture test: flush'
row E6 A 1 flush:break 129 '+User interrupt.'
extra=(-d backtrace -d misc)
row E7 A 1 try:break 129 backtrace
extra=()
row E8 A 2 try:break 129 worker
row E9 A 1 try:print,try:break 129 '+User interrupt.' '-rocqchk capture test'
row E10 A 1 try:failure,tried:break 129 '+User interrupt.' '-rocqchk capture test: try'

same X1 I1 E1
same X2 I2 E2
same X3 I4 E8 pid

row S1 R 1 - '!0' '+Type error: ActualType'
row S2 R 1 try:print '!0' '+Type error: ActualType' '-rocqchk capture test'
row S3 R 1 entry:break 129 '+User interrupt.'
row S4 R 1 exit:oom 129 '+Out of memory'
row S5 R 1 flush:failure 129 '+Failure: rocqchk capture test: flush'
row S6 R 2 try:print '!0' '+Type error: ActualType'

row W1 A 1 - 0 after '-rocqchk capture test'
row W2 A 1 '' 0 after '-rocqchk capture test'
row W3a A 1 ',' 0 after '-rocqchk capture test'
row W3b A 1 ',,' 0 after '-rocqchk capture test'
row W4 A 1 entry 0 after '-rocqchk capture test'
row W5 A 1 bogus:break 0 after '-rocqchk capture test'
row W6 A 1 entry:bogus 0 after '-rocqchk capture test'
row W7 A 1 exit:print 0 after '-rocqchk capture test'
row W8a A 1 ' entry:break' 0 after '-rocqchk capture test'
row W8b A 1 ENTRY:BREAK 0 after '-rocqchk capture test'
row W9 A 1 entry:break, 129 '+Fatal Error:' '+User interrupt.'
row W10 A 1 bogus:break,entry:oom 129 '+Out of memory'
row W11 A 1 entry:failure,entry:break 129 '+Failure: rocqchk capture test: entry' '-User interrupt.'

# The inventory: every point of the switch has a row that raises there.
for p in "${points[@]}"; do
  found=
  for id in "${!switch_of[@]}"; do
    IFS=, read -r -a entries <<< "${switch_of[$id]}"
    for e in ${entries[@]+"${entries[@]}"}; do
      case $e in "$p:break" | "$p:oom" | "$p:failure") found=$id ;; esac
    done
  done
  if [ -n "$found" ]; then
    echo "POINT $p raised by a row PASS"
  else
    echo "POINT $p raised by no row FAIL"
    status=1
  fi
done

exit $status
