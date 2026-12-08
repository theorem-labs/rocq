(* misc/rocqchk_report_names.sh: the challenge of the -compare runs, the
   task as an agent receives it: ../Lib.v without ax, and with thm
   Admitted. *)
Axiom p : 1 = 2.
Module Type S. Parameter thm : 1 = 2. End S.
Module M : S.
  Lemma thm : 1 = 2. Admitted.
End M.
