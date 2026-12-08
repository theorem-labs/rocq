(* As sealed-algebraic-r12-in-modtype, but which is True, so no
   challenge declaration names g. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module F (X : ET).
  Parameter g : True \/ True.
  Definition which : Prop := True.
  Theorem thm : which. Admitted.
End F.
Module Type T.
  Module Inner : S := F E.
End T.
Declare Module M : T.
