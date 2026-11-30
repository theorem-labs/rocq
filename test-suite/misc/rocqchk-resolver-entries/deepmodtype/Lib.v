(* misc/rocqchk_resolver_entries.sh, B-deep: M : S, sealed, holds a module
   type T that holds a module type U with a module N (y := true), y :=
   false and q : eq y y. Subtyping.check_subtypes binds the path of T with
   the own resolver of the implementation's T, and the path of U, below
   it, with the own resolver of the implementation's U
   (Subtyping.bind_path_exactly): the resolver of T does not reach the
   names of U. The forged copies make the first y of q's type in M's
   stored type N.y, and give the own resolver of the implementation's T an
   entry keyed below U, which no alias check reads and which would make
   N.y the name y: M.T.U.N.y -> M.T.U.y (B-deep-kn, row B7) or the
   module-path entry M.T.U.N -> M.T.U (B-deep-mp, row B8m). The honest
   library is B-deep-twin. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.
Inductive eq (a : bool) : forall _ : bool, Prop := eq_refl : eq a a.

Module Type S.
  Module Type T.
    Module Type U.
      Module N.
        Definition y : bool := true.
      End N.
      Definition y : bool := false.
      Parameter q : eq y y.
    End U.
  End T.
End S.

Module M : S.
  Module Type T.
    Module Type U.
      Module N.
        Definition y : bool := true.
      End N.
      Definition y : bool := false.
      Parameter q : eq y y.
    End U.
  End T.
End M.
