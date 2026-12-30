#!/usr/bin/env bash

set -e

export PATH=$BIN:$PATH
export OCAMLRUNPARAM=s=1

d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

# A closure over N variables is larger than the minor heap that s=1 gives (4096
# words on OCaml 4.14, less on OCaml 5). A smaller closure proves nothing: above
# Max_young_wosize (256 words), an allocation that must not use the minor heap
# still succeeds there while the block fits.
N=4200

vars() { for i in $(seq 1 $N); do printf ' x%d' "$i"; done; }
zeros() { for i in $(seq 1 $N); do printf ' O'; done; }
sum() {
  for i in $(seq 1 $N); do printf 'Nat.add x%d (' "$i"; done
  printf '%s' "$1"; for i in $(seq 1 $N); do printf ')'; done
}

{
  echo "Definition clos := fun$(vars) : nat => fun y : nat => $(sum y)."
  echo "Definition t1 := Eval vm_compute in clos$(zeros)."
  echo "Definition t2 := Eval vm_compute in clos$(zeros) 0."

  echo "Definition grab := fun$(vars) z : nat => x1."
  echo "Definition t3 := Eval vm_compute in grab$(zeros)."

  echo "Fixpoint grabrec ($(vars) : nat) (n : nat) {struct n} : nat :="
  echo "  match n with O => x1 | S m => grabrec$(vars) m end."
  echo "Definition t4 := Eval vm_compute in grabrec$(zeros)."
  echo "Definition t5 := Eval vm_compute in fun n => grabrec$(zeros) n."
  echo "Definition t6 := Eval vm_compute in grabrec$(zeros) 5."

  echo "Definition fx := fun$(vars) : nat =>"
  echo "  fix f1 (n : nat) : nat := match n with O => $(sum O) | S m => f2 m end"
  echo "  with f2 (n : nat) : nat := match n with O => O | S m => f1 m end for f1."
  echo "Definition t7 := Eval vm_compute in fx$(zeros) 1000."
  echo "Definition t8 := Eval vm_compute in fun n => fx$(zeros) (S n)."

  echo "CoInductive stream := Cons : nat -> stream -> stream."
  echo "Definition cofx := fun$(vars) : nat => cofix c : stream := Cons ($(sum O)) c."
  echo "Definition t9 := Eval vm_compute in match cofx$(zeros) with Cons n _ => n end."
} > "$d/bug_22775.v"

# Without the fix the allocation loops; a CPU-time limit makes that a failure.
(ulimit -t 900; ${coqc#"$BIN"} -native-compiler no "$d/bug_22775.v")
