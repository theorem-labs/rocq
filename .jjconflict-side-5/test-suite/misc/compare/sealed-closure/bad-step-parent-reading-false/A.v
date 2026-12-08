(* bad-step-parent-reading with an axiom of False: TQI gives h the body (fun
   _ : False => 0) bot, where bot : False is the answer's axiom, while TQ2,
   G7.Q and FT2 give h the body 0; M6 := WI6 G7 EI, PP := W6 G6 EI, and R :=
   W2 PP.Q EI. thm's term names R.h. The closure descends PP's step layers
   by Q and binds Z to EI, names Top.A.bot, which the config does not
   permit, and thm fails. A closure that walked only FT2's h and G7.Q's h
   would name nothing and pass thm. *)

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

Axiom bot : False.

Module Type EI0.
End EI0.

Module EI : EI0.
End EI.

Module Type TQI.
  Definition h : nat := (fun _ : False => 0) bot.
End TQI.

Module Type TQ2.
  Definition h : nat := 0.
End TQ2.

Module Type FTI6 (X : EI0).
  Declare Module Q (Z : EI0) : TQI.
End FTI6.

Module G7 (X : EI0).
  Module Q (Z : EI0).
    Definition h : nat := 0.
  End Q.
End G7.

Module WI6 (H : FTI6) (Y : EI0) := H Y.

Module M6 := WI6 G7 EI.

Module Type FT6 (X : EI0).
  Declare Module Q (Z : EI0) : TQ2.
End FT6.

Module G6 (X : EI0) := M6.

Module W6 (H : FT6) (Y : EI0) := H Y.

Module PP := W6 G6 EI.

Module Type FT2 (X : EI0).
  Definition h : nat := 0.
End FT2.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R := W2 PP.Q EI.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) R.h).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
