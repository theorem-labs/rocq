(* As sealed-algebraic-r9-argument: M is sealed by S and is the
   application FC EC. In FC's body only the module type T names the
   parameter's field X.c, and thm, about True, names nothing of it. The
   fields that the comparator computes from FC EC name EC.c through T
   alone. The honest answer proves EC.c opaque and thm, and passes.
   bad-transparent-named gives EC.c a transparent body: it is refused on
   EC.c (rule (2) of eq_const_body, checker/check_compare.ml). *)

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
  Module Type T.
    Parameter p : X.c = or_introl I.
  End T.
  Definition which : Prop := True.
  Theorem thm : which. Admitted.
End FC.
Module M : S := FC EC.
