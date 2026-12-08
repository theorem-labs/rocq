#!/usr/bin/env bash

# A reading that nests more readings than the checker's bound fails as a
# whole: nothing read on the way falls back to a signature and is kept. The
# library below, which coqc writes, chains 500 applications of F (X : T) :
# T := X down to A0 := Outer.P.S.Z. Each application nests two readings, so
# reading A500 reaches Outer.P about 1000 readings deep, and Outer.P is an
# alias at the end of a chain of 60 more: the bound of 1024 falls inside
# that chain. Outer's signature TO declares P : TP, whose h is proj1_sig
# S.c with S.c opaque, and P's implementation P0 gives S.c a body that uses
# Axiom ax : False, so that thm, a proof of 0 = 1 from Outer.z, rests on
# P0.S.ax. The report asks for trig := A500.k first, then thm, in one walk.
# The reading of A500 passes the bound, so trig names A500.k, which has no
# public body; a reader with no bound, or one whose bound fell outside the
# chain, would read A500.k's body and name nothing for trig. A reader that
# met the bound inside Outer.P and fell back to TP's S would keep that
# signature as Outer.P.S's implementation, and thm would then name no
# axiom.
set -eu

d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

n=500
m=60
{
  cat <<'EOF'
Module Type TP.
  Module S.
    Lemma c : {n : nat | n = 0 \/ False}.
    Proof. exists 0. left. reflexivity. Qed.
    Module Z. Definition k : nat := 0. End Z.
  End S.
  Definition h : nat := proj1_sig S.c.
  Parameter u : h = 1.
End TP.

Module P0.
  Module S.
    Axiom ax : False.
    Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
    Module Z. Definition k : nat := 0. End Z.
  End S.
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End P0.

Module Q0 := P0.
EOF
  seq 1 "$m" | awk '{ print "Module Q" $1 " := Q" ($1 - 1) "." }'
  cat <<EOF

Module Type TO.
  Declare Module P : TP.
  Parameter z : 0 = 1.
End TO.

Module Outer : TO.
  Module P : TP := Q$m.
  Definition z : 0 = 1 :=
    match proj2_sig P.S.c with
    | or_introl e => eq_trans (eq_sym e) P.u
    | or_intror f => False_rect _ f
    end.
End Outer.

Module Type T. Parameter k : nat. End T.
Module F (X : T) : T := X.
Module A0 := Outer.P.S.Z.
EOF
  seq 1 "$n" | awk '{ print "Module A" $1 " := F A" ($1 - 1) "." }'
  echo "Definition trig := A$n.k."
  echo "Definition thm : 0 = 1 := Outer.z."
} > "$d/Deep.v"
$coqc -Q "$d" Depth "$d/Deep.v"

printf '%s\n' 'trig Depth.Deep.trig' 'thm Depth.Deep.thm' > "$d/req"
timeout 300 "$BIN"rocqchk -silent -statement-report "$d/req" -Q "$d" Depth Depth.Deep \
  > "$d/out" 2>&1 || { cat "$d/out"; echo "rocqchk exited non-zero or ran past 300 s"; exit 1; }
sed -n '/^STATEMENT REPORT$/,/^END STATEMENT REPORT$/p' "$d/out"
grep -q '^END STATEMENT REPORT$' "$d/out" || { cat "$d/out"; echo "no whole report"; exit 1; }
grep -qxF "axiom trig Depth.Deep.A$n.k" "$d/out" \
  || { echo "trig does not name Depth.Deep.A$n.k"; exit 1; }
grep -qxF 'axiom thm Depth.Deep.P0.S.ax' "$d/out" \
  || { echo "thm does not name Depth.Deep.P0.S.ax"; exit 1; }
