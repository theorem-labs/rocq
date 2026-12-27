(* c5: one opaque proof, q, read through s. The forgers edit its handle, its table of opaque proofs, its
   summary, its table of segments.          *)
Theorem q : Type. Proof. exact Prop. Qed.
Definition s : Type := q.
