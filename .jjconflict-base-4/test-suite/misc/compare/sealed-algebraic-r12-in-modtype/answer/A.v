(* The honest answer: T's Inner as a structure, with g opaque and thm
   admitted; thm fails by its own axiom only. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module F (X : ET).
  Parameter g : True \/ True.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End F.
Module Type T.
  Module Inner : S.
    Lemma g : True \/ True. Proof. left; exact I. Qed.
    Definition which : Prop := g = or_introl I.
    Theorem thm : which. Admitted.
  End Inner.
End T.
Declare Module M : T.
