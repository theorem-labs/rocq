(* Objects for misc/statement_report_sealed.sh, compiled with
   -allow-rewrite-rules: a sealed module R whose implementation holds a
   rewrite rule whose right-hand side names A.far, which nothing else
   reaches. *)

Module A.
  Axiom far : nat.
End A.

Module Type SR.
  Parameter g : nat.
End SR.

Module R : SR.
  Symbol s : nat.
  Rewrite Rule s_far := s => A.far.
  Definition g : nat := 0.
End R.

Definition rule_model : nat := R.g.
