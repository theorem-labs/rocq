(* misc/rocqchk_name_parts.sh, row A6-recarg-include: honest, the text of
   test-suite/coqchk/include.v (rocq-prover/rocq#5747). M, sealed by S,
   includes N: the inductive I of M's implementation has the user part M.I
   and the canonical part N.I, and so has the label of its stored
   recursive-argument tree. checker/checkInductive.ml's comment on
   eq_recarg_type names include.v. *)
Module Type S.
End S.

Module N.
Inductive I := .
End N.

Module M : S.
  Include N.
End M.
