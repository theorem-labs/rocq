(* An alias step with no arguments under a sealed parent: TN gives h the
   body myadd 1 1, SP declares N : TN, M0 gives h the body 2, P : SP defines
   N := M0, TR gives h the body 2, and R : TR := P.N. R's reading passes
   through the alias step P.N, then M0; P.N's declaration in the type SP of
   its sealed parent P gives h := myadd 1 1. thm's term names R.h. The
   closure climbs P.N's path at that step and descends SP to N, names
   Top.A.myadd, which the config does not permit, and thm fails. R's head
   P.N lies in the sealed P, so the closure also walks P's implementation,
   whose P.N.h has the same declaration in SP: a closure that skipped steps
   with no arguments would still name Top.A.myadd through P.N.h;
   bad-step-alias-unsealed pins the step alone. A closure that walked
   neither (TR's h and M0's h := 2 only) would name only int, which the
   config permits, and pass thm. *)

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

Module Type TN.
  Definition h : int := myadd 1%uint63 1%uint63.
End TN.

Module Type SP.
  Declare Module N : TN.
End SP.

Module M0.
  Definition h : int := 2%uint63.
End M0.

Module P : SP.
  Module N := M0.
End P.

Module Type TR.
  Definition h : int := 2%uint63.
End TR.

Module R : TR := P.N.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : int) => real_proof) R.h).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
