Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Type FSIG (X : FT). Parameter q : nat. End FSIG.
Module Z : FT. Axiom z : nat. Definition p := z. End Z.
Module FTh (X : FT) : ST. Definition q := X.p. End FTh.
Module Apply (X : FSIG) (Y : FT) := X Y.
Module RA1 := Apply FTh Z.
Definition f1 := RA1.q. Print Assumptions f1.
