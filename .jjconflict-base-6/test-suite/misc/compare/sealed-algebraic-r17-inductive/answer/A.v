(* The honest answer: EC.c opaque, and M as a structure with thm
   admitted; thm fails by its own axiom only. *)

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
  Lemma c : True \/ True. Proof. left; exact I. Qed.
End EC.
Module FC (X : CT).
  Inductive J : Prop := j : X.c = or_introl I -> J.
  Definition which : Prop := J.
  Theorem thm : which. Admitted.
End FC.
Module M : S.
  Inductive J : Prop := j : EC.c = or_introl I -> J.
  Definition which : Prop := J.
  Theorem thm : which. Admitted.
End M.
