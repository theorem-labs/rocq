(* The honest answer: M.Inner as a structure whose g is transparent,
   which no challenge declaration names, and whose thm is proved; it
   passes. *)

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
  Module Inner : S.
    Definition g : True \/ True := or_introl I.
    Definition which : Prop := True.
    Theorem thm : which. Proof. exact I. Qed.
  End Inner.
End M.
