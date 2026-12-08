(* An application whose head is a sealed functor whose type shows all of its
   body: FS (X : E0) : TS, where TS declares ax : False and gives c the body 0,
   and FS's body declares Axiom ax : False and gives c the body 0. R := FS E.
   thm is a correct proof whose term names R.c alone. R's type, TS's, hides
   nothing that its implementation gives, but R's head FS is sealed, so R is
   sealed: the closure walks R's implementation, FS's body, names Top.A.R.ax,
   and thm fails. A closure that sealed an application only by what its type
   hides would read R.c's body 0, name nothing, and pass thm. *)

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type TS.
  Parameter ax : False.
  Definition c : nat := 0.
End TS.

Module FS (X : E0) : TS.
  Axiom ax : False.
  Definition c : nat := 0.
End FS.

Module R := FS E.

Theorem thm : exists n : nat, n = n.
Proof.
  exists R.c. reflexivity.
Qed.
