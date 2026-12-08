(* The honest answer: EC.c transparent, which no challenge declaration
   names, and M as a structure whose thm is proved; it passes. *)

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
  Definition c : True \/ True := or_introl I.
End EC.
Module FC (X : CT).
  Definition which : Prop := True.
  Theorem thm : which. Admitted.
End FC.
Module M : S.
  Definition which : Prop := True.
  Theorem thm : which. Proof. exact I. Qed.
End M.
