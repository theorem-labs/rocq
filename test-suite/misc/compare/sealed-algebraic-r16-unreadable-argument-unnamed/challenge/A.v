(* As sealed-algebraic-r16-unreadable-argument, but which is True, so
   nothing names EC.c. thm is still FC's, admitted. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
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
Module G (X : CT) : S := FC X.
Module M := G EC.
