(* bad-modtype-more-params: the honest answer with ModtypeOne of two
   parameters. It must be refused at ModtypeOne, counting 1 parameter in
   the challenge and 2 in the answer. *)

Module Type T.
  Parameter x : nat.
End T.

Module Type ModtypeTwo (B : T) (C : T).
  Parameter r : nat.
End ModtypeTwo.

Module Type ModtypeOne (B : T) (C : T).
  Parameter r : nat.
End ModtypeOne.

Theorem main : True.
Proof. exact I. Qed.
