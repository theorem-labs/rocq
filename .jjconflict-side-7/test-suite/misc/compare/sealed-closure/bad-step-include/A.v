(* The canonical name's steps after Include: as bad-alg-functor-impl-check,
   plus Module R4. Include R. End R4., and thm's term names R4.h. R4 itself
   has no steps, while R4.h's canonical name R.h has step M whose type gives
   h := myadd 1 1. The closure walks the steps of R4.h's canonical name R.h,
   names Top.A.myadd, which the config does not permit, and thm fails. A
   closure that walked only R4's own steps and where R's reading ends (FT2's
   h and F1's h := 2) would name only int, which the config permits, and
   pass thm. *)

Require Img.Logic Img.Lib.
From Corelib Require Import PrimInt63.

Module Type SG.
  Parameter v : nat.
End SG.

Module G : SG.
  Parameter hidden : nat.
  Definition v : nat := 0.
End G.

Module Type S1.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 0.
End S1.

Primitive myadd := #int63_add.

Inductive Is2 : int -> Type := is2 : Is2 2%uint63.

Module Type EI0.
End EI0.

Module EI : EI0.
End EI.

Module Type FTI (X : EI0).
  Definition h : int := myadd 1%uint63 1%uint63.
End FTI.

Module F1 (X : EI0).
  Definition h : int := 2%uint63.
End F1.

Module WI (H : FTI) (Y : EI0) := H Y.

Module M := WI F1 EI.

Module Type FT2 (X : EI0).
  Definition h : int := 2%uint63.
End FT2.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module F2 (X : EI0) := M.

Module R := W2 F2 EI.

Module R4.
  Include R.
End R4.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : int) => real_proof) R4.h).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
