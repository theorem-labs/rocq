(* bad-impl-include-of-app's Include copy with an axiom of False: RB := WB
   F1B EI, and R5 includes RB. FTB gives h the body 0; F1B gives h the body
   (fun _ : False => 0) bot, where bot : False is the answer's axiom. R5's h
   keeps the canonical name RB.h, whose implementation declaration is F1B's
   h. thm names R5.h. The closure walks the canonical name's implementation
   declaration and its declaration at each step of its reading, where RB's
   reading passes through F1B, names Top.A.bot, which the config does not
   permit, and thm fails. A closure that read only the user name's
   declarations, and neither the canonical name's implementation declaration
   nor its reading steps, would find none under R5, name nothing, and pass
   thm. *)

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

Module Type FTB (X : EI0).
  Definition h : nat := 0.
End FTB.

Module F1B (X : EI0).
  Definition h : nat := (fun _ : False => 0) bot.
End F1B.

Module WB (H : FTB) (Y : EI0) := H Y.

Module RB := WB F1B EI.

Module R5.
  Include RB.
End R5.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) R5.h).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
