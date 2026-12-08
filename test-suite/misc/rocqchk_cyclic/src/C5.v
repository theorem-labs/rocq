(* C5: one opaque proof, q; the forger replaces it by two Cast nodes that
   point to each other. *)
Theorem q : Type. Proof. exact Prop. Qed.
Definition s : Type := q.
