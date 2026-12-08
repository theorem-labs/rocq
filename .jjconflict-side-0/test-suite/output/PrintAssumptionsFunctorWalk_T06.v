Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Zb : FT. Axiom b : nat. Definition p := b. End Zb.
Module Zc : FT. Axiom c : nat. Definition p := c. End Zc.
Module G (X : FT).
  Module A (Y : FT) : ST. Definition q := X.p + Y.p. End A.
  Module B (W : FT) := A W.
End G.
Module R := G Zb. Module S := R.B Zc.
Definition e := S.q. Print Assumptions e.
