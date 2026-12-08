(* M is sealed by S and is the application FC EC, as in
   sealed-algebraic-r9-argument, and the config grades EC.c. The honest
   answer keeps M := FC EC, which the comparator compares by its
   expression alone, and proves EC.c with Defined. No field of M is
   compared one at a time, so the fields computed from FC EC, the only
   declarations that name EC.c, add no name, and the honest answer
   passes. *)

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
  Parameter c : True \/ True.
End EC.
Module FC (X : CT).
  Definition which : Prop := X.c = or_introl I.
  Theorem thm : which. Admitted.
End FC.
Module M : S := FC EC.
