(* As sealed-algebraic-r2-app2, but which is True, so no challenge
   declaration names g. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module E2. End E2.
Module F2 (X : ET) (Y : ET).
  Parameter g : True \/ True.
  Definition which : Prop := True.
  Theorem thm : which. Admitted.
End F2.
Module M : S := F2 E E2.
