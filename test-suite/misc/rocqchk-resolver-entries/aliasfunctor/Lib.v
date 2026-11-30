(* misc/rocqchk_resolver_entries.sh, A (the alias branch of
   Modops.strengthen_and_subst_struct): N2 := N, an alias of an alias of M,
   whose functor
   F holds a module G (x := true) and z := G.x. The forged copies give
   N2.F.z the body Other.x and give N's resolver an entry that would make
   G.x the name Other.x: N.F.G.x -> Other.x (A-kn, row B7) or the
   module-path entry N.F.G -> Other (A-mp, row B8m). The alias branch binds
   the functor's own path to an empty resolver
   (Mod_declarations.subst_module_body), so neither entry renames G.x in
   the z of the module that rocqchk computes for N2. The honest library is
   A-twin. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type T0.
End T0.

Module Other.
  Definition x : bool := false.
End Other.

Module M.
  Module F (X : T0).
    Module G.
      Definition x : bool := true.
    End G.
    Definition z : bool := G.x.
  End F.
End M.

Module N := M.
Module N2 := N.
