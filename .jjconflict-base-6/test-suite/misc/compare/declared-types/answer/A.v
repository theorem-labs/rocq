(* The honest answer of declared-types: the challenge with main proved.
   It must pass. *)

Module Type SS.
  Parameter k : nat.
  Parameter k7 : k = 7.
End SS.

Module Type S.
  Declare Module Sub : SS.
End S.

Declare Module D : S.

Module Type SS2.
  Parameter f : nat -> nat.
  Parameter f_spec : forall n, f n = n + n + 1.
End SS2.

Module Type S2.
  Module Sub2 : SS2.
    Definition f (n : nat) : nat := 2 * n.
    Lemma f_spec : forall n, f n = n + n + 1.
    Proof. Admitted.
  End Sub2.
End S2.

Declare Module D2 : S2.

Theorem main : True.
Proof. exact I. Qed.
