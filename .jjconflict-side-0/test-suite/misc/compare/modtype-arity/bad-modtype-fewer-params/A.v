(* bad-modtype-fewer-params: the honest answer with ModtypeTwo of one
   parameter. It must be refused at ModtypeTwo, counting 2 parameters in
   the challenge and 1 in the answer. *)

Module Type T.
  Parameter x : nat.
End T.

Module Type ModtypeTwo (B : T).
  Parameter r : nat.
End ModtypeTwo.

Module Type ModtypeOne (B : T).
  Parameter r : nat.
End ModtypeOne.

Theorem main : True.
Proof. exact I. Qed.
