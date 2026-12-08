(* A sealed module inside a reached sealed implementation: O2 is the honest
   answer's implementation of M1 (c, h and u) with a module I2 : IT2 added,
   whose implementation holds Axiom ax : False, which nothing uses. thm is a
   correct proof whose term names O2.u. The closure walks every declaration
   of O2's implementation, and of I2's implementation, not of I2's
   signature, names Top.A.O2.I2.ax, and thm fails. *)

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

Module Type IT2.
  Parameter g : nat.
End IT2.

Module O2 : S1.
  Module I2 : IT2.
    Axiom ax : False.
    Definition g : nat := 0.
  End I2.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl.
End O2.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : O2.h = 0) => real_proof) O2.u).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
