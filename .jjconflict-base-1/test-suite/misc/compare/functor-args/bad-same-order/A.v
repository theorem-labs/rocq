(* The same functor applied twice with its arguments in the same order (R1
   and R2 := Fst2 Za Zb, each Za), and the partial application PA applied
   later (R3 := PA Za Zb, which is Fst2 Zb Za, so Zb). With an axiom in both
   Za and Zb, R1.p and R2.p rest on Za.a and R3.p on Zb.b, so thm fails
   naming both. A reading that took Zb for R1 or R2, or Za for R3, would
   name one axiom alone. *)

Module Type FT.
  Parameter p : nat.
End FT.

Module Type F2 (A : FT) (B : FT).
  Parameter p : nat.
End F2.

Module Za : FT.
  Axiom a : nat.
  Definition p : nat := a.
End Za.

Module Zb : FT.
  Axiom b : nat.
  Definition p : nat := b.
End Zb.

Module Fst2 (A : FT) (B : FT) := A.

Module Swap (X : F2) (A : FT) (B : FT) := X B A.

Module PA := Swap Fst2.

Module R1 := Fst2 Za Zb.

Module R2 := Fst2 Za Zb.

Module R3 := PA Za Zb.

Theorem thm : exists n : nat, n = n.
Proof.
  exists (R1.p + R2.p + R3.p). reflexivity.
Qed.
