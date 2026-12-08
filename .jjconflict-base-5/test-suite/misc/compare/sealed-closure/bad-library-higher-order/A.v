(* bad-signature-check's route through a library's functor whose body
   applies its functor parameter: R := Img.Lib.LW F0 Img.Lib.EL, where LW (H
   : FSAL) (Y : EMPTYL) := H Y and the answer's F0 (X : EMPTYL) := K. FSAL
   gives c an opaque body, h the body proj1_sig c and u : h = 1 no body; K's
   c uses Axiom ax : False. goal_proof proves 0 = 1 from R.c and R.u. R's
   type, FSAL's, hides the bodies that its implementation, read through H
   bound to F0, gives: K's c and u. So R is sealed, the closure walks R's
   implementation, K's, names Top.A.K.ax, and thm fails. A closure that
   looked only at the head R names, LW, which lies in the shared library,
   would name nothing and pass thm. *)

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

Module K.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End K.

Module F0 (X : Img.Lib.EMPTYL) := K.

Module R := Img.Lib.LW F0 Img.Lib.EL.

Definition goal_proof : 0 = 1 :=
  match proj2_sig R.c with
  | or_introl e => eq_trans (eq_sym e) R.u
  | or_intror f => False_rect _ f
  end.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  intros n. exfalso. exact (O_S 0 goal_proof).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
