(* The honest answer: M.Inner as a structure, with g opaque and thm
   admitted; thm fails by its own axiom only. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module Type SO.
  Declare Module Inner : S.
End SO.
Module F0 (X : ET).
  Parameter g : True \/ True.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End F0.
Module F (X : ET).
  Module Inner : S := F0 X.
End F.
Module M : SO.
  Module Inner : S.
    Lemma g : True \/ True. Proof. left; exact I. Qed.
    Definition which : Prop := g = or_introl I.
    Theorem thm : which. Admitted.
  End Inner.
End M.
