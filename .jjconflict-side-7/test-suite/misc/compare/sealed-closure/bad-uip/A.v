(* Definitional UIP in a reached sealed implementation: MQ is the honest
   answer's implementation of M1 (c, h and u) with an inductive seq of
   SProp, declared under Set Definitional UIP, added and used by nothing.
   thm is a correct proof whose term names MQ.u. The closure walks every
   declaration of MQ's implementation, records uip and indices-not-mattering
   on Top.A.MQ.seq, which the config does not tolerate, and thm fails; a
   config that tolerates both kinds on every object passes it. *)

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

Module MQ : S1.
  Set Definitional UIP.
  Inductive seq {A : Type} (a : A) : A -> SProp := srefl : seq a a.
  Unset Definitional UIP.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl.
End MQ.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : MQ.h = 0) => real_proof) MQ.u).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
