(* misc/rocqchk_resolver_entries.sh, B (the module-type branch of
   Subtyping.check_subtypes):
   M : S, sealed, holds a module type T with a module N (y := true), y :=
   false and q : eq y y. rocqchk checks M's Struct implementation against
   M's stored type. Before Subtyping.bind_path_exactly, it renamed the
   names of the stored type with the implementation's resolver, down into
   the nested module type T. The forged copies make the first y of q's
   type in M's stored type N.y, so that it reads eq N.y y, and give a
   resolver an entry that would make N.y the name y:
   M.T.N.y -> M.T.y in the resolver of M's implementation (B-kn, a name of
   the nested module type M.T, row B7), the module-path entry M.T.N -> M.T
   there (B-mp, row B8m), M.T.N.y -> M.T.y (B-own-kn) or M.T.N -> M.T
   (B-own-mp) in the own resolver of the implementation's module type T;
   B-ctl changes the type and adds no entry. The honest library is
   B-twin. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.
Inductive eq (a : bool) : forall _ : bool, Prop := eq_refl : eq a a.

Module Type S.
  Module Type T.
    Module N.
      Definition y : bool := true.
    End N.
    Definition y : bool := false.
    Parameter q : eq y y.
  End T.
End S.

Module M : S.
  Module Type T.
    Module N.
      Definition y : bool := true.
    End N.
    Definition y : bool := false.
    Parameter q : eq y y.
  End T.
End M.
