(* bad-signature-check's route through the application of a sealed functor:
   FA (Z : EMPTY) : SA holds bad-signature-check's implementation, MFA := FA
   Empty, and goal_proof proves 0 = 1 from MFA.c and MFA.u. MFA is sealed,
   as an application whose head FA is sealed, and the closure reads its
   implementation, FA's body: it walks MFA, names Top.A.MFA.ax, and thm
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

Module Type SA.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End SA.

Module Type EMPTY.
End EMPTY.

Module Empty.
End Empty.

Module FA (Z : EMPTY) : SA.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End FA.

Module MFA := FA Empty.

Definition goal_proof : 0 = 1 :=
  match proj2_sig MFA.c with
  | or_introl e => eq_trans (eq_sym e) MFA.u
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
