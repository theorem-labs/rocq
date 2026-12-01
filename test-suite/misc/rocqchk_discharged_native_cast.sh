#!/usr/bin/env bash
# rocqchk checks an opaque proof made inside sections in its discharged form,
# and first tries it with some applications of section constants bound
# (checker/checkDischarged.ml, "the try"); when the try does not accept, or
# writes anything, rocqchk runs the stock check on the cooked body. The rule
# this test holds: a native cast (<<:) in a root of the try, the body under
# the named block or the statement under it, sends the check to the stock
# check, with the VM on or off, whatever the cast's two types and whatever
# it reaches. CheckDischargedKeys.find_keys's scan of the roots falls back on
# such a cast before any key is bound, and the test-only trace
# (ROCQCHK_DISCHARGED_TRACE) names that path: "rocqchk: the stock check ran
# for <constant> (a native cast)".
#
# The table below holds one Lib.v per row, each with one opaque lemma L
# (T.Lib.L), the trace line that each mode must print for L (R: the rewritten
# check accepted it; S: the stock check ran; SN: the stock check ran for a
# native cast), rocqchk's verdict (accept, or for a refused row the error
# that its refusal must print), and, for a row whose cast is in a
# transparent term, the constant whose Print must show it. In each of the
# modes grader (the VM on) and grader-novm (the VM off), a row passes when:
#  1. the run with the trace prints the row's line for T.Lib.L, and no other
#     trace line names T.Lib.L;
#  2. the same run with the try off prints S for T.Lib.L;
#  3. with the trace unset, the run with the try on and the run with the try
#     off exit with the same status, 0 for an accepted row and not 0 for a
#     refused one, the run with the try on prints a refused row's error, and
#     the two print the same bytes on stdout and on stderr;
#  4. (C4, C5, C6, N7, N9) Print of the row's constant, in a file compiled
#     after Lib.vo, shows <<:, so the file holds the cast where the row says.
# The try is off with ROCQ_VMZNATIVE_DUMP set: vm_writes_outside_capture
# (checker/checkDischarged.ml) is then true, and check runs the stock check
# at once. The dump writes only to the file it names, which nothing here
# reads.
#
# The C rows hold no native cast that the scan of the roots meets:
# none at all (C0), a VM cast (C1; C2's reaches a key, so the cast
# gate sends C2 to the stock check when the VM is on), one in a body
# with no key (C3, which falls back before any root is scanned), one
# in a type of the named block (C4's two types are syntactically
# equal, so nothing prints; C5's differ, so the warning prints and the
# try is abandoned) or one in a key's value (C6). The N rows hold one
# in a root: the body (N1 to N4, N6), a kept section Let (N5), the statement
# (N7), a key's extra argument (N8), a kept assumption's type, which the
# statement holds too (N9), and a let's type annotation (N10). The S rows
# are files that the stock check refuses and the rewritten check would
# accept: the stock check has the section block as Lambdas above the cast,
# closes the cast's two types over them and compares them under those
# Lambdas, by CONV, where the rewritten check has the named block as Vars,
# so that a cast under no other binder, as in S1 and S2, is closed over
# nothing and compared by CUMUL. S1 and S2 also run at -j 2 in mode grader,
# with the try on and off: both runs must exit with the same status, not 0,
# and a grader must read each of them as refused (refused_as_grader), as the
# grader runs rocqchk -j 16, where the check runs in a worker.
set -eu

# rocqchk takes the stock check at once, so the try this test exercises does
# not run, with ROCQ_VM_BINNUM_STATS set to anything but 0 or
# ROCQ_VMZNATIVE_DUMP set (checker/checkDischarged.ml:
# vm_writes_outside_capture), and the Makefile hands a test the caller's
# environment, so the test clears both and sets the dump on its try-off runs
# only. ROCQ_VM_INLINE changes what the VM compiles again
# (Vmsymtable.compile_again); the sibling tests clear it too, and so does
# this one, so that no run depends on the caller's setting.
unset ROCQ_VM_INLINE ROCQ_VM_BINNUM_STATS ROCQ_VMZNATIVE_DUMP
# Rule 3 compares runs with the trace unset, and only the trace runs set it.
unset ROCQCHK_DISCHARGED_TRACE

