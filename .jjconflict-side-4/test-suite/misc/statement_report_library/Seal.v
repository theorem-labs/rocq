(* Objects for misc/statement_report_library.sh: the library, compiled as
   LibS in the checker's own user-contrib, and as LibL and LibF outside it,
   which user-contrib reaches only through a link. The kernel's check of
   MA's signature rests on MA's axiom ax, which no term names. *)

Module Type SA.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End SA.

Module MA : SA.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End MA.
