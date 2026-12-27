(* The library of the window rows (T1a, T1b, T2a, T2b), as
   misc/rocqchk_lazyopaque.sh's (j): ../swapj/Swap.v exchanges the proofs
   of s1 and s2, so its table of opaque proofs is just as long and just as
   correct, but its bytes differ. *)
Inductive B : Prop := I | J.
Lemma s1 : B. Proof. exact I. Qed.
Lemma s2 : B. Proof. exact J. Qed.
