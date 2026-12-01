(* misc/rocqchk_resolver_entries.sh, row w6: an
   honest library the base's rocq compile refuses and the head compiles and
   accepts. M : S is sealed; S holds a module type T with an alias N' := N
   inside it and q : N'.y = N.y, and a functor G that includes an inductive.
   M2 := M, M3 := M2, so M3 is an alias of an alias holding the module type
   T, and M3 is given to the functor L whose parameter type S declares its
   own T. coqc gives the library's resolver the alias entries M3.T -> M2.T
   and M3.G -> M2.G (row B8m) at M3's own paths. Checking L M3 against L's
   parameter type S compares M3's T, nested in an alias of an alias, with
   S's T. The base's rocq compile refuses the library with the whole-module
   resolver that the head's Subtyping.check_subtypes no longer binds ("Signature components for field T.N'.y do not
   match: the body of definitions differs"); the head compiles it and
   rocqchk accepts it. *)
Module Type S0. End S0.
Module Type SN.
  Parameter y : nat.
End SN.
Module Type S.
  Module Type T.
    Declare Module N : SN.
    Module N' := N.
    Parameter q : N'.y = N.y.
  End T.
  Module G (X : S0).
    Inductive I : Set := c.
    Definition d : I := c.
  End G.
End S.
Module M : S.
  Module Type T.
    Declare Module N : SN.
    Module N' := N.
    Parameter q : N'.y = N.y.
  End T.
  Module G (X : S0).
    Inductive I : Set := c.
    Definition d : I := c.
  End G.
End M.
Module M2 := M.
Module M3 := M2.
Module L (Y : S).
  Module GA := Y.G.
End L.
Module R := L M3.
Module Type HO.
  Declare Module P : S.
End HO.
Module L2 (Z : HO).
  Module R := L Z.P.
End L2.
