(* misc/rocqchk_resolver_entries.sh, B4-ind-omega: B includes A, so B's
   resolver has the entry B.P -> A.P for the inductive P, whose parameter
   has the type bool. The forged copy gives the parameter of B.P, in the
   stored field mind_params_ctxt, the type Omega,
   (fun x : bool => x x) (fun x : bool => x x): a term that is not typed,
   and whose reduction does not end. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Inductive P (b : bool) : Set := cp.
End A.

Module B.
  Include A.
End B.
