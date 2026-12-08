(* The implementation side of the check of a functor's argument, where the
   argument is a functor whose body is an application: M := WI F1 EI, where
   WI (H : FTI) (Y : EI0) := H Y, FTI gives h the body myadd 1 1 and F1
   gives h the body 2, so M.h's public declaration has the body myadd 1 1.
   F2 (X : EI0) := M, and R := W2 F2 EI, where W2 (H : FT2) (Y : EI0) := H Y
   and FT2 gives h the body 2. The kernel's check of F2 against FT2 converts
   M.h's body myadd 1 1 with 2. thm's term names R.h. The closure walks the
   declaration that the check compared, M.h's public one, names Top.A.myadd,
   which the config does not permit, and thm fails. A closure that walked
   only FT2's h and the h that R's reading gives, F1's h := 2, would name
   only int, which the config permits, and pass thm. *)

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

Module F2 (X : EI0) := M.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R := W2 F2 EI.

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
