(* An answer's primitive that only an implementation's inductive declaration
   names, where the functor parameter's type keeps the inductive: RII := WII
   FII EII, where WII (H : FTII) (Y : EII0) := H Y. FTII gives the
   constructor mkw of w the argument type Is2 2; FII gives it Is2 (myadd 1
   1). The kernel's check of FII against FTII computes myadd 1 1. RII's type
   keeps w with default flags and hides nothing, so RII is not sealed. thm's
   term matches on RII.mkw is2 and keeps the match with exact. The closure
   selects RII.w's public declaration and also walks its implementation
   declaration in the implementation view, names Top.A.myadd, which the
   config does not permit, and thm fails. A closure that walked only the
   public declaration would name only int, which the config permits, and
   pass thm. *)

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

Module Type EII0.
End EII0.

Module EII : EII0.
End EII.

Module Type FTII (X : EII0).
  Inductive w : Type := mkw : Is2 2%uint63 -> w.
End FTII.

Module FII (X : EII0).
  Inductive w : Type := mkw : Is2 (myadd 1%uint63 1%uint63) -> w.
End FII.

Module WII (H : FTII) (Y : EII0) := H Y.

Module RII := WII FII EII.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) (match RII.mkw is2 with RII.mkw _ => 0 end)).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
