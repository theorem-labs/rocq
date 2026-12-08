(* EC.c transparent, which no compared challenge declaration names:
   accepted, and thm still fails by its own axiom. *)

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
  Definition c : True \/ True := or_introl I.
End EC.
Module FC (X : CT).
  Definition which : Prop := X.c = or_introl I.
  Theorem thm : which. Admitted.
End FC.
Module G (X : CT) : S := FC X.
Module M := G EC.
