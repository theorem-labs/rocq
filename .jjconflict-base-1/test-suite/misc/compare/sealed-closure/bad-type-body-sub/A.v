(* An answer's primitive in the body that a seal's type gives: MVB : SVB
   holds Sub : TSB, where TSB gives h the body myadd 1 1 and Sub gives it 2,
   and MVB.v names Sub.h. SVB declares only v, so Sub.h is reached in the
   implementation view, where the closure selects Sub's declaration. The
   kernel's check of Sub against TSB computes myadd 1 1. thm names MVB.v.
   The closure walks TSB's declaration of h too, its body included, names
   Top.A.myadd, and thm fails. *)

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

Module Type TSB.
  Definition h : int := myadd 1%uint63 1%uint63.
End TSB.

Module Type SVB.
  Parameter v : nat.
End SVB.

Module MVB : SVB.
  Module Sub : TSB.
    Definition h : int := 2%uint63.
  End Sub.
  Definition v : nat := (fun (_ : int) => 0) Sub.h.
End MVB.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) MVB.v).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
