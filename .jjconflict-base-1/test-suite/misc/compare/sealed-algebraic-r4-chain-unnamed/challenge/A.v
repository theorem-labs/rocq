(* As sealed-algebraic-r4-chain, but which is True: a structure answer
   is refused all the same, on g, whose body is not N2.g, and on thm,
   whose type names which, a field of M. *)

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
Module M : S := N2.
