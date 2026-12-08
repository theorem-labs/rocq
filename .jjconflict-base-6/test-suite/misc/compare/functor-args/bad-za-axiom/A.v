(* The honest answer with Axiom a in Za's implementation, which Za.p uses.
   R is Za, so thm rests on Za.a and fails. A reading that bound Swap's
   parameters of the first entry again in the second reads Zb, and names
   nothing. *)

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
  Definition p : nat := 0.
End Zb.

Module Fst2 (A : FT) (B : FT) := A.

Module Swap (X : F2) (A : FT) (B : FT) := X B A.

Module PA := Swap Fst2.

Module R := Swap PA Za Zb.

Theorem thm : exists n : nat, n = n.
Proof.
  exists (R.p). reflexivity.
Qed.
