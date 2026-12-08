(* An answer's primitive that only a sealed implementation's inductive arity
   names: MVA2 : SVA2 declares w with arity (fun _ : Is2 (myadd 1 1) => Set)
   is2 and v := 0, and thm names MVA2.v. The closure walks MVA2's
   implementation, including w's mind_user_arity, names Top.A.myadd, and thm
   fails. A closure that walked only mind_arity_ctxt would name nothing and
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

Module Type SVA2.
  Parameter v : nat.
End SVA2.

Module MVA2 : SVA2.
  Inductive w : (fun _ : Is2 (myadd 1%uint63 1%uint63) => Set) is2 := mkw : w.
  Definition v : nat := 0.
End MVA2.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) MVA2.v).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
