(* M.Inner as a structure whose g is transparent, which the field which
   names, and whose thm is proved by reflexivity: refused on
   Top.A.M.Inner.g. *)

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
Module M : SO.
  Module Inner : S.
    Definition g : True \/ True := or_introl I.
    Definition which : Prop := g = or_introl I.
    Theorem thm : which. Proof. reflexivity. Qed.
  End Inner.
End M.
