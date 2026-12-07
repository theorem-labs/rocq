(* M is sealed by S and is the application FC EC, and which, a field of
   FC's body, names the parameter's field X.c: the fields that the
   comparator computes from FC EC name EC.c, a constant of the
   environment's tables that no other challenge declaration names. The
   honest answer proves EC.c opaque and leaves thm admitted, so thm
   fails by its own axiom only. bad-transparent-named gives EC.c a
   transparent body and proves thm by reflexivity: it is refused on EC.c
   (rule (2) of eq_const_body, checker/check_compare.ml). *)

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
