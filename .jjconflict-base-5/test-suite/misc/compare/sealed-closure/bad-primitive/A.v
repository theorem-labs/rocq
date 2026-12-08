(* A primitive, a symbol and a primitive literal in a reached sealed
   implementation, used by nothing: MP is the honest answer's implementation
   of M1 (c, h and u) with Primitive p := #int63_add, Symbol s : nat and
   Definition d := 1%uint63 added. thm is a correct proof whose term names
   MP.u. The closure walks every declaration of MP's implementation and
   names Top.A.MP.p, Top.A.MP.s and the primitive type int. The config
   permits int, but MP.p and MP.s are hidden fields of the answer, and thm
   fails. *)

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

Module MP : S1.
  Primitive p := #int63_add.
  Symbol s : nat.
  Definition d := 1%uint63.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl.
End MP.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : MP.h = 0) => real_proof) MP.u).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
