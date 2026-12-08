(* misc/rocqchk_resolver_entries.sh, BadConst: the constant cc has the type
   relind (in Set), so coqc stores it with relevance Relevant. B includes A,
   so B's resolver has the honest entry B.x -> A.x. The forged copy renames
   the leaf relind in cc's stored type to the SProp inductive spind, whose
   relevance is Irrelevant; that no longer matches cc's stored relevance, and
   rocqchk refuses the constant with Mod_checking.BadConstant. *)
Unset Elimination Schemes.
Inductive relind : Set := relc.
Inductive spind : SProp :=.
Definition cc : relind := relc.

Module A.
  Definition x : Set := relind.
End A.

Module B.
  Include A.
End B.
