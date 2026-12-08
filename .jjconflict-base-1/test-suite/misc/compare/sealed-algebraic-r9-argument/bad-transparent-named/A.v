(* EC.c transparent, which the fields computed from FC EC name, and thm
   proved by reflexivity: refused on Top.A.EC.c. *)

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
  Definition which : Prop := X.c = or_introl I.
  Theorem thm : which. Admitted.
End FC.
Module M : S.
  Definition which : Prop := EC.c = or_introl I.
  Theorem thm : which. Proof. reflexivity. Qed.
End M.
