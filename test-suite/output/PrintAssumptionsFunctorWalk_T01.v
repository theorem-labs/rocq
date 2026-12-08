Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Z : FT. Definition p := 0. End Z.
Module FTh (X : FT) : ST. Axiom a : nat. Definition q := a. End FTh.
Module Type FSIG (X : FT). Parameter q : nat. End FSIG.
Module Apply (X : FSIG) (Y : FT) := X Y.
Module AF := Apply FTh.
Module RA := Apply AF Z.
Definition f := RA.q.
Print Assumptions f.
