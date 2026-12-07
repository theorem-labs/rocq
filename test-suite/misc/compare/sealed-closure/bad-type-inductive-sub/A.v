(* bad-type-primitive-sub with an inductive: MVI : SVI holds Sub : TSubI,
   where TSubI gives the constructor mkw of w the argument type Is2 (myadd 1
   1) and Sub gives it Is2 2, and MVI.v builds Sub.mkw is2. SVI declares
   only v, so Sub.w is reached only in the implementation view. thm names
   MVI.v. The closure walks the declaration of Sub.w in TSubI beside Sub's,
   names Top.A.myadd, and thm fails. *)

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

Module Type TSubI.
  Inductive w : Type := mkw : Is2 (myadd 1%uint63 1%uint63) -> w.
End TSubI.

Module Type SVI.
  Parameter v : nat.
End SVI.

Module MVI : SVI.
  Module Sub : TSubI.
    Inductive w : Type := mkw : Is2 2%uint63 -> w.
  End Sub.
  Definition v : nat := match Sub.mkw is2 with Sub.mkw _ => 0 end.
End MVI.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) MVI.v).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
