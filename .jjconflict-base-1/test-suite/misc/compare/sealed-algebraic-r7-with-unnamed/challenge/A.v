(* As sealed-algebraic-r7-with, but which is True, so no challenge
   declaration names g. *)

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
  Definition which : Prop := True.
  Theorem thm : which. Admitted.
End FW.
Module M : SW with Definition k := 0 := FW E.
