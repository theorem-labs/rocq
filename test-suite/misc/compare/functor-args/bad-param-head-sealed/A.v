(* A head that is a functor parameter, bound to a sealed functor: R := Swap PA
   Za Zb with PA := Swap Fst, where Fst (A) (B) : ST is sealed, so R is Fst Za
   Zb. thm is a correct proof whose term names R.c alone, which ST gives an
   opaque body. R is sealed: its head leads, through Swap's parameter X bound to
   PA and PA's to Fst, to the sealed Fst, and its type gives c an opaque body
   that Fst's body defines. The closure reads R's implementation, Fst's body
   with A bound to Za and B to Zb: it walks R, names Top.A.R.ax, and thm fails.
   A closure that read R.c's public body alone would pass thm. *)

Module Type FT.
  Parameter p : nat.
End FT.

Module Type ST.
  Lemma c : nat.
  Proof. exact 0. Qed.
End ST.

Module Type F2 (A : FT) (B : FT).
  Lemma c : nat.
  Proof. exact 0. Qed.
End F2.

Module Za : FT.
  Definition p : nat := 1.
End Za.

Module Zb : FT.
  Definition p : nat := 0.
End Zb.

Module Fst (A : FT) (B : FT) : ST.
  Axiom ax : False.
  Definition c : nat := A.p.
End Fst.

Module Swap (X : F2) (A : FT) (B : FT) := X B A.

Module PA := Swap Fst.

Module R := Swap PA Za Zb.

Theorem thm : exists n : nat, n = n.
Proof.
  exists (R.c). reflexivity.
Qed.
