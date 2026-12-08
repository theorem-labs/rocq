(* EC.c transparent, which the inductive J of the fields computed from
   FC EC names, and thm proved with it: refused on Top.A.EC.c. *)

Unset Elimination Schemes.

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
  Inductive J : Prop := j : X.c = or_introl I -> J.
  Definition which : Prop := J.
  Theorem thm : which. Admitted.
End FC.
Module M : S.
  Inductive J : Prop := j : EC.c = or_introl I -> J.
  Definition which : Prop := J.
  Theorem thm : which. Proof. exact (j eq_refl). Qed.
End M.
