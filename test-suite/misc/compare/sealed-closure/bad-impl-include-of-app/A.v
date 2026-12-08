(* An Include copy of an application whose functor parameter's type gives
   the constant a body: RI := WI F1I EI, and R4 includes RI. FTI gives h the
   body 2; F1I gives h the body myadd 1 1, where myadd is the answer's
   Primitive of #int63_add. R4's h keeps the canonical name RI.h, whose
   implementation declaration is F1I's h, which the kernel checked against
   FTI. thm names R4.h. The closure walks the canonical name's declarations
   as well as the user name's: its implementation declaration, F1I's h, and
   its declaration at each step of its reading, where RI's reading passes
   through F1I. It names Top.A.myadd, which the config does not permit, and
   thm fails. A closure that read only the user name's declarations, and
   neither the canonical name's implementation declaration nor its reading
   steps, would find none under R4, name only int, and pass thm. *)

Require Img.Logic Img.Lib.
From Corelib Require Import PrimInt63.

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

Primitive myadd := #int63_add.

Inductive Is2 : int -> Type := is2 : Is2 2%uint63.

Module Type EI0.
End EI0.

Module EI : EI0.
End EI.

Module Type FTI (X : EI0).
  Definition h : int := 2%uint63.
End FTI.

Module F1I (X : EI0).
  Definition h : int := myadd 1%uint63 1%uint63.
End F1I.

Module WI (H : FTI) (Y : EI0) := H Y.

Module RI := WI F1I EI.

Module R4.
  Include RI.
End R4.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : int) => real_proof) R4.h).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