. misc/rocqchk_forge_common.bash

# compile_files (misc/rocqchk_forge_common.bash) runs this command per file,
# and probe runs it on Probe.v.
compile_cmd=("${BIN}rocq" c -native-compiler no)

d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

# row <id> <grader> <grader-novm> <accept|error> <constant to Print|-> <Lib.v>:
# for a refused row, <error> is the text that its refusal must print
ids=()
declare -A want_grader want_novm verdict error_of print_of text
row() {
  ids+=("$1")
  want_grader[$1]=$2
  want_novm[$1]=$3
  if [ "$4" = accept ]; then verdict[$1]=accept; else verdict[$1]=refuse error_of[$1]=$4; fi
  print_of[$1]=$5
  text[$1]=${6#$'\n'}
}

# The decision table. Each row's Lib.v is the text after its fields.
row C0 R R accept - '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n. exact (let _ : k2 = k2 := eq_refl in I). Qed.
End S.'
row C1 R R accept - '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n. exact (let _ : k2 = k2 := eq_refl in let _ := (I <: True) in I). Qed.
End S.'
row C2 S R accept - '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n. exact (let _ : k2 = k2 := eq_refl in let _ := (@eq_refl nat k2 <: k2 = k2) in I). Qed.
End S.'
row C3 S S accept - '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n. exact (let _ := (I <<: True) in I). Qed.
End S.'
row C4 R R accept T.Lib.L '
Section S.
Variable n : nat.
Hypothesis H : (fun _ : True => True) (I <<: True).
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n H. exact (let _ : k2 = k2 := eq_refl in I). Qed.
End S.'
row C5 S S accept T.Lib.L '
Section S.
Variable n : nat.
Hypothesis H : (fun _ : 2 = 2 => True) (@eq_refl nat 2 <<: 1 + 1 = 2).
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n H. exact (let _ : k2 = k2 := eq_refl in I). Qed.
End S.'
row C6 R R accept T.Lib.k0 '
Section S.
Variable n : nat.
Definition k0 : nat := (n <<: nat).
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n. exact (let _ : k2 = k2 := eq_refl in I). Qed.
End S.'
row N1 SN SN accept - '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n. exact (let _ : k2 = k2 := eq_refl in let _ := (I <<: True) in I). Qed.
End S.'
row N2 SN SN accept - '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n. exact (let _ : k2 = k2 := eq_refl in let _ := (I <<: (fun _ : nat => True) (1 + 1)) in I). Qed.
End S.'
row N3 SN SN accept - '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n. exact (let _ : k2 = k2 := eq_refl in let _ := (@eq_refl nat k2 <<: k2 = k2) in I). Qed.
End S.'
row N4 SN SN accept - '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n. exact (let _ : k2 = k2 := eq_refl in let _ := (@eq_refl nat k2 <<: k2 = k0 + k0) in I). Qed.
End S.'
row N5 SN SN accept - '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Let m : True := (I <<: True).
Lemma L : True.
Proof using n. exact (let _ : k2 = k2 := eq_refl in m). Qed.
End S.'
row N6 SN SN accept - '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n. exact (let _ : k2 = k2 := eq_refl in let _ := (fun x : nat => (I <<: True)) in I). Qed.
End S.'
row N7 SN SN accept T.Lib.L '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : (fun _ : True => k2 = k2) (I <<: True).
Proof using n. exact (@eq_refl nat k2). Qed.
End S.'
row N8 SN SN accept - '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Definition g : nat -> nat := Nat.add (k0 + k0).
Lemma L : True.
Proof using n. exact (let _ : g (0 <<: nat) = g (0 <<: nat) := eq_refl in I). Qed.
End S.'
row N9 SN SN accept T.Lib.L '
Section S.
Variable n : nat.
Let l : nat := n.
Hypothesis h : (fun _ : True => l = l) (I <<: True).
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n h. exact (let _ : k2 = k2 := eq_refl in I). Qed.
End S.'
row N10 SN SN accept - '
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : True.
Proof using n. exact (let _ : k2 = k2 := eq_refl in let _ : (fun _ : True => True) (I <<: True) := I in I). Qed.
End S.'
row S1 SN SN 'Type error: ActualType' - '
Universe v.
Definition U : Type := Set.
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Lemma L : (k2 = k2) * Type@{v}.
Proof using n. exact (eq_refl, ((nat : U) <<: Type@{v})). Qed.
End S.'
row S2 SN SN 'Type error: ActualType' - '
Universe v.
Definition U : Type := Set.
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Let m : Type@{v} := ((nat : U) <<: Type@{v}).
Lemma L : (k2 = k2) * Type@{v}.
Proof using n. exact (eq_refl, m). Qed.
End S.'

# 19 rows in 2 modes, and S1 and S2 at -j 2
want_ok=40

# line_of <R|S|SN>: the trace line of that path for T.Lib.L (trace_line)
line_of() {
  case $1 in
    R) trace_line rewritten T.Lib.L ;;
    S) trace_line stock T.Lib.L ;;
    SN) trace_line native T.Lib.L ;;
  esac
}

