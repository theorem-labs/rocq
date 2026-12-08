(* The honest answer: M.Inner as a structure whose g is transparent,
   which no challenge declaration names, and whose thm is proved; it
   passes. *)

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
Module M : SO.
  Module Inner : S.
    Definition g : True \/ True := or_introl I.
    Definition which : Prop := True.
    Theorem thm : which. Proof. exact I. Qed.
  End Inner.
End M.
