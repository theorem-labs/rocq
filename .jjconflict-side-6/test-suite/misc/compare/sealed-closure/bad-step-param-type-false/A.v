(* bad-step-param-type with an axiom of False: FT2 gives h the body (fun _ :
   False => 0) bot, where bot : False is the answer's axiom, TW and F1 give
   h the body 0, W (H : FT2) (Y : EI0) : TW := H Y, and R := W F1 EI. thm's
   term names R.h. The closure walks FT2's h at R's step F1, reached through
   W's parameter H, names Top.A.bot, which the config does not permit, and
   thm fails. A closure that walked only F1's h and TW's h would name
   nothing and pass thm. *)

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

Module Type FT2 (X : EI0).
  Definition h : nat := (fun _ : False => 0) bot.
End FT2.

Module Type TW.
  Definition h : nat := 0.
End TW.

Module W (H : FT2) (Y : EI0) : TW := H Y.

Module F1 (X : EI0).
  Definition h : nat := 0.
End F1.

Module R := W F1 EI.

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