# trace_of <log>: every trace line of <log> that names T.Lib.L, one per line
trace_of() {
  grep -E '^rocqchk: the (rewritten check accepted|stock check ran for) T\.Lib\.L( |$)' "$1" || true
}

# shown <lines>: <lines> on one line, or "no trace line"
shown() {
  if [ -z "$1" ]; then echo 'no trace line'; else echo "[${1//$'\n'/] [}]"; fi
}

# first_diff <a> <b>: the first line where the files <a> (try on) and <b>
# (try off) differ
first_diff() {
  awk -v a="$1" -v b="$2" 'BEGIN {
    for (n = 1; ; n++) {
      ra = ((getline la < a) > 0); rb = ((getline lb < b) > 0)
      if (!ra && !rb) { print "the same lines, other bytes"; exit }
      if (!ra || !rb || la != lb) {
        printf "line %d: try on [%s], try off [%s]\n", n, ra ? la : "<end>", rb ? lb : "<end>"
        exit
      }
    }
  }'
}

# probe <row>: rule 4, once for the row; sets probe_fail[<row>] to what it
# saw when it fails
declare -A probe_fail
probe() {
  local id=$1 c=${print_of[$1]} p=$d/$1-probe rc=0
  mkdir -p "$p"
  printf 'Require T.Lib.\nPrint %s.\n' "$c" > "$p/Probe.v"
  "${compile_cmd[@]}" -R "$d/$id" T "$p/Probe.v" > "$p/out.log" 2>&1 || rc=$?
  if [ "$rc" != 0 ]; then
    probe_fail[$id]="the file that prints $c exited $rc: $(head -n 2 "$p/out.log" | tr '\n' ' ')"
  elif ! grep -Fq '<<:' "$p/out.log"; then
    probe_fail[$id]="Print $c shows no <<:, it printed: $(head -n 3 "$p/out.log" | tr '\n' ' ')"
  fi
}

