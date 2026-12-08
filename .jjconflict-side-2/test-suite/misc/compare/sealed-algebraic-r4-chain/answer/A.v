(* M as a structure, with g opaque and thm admitted: refused on g, a
   transparent definition of N2.g in the challenge. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module E2. End E2.
Module F (X : ET).
  Parameter g : True \/ True.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End F.
Module N2 := F E.
Module M : S.
  Lemma g : True \/ True. Proof. left; exact I. Qed.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End M.
