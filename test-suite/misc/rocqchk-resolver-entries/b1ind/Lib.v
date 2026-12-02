(* misc/rocqchk_resolver_entries.sh, B1-ind: B includes A, whose field is an
   inductive, so B's resolver has the entry B.I -> A.I, an inductive equal
   to its target. *)
Unset Elimination Schemes.

Module A.
  Inductive I : Set := c1 | c2 : forall _ : I, I.
End A.

Module B.
  Include A.
End B.
