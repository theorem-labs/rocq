(* As sealed-algebraic-r9-argument, but which is True, so no challenge
   declaration names EC.c. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module E2. End E2.
Module Type CT.
  Parameter c : True \/ True.
End CT.
Module EC.
  Parameter c : True \/ True.
End EC.
Module FC (X : CT).
  Definition which : Prop := True.
  Theorem thm : which. Admitted.
End FC.
Module M : S := FC EC.
