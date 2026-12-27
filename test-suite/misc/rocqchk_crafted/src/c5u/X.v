(* c5u: one opaque proof whose name holds a letter outside ASCII (qα, UTF-8), read through s.          *)
Theorem qα : Type. Proof. exact Prop. Qed.
Definition s : Type := qα.
