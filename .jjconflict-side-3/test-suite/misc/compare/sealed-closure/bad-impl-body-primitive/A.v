(* An answer's primitive that only an implementation's body names, where the
   functor parameter's type gives the constant a body: RI := WI F1I EI,
   where WI (H : FTI) (Y : EI0) := H Y. FTI gives h the body 2; F1I gives h
   the body myadd 1 1, where myadd is the answer's Primitive of #int63_add.
   The kernel's check of F1I against FTI computes myadd 1 1. RI's type gives
   h a body and hides nothing, so RI is not sealed. thm's term names RI.h.
   The closure selects RI.h's public declaration and also walks its
   implementation declaration in the implementation view, names Top.A.myadd,
   which the config does not permit, and thm fails. A closure that walked
   only the public declaration would name only int, which the config
   permits, and pass thm. *)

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
  Definition h : int := 2%uint63.
End FTI.

Module F1I (X : EI0).
  Definition h : int := myadd 1%uint63 1%uint63.
End F1I.

Module WI (H : FTI) (Y : EI0) := H Y.

Module RI := WI F1I EI.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : int) => real_proof) RI.h).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
