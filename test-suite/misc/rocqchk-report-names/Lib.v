(* misc/rocqchk_report_names.sh: the library fixture.
   The config of the -compare runs permits the axiom p. The axiom
   ax is declared only in the implementation of M, which the module type S
   seals, and thm's proof, @proj2 _ _ (@conj _ _ p ax), names p, then ax.
   R3-forged gives that ax the user part of p. *)
Axiom p : 1 = 2.
Module Type S. Parameter thm : 1 = 2. End S.
Module M : S.
  Axiom ax : 1 = 2.
  Lemma thm : 1 = 2. Proof. exact (proj2 (conj p ax)). Qed.
End M.
