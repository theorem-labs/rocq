(* misc/rocqchk_resolver_entries.sh, BS-with (honest): why
   Subtyping.check_subtypes binds the path of a nested functor with the
   functor's own resolver, and not with an empty one. T' is T with Module
   F := G, where the functor G includes B, so G's resolver has G.I -> B.I,
   and T''s resolver and the resolver of T'.F both have T'.F.I -> B.I
   (Mod_typing.check_with_mod). A : T' is given to the functor L, whose
   parameter type T2 declares a functor F with an inductive type I of its
   own and d : I: A is a subtype of T2 only when the names of T2's F are
   renamed with A.F's resolver, which makes I the name B.I. *)
Unset Elimination Schemes.

Module Type S0.
End S0.

Module B.
  Inductive I : Set := c.
  Definition d : I := c.
End B.

Module G (X : S0).
  Include B.
End G.

Module Type TX.
  Inductive I : Set := c.
  Parameter d : I.
End TX.

Module Type T.
  Declare Module F (X : S0) : TX.
End T.

Module Type T' := T with Module F := G.

Module A : T'.
  Module F := G.
End A.

Module Type T2.
  Declare Module F (X : S0) : TX.
End T2.

Module L (Y : T2).
End L.

Module R := L A.
