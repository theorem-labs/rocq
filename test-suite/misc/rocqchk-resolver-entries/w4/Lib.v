(* misc/rocqchk_resolver_entries.sh, row w4: an
   honest library the base's rocq compile refuses and the head compiles and
   accepts. N2 := N, N := M, M holding a module type U; N2 is given to a
   functor L whose parameter type S declares its own U. coqc gives the
   library's resolver the alias entry N2.U -> N.U (row B8m) at N2's own
   path. Checking L N2 against L's parameter type S compares N2's U, nested
   in an alias, with S's U. The base's rocq compile refuses the library
   with the whole-module resolver that the head's Subtyping.check_subtypes no longer binds ("Signature components
   for field U.y do not match"); the head compiles it and rocqchk accepts
   it. *)
Module Type S.
  Module Type U.
    Parameter x : nat.
    Parameter y : x = x.
  End U.
End S.
Module M.
  Module Type U.
    Parameter x : nat.
    Parameter y : x = x.
  End U.
End M.
Module N := M.
Module N2 := N.
Module L (Y : S).
End L.
Module R := L N2.
Module R1 := L N.
Module R0 := L M.