oks=0
nfail=0
# report <row> <mode> <failure>...: the line of <row> in <mode>
report() {
  local id=$1 mode=$2 msg
  shift 2
  if [ $# = 0 ]; then
    echo "ok $id $mode"
    oks=$((oks + 1))
  else
    msg=$1
    shift
    while [ $# != 0 ]; do msg="$msg; $1"; shift; done
    echo "FAIL $id $mode: $msg"
    nfail=$((nfail + 1))
  fi
}

# status_failure <row> <rc_on> <rc_off>: what is wrong with the exit statuses
# of a run with the try on and of the same run with the try off, or nothing:
# they differ, or a refused row exited 0, or an accepted row exited non-0
status_failure() {
  local id=$1 on=$2 off=$3
  if [ "$on" != "$off" ]; then
    echo "the try on exited $on, the try off $off"
  elif [ "${verdict[$id]}" = accept ] && [ "$on" != 0 ]; then
    echo "both exited $on, where the row is accepted"
  elif [ "${verdict[$id]}" = refuse ] && [ "$on" = 0 ]; then
    echo "both exited 0, where the row is refused"
  fi
}

# check_mode <row> <mode>: rules 1 to 3 of <row> in <mode>, and rule 4's
# result for the row
check_mode() {
  local id=$1 mode=$2 kind want seen rc_on=0 rc_off=0 f=$d/$1-$2 fails=() status
  if [ "$mode" = grader ]; then kind=${want_grader[$id]}; else kind=${want_novm[$id]}; fi
  want=$(line_of "$kind")
  mode_args "$mode" "$d/$id" T
  # Rule 1: the path, with the try on.
  ROCQCHK_DISCHARGED_TRACE=1 "$BIN"rocqchk -j 1 "${mode_argv[@]}" > "$f.trace-on.log" 2>&1 || true
  seen=$(trace_of "$f.trace-on.log")
  if [ "$seen" != "$want" ]; then fails+=("rule 1: $(shown "$seen") (want $kind)"); fi
  # Rule 2: with the try off, the stock check.
  ROCQCHK_DISCHARGED_TRACE=1 ROCQ_VMZNATIVE_DUMP="$f.dump" "$BIN"rocqchk -j 1 "${mode_argv[@]}" > "$f.trace-off.log" 2>&1 || true
  seen=$(trace_of "$f.trace-off.log")
  if [ "$seen" != "$(line_of S)" ]; then fails+=("rule 2: $(shown "$seen") (want S)"); fi
  # Rule 3: the stock check's verdict, exit status and output.
  "$BIN"rocqchk -j 1 "${mode_argv[@]}" > "$f.on.out" 2> "$f.on.err" || rc_on=$?
  ROCQ_VMZNATIVE_DUMP="$f.dump" "$BIN"rocqchk -j 1 "${mode_argv[@]}" > "$f.off.out" 2> "$f.off.err" || rc_off=$?
  status=$(status_failure "$id" "$rc_on" "$rc_off")
  if [ -n "$status" ]; then
    fails+=("rule 3: $status")
  elif [ "${verdict[$id]}" = refuse ] && ! grep -Fq -e "${error_of[$id]}" "$f.on.out" "$f.on.err"; then
    fails+=("rule 3: the try on printed no \"${error_of[$id]}\", the error of the row's refusal")
  elif ! cmp -s "$f.on.out" "$f.off.out"; then
    fails+=("rule 3: stdout differs, $(first_diff "$f.on.out" "$f.off.out")")
  elif ! cmp -s "$f.on.err" "$f.off.err"; then
    fails+=("rule 3: stderr differs, $(first_diff "$f.on.err" "$f.off.err")")
  fi
  # Rule 4, run once for the row.
  if [ -n "${probe_fail[$id]-}" ]; then fails+=("rule 4: ${probe_fail[$id]}"); fi
  report "$id" "$mode" ${fails[@]+"${fails[@]}"}
}

for id in "${ids[@]}"; do
  mkdir -p "$d/$id"
  printf '%s\n' "${text[$id]}" > "$d/$id/Lib.v"
  compile_files "$d/$id" T Lib.v || exit 1
  if [ "${print_of[$id]}" != - ]; then probe "$id"; fi
  for mode in grader grader-novm; do check_mode "$id" "$mode"; done
done

# S1 and S2 at -j 2, where the check runs in a worker: the try on and the try
# off exit with the same status, the one of the row's verdict, and a grader
# reads each run as refused.
for id in S1 S2; do
  mode_args grader "$d/$id" T
  rc_on=0
  rc_off=0
  "$BIN"rocqchk -j 2 "${mode_argv[@]}" > "$d/$id-j2-on.log" 2>&1 || rc_on=$?
  ROCQ_VMZNATIVE_DUMP="$d/$id-j2.dump" "$BIN"rocqchk -j 2 "${mode_argv[@]}" > "$d/$id-j2-off.log" 2>&1 || rc_off=$?
  fails=()
  status=$(status_failure "$id" "$rc_on" "$rc_off")
  if [ -n "$status" ]; then fails+=("$status"); fi
  if ! refused_as_grader "$d/$id-j2-on.log" "$rc_on" - j2; then
    fails+=("a grader reads the try-on run as $grader_reading (row $grader_row)")
  fi
  if ! refused_as_grader "$d/$id-j2-off.log" "$rc_off" - j2; then
    fails+=("a grader reads the try-off run as $grader_reading (row $grader_row)")
  fi
  report "$id" grader-j2 ${fails[@]+"${fails[@]}"}
done

echo "$oks ok, $nfail FAIL; $want_ok ok expected"
if [ "$nfail" != 0 ] || [ "$oks" != "$want_ok" ]; then exit 1; fi
