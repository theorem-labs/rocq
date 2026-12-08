(* As sealed-algebraic-r14-seal-head, but which is True, so no challenge
   declaration names g. *)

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
      Definition which : Prop := True.
      Theorem thm : which. Admitted.
    End Fx.
  End Hd.
  Module Inner : S := Hd.Fx E.
End M.
