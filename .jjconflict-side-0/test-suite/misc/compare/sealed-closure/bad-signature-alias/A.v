(* A sealed module reached through an alias that its signature declares: SR
   declares N := Y, R : SR holds N := Y and Axiom unused : False, which
   nothing uses, and thm is a correct proof whose term names R.N.g. The
   canonical name of R.N.g is Y.g, and Y is no sealed module, but R.N.g lies
   in R, which is: the closure walks every declaration of R's
   implementation, names Top.A.R.unused, and thm fails. *)

Require Img.Logic Img.Lib.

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

Module Y.
  Definition g : nat := 0.
End Y.

Module Type SR.
  Module N := Y.
End SR.

Module R : SR.
  Module N := Y.
  Axiom unused : False.
End R.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) R.N.g).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
