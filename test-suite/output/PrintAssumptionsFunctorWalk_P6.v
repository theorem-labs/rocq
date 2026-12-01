Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Type HT. Declare Module Sub : FT. End HT.
Module Ha : HT. Module Sub : FT. Definition p := 0. End Sub. End Ha.
Module Hb : HT. Module Sub : FT. Axiom b : nat. Definition p := b. End Sub. End Hb.
Module Fst (A : FT) (B : FT) : ST. Definition q := A.p. End Fst.
Module SwapSub (A : HT) (B : HT) := Fst B.Sub A.Sub.
Module R := SwapSub Ha Hb.
Definition h := R.q.
Print Assumptions h.
