(* c5d: one opaque proof, q, read through s; t names T.Target.q. The forger gives Holder's root delta
   resolver the equivalence T.Holder.q -> T.Target.q (both names read from s and t) and points q's handle at a table
   no loaded library holds.          *)
Require T.Target.
Theorem q : Type. Proof. exact Prop. Qed.
Definition s : Type := q.
Definition t : Type := T.Target.q.
