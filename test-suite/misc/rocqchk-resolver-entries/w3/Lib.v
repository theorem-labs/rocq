(* misc/rocqchk_resolver_entries.sh, row w3: an
   honest library the base's rocq compile refuses and the head compiles and
   accepts. M <: S, where the signature S declares a functor F with an
   inductive I and a d : I of its own, and M's F includes B (its own I and
   d : I). Subtyping.check_subtypes compares M's F, a functor, against S's
   F, and binds M.F's own resolver, which names the included I as B.I (the
   entry M.F.I -> B.I, row B7). The base's rocq compile refuses the library
   with the whole-module resolver that the head's Subtyping.check_subtypes no longer binds ("Signature components
   for field F.I do not match: types given to constructor c differ"); the
   head compiles it and rocqchk accepts it. *)
Module Type S0. End S0.
Module B.
  Inductive I : Set := c.
  Definition d : I := c.
End B.
Module Type S.
  Module F (X : S0).
    Inductive I : Set := c.
    Parameter d : I.
  End F.
End S.
Module M <: S.
  Module F (X : S0).
    Include B.
  End F.
End M.
