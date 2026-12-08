(* An answer's primitive that only a seal's inductive arity names: MVA : SVA
   holds Sub : TSubA, where TSubA declares w with arity (fun _ : Is2 (myadd
   1 1) => Set) is2 and Sub declares w : Set, and MVA.v matches on Sub.mkw.
   SVA declares only v, so Sub.w is reached only in the implementation view.
   thm names MVA.v. The closure walks Sub.w's declaration in TSubA,
   including mind_user_arity, names Top.A.myadd, and thm fails. A closure
   that walked only mind_arity_ctxt would name nothing and pass thm. *)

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

Module Type TSubA.
  Inductive w : (fun _ : Is2 (myadd 1%uint63 1%uint63) => Set) is2 := mkw : w.
End TSubA.

Module Type SVA.
  Parameter v : nat.
End SVA.

Module MVA : SVA.
  Module Sub : TSubA.
    Inductive w : Set := mkw : w.
  End Sub.
  Definition v : nat := match Sub.mkw with Sub.mkw => 0 end.
End MVA.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) MVA.v).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
