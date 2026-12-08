(* M is sealed by SO, which declares Inner : S, and is the application
   F E, whose body holds Inner : S := F0 X; S hides g, which the field
   which names. Among the fields computed from F E is a sealed
   application, whose own fields are computed in turn. The honest answer
   proves g opaque and leaves thm admitted, so thm fails by its own
   axiom only. bad-transparent-named gives g a transparent body and
   proves thm by reflexivity: it is refused on g, which another compared
   challenge declaration names (rule (2) of eq_const_body,
   checker/check_compare.ml). *)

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
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End F0.
Module F (X : ET).
  Module Inner : S := F0 X.
End F.
Module M : SO := F E.
