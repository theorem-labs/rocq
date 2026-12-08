(* The sealed functor G (X : ET) : S is the application F X, and
   M := G E; S hides g, which the field which names. The fields of G are
   computed with its parameter X. The honest answer proves g opaque and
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
Module F (X : ET).
  Parameter g : True \/ True.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End F.
Module G (X : ET) : S := F X.
Module M := G E.
