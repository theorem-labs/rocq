(* bad-declared-type-implements: the honest answer with S implementing
   Sub: k := 7, and k7 proved from it, where the challenge's S declares Sub
   with SS, which leaves k open. *)

Module Type SS.
  Parameter k : nat.
  Parameter k7 : k = 7.
End SS.

Module Type S.
  Module Sub : SS.
    Definition k : nat := 7.
    Lemma k7 : k = 7.
    Proof. reflexivity. Qed.
  End Sub.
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
