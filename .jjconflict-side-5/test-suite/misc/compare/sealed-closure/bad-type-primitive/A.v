(* An answer's primitive that only a seal's type names: SI2 gives u the type
   Is2 (myadd 1 1), where myadd is the answer's Primitive of #int63_add, and
   the sealed MI2 gives u the type Is2 2 and the body is2. The kernel's
   check of MI2 against SI2 computes myadd 1 1. thm is a correct proof whose
   term matches on MI2.u and keeps no index, so thm's term does not name
   myadd. The closure walks the declaration of MI2.u in SI2 beside its
   implementation's, names Top.A.myadd, which the config does not permit,
   and thm fails. A closure that walked only the implementation's
   declaration would name only int, which the config permits, and pass thm. *)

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

Module Type SI2.
  Parameter u : Is2 (myadd 1%uint63 1%uint63).
End SI2.

Module MI2 : SI2.
  Definition u : Is2 2%uint63 := is2.
End MI2.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) (match MI2.u with is2 => 0 end)).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
