(* A sealed module that only an implementation reaches: Q's implementation
   holds Axiom unused : False, which nothing uses, and P is the honest
   answer's implementation of M1 (c, h and u) with a field k := Q.z added.
   thm is a correct proof whose term names P.u. The closure walks every
   declaration of P's implementation, reaches Q.z from P.k, walks every
   declaration of Q's implementation, names Top.A.Q.unused, and thm fails. *)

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

Module Type SQ.
  Parameter z : nat.
End SQ.

Module Q : SQ.
  Axiom unused : False.
  Definition z : nat := 0.
End Q.

Module P : S1.
  Definition k : nat := Q.z.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl.
End P.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : P.h = 0) => real_proof) P.u).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
