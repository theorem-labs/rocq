(* bad-signature-check's route with a library axiom that the config does not
   permit. The implementation of the sealed module MC gives c the body exist
   _ 1 (or_intror Img.Logic.classic); its h is 1 and its u is eq_refl, which
   names neither c nor classic. thm is a correct proof whose term names
   MC.u. The closure walks every declaration of MC's implementation, names
   Img.Logic.classic, and thm fails. *)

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

Module Type SC.
  Lemma c : {n : nat | n = 0 \/ (forall P : Prop, P \/ ~ P)}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End SC.

Module MC : SC.
  Definition c : {n : nat | n = 0 \/ (forall P : Prop, P \/ ~ P)} :=
    exist _ 1 (or_intror Img.Logic.classic).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End MC.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : MC.h = 1) => real_proof) MC.u).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
