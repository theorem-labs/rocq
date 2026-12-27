(* c3: three opaque proofs, indices 0, 1 and 2 of one table; s reads the last.          *)
Theorem q0 : Type. Proof. exact Prop. Qed.
Theorem q1 : Type. Proof. exact Set. Qed.
Theorem q2 : Type. Proof. exact (Prop -> Prop). Qed.
Definition s : Type := q2.
