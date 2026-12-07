(* The type that a sealed parent gives a step: P : SP seals the functor P.F
   with TSI (h := myadd 1 1), while P's implementation gives F the body h :=
   2. R := W2 P.F EI, where FT2 gives h := 2. P.F is a step of R's reading;
   its implementation holds h := 2, while P's type SP gives it TSI. thm's
   term names R.h. The closure climbs P.F's path at that step, descends SP
   to F and binds X to EI, names Top.A.myadd, which the config does not
   permit, and thm fails. A closure that walked only where the reading ends
   (FT2's h and P.F's implementation h := 2) would name only int, which the
   config permits, and pass thm. *)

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

Module Type TSI.
  Definition h : int := myadd 1%uint63 1%uint63.
End TSI.

Module Type SP.
  Declare Module F (X : EI0) : TSI.
End SP.

Module P : SP.
  Module F (X : EI0).
    Definition h : int := 2%uint63.
  End F.
End P.

Module Type FT2 (X : EI0).
  Definition h : int := 2%uint63.
End FT2.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R := W2 P.F EI.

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
