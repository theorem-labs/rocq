(* As sealed-algebraic-r3-alias, but which is True: a structure answer
   is refused all the same, on g, whose body is not N.g, and on thm,
   whose type names which, a field of M. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module E2. End E2.
Module N.
  Parameter g : True \/ True.
  Definition which : Prop := True.
  Theorem thm : which. Admitted.
End N.
Module M : S := N.
