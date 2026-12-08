(* M is sealed by S, which hides g, and is the application G E of the
   sealed functor G. The comparator does not compute the fields of an
   application of a sealed functor, so it refuses every structure answer
   for the form of M and compares none of its fields one by one:
   rule (2) of eq_const_body is not asked for them, and no name of them
   is read. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module F (X : ET).
  Parameter g : True \/ True.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End F.
Module G (X : ET) : S := F X.
Module M : S := G E.
