(* As sealed-algebraic-r13-nested-app, but which is True, so no
   challenge declaration names g. *)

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
  Definition which : Prop := True.
  Theorem thm : which. Admitted.
End F0.
Module F (X : ET).
  Module Inner : S := F0 X.
End F.
Module M : SO := F E.
