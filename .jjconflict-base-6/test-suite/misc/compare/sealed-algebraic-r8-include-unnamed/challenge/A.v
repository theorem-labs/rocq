(* As sealed-algebraic-r8-include, but which is True, so no challenge
   declaration names g. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module E2. End E2.
Module F (X : ET).
  Parameter g : True \/ True.
  Definition which : Prop := True.
  Theorem thm : which. Admitted.
End F.
Module M : S.
  Include F E.
End M.
