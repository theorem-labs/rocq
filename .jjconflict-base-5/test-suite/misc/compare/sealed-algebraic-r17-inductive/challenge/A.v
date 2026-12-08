(* As sealed-algebraic-r9-argument: M is sealed by S and is the
   application FC EC. In FC's body only the constructor of the inductive
   J names the parameter's field X.c: which is J, and no constant names
   X.c (no elimination scheme is made). The fields that the comparator
   computes from FC EC name EC.c through J alone. The honest answer
   proves EC.c opaque and leaves thm admitted, so thm fails by its own
   axiom only. bad-transparent-named gives EC.c a transparent body and
   proves thm with it: it is refused on EC.c (rule (2) of eq_const_body,
   checker/check_compare.ml). *)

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
  Parameter c : True \/ True.
End EC.
Module FC (X : CT).
  Inductive J : Prop := j : X.c = or_introl I -> J.
  Definition which : Prop := J.
  Theorem thm : which. Admitted.
End FC.
Module M : S := FC EC.
