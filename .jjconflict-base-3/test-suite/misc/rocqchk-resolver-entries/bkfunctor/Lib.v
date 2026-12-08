(* misc/rocqchk_resolver_entries.sh, BK-functor and its twin: F includes
   its parameter P, so the functor's own resolver has the entry F.x -> P.x.
   The forged copy adds F.zz -> A.zz: F's body declares no zz. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Definition x : bool := true.
End A.

Module Type S.
  Parameter x : bool.
End S.

Module F (P : S).
  Include P.
End F.
