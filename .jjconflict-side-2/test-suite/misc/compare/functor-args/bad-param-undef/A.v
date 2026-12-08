(* A route through a functor parameter's type that leaves a constant without
   a body: W (H : FTU) (Y : E0) := H Y and R := W F0 E, where F0 (X : E0) := K.
   K gives d the body ax, an axiom outside K, and c the body 0; FTU gives d the
   same body and leaves c without one. thm is a correct proof whose term names
   R.c alone. R's type, FTU's, shows d and drops nothing, and leaves c without
   a body where its implementation, K's, defines it, so R is sealed: the
   closure walks R's implementation, reaches K.d, names Top.A.ax, and thm
   fails. A closure that did not take a constant without a body as hidden
   would read R.c's body from K, 0, name nothing, and pass thm. *)

Module Type E0.
End E0.

Module E : E0.
End E.

Axiom ax : False.

Module Type FTU (X : E0).
  Definition d : False := ax.
  Parameter c : nat.
End FTU.

Module K.
  Definition d : False := ax.
  Definition c : nat := 0.
End K.

Module F0 (X : E0) := K.

Module W (H : FTU) (Y : E0) := H Y.

Module R := W F0 E.

Theorem thm : exists n : nat, n = n.
Proof.
  exists R.c. reflexivity.
Qed.
