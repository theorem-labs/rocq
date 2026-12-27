Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Type F2 (A : FT) (B : FT). Parameter q : nat. End F2.
Module Za : FT. Axiom a : nat. Definition p := a. End Za.
Module Zb : FT. Axiom b : nat. Definition p := b. End Zb.
Module Fst (A : FT) (B : FT) : ST. Definition q := A.p. End Fst.
Module Swap (X : F2) (A : FT) (B : FT) := X B A.
Module PA := Swap Fst.
Module F (Y : FT). Module R := Swap PA Y Zb. End F.
Module G := F Za.
Definition h := G.R.q.
Print Assumptions h.
