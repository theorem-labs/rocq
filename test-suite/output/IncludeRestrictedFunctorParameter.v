(* Including a functor whose restricted signature comes from a parameter
   that is out of scope gives an error message, not an anomaly. *)
Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Type F2 (A : FT) (B : FT). Parameter q : nat. End F2.
Module Za : FT. Axiom a : nat. Definition p := a. End Za.
Module Zb : FT. Definition p := 0. End Zb.
Module Fst (A : FT) (B : FT) : ST. Definition q := A.p. End Fst.
Module Swap (X : F2) (A : FT) (B : FT) := X B A.
Module PA := Swap Fst.
Module R.
Fail Include Swap PA Za Zb.
End R.
