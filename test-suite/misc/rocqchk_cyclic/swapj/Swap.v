(* ../src/Swap.v with the proofs of s1 and s2 exchanged. *)
Inductive B : Prop := I | J.
Lemma s1 : B. Proof. exact J. Qed.
Lemma s2 : B. Proof. exact I. Qed.
