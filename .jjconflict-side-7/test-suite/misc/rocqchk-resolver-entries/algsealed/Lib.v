(* misc/rocqchk_resolver_entries.sh, B12-sealed: RS : XT := G A is an
   Algebraic module sealed by XT, which includes Q, so RS's stored resolver
   (XT's, at RS) has the entry RS.c -> Q.c, while the resolver of G A,
   which rocqchk computes, has none: G's c is a definition of its own. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type S.
  Parameter x : bool.
End S.

Module A.
  Definition x : bool := true.
End A.

Module Q.
  Definition c : bool := true.
End Q.

Module Type XT.
  Include Q.
End XT.

Module G (P : S).
  Definition c : bool := Q.c.
End G.

Module RS : XT := G A.
