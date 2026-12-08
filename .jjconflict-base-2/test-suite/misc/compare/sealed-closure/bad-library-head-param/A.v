(* A head that is a functor parameter of a library's functor, bound to the
   answer's sealed functor: R := Img.Lib.LSwap PA Za Zb with PA :=
   Img.Lib.LSwap Fst, where LSwap (X) (A) (B) := X B A and Fst (A) (B) : STL
   is sealed, so R is Fst Za Zb. thm is a correct proof whose term names R.c
   alone. R is sealed twice over: its head leads, through LSwap's parameter
   X bound to PA and PA's to Fst, to the sealed Fst, and its type, F2L's,
   gives c an opaque body that its implementation, Fst's body, defines. The
   closure reads that implementation with A bound to Za and B to Zb: it
   walks R, names Top.A.R.ax, and thm fails. A closure that sealed R by
   neither would read R.c's opaque public body, name nothing, and pass thm. *)

Require Img.Logic Img.Lib.

Module Type SG.
  Parameter v : nat.
End SG.

Module G : SG.
  Parameter hidden : nat.
  Definition v : nat := 0.
End G.

Module Type S1.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 0.
End S1.

Module Type STL.
  Lemma c : nat.
  Proof. exact 0. Qed.
End STL.

Module Za : Img.Lib.FTL.
  Definition p : nat := 1.
End Za.

Module Zb : Img.Lib.FTL.
  Definition p : nat := 0.
End Zb.

Module Fst (A : Img.Lib.FTL) (B : Img.Lib.FTL) : STL.
  Axiom ax : False.
  Definition c : nat := A.p.
End Fst.

Module PA := Img.Lib.LSwap Fst.

Module R := Img.Lib.LSwap PA Za Zb.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) R.c).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
