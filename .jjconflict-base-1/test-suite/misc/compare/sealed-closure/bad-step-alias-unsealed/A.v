(* A step with no arguments under an unsealed application: TN gives h the
   body myadd 1 1, FTI (X : EI0) declares N : TN, M0 gives h the body 2, F1
   (X : EI0) defines N := M0, WI (H : FTI) (Y : EI0) := H Y, P := WI F1 EI,
   TR gives h the body 2, and R : TR := P.N. P is not sealed: its type,
   FTI's body, gives N.h a body, so it hides nothing, and its head WI is not
   sealed; so no seal walk reaches P.N.h. R's reading passes through the
   step P.N, with no arguments, then M0. P's implementation is apart from
   its type (Algebraic), and P's type, descended to N, gives TN's h := myadd
   1 1; so do P's own step layers descended to N (WI's type, and FTI, the
   declared type of WI's parameter H that F1 is reached through). thm's term
   names R.h. The closure walks R.h's declarations at the step P.N, names
   Top.A.myadd, which the config does not permit, and thm fails. A closure
   that skipped steps with no arguments (TR's h and M0's h := 2 only) would
   name only int, which the config permits, and pass thm. *)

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

Module Type EI0.
End EI0.

Module EI : EI0.
End EI.

Module Type TN.
  Definition h : int := myadd 1%uint63 1%uint63.
End TN.

Module Type FTI (X : EI0).
  Declare Module N : TN.
End FTI.

Module M0.
  Definition h : int := 2%uint63.
End M0.

Module F1 (X : EI0).
  Module N := M0.
End F1.

Module WI (H : FTI) (Y : EI0) := H Y.

Module P := WI F1 EI.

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
