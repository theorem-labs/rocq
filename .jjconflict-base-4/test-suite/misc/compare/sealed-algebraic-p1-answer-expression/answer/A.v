(* The honest answer: EC.g opaque, and M as the challenge has it; thm
   fails by its own axiom only. *)

Module Type S2.
  Parameter which : Prop.
  Parameter thm : which.
End S2.
Module Type S.
  Declare Module Inner : S2.
End S.
Module Type CT.
  Parameter g : True \/ True.
End CT.
Module EC.
  Lemma g : True \/ True. Proof. left; exact I. Qed.
End EC.
Module FC (X : CT).
  Definition which : Prop := X.g = or_introl I.
  Theorem thm : which. Admitted.
End FC.
Module M : S.
  Module Inner : S2 := FC EC.
End M.
