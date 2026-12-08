(* M.Inner as a structure whose g is transparent, which the field which
   names, and whose thm is proved by reflexivity: refused on
   Top.A.M.Inner.g. *)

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
  Module Inner.
    Parameter g : True \/ True.
    Definition which : Prop := g = or_introl I.
    Theorem thm : which. Admitted.
  End Inner.
End F.
Module M : SO.
  Module Inner.
    Definition g : True \/ True := or_introl I.
    Definition which : Prop := g = or_introl I.
    Theorem thm : which. Proof. reflexivity. Qed.
  End Inner.
End M.
