(* misc/rocqchk_resolver_entries.sh, B2, B4 and B5: the forged copies give
   B's or N's resolver an entry for one of its fields.
   - B2-const, B2-ind: B.x -> A.y, B.I -> A.J (B's entries B.x -> A.x and
     B.I -> A.I, from the Include, retargeted): another label, where the
     bodies would convert and the blocks are equal but for their names;
   - B4-const, B4-ind: N.x -> A.x, N.I -> A.I: false is not true, and N.I
     has no constructor where A.I has one;
   - B5-const, B5-ind: N.x -> Z.x, N.I -> Z.I, names that nothing declares;
   - B5-const-later, B5-ind-later: N.x -> L.x, N.I -> L.I, which convert
     with N.x and equal N.I but are declared after N.
   B4-ind-leaf changes no entry: in B.K, the alias of A.K that the Include
   makes, the type T of the argument of the constructor ck becomes Z.T, a
   constant that nothing declares, in the stored field mind_nf_lc. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Definition x : bool := true.
  Definition y : bool := true.
  Inductive I : Set := ci.
  Inductive J : Set := cj.
  Definition T : Set := bool.
  Inductive K : Set := ck : forall _ : T, K.
End A.

Module B.
  Include A.
End B.

Module N.
  Definition x : bool := false.
  Inductive I : Set := .
End N.

Module L.
  Definition x : bool := false.
  Inductive I : Set := .
End L.
