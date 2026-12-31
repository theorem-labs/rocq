#!/usr/bin/env bash

# A worker of -async-proofs gives a finished proof to the kernel before it
# answers that the proof is built: the fix tactic can build a bad fixpoint, and
# no tactic catches it. In the .aux file, the main process notes
# proof_build_time when a worker answers so, and proof_check_time too for a
# proof that it builds itself.

set -u

export PATH="$BIN:$PATH"

D=misc/tmp_async_worker_check
rm -rf "$D"
mkdir -p "$D"

rc=0
fail () { printf 'async_worker_check: %s\n' "$1"; rc=1; }

by_worker () { # by_worker NAME PROOF: compile a lemma with this proof, which a worker runs
  printf '%s\n' 'Lemma l : nat -> False -> False.' "Proof using. $2 Qed." > "$D/$1.v"
  rocq c -q -async-proofs on -async-proofs-delegation-threshold 0 "$D/$1.v" > "$D/$1.out" 2>&1
}

if ! by_worker good 'intros n H; exact H.'; then
  cat "$D/good.out"; fail "a worker does not build a good proof"
elif ! grep -q proof_build_time "$D/.good.aux" || grep -q proof_check_time "$D/.good.aux"; then
  cat "$D/.good.aux"; fail "no worker built the good proof"
fi

if by_worker bad 'fix f 1; exact f.'; then
  fail "a bad fixpoint compiles"
elif ! grep -q 'ill-formed' "$D/bad.out"; then
  cat "$D/bad.out"; fail "the error is not that of the fixpoint"
elif grep -q proof_build_time "$D/.bad.aux"; then
  fail "a worker answers that a proof with a bad fixpoint is built"
fi

exit $rc
