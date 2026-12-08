(* M := G EC, where the sealed functor G (X : CT) : S is FC X, and
   which, a field of FC's body, names the parameter's field X.c. The
   comparator does not compute the fields of an application of a sealed
   functor, so no compared challenge declaration names EC.c, and an
   answer may give it a transparent body. That gains nothing: thm is
   FC's, admitted, and a proof of it would sit in FC's body, where X.c
   is abstract. So thm fails by its own axiom whether EC.c is opaque
   (the honest answer) or transparent (bad-transparent-named), and no
   declaration is refused. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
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
Module G (X : CT) : S := FC X.
Module M := G EC.
