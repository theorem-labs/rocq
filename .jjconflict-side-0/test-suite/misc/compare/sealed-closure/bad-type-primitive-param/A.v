(* bad-type-primitive through a functor parameter's type: RU := WU G0 EU,
   where WU (H : FTU) (Y : EU0) := H Y. FTU gives u the type Is2 (myadd 1 1)
   and no body; G0's body gives u the type Is2 2 and the body is2. thm
   matches on RU.u and keeps no index. The closure walks the declaration of
   RU.u in RU's type beside its implementation's, names Top.A.myadd, and thm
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

Primitive myadd := #int63_add.

Inductive Is2 : int -> Type := is2 : Is2 2%uint63.

Module Type EU0.
End EU0.

Module EU : EU0.
End EU.

Module Type FTU (X : EU0).
  Parameter u : Is2 (myadd 1%uint63 1%uint63).
End FTU.

Module G0 (X : EU0).
  Definition u : Is2 2%uint63 := is2.
End G0.

Module WU (H : FTU) (Y : EU0) := H Y.

Module RU := WU G0 EU.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) (match RU.u with is2 => 0 end)).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
