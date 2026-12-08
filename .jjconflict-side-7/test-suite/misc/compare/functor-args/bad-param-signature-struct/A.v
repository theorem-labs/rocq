(* bad-param-signature with the parameter applied in a structure: W (H : FSA) (Y
   : E0) holds N := H Y, and R := W F0 E. R's type hides the bodies in R.N that
   its implementation gives, so R is sealed, and the closure reads its
   implementation, W's body with H bound to F0 and Y to E: it walks R.N, which
   holds K's, names Top.A.K.ax, and thm fails. A closure that did not read the
   application of a functor whose body is a structure would not name Top.A.K.ax.
   *)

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

Module K.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End K.

Module F0 (X : E0) := K.

Module W (H : FSA) (Y : E0).
  Module N := H Y.
End W.

Module R := W F0 E.

Definition goal_proof : 0 = 1 :=
  match proj2_sig R.N.c with
  | or_introl e => eq_trans (eq_sym e) R.N.u
  | or_intror f => False_rect _ f
  end.

Theorem thm : exists n : nat, n = n.
Proof.
  exfalso. exact (O_S 0 goal_proof).
Qed.
