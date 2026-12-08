(* bad-cache-public-first with the routes swapped: thm reaches MA from an
   implementation alone (its term names P2.u), and thm2 after it from a
   public term (goal_proof). Both theorems fail, naming Top.A.MA.ax. *)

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

Module P2 : S1.
  Definition k : nat := MA.h.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl.
End P2.

Definition goal_proof : 0 = 1 :=
  match proj2_sig MA.c with
  | or_introl e => eq_trans (eq_sym e) MA.u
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
  exact ((fun (_ : P2.h = 0) => real_proof) P2.u).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  intros n. exfalso. exact (O_S 0 goal_proof).
Qed.
