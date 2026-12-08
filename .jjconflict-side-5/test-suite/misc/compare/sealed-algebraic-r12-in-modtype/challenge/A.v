(* The module type T holds Inner : S := F E, and M is declared of type
   T; S hides g, which the field which names. Inner is reached through a
   declared module's type. The honest answer proves g opaque and leaves
   thm admitted, so thm fails by its own axiom only.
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
Module Type T.
  Module Inner : S := F E.
End T.
Declare Module M : T.
