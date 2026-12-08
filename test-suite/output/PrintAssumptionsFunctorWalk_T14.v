Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Type F2 (A : FT) (B : FT). Parameter q : nat. End F2.
Module Za : FT. Axiom a : nat. Definition p := a. End Za.
Module Zb : FT. Axiom b : nat. Definition p := b. End Zb.
Module Z0 : FT. Definition p := 0. End Z0.
Module Fst (A : FT) (B : FT) : ST. Definition q := A.p. End Fst.
Module Swap (D01 : FT) (D02 : FT) (D03 : FT) (D04 : FT) (D05 : FT) (D06 : FT) (D07 : FT) (D08 : FT) (D09 : FT) (D10 : FT) (D11 : FT) (D12 : FT) (D13 : FT) (D14 : FT) (D15 : FT) (D16 : FT) (D17 : FT) (D18 : FT) (D19 : FT) (D20 : FT) (D21 : FT) (D22 : FT) (D23 : FT) (D24 : FT) (D25 : FT) (D26 : FT) (D27 : FT) (D28 : FT) (D29 : FT) (D30 : FT) (D31 : FT) (D32 : FT) (D33 : FT) (D34 : FT) (D35 : FT) (D36 : FT) (D37 : FT) (D38 : FT) (D39 : FT) (D40 : FT) (D41 : FT) (D42 : FT) (D43 : FT) (D44 : FT) (D45 : FT) (D46 : FT) (D47 : FT) (D48 : FT) (D49 : FT) (D50 : FT) (D51 : FT) (D52 : FT) (D53 : FT) (D54 : FT) (D55 : FT) (D56 : FT) (D57 : FT) (D58 : FT) (D59 : FT) (D60 : FT) (D61 : FT) (D62 : FT) (D63 : FT) (D64 : FT) (X : F2) (A : FT) (B : FT) := X B A.
Module PA := Swap Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Fst.
Module R := Swap Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 Z0 PA Za Zb.
Definition h := R.q.
Print Assumptions h.
