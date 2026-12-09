#!/usr/bin/env bash
# Exercise CHECKLDSHIFTEXP allocations with a small minor heap. Use a runtime
# containing the GC-root fix. From the repository root after building it:
# BIN="$PWD/_build/install/default/bin" bash test-suite/misc/bug_checkldshiftexp_gc.sh
#
# Each evaluation allocates 64 * 1024 * 8 = 524,288 ldshiftexp results, retaining
# them across all rounds before checking every float with Leibniz equality.
# With input 1, the raw shifts 0, 2100, 2102, max63, 2101, 1 give respectively
# +0, 0.5, 2, +infinity, 1, +0: the exponent is min(shift, 4202) - 2101.
# These expected values are literals, never computed with ldshiftexp.
set -eu
: "${BIN:?Set BIN to the directory containing the built rocq and rocqchk}"
export PATH="$BIN:$PATH"
ulimit -t 900

d=$(mktemp -d)
trap 'rm -rf -- "$d"' EXIT

cat > "$d/harness.v" <<'EOF'
From Corelib Require Import PrimInt63 PrimFloat.

Fixpoint allocate_block (shift : int) (input : float) (steps : nat)
    (retained : list float) : list float :=
  match steps with
  | O => retained
  | S steps' =>
      let r1 := cons (PrimFloat.ldshiftexp input shift) retained in
      let r2 := cons (PrimFloat.ldshiftexp input shift) r1 in
      let r3 := cons (PrimFloat.ldshiftexp input shift) r2 in
      let r4 := cons (PrimFloat.ldshiftexp input shift) r3 in
      let r5 := cons (PrimFloat.ldshiftexp input shift) r4 in
      let r6 := cons (PrimFloat.ldshiftexp input shift) r5 in
      let r7 := cons (PrimFloat.ldshiftexp input shift) r6 in
      let r8 := cons (PrimFloat.ldshiftexp input shift) r7 in
      allocate_block shift input steps' r8
  end.

Fixpoint allocate_round (shift : int) (input : float) (blocks : nat)
    (retained : list float) : list float :=
  match blocks with
  | O => retained
  | S blocks' =>
      allocate_round shift input blocks'
        (allocate_block shift input 32%nat retained)
  end.

Fixpoint run_rounds (shift : int) (input : float) (rounds : nat)
    (retained : list float) : list float :=
  match rounds with
  | O => retained
  | S rounds' =>
      run_rounds shift input rounds'
        (allocate_round shift input 32%nat retained)
  end.

Fixpoint count_matches (expected : float) (results : list float) (seen : int)
    {struct results} : int :=
  match results with
  | nil => seen
  | cons actual rest =>
      if PrimFloat.Leibniz.eqb actual expected then
        count_matches expected rest (PrimInt63.add seen 1%uint63)
      else 0%uint63
  end.

Definition run (shift : int) (expected : float) : int :=
  count_matches expected
    (run_rounds shift 1%float 64%nat nil) 0%uint63.
EOF

OCAMLRUNPARAM=s=64M rocq c -q -native-compiler no -Q "$d" "" "$d/harness.v"
if [ ! -s "$d/harness.vo" ]; then
  echo 'FAIL missing or empty harness.vo' >&2
  exit 1
fi

run_case() {
  local mode=$1 parity=$2 label=$3 shift expected id module runtime
  case "$label" in
    0|1) shift=$label; expected=0%float ;;
    2100) shift=2100; expected=0.5%float ;;
    2102) shift=2102; expected=2%float ;;
    max63) shift=9223372036854775807; expected=PrimFloat.infinity ;;
    2101) shift=2101; expected=1%float ;;
  esac
  if [ "$parity" = even ]; then
    id="GC-$mode-even-$label"
  else
    id="GC-ctrl-$mode-odd-$label"
  fi
  module="Case_${mode}_${label}"
  cat > "$d/$module.v" <<'EOF'
From Corelib Require Import PrimInt63 PrimFloat.
Require Import harness.
EOF
  if [ "$mode" = vmcompute ]; then
    cat >> "$d/$module.v" <<EOF
Definition result : int := Eval vm_compute in run $shift%uint63 $expected.
Definition checked : result = 524288%uint63 := eq_refl 524288%uint63.
EOF
  else
    # The inferred proof type contains only the independent count constant.
    # Its cast type contains an identity application and the unevaluated run,
    # so the two types cannot take the syntactically-identical-type shortcut.
    cat >> "$d/$module.v" <<EOF
Definition checked :
    (fun n : int => n) (run $shift%uint63 $expected) = 524288%uint63 :=
  (eq_refl 524288%uint63 <:
    (fun n : int => n) (run $shift%uint63 $expected) = 524288%uint63).
EOF
  fi

  runtime=s=4k,o=1
  if [ "$mode" = rocqchk ]; then
    # Build an honest object without heap pressure; recheck its VM cast below.
    runtime=s=64M
  fi
  OCAMLRUNPARAM=$runtime rocq c -q -native-compiler no -Q "$d" "" "$d/$module.v"
  if [ ! -s "$d/$module.vo" ]; then
    echo "FAIL missing or empty $module.vo" >&2
    exit 1
  fi
  if [ "$mode" = rocqchk ]; then
    OCAMLRUNPARAM=s=4k,o=1 rocqchk -o -bytecode-compiler yes -Q "$d" "" -norec "$module"
  fi
  echo "CASE $id ok"
}

for mode in vmcast vmcompute rocqchk; do
  for label in 0 2100 2102 max63; do
    run_case "$mode" even "$label"
  done
done
for mode in vmcast vmcompute rocqchk; do
  for label in 2101 1; do
    run_case "$mode" odd "$label"
  done
done
