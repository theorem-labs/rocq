(* misc/rocqchk_name_parts.sh, row A6-recarg-include-fix: honest,
   test-suite/coqchk/include.v with a recursive I and, in M after the
   Include, a fixpoint over the included type, whose guard reads the
   stored recursive-argument tree of M's I (user part M.I, canonical part
   N.I). N's elimination schemes, fixpoints over N.I, are included in M
   too. *)
Module Type S.
End S.

Module N.
Inductive I := i0 : I | i1 : I -> I.
End N.

Module M : S.
  Include N.
  Fixpoint f (x : I) : nat := match x with i0 => 0 | i1 y => S (f y) end.
End M.
