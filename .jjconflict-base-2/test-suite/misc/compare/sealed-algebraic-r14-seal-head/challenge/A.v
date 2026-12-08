(* The sealed structure M holds Hd, whose functor Fx defines g and
   which, and Inner : S := Hd.Fx E; S hides g, which the field which
   names. The seal SO2 declares Hd : SFx, whose Fx has neither, so the
   fields of Inner are computed from Hd as M's structure holds it, not
   as the environment holds it through the seal. The honest answer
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
  Module Inner : S := Hd.Fx E.
End M.
