(* A functor step's own type, with no alias step: FT2 gives h the body myadd
   1 1, F1 gives h the body 2, W2 (H : FT2) (Y : EI0) := H Y, TR gives h the
   body 2, and R : TR := W2 F1 EI. W2 is an application step of R's reading,
   and W2's own type holds FT2's h := myadd 1 1. thm's term names R.h. The
   closure walks W2's type with its parameters bound to F1 and EI, names
   Top.A.myadd, which the config does not permit, and thm fails. A closure
   that walked only TR's h and where R's reading ends (F1's h := 2) would
   name only int, which the config permits, and pass thm. *)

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

Module F1 (X : EI0).
  Definition h : int := 2%uint63.
End F1.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module Type TR.
  Definition h : int := 2%uint63.
End TR.

Module R : TR := W2 F1 EI.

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
