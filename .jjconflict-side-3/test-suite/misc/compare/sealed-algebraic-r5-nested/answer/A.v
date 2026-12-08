(* The honest answer: M.Inner as a structure, with g opaque and thm
   admitted; thm fails by its own axiom only. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module E2. End E2.
Module Type SO.
  Declare Module Inner : S.
End SO.
Module F (X : ET).
  Module Inner.
    Parameter g : True \/ True.
    Definition which : Prop := g = or_introl I.
    Theorem thm : which. Admitted.
  End Inner.
End F.
Module M : SO.
  Module Inner.
    Lemma g : True \/ True. Proof. left; exact I. Qed.
    Definition which : Prop := g = or_introl I.
    Theorem thm : which. Admitted.
  End Inner.
End M.
