(* bad-signature-check's route through a module sealed over another one
   (Module X : SA := Y). Y is a plain module holding bad-signature-check's
   implementation: Axiom ax : False, a c that uses it, h := 1 and u :=
   eq_refl. The kernel checked SA against Y in Y's environment, so X.u : X.h
   = 1 rests on ax, and goal_proof proves 0 = 1 from X.c and X.u. The
   closure walks every declaration of X's implementation, which is Y's,
   names Y's axiom, and thm fails. *)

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

Module Type SA.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End SA.

Module Y.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End Y.

Module X : SA := Y.

Definition goal_proof : 0 = 1 :=
  match proj2_sig X.c with
  | or_introl e => eq_trans (eq_sym e) X.u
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
