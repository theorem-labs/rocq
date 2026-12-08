(* bad-signature-check's route through a functor parameter's type: W (H : FSA)
   (Y : E0) := H Y and R := W F0 E, where F0 (X : E0) := K. FSA gives c an
   opaque body, h the body proj1_sig c and u : h = 1 no body; K's c uses Axiom
   ax : False, so that proj1_sig c is 1, and its h is 1 and its u is eq_refl.
   The kernel checks F0 against FSA where it types W F0 E, and that check
   unfolds K.c. goal_proof proves 0 = 1 from R.c and R.u, whose public
   declarations are FSA's: R.u has no body, and the closure takes it from the
   implementation, K's u, which names neither c nor ax. R's type, FSA's, leaves
   c opaque and u without a body where its implementation, K's, defines them, so
   R is sealed: the closure walks R's implementation, which holds K's, names
   Top.A.K.ax, and thm fails. A closure that read only R.u's body would name
   nothing and pass thm. *)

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
