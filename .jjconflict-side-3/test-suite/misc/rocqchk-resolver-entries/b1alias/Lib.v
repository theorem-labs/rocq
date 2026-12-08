(* misc/rocqchk_resolver_entries.sh, B1-alias: B includes A, whose x is an
   axiom, so coqc strengthens B.x into the definition A.x and gives B's
   resolver the entry B.x -> A.x. rocqchk's alias check compares B.x with
   A.x strengthened the same way. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Axiom x : bool.
End A.

Module B.
  Include A.
End B.
