(* A route through a functor parameter's type that drops a declaration: W
   (H : FTD) (Y : E0) := H Y and R := W F0 E, where F0 (X : E0) := K. FTD
   gives c the body 0; K gives c the body 0 too, and declares Axiom ax : False,
   which FTD drops. thm is a correct proof whose term names R.c alone. R's
   type, FTD's, drops K's ax, so R is sealed: the closure walks R's
   implementation, which holds K's, names Top.A.K.ax, and thm fails. A closure
   that sealed such an application only where its type leaves a constant
   without a body, or opaque, would read R.c's body 0, name nothing, and pass
   thm. *)

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type FTD (X : E0).
  Definition c : nat := 0.
End FTD.

Module K.
  Axiom ax : False.
  Definition c : nat := 0.
End K.

Module F0 (X : E0) := K.

Module W (H : FTD) (Y : E0) := H Y.

Module R := W F0 E.

Theorem thm : exists n : nat, n = n.
Proof.
  exists R.c. reflexivity.
Qed.
