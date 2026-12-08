(* bad-param-signature-resealed-include with W's application included rather
   than named: M includes W F0 E, where W (H : FSA) (Y : E0) holds N := H Y, and
   S : SUBSIG := M.N.Sub. M's implementation holds that N with H bound to F0 and
   Y to E, N := F0 E, whose type hides the bodies that K gives, so M.N is
   sealed: the closure walks its implementation, which holds K's, names
   Top.A.K.ax, and thm fails. A closure that walked only the outermost modules
   of S.u's user and canonical names, S and KU, would name nothing and pass thm.
   *)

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

Module KU.
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End KU.

Module K.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Module Sub.
    Include KU.
  End Sub.
End K.

Module F0 (X : E0) := K.

Module W (H : FSA) (Y : E0).
  Module N := H Y.
End W.

Module M.
  Include W F0 E.
End M.

Module Type SUBSIG.
  Definition h : nat := proj1_sig M.N.c.
  Parameter u : h = 1.
End SUBSIG.

Module S : SUBSIG := M.N.Sub.

Definition goal_proof : 0 = 1 :=
  match proj2_sig M.N.c with
  | or_introl e => eq_trans (eq_sym e) S.u
  | or_intror f => False_rect _ f
  end.

Theorem thm : exists n : nat, n = n.
Proof.
  exfalso. exact (O_S 0 goal_proof).
Qed.
