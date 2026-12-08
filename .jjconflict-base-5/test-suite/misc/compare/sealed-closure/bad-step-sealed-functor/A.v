(* A sealed interactive functor at the end of a reading: F1 (X : EI0) : TI1
   is sealed by TI1 (h := myadd 1 1) and defines h := 2; FTI gives h := 2,
   WI (H : FTI) (Y : EI0) := H Y, and M := WI F1 EI. F1 is the last step of
   M's reading, and its type is TI1. thm's term names M.h. The closure walks
   F1's type with X bound to EI, names Top.A.myadd, which the config does
   not permit, and thm fails. A closure that walked only FTI's h and F1's
   Struct body (h := 2) would name only int, which the config permits, and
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

Module Type TI1.
  Definition h : int := myadd 1%uint63 1%uint63.
End TI1.

Module F1 (X : EI0) : TI1.
  Definition h : int := 2%uint63.
End F1.

Module Type FTI (X : EI0).
  Definition h : int := 2%uint63.
End FTI.

Module WI (H : FTI) (Y : EI0) := H Y.

Module M := WI F1 EI.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : int) => real_proof) M.h).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
