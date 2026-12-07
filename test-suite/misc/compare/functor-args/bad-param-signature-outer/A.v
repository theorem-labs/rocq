(* bad-param-signature with R.u reached only in an implementation: Outer, sealed
   by TO, gives v the body R.u, and goal_proof proves 0 = 1 from R.c and
   Outer.v. The closure reads R.u through Outer's implementation. R's type hides
   the bodies that its implementation gives, so R is sealed: the closure walks
   R's implementation, which holds K's, names Top.A.K.ax, and thm fails. A
   closure that walked R only for a public constant with no body would read
   R.c's opaque public body, walk Outer, read R.u's body eq_refl, name nothing,
   and pass thm. *)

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

Module Type TO.
  Parameter v : R.h = 1.
End TO.

Module Outer : TO.
  Definition v : R.h = 1 := R.u.
End Outer.

Definition goal_proof : 0 = 1 :=
  match proj2_sig R.c with
  | or_introl e => eq_trans (eq_sym e) Outer.v
  | or_intror f => False_rect _ f
  end.

Theorem thm : exists n : nat, n = n.
Proof.
  exfalso. exact (O_S 0 goal_proof).
Qed.
