(* M as a structure whose g is transparent and whose thm is proved:
   refused on g and thm, so thm fails. *)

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
Module N2 := F E.
Module M : S.
  Definition g : True \/ True := or_introl I.
  Definition which : Prop := True.
  Theorem thm : which. Proof. exact I. Qed.
End M.
