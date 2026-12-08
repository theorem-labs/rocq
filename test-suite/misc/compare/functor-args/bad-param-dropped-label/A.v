(* bad-param-dropped with a module of the same label as the dropped
   constant: FTL gives c the body 0 and declares the module ax : E0; K gives
   c the body 0, declares Axiom ax : False, which FTL drops, and the empty
   module ax. A constant and a module of one structure may share a label,
   since they lie in two namespaces. thm is a correct proof whose term names
   R.c alone. R's type, FTL's, drops K's constant ax, so R is sealed: the
   closure walks R's implementation, which holds K's, names Top.A.K.ax, and
   thm fails. A closure that kept the type's labels in one set would take
   the module ax for the constant, find nothing dropped, and pass thm. *)

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type FTL (X : E0).
  Definition c : nat := 0.
  Declare Module ax : E0.
End FTL.

Module K.
  Axiom ax : False.
  Definition c : nat := 0.
  Module ax.
  End ax.
End K.

Module F0 (X : E0) := K.

Module W (H : FTL) (Y : E0) := H Y.

Module R := W F0 E.

Theorem thm : exists n : nat, n = n.
Proof.
  exists R.c. reflexivity.
Qed.
