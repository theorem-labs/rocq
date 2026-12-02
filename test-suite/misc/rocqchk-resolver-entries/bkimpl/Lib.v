(* misc/rocqchk_resolver_entries.sh, BK-impl and its twin: M, sealed by T,
   includes A, so the resolver of M's Struct implementation has the entry
   M.x -> A.x. The forged copy adds M.zz -> A.zz to it: M's implementation
   declares no zz. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Definition x : bool := true.
End A.

Module Type T.
  Parameter x : bool.
End T.

Module M : T.
  Include A.
End M.
