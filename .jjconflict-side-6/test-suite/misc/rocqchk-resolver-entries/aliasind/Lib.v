(* misc/rocqchk_resolver_entries.sh, BS-alias (honest): N2 := N, an alias
   of an alias of M, whose functor F holds an inductive type I and d : I.
   coqc gives N2's resolver the entry N2.F -> N.F (row B8m, H1). rocqchk
   checks N2's stored type against the module that it computes from N,
   with that resolver. Without the binding of the nested functor's path
   (Subtyping.bind_path_exactly), the entry renames N2.F.I into N.F.I in
   the stored type and not in the computed module, whose I is N2.F.I, and
   rocqchk refuses this library, which coqc wrote. *)
Unset Elimination Schemes.

Module Type S0.
End S0.

Module M.
  Module F (X : S0).
    Inductive I : Set := c.
    Definition d : I := c.
  End F.
End M.

Module N := M.
Module N2 := N.
