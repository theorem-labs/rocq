(* misc/rocqchk_resolver_entries.sh, B1-functor-app: C includes the functor
   application F A, and F includes its parameter, so C's resolver has the
   entry C.x -> A.x. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type S.
  Parameter x : bool.
End S.

Module A.
  Definition x : bool := true.
End A.

Module F (P : S).
  Include P.
End F.

Module C.
  Include F A.
End C.
