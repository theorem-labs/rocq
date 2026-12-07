(* The sealed structure M holds Inner : S2 := FC EC, and which, a field
   of FC's body, names the parameter's field X.g. The honest answer
   keeps M as it is, proves EC.g opaque and leaves thm admitted, so thm
   fails by its own axiom only. bad-transparent-named gives M as HC EC,
   a functor of its own whose Inner, sealed by S2, defines which as
   EC.g = or_introl I and proves thm by reflexivity, and gives EC.g a
   transparent body. The comparator compares the structure of M against
   the fields computed from HC EC, and Inner's FC EC against a
   structure, so it reads the fields computed from FC EC, where which
   names EC.g: the answer is refused on EC.g (rule (2) of eq_const_body,
   checker/check_compare.ml). *)

Module Type S2.
  Parameter which : Prop.
  Parameter thm : which.
End S2.
Module Type S.
  Declare Module Inner : S2.
End S.
Module Type CT.
  Parameter g : True \/ True.
End CT.
Module EC.
  Parameter g : True \/ True.
End EC.
Module FC (X : CT).
  Definition which : Prop := X.g = or_introl I.
  Theorem thm : which. Admitted.
End FC.
Module M : S.
  Module Inner : S2 := FC EC.
End M.
