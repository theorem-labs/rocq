(* The challenge of modtype-arity: a functor module type must take as many
   parameters in the answer as here. answer/ is the honest answer, the
   challenge with main proved; it must pass. Each bad-<row>/ gives one
   functor module type another number of parameters, and must be refused
   with the reason that counts them:
   bad-modtype-fewer-params: ModtypeTwo with one parameter;
   bad-modtype-more-params: ModtypeOne with two parameters. *)

Module Type T.
  Parameter x : nat.
End T.

Module Type ModtypeTwo (B : T) (C : T).
  Parameter r : nat.
End ModtypeTwo.

Module Type ModtypeOne (B : T).
  Parameter r : nat.
End ModtypeOne.

Theorem main : True.
Proof.
Admitted.
