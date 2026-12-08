Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Type F3 (A : FT) (B : FT) (C : FT). Parameter q : nat. End F3.
Module Za : FT. Axiom a : nat. Definition p := a. End Za.
Module Zb : FT. Axiom b : nat. Definition p := b. End Zb.
Module Zc : FT. Axiom c : nat. Definition p := c. End Zc.
Module Snd (A : FT) (B : FT) (C : FT) : ST. Definition q := B.p. End Snd.
Module Rot (X : F3) (A : FT) (B : FT) (C : FT) := X B C A.
Module PA := Rot Snd.
Module R := Rot PA Za Zb Zc.
Definition h := R.q.
Print Assumptions h.
