(* M.Inner as a structure whose g is transparent, which the field which
   names, and whose thm is proved by reflexivity: refused on
   Top.A.M.Inner.g. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module Type FT (X : ET).
  Parameter which : Prop.
  Parameter thm : which.
End FT.
Module Type SFx.
  Declare Module Fx : FT.
End SFx.
Module Type SO2.
  Declare Module Hd : SFx.
  Declare Module Inner : S.
End SO2.
Module M : SO2.
  Module Hd.
    Module Fx (X : ET).
      Parameter g : True \/ True.
      Definition which : Prop := g = or_introl I.
      Theorem thm : which. Admitted.
    End Fx.
  End Hd.
  Module Inner : S.
    Definition g : True \/ True := or_introl I.
    Definition which : Prop := g = or_introl I.
    Theorem thm : which. Proof. reflexivity. Qed.
  End Inner.
End M.
