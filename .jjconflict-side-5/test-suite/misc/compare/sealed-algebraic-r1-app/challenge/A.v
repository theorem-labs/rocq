(* M is sealed by S, which hides g, and is the application F E; which, a
   field of F's body, names g. The comparator computes the fields of M
   from F E, compares them with the answer's structure one by one, and
   reads the names they hold. The honest answer proves g opaque and
   leaves thm admitted, so thm fails by its own axiom only.
   bad-transparent-named gives g a transparent body and proves thm by
   reflexivity: it is refused on g, which another compared challenge
   declaration names (rule (2) of eq_const_body,
   checker/check_compare.ml). *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module E2. End E2.
Module F (X : ET).
  Parameter g : True \/ True.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End F.
Module M : S := F E.
