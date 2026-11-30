(* Queries across a module close and a section close. Once a module sealed
   by a signature is closed, the environment holds only its signature, and a
   query reaches the axioms of its body through the module's implementation;
   a section discharges its constants under the names they had inside it,
   over the section's variables. Both change how a query reaches its answer,
   under names that were queried before.

   The (*NOREUSE*) marks are where the control arm of
   print-assumptions-memo-stale.sh puts a definition of its own, which
   changes the environment and so leaves every query a walk without reuse. *)

Axiom ax1 : nat.
Axiom ax2 : nat.

Module Type T.
  Parameter p : nat.
End T.

Module M : T.
  Definition p : nat := ax1.
  Definition q : nat := p.
  (*NOREUSE*) Print Assumptions p.
  (*NOREUSE*) Print Assumptions q.
  (*NOREUSE*) Print Assumptions p.
End M.

(*NOREUSE*) Print Assumptions M.p.
(*NOREUSE*) Print Assumptions M.p.

(* The same query inside another module. Opening a module changes the
   current module path without changing the environment. Since the fix of
   rocq-prover/rocq#22533, a sealed constant of the enclosing file is looked
   up through its module's implementation from inside an open module too, so
   these queries answer as they do outside it. *)
Module Inside.
  (*NOREUSE*) Print Assumptions M.p.
  (*NOREUSE*) Print Assumptions M.p.
End Inside.

(*NOREUSE*) Print Assumptions M.p.

Module N.
  Definition u : nat := ax2.
  (*NOREUSE*) Print Assumptions u.
  (*NOREUSE*) Print Assumptions u.
End N.

(*NOREUSE*) Print Assumptions N.u.
(*NOREUSE*) Print Assumptions N.u.

Section S.
  Variable v : nat.
  Let l : nat := ax1.
  Definition s : nat := v + l.
  Definition t : nat := s + ax2.
  (*NOREUSE*) Print Assumptions s.
  (*NOREUSE*) Print Assumptions t.
  (*NOREUSE*) Print Assumptions s.
End S.

(*NOREUSE*) Print Assumptions s.
(*NOREUSE*) Print Assumptions t.
(*NOREUSE*) Print Assumptions s.
