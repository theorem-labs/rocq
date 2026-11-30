(* misc/rocqchk_resolver_entries.sh, B8r, compiled with
   -allow-rewrite-rules: B includes A, which declares the symbol f and the
   rewrite rules r, so B's resolver has the entry B.r -> A.r at the label of
   a rewrite-rules field (B8r-include). The forged copies retarget it to
   Z.r (B8r-forged), which nothing declares, or to D.r (B8r-rules), a
   definition. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Symbol f : forall _ : bool, bool.
  Rewrite Rules r :=
  | f true => false.
End A.

Module B.
  Include A.
End B.

Module D.
  Definition r : bool := true.
End D.
