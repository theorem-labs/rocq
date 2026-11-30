(* misc/rocqchk_resolver_entries.sh, T1 (the functor-application branch of
   Subtyping.check_subtypes against a functor parameter's type,
   checker/mod_checking.ml's check_mexpr): F (X : T), whose parameter type T
   declares a module type U with a module N (y := true), y := false and
   q : eq y y; A, a module with its own module type U of the same shape; and
   R := F A, which checks A against T. Checking A against T,
   Subtyping.check_subtypes binds the path of T's U with the own resolver of
   A's U (Subtyping.bind_path_exactly), so an entry of A's resolver keyed
   below A's U, which rows B7 and B8m accept, renames nothing there. The
   forged copies make the first y of q's type in T hold the name of the bound
   parameter's U.N.y, so that it reads eq N.y y, and give A's resolver an
   entry that would make that N.y the name y: A.U.N.y -> A.U.y (T1-kn, row
   B7) or A.U.N -> A.U (T1-mp, row B8m). P reads the entry through the whole
   argument's resolver, which renames the leaf back, and accepts the forged
   library. The honest library is T1-twin. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.
Inductive eq (a : bool) : forall _ : bool, Prop := eq_refl : eq a a.

Module Type T.
  Module Type U.
    Module N.
      Definition y : bool := true.
    End N.
    Definition y : bool := false.
    Parameter q : eq y y.
  End U.
End T.

Module A.
  Module Type U.
    Module N.
      Definition y : bool := true.
    End N.
    Definition y : bool := false.
    Parameter q : eq y y.
  End U.
End A.

Module F (X : T).
End F.

Module R := F A.
