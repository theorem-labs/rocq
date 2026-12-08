(* M as HC EC, whose Inner proves thm by reflexivity from the
   transparent EC.g: refused on Top.A.EC.g. *)

Module Type S2.
  Parameter which : Prop.
  Parameter thm : which.
End S2.
Module Type S.
  Declare Module Inner : S2.
End S.
Module Type CT.
  Parameter g : True \/ True.
End CT.
Module EC.
  Definition g : True \/ True := or_introl I.
End EC.
Module FC (X : CT).
  Definition which : Prop := X.g = or_introl I.
  Theorem thm : which. Admitted.
End FC.
Module HC (X : CT).
  Module Inner : S2.
    Definition which : Prop := EC.g = or_introl I.
    Theorem thm : which. Proof. reflexivity. Qed.
  End Inner.
End HC.
Module M : S := HC EC.
