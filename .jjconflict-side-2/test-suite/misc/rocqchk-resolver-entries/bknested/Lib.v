(* misc/rocqchk_resolver_entries.sh, BK-nested and its twin: O.B includes
   A, so the nested module O.B's own resolver has the entry O.B.x -> A.x.
   The forged copy adds O.B.zz -> A.zz: O.B declares no zz. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Definition x : bool := true.
End A.

Module O.
  Module B.
    Include A.
  End B.
End O.
