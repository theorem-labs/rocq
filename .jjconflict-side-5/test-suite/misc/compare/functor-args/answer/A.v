(* The honest answer: thm through R.p, which has no public body, Q.r, RH.c and
   RH.t. R's implementation is Za's, whose p is 1. Q := Plus Za applies the
   unsealed functor Plus, whose body is a structure; Q's type hides nothing that
   its implementation gives, so Q is not sealed. RH := WH FH E applies FH
   through a parameter type, FTH, that keeps each declaration of FH with the
   same body and the same typing flags, so RH's type hides nothing and RH is not
   walked whole: the axiom ax, on which e rests, is not named, since no term
   uses e. thm gives its witness with exact, which keeps the match on RH.mk
   (exists would store it reduced to 0). Neither Za, Zb nor Plus holds an
   axiom, so thm passes with no axiom. *)

Module Type FT.
  Parameter p : nat.
End FT.

Module Type F2 (A : FT) (B : FT).
  Parameter p : nat.
End F2.

Module Za : FT.
  Definition p : nat := 1.
End Za.

Module Zb : FT.
  Definition p : nat := 0.
End Zb.

Module Fst2 (A : FT) (B : FT) := A.

Module Swap (X : F2) (A : FT) (B : FT) := X B A.

Module PA := Swap Fst2.

Module R := Swap PA Za Zb.

Module Plus (A : FT).
  Definition r : nat := A.p + 1.
End Plus.

Module Q := Plus Za.

Axiom ax : False.

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type FTH (X : E0).
  Definition c : nat := 0.
  Definition e : nat := match ax with end.
  Inductive t : Type := mk : t.
End FTH.

Module FH (X : E0).
  Definition c : nat := 0.
  Definition e : nat := match ax with end.
  Inductive t : Type := mk : t.
End FH.

Module WH (H : FTH) (Y : E0) := H Y.

Module RH := WH FH E.

Theorem thm : exists n : nat, n = n.
Proof.
  exact (ex_intro (fun n => n = n)
           (R.p + Q.r + RH.c + match RH.mk with RH.mk => 0 end) eq_refl).
Qed.
