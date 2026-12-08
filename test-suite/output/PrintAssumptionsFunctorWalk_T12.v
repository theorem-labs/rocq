Module Type FT. Parameter p : nat. End FT.
Module M : FT. Axiom m : nat. Definition p := m. End M.
Axiom unused : nat.
Definition h := M.p.
Print Assumptions h.
