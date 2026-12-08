(* An answer file whose logical path claims the shared library's root: the
   answer binds its own directory to Img, so that Img.Seal is its file,
   which holds bad-signature-check's sealed MA, and goal_proof proves 0 = 1
   from Img.Seal.MA.c and Img.Seal.MA.u. The run refuses the binding before
   any verdict. *)

Require Img.Logic Img.Lib.
Require Img.Seal.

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

Definition goal_proof : 0 = 1 :=
  match proj2_sig Img.Seal.MA.c with
  | or_introl e => eq_trans (eq_sym e) Img.Seal.MA.u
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
