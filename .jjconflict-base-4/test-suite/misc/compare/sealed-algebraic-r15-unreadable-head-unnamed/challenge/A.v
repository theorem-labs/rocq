(* As sealed-algebraic-r15-unreadable-head, but which is True: a
   structure answer is refused all the same, for the form of M. *)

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
Module G (X : ET) : S := F X.
Module M : S := G E.
