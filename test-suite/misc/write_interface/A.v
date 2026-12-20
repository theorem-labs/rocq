(* The import of misc/write_interface.sh: the axiom [secret] is used only
   inside the opaque proof of [a_lemma]. *)

Axiom secret : 0 = 0 -> True.

Definition a_def := 42.

Lemma a_lemma : True.
Proof. exact (secret eq_refl). Qed.

Ltac a_tac := exact a_lemma.

Notation "'a_note'" := a_def.
