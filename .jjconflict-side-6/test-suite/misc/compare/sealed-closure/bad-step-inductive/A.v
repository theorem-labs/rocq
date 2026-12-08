(* An inductive declaration at a step of a reading: FTI declares w with
   constructor mkw : Is2 (myadd 1 1) -> w, while F1 and FT2 declare mkw :
   Is2 2 -> w; M := WI F1 EI, F2 (X : EI0) := M, and R := W2 F2 EI. thm
   matches on R.mkw is2. The closure walks M.w at R's step M, names
   Top.A.myadd, which the config does not permit, and thm fails. A closure
   that walked only where the reading ends (FT2's w and F1's w) would name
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
  Inductive w : Type := mkw : Is2 (myadd 1%uint63 1%uint63) -> w.
End FTI.

Module F1 (X : EI0).
  Inductive w : Type := mkw : Is2 2%uint63 -> w.
End F1.

Module WI (H : FTI) (Y : EI0) := H Y.

Module M := WI F1 EI.

Module Type FT2 (X : EI0).
  Inductive w : Type := mkw : Is2 2%uint63 -> w.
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
  exact ((fun (_ : nat) => real_proof) (match R.mkw is2 with R.mkw _ => 0 end)).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
