(* C5, sealed variant: the opaque proof q lives in a module sealed by S,
   whose opaque bodies -o reads (Mod_checking.collect_module_opaques). *)
Module Type S. Parameter q : Type. End S.
Module M : S. Theorem q : Type. Proof. exact Prop. Qed. End M.
