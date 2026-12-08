(* misc/rocqchk_resolver_entries.sh, BR: A's resolver has no entry
   (BR-empty). The forged copy of BR-root sets its root to the library's
   path, which is not A's. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Definition x : bool := true.
End A.
