(* misc/rocqchk_resolver_entries.sh, B10-inline-term: T's x is a Parameter
   Inline, F includes its parameter, and R := F A inlines A.x through the
   parameter's type (Modops.inline_delta_resolver), so R's resolver has the
   entry R.x -> Inline with the term A.x's body, a term rocqchk drops when
   it loads the library. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type T.
  Parameter Inline x : bool.
End T.

Module A.
  Definition x : bool := true.
End A.

Module F (P : T).
  Include P.
End F.

Module R := F A.
