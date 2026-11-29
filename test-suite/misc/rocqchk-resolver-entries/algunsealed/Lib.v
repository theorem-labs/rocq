(* misc/rocqchk_resolver_entries.sh, B12-unsealed and B12-forged: R := F A
   is an Algebraic module; F includes its parameter, so R's stored
   resolver has the entry R.x -> A.x. The forged copy of B12-forged
   retargets it to A2.x, which is false where R.x is A.x, true. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type S.
  Parameter x : bool.
End S.

Module A.
  Definition x : bool := true.
End A.

Module A2.
  Definition x : bool := false.
End A2.

Module F (P : S).
  Include P.
End F.

Module R := F A.
