(* The honest answer: M as a structure whose g is transparent, which no
   challenge declaration names, and whose thm is proved; it passes. *)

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
Module M : S.
  Definition g : True \/ True := or_introl I.
  Definition which : Prop := True.
  Theorem thm : which. Proof. exact I. Qed.
End M.
