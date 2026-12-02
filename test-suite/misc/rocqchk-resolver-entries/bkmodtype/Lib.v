(* misc/rocqchk_resolver_entries.sh, BK-modtype and its twin: the module
   type T includes A, so T's own resolver has the entry T.x -> A.x. The
   forged copy adds T.zz -> A.zz: T declares no zz. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Definition x : bool := true.
End A.

Module Type T.
  Include A.
End T.
