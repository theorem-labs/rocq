(* C2: R is the functor application Id Z sealed by S; the forger makes its
   MEapply spine cyclic (e = MEapply (e, Z)). *)
Module Type S. Parameter q : Type. End S.
Module Z. Definition q := Prop. End Z.
Module Id (Y : S) : S := Y.
Module R : S := Id Z.
Definition s := R.q.
