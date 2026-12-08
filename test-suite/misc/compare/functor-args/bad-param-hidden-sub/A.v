(* bad-param-undef with the hidden constant in a module of the type: FTS
   declares Sub : SubT, where SubT gives d the body ax, an axiom outside K,
   and leaves c without a body; K's Sub gives d the same body and c the body
   0. thm is a correct proof whose term names R.Sub.c alone. Nothing at the
   top of R's type is hidden or dropped, but R.Sub's type leaves c without a
   body where its implementation, K.Sub's, defines it, so R is sealed: the
   closure walks R's implementation, reaches K.Sub.d, names Top.A.ax, and thm
   fails. A closure that looked only at the top of R's type would read
   R.Sub.c's body from K.Sub, 0, name nothing, and pass thm. *)

Module Type E0.
End E0.

Module E : E0.
End E.

Axiom ax : False.

Module Type SubT.
  Definition d : False := ax.
  Parameter c : nat.
End SubT.

Module Type FTS (X : E0).
  Declare Module Sub : SubT.
End FTS.

Module K.
  Module Sub.
    Definition d : False := ax.
    Definition c : nat := 0.
  End Sub.
End K.

Module F0 (X : E0) := K.

Module W (H : FTS) (Y : E0) := H Y.

Module R := W F0 E.

Theorem thm : exists n : nat, n = n.
Proof.
  exists R.Sub.c. reflexivity.
Qed.
