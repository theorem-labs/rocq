(* misc/rocqchk_resolver_entries.sh, NotCtor-ok and NotCtor: ind is an
   inductive whose one constructor c has the type ind; other is a second,
   parameterless inductive. coqc stores c's constructor type with ind as a
   global reference, which to_entry abstracts back to the block's variable.
   The forged copy renames the leaf ind in c's stored constructor type
   (user_lc1) to other, so the stored block's constructor no longer ends in
   its inductive type, and rocqchk refuses it with Type_errors.InductiveError
   (NotConstructor). B includes A, so B's resolver has the honest entry
   B.x -> A.x. *)
Unset Elimination Schemes.
Inductive other : Prop := .
Inductive ind : Prop := c : ind.

Module A.
  Definition x : Prop := ind.
End A.

Module B.
  Include A.
End B.
