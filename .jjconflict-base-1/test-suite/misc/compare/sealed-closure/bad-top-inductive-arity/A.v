(* An answer's primitive that only a top-level inductive's unreduced arity
   names: w has arity (fun _ : Is2 (myadd 1 1) => Set) is2, whose reduced
   mind_arity_ctxt is empty while its unreduced mind_user_arity computes
   myadd 1 1. thm matches on mkw and keeps the match with exact. The closure
   walks w's mind_user_arity, names Top.A.myadd, and thm fails. A closure
   that walked only mind_arity_ctxt, as Print Assumptions does, would name
   nothing and pass thm. *)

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

Inductive w : (fun _ : Is2 (myadd 1%uint63 1%uint63) => Set) is2 := mkw : w.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) (match mkw with mkw => 0 end)).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
