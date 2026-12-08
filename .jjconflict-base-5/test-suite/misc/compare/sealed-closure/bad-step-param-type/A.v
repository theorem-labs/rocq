(* A step reached through a functor parameter: FT2 (X : EI0) gives h the
   body myadd 1 1, TW gives h the body 2, W (H : FT2) (Y : EI0) : TW := H Y,
   F1 (X : EI0) gives h the body 2, and R := W F1 EI. R's reading passes
   through the parameter H of W, bound to F1; the kernel checked F1 against
   H's declared type FT2, whose h is myadd 1 1. thm's term names R.h. The
   closure walks that declaration at R's step F1, with X bound to EI, names
   Top.A.myadd, which the config does not permit, and thm fails. A closure
   that walked only the step's own module F1 and W's type TW would name only
   int, which the config permits, and pass thm. *)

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

Module Type FT2 (X : EI0).
  Definition h : int := myadd 1%uint63 1%uint63.
End FT2.

Module Type TW.
  Definition h : int := 2%uint63.
End TW.

Module W (H : FT2) (Y : EI0) : TW := H Y.

Module F1 (X : EI0).
  Definition h : int := 2%uint63.
End F1.

Module R := W F1 EI.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : int) => real_proof) R.h).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
