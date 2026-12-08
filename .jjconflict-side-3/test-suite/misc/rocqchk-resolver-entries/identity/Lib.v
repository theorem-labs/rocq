(* misc/rocqchk_resolver_entries.sh, B9i: the module alias K := V of a
   module V that holds a functor F and a module type T gives K's resolver
   the identity entries K.F -> K.F and K.T -> K.T (B9i-identity,
   Modops.strengthen_and_subst_struct). The forged copy of B9i-root gives
   V's resolver the identity entry V -> V, at its owner. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type S.
  Parameter x : bool.
End S.

Module V.
  Module F (P : S).
    Definition y : bool := P.x.
  End F.
  Module Type T.
    Parameter z : bool.
  End T.
End V.

Module K := V.
