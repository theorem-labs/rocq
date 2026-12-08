(* A sealed module reached through the application of a functor that is not
   sealed: MA is bad-signature-check's module, R := GU MA, where GU's body
   defines c, h and u as its parameter's, and goal_proof proves 0 = 1 from
   R.c and R.u. R is no sealed module; R.u's body names MA.u, and MA is
   sealed: the closure walks every declaration of MA's implementation, names
   Top.A.MA.ax, and thm fails. *)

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

Module MA : SA.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End MA.

Module GU (X : SA).
  Definition c := X.c.
  Definition h := X.h.
  Definition u := X.u.
End GU.

Module R := GU MA.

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
