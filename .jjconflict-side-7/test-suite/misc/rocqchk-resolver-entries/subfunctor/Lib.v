(* misc/rocqchk_resolver_entries.sh, A2 (the alias into
   Subtyping.check_subtypes): N2 :=
   N, an alias of an alias of M, whose functor F holds modules G (x :=
   true) and H (x := false) and z := G.x. rocqchk checks N2's stored type
   against the module that it computes from N. Before
   Subtyping.bind_path_exactly, it renamed the names of the stored type
   with the resolver that it computes from N's, down into the body of the
   nested functor F. The forged copies give N2.F.z the body H.x and give a
   resolver an entry that would make H.x the name G.x:
   N.F.H.x -> N2.F.G.x in N's resolver (A2-kn, a name of the body of the
   nested functor N.F, row B7), the module-path entry N.F.H -> N2.F.G there
   (A2-mp, row B8m), N.F.H.x -> N.F.G.x (A2-own-kn) or N.F.H -> N.F.G
   (A2-own-mp) in the nested functor N.F's own resolver; A2-ctl changes the
   body and adds no entry. The honest library is A2-twin. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type T0.
End T0.

Module M.
  Module F (X : T0).
    Module G.
      Definition x : bool := true.
    End G.
    Module H.
      Definition x : bool := false.
    End H.
    Definition z : bool := G.x.
  End F.
End M.

Module N := M.
Module N2 := N.
