(* A step that lies under a parent's reading: FTI6 declares Q : TQI (h :=
   myadd 1 1), G7 defines Q with h := 2, M6 := WI6 G7 EI, FT6 declares Q :
   TQ2 (h := 2), G6 (X : EI0) := M6, PP := W6 G6 EI, and R := W2 PP.Q EI
   with FT2 giving h := 2. PP.Q is a step of R's reading, and TQI appears
   only at PP's steps G6, M6 and WI6, and at its step G7 through FTI6, the
   declared type of the parameter H of WI6 that G7 is reached through. thm's
   term names R.h. The closure descends PP's step layers by Q and binds Z to
   EI, names Top.A.myadd, which the config does not permit, and thm fails. A
   closure that walked only where the reading ends (FT2's h and G7.Q's h :=
   2) would name only int, which the config permits, and pass thm. *)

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

Module Type TQI.
  Definition h : int := myadd 1%uint63 1%uint63.
End TQI.

Module Type TQ2.
  Definition h : int := 2%uint63.
End TQ2.

Module Type FTI6 (X : EI0).
  Declare Module Q (Z : EI0) : TQI.
End FTI6.

Module G7 (X : EI0).
  Module Q (Z : EI0).
    Definition h : int := 2%uint63.
  End Q.
End G7.

Module WI6 (H : FTI6) (Y : EI0) := H Y.

Module M6 := WI6 G7 EI.

Module Type FT6 (X : EI0).
  Declare Module Q (Z : EI0) : TQ2.
End FT6.

Module G6 (X : EI0) := M6.

Module W6 (H : FT6) (Y : EI0) := H Y.

Module PP := W6 G6 EI.

Module Type FT2 (X : EI0).
  Definition h : int := 2%uint63.
End FT2.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R := W2 PP.Q EI.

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
