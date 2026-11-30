(* misc/rocqchk_resolver_entries.sh, B11-inline-none: T's x is a Parameter
   Inline, so T's resolver has the entry T.x -> Inline with no term. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type T.
  Parameter Inline x : bool.
End T.
