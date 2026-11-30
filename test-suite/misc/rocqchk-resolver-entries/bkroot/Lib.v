(* misc/rocqchk_resolver_entries.sh, BK-root and its twin: the library
   includes A, so the library's own resolver has the entry x -> A.x. The
   forged copy adds zz -> A.zz: the library declares no zz. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Definition x : bool := true.
End A.

Include A.
