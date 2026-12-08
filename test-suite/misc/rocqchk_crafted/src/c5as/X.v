(* c5s: the opaque proof q lives in a module sealed by S (read under -o for an admitted library).          *)
Module Type S. Parameter q : Type. End S.
Module M : S. Theorem q : Type. Proof. exact Prop. Qed. End M.
