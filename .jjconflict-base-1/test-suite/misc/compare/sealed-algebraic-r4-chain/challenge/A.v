(* M is sealed by S, which hides g, and is N2, itself the unsealed
   application F E: as for the alias of a structure
   (sealed-algebraic-r3-alias). The comparator makes each field of M
   that has no transparent body a definition of N2's field, so a
   structure answer whose fields are its own is refused: on g, and on
   which and thm, which name fields of M. No field of M is left without
   a body, so rule (2) of eq_const_body is not asked for them. *)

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
Module M : S := N2.
