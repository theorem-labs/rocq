(* misc/rocqchk_lazyopaque.sh's Dep, compiled as it compiles it (the empty
   root), so that DIFF-corpus can damage its table as that test's (u) does
   (eight bytes at offset 24 of the opaques segment). *)
Inductive T : Prop := I.
Lemma dep : T. Proof. exact I. Qed.
