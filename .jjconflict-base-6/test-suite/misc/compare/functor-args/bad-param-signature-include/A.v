(* bad-param-signature with K's h and u from Include KU, so that R.u's body has
   the canonical name KU.u. R's type hides the bodies that its implementation
   gives, so R is sealed, and the closure walks R's implementation, reaches K.c,
   names Top.A.K.ax, and thm fails. A closure that walked the module of the
   body's canonical name, KU, would name nothing and pass thm. *)

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type FSA (X : E0).
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End FSA.

Module KU.
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End KU.

Module K.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Include KU.
End K.

Module F0 (X : E0) := K.

Module W (H : FSA) (Y : E0) := H Y.

Module R := W F0 E.

Definition goal_proof : 0 = 1 :=
  match proj2_sig R.c with
  | or_introl e => eq_trans (eq_sym e) R.u
  | or_intror f => False_rect _ f
  end.

Theorem thm : exists n : nat, n = n.
Proof.
  exfalso. exact (O_S 0 goal_proof).
Qed.
