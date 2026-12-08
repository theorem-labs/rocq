(* A route through a functor parameter's type that leaves a constant
   opaque: W (H : FTO) (Y : E0) := H Y and R := W F0 E, where F0 (X : E0) := K.
   K gives d the body ax, an axiom outside K, and c the body 0; FTO gives d
   the same body and c an opaque one. thm is a correct proof whose term names
   R.c alone. R's type, FTO's, shows d and drops nothing, and leaves c opaque
   where its implementation, K's, defines it, so R is sealed: the closure
   walks R's implementation, reaches K.d, names Top.A.ax, and thm fails. A
   closure that did not take an opaque constant as hidden would read R.c's
   opaque public body, name nothing, and pass thm. *)

Module Type E0.
End E0.

Module E : E0.
End E.

Axiom ax : False.

Module Type FTO (X : E0).
  Definition d : False := ax.
  Lemma c : nat.
  Proof. exact 0. Qed.
End FTO.

Module K.
  Definition d : False := ax.
  Definition c : nat := 0.
End K.

Module F0 (X : E0) := K.

Module W (H : FTO) (Y : E0) := H Y.

Module R := W F0 E.

Theorem thm : exists n : nat, n = n.
Proof.
  exists R.c. reflexivity.
Qed.
