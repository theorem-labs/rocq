(* misc/rocqchk_resolver_entries.sh, B7 and B7m: the forged copies give A's
   resolver an entry that no alias check reads: A.F.x -> A.Z.y, a name of
   the nested functor F with a target of another label (B7-functor), and
   A.T.x -> A.W.x, a name of the nested module type T with a target that
   nothing declares (B7-modtype), which the rule of row B7 refuses; the
   module-path entry A.F -> A.G at the functor F's own path, to the
   declared functor G of another last label (B7m-functor-path), which the
   rule of row B8m accepts. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type S.
  Parameter x : bool.
End S.

Module A.
  Module F (P : S).
    Definition x : bool := true.
  End F.
  Module G (P : S).
    Definition x : bool := false.
  End G.
  Module Type T.
    Parameter x : bool.
  End T.
  Module Z.
    Definition x : bool := false.
    Definition y : bool := false.
  End Z.
End A.
