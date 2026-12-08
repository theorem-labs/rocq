(* The sealed structure M holds Inner : S := F E, a sealed application
   in a sealed structure; S hides g, which the field which names. The
   honest answer proves g opaque and leaves thm admitted, so thm fails
   by its own axiom only. bad-transparent-named gives g a transparent
   body and proves thm by reflexivity: it is refused on g, which another
   compared challenge declaration names (rule (2) of eq_const_body,
   checker/check_compare.ml). *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module E2. End E2.
Module Type SO.
  Declare Module Inner : S.
End SO.
Module F (X : ET).
  Parameter g : True \/ True.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End F.
Module M : SO.
  Module Inner : S := F E.
End M.
