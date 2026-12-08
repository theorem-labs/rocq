(* A functor of the answer that returns an unsealed module of the shared
   library: F0 (X : EMPTYL) := Img.Lib.LU, and R := WU F0 Img.Lib.EL, where
   WU (H : FSU) (Y : EMPTYL) := H Y. FSU gives c an opaque body, h the body
   proj1_sig c and u : h = true no body; LU's c rests on Img.Logic.classic.
   The kernel checked F0 against FSU, whose h is proj1_sig c, which unfolds
   LU.c. thm is a correct proof whose term names R.u, whose implementation
   is LU.u, eq_refl. R's type, FSU's, hides the bodies that its
   implementation gives, so R is sealed, the closure walks R, reaches LU.c
   and names Img.Logic.classic, which the config does not permit, and thm
   fails. *)

Require Img.Logic Img.Lib.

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

Module Type FSU (Y : Img.Lib.EMPTYL).
  Lemma c : {b : bool | b = true}.
  Proof. exists true. reflexivity. Qed.
  Definition h : bool := proj1_sig c.
  Parameter u : h = true.
End FSU.

Module F0 (X : Img.Lib.EMPTYL) := Img.Lib.LU.

Module WU (H : FSU) (Y : Img.Lib.EMPTYL) := H Y.

Module R := WU F0 Img.Lib.EL.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : R.h = true) => real_proof) R.u).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
