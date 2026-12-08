(* bad-type-primitive inside a sealed implementation: MV : SV holds Sub :
   TSub, where TSub gives u the type Is2 (myadd 1 1) and Sub gives it Is2 2
   and the body is2, and MV.v matches on Sub.u. SV declares only v, so Sub.u
   is reached only in the implementation view. thm names MV.v. The closure
   walks the declaration of Sub.u in TSub beside Sub's, names Top.A.myadd,
   and thm fails. *)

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

Module Type TSub.
  Parameter u : Is2 (myadd 1%uint63 1%uint63).
End TSub.

Module Type SV.
  Parameter v : nat.
End SV.

Module MV : SV.
  Module Sub : TSub.
    Definition u : Is2 2%uint63 := is2.
  End Sub.
  Definition v : nat := match Sub.u with is2 => 0 end.
End MV.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) MV.v).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
