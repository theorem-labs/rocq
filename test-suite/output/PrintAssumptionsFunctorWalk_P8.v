Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Type F2 (A : FT) (B : FT). Parameter q : nat. End F2.
Module Za : FT. Axiom a : nat. Definition p := a. End Za.
Module Zb : FT. Axiom b : nat. Definition p := b. End Zb.
Module Swap (X : F2) (A : FT) (B : FT) := X B A.
Declare Module DF : F2.
Module PD := Swap DF.
Module R := Swap PD Za Zb.
Definition h := R.q.
Print Assumptions h.
