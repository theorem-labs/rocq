(* misc/rocqchk_resolver_entries.sh, B1-include and B1-self: B includes A,
   so B's resolver has the entry B.x -> A.x, a definition that converts
   with its target. B1-self adds to B's resolver the entry B.own -> B.own,
   an entry to itself. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Definition x : bool := true.
End A.

Module B.
  Include A.
  Definition own : bool := false.
End B.
