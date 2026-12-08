(* An answer's primitive that only a declared module of a seal's type names:
   SVN declares Sub : TSN, where TSN gives u the type Is2 (myadd 1 1), and
   v; the sealed MVN implements Sub as an unsealed structure whose u has the
   type Is2 2 and the body is2, and v as a match on Sub.u that keeps no
   index. Sub has only its own type, so the declaration of MVN.Sub.u in a
   type is SVN's, found through its declared module Sub. thm names MVN.v.
   The closure walks that declaration beside Sub's, names Top.A.myadd, and
   thm fails. *)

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

Module Type TSN.
  Parameter u : Is2 (myadd 1%uint63 1%uint63).
End TSN.

Module Type SVN.
  Declare Module Sub : TSN.
  Parameter v : nat.
End SVN.

Module MVN : SVN.
  Module Sub.
    Definition u : Is2 2%uint63 := is2.
  End Sub.
  Definition v : nat := match Sub.u with is2 => 0 end.
End MVN.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) MVN.v).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
