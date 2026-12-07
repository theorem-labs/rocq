(* M is sealed by SW with Definition k := 0, which hides g, and is the
   application FW E; the field which names g. The honest answer proves g
   opaque and leaves thm admitted, so thm fails by its own axiom only.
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
Module E2. End E2.
Module Type SW.
  Parameter k : nat.
  Parameter which : Prop.
  Parameter thm : which.
End SW.
Module FW (X : ET).
  Definition k : nat := 0.
  Parameter g : True \/ True.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End FW.
Module M : SW with Definition k := 0 := FW E.
