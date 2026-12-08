(* bad-param-signature-sub with R.Sub sealed again: S : SUBSIG := R.Sub, where
   SUBSIG gives h the body proj1_sig R.c and u : h = 1 no body, and goal_proof
   proves 0 = 1 from R.c and S.u. S's head R.Sub lies in R, whose type hides the
   bodies that its implementation gives, so R is sealed: the closure walks R's
   implementation, which holds K's, names Top.A.K.ax, and thm fails. A closure
   that walked only S, the module of S.u's own path, would read K.Sub's fields
   alone, name nothing, and pass thm. *)

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type FSA (X : E0).
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Module Sub.
    Definition h : nat := proj1_sig c.
    Parameter u : h = 1.
  End Sub.
End FSA.

Module K.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Module Sub.
    Definition h : nat := 1.
    Definition u : h = 1 := eq_refl.
  End Sub.
End K.

Module F0 (X : E0) := K.

Module W (H : FSA) (Y : E0) := H Y.

Module R := W F0 E.

Module Type SUBSIG.
  Definition h : nat := proj1_sig R.c.
  Parameter u : h = 1.
End SUBSIG.

Module S : SUBSIG := R.Sub.

Definition goal_proof : 0 = 1 :=
  match proj2_sig R.c with
  | or_introl e => eq_trans (eq_sym e) S.u
  | or_intror f => False_rect _ f
  end.

Theorem thm : exists n : nat, n = n.
Proof.
  exfalso. exact (O_S 0 goal_proof).
Qed.
