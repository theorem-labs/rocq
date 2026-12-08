(* bad-za-axiom's route through a functor whose entries bind more than 64
   parameters: S (A) (B) (P1) ... (P62) (X) := X B A, PA (A0) (B0) := S A0
   B0 Zd ... Zd Fst2, and R := S Za Zb Zd ... Zd PA, so R is PA Zb Za, which
   is Fst2 Za Zb, Za. A reading whose bindings were composed would, past 64
   of them, keep the first entry's A and B in the second and read Zb. *)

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

Module Zd : FT.
  Definition p : nat := 0.
End Zd.

Module Fst2 (A : FT) (B : FT) := A.

Module S (A : FT) (B : FT) (P1 : FT) (P2 : FT) (P3 : FT) (P4 : FT) (P5 : FT)
  (P6 : FT) (P7 : FT) (P8 : FT) (P9 : FT) (P10 : FT) (P11 : FT) (P12 : FT)
  (P13 : FT) (P14 : FT) (P15 : FT) (P16 : FT) (P17 : FT) (P18 : FT) (P19 :
  FT) (P20 : FT) (P21 : FT) (P22 : FT) (P23 : FT) (P24 : FT) (P25 : FT) (P26
  : FT) (P27 : FT) (P28 : FT) (P29 : FT) (P30 : FT) (P31 : FT) (P32 : FT)
  (P33 : FT) (P34 : FT) (P35 : FT) (P36 : FT) (P37 : FT) (P38 : FT) (P39 :
  FT) (P40 : FT) (P41 : FT) (P42 : FT) (P43 : FT) (P44 : FT) (P45 : FT) (P46
  : FT) (P47 : FT) (P48 : FT) (P49 : FT) (P50 : FT) (P51 : FT) (P52 : FT)
  (P53 : FT) (P54 : FT) (P55 : FT) (P56 : FT) (P57 : FT) (P58 : FT) (P59 :
  FT) (P60 : FT) (P61 : FT) (P62 : FT) (X : F2) := X B A.

Module PA (A0 : FT) (B0 : FT) := S A0 B0 Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd
  Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd
  Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd
  Fst2.

Module R := S Za Zb Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd
  Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd
  Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd Zd PA.

Theorem thm : exists n : nat, n = n.
Proof.
  exists (R.p). reflexivity.
Qed.
