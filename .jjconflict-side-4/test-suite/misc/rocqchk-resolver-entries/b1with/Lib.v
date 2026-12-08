(* misc/rocqchk_resolver_entries.sh, B1-with: the module type XT includes
   the module Q, and S2 is XT with a constraint on d, so S2's resolver has
   the entry S2.c -> Q.c. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Q.
  Definition c : bool := true.
End Q.

Module Type XT.
  Include Q.
  Parameter d : bool.
End XT.

Module Type S2 := XT with Definition d := false.
