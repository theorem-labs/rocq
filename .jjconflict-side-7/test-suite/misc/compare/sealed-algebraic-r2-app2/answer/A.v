(* The honest answer: M as a structure, with g opaque and thm admitted;
   thm fails by its own axiom only. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module E2. End E2.
Module F2 (X : ET) (Y : ET).
  Parameter g : True \/ True.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End F2.
Module M : S.
  Lemma g : True \/ True. Proof. left; exact I. Qed.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End M.
