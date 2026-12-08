(* M is sealed by the empty Empty and is the application F EC. F's body
   holds the module type T, whose module H is sealed by S and has a body
   that names the parameter's field X.c, and N : T := G X. The honest
   answer gives M as a structure that includes F EC, so the comparator
   compares the fields of F EC one at a time, and keeps N := G EC, which
   it compares by its expression; H's body, in N's type, it compares by
   H's signature S alone. The answer proves the graded EC.c with
   Defined. The case guards that a Struct body in the type of a module
   that the answer keeps adds no name to the set that rule (2) of
   eq_const_body reads (checker/check_compare.ml): no compared
   declaration names EC.c, so the honest answer passes. *)

Module Type CT. Parameter c : True. End CT.
Module EC. Parameter c : True. End EC.
Module Type S. End S.
Module G (Y : CT).
  Module H : S.
    Definition hidden : Prop := Y.c = I.
  End H.
End G.
Module F (X : CT).
  Module Type T.
    Module H : S.
      Definition hidden : Prop := X.c = I.
    End H.
  End T.
  Module N : T := G X.
End F.
Module Type Empty. End Empty.
Module M : Empty := F EC.
