Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Type FSIG (X : FT). Parameter q : nat. End FSIG.
Module Z0 : FT. Definition p := 0. End Z0.
Module Zfix : FT. Axiom afix : nat. Inductive TT : Prop := tt (y := afix). Definition p : nat := match tt with tt y => y end. End Zfix.
Module FTh (X : FT) : ST. Definition q := X.p. End FTh.
Module G (X : FSIG). Module Ap (Y : FT) := X Y. End G.
Module R2 := G FTh.
Module K (V : FT) := R2.Ap Zfix.
Module R1 := G K.
Module S := R1.Ap Z0.
Definition h := S.q.
Print Assumptions h.
