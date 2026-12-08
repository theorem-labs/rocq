(* EC.c transparent, which the module type T of the fields computed from
   FC EC names: refused on Top.A.EC.c. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module E2. End E2.
Module Type CT.
  Parameter c : True \/ True.
End CT.
Module EC.
  Definition c : True \/ True := or_introl I.
End EC.
Module FC (X : CT).
  Module Type T.
    Parameter p : X.c = or_introl I.
  End T.
  Definition which : Prop := True.
  Theorem thm : which. Admitted.
End FC.
Module M : S.
  Module Type T.
    Parameter p : EC.c = or_introl I.
  End T.
  Definition which : Prop := True.
  Theorem thm : which. Proof. exact I. Qed.
End M.
