(* As sealed-algebraic-r5-nested, but which is True, so no challenge
   declaration names g. *)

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
    Definition which : Prop := True.
    Theorem thm : which. Admitted.
  End Inner.
End F.
Module M : SO := F E.
