(* bad-alg-functor-impl-check with an axiom of False: M := WB F1B EI, where
   WB (H : FTB) (Y : EI0) := H Y, FTB gives h the body (fun _ : False => 0)
   bot, where bot : False is the answer's axiom, and F1B gives h the body 0,
   so M.h's public declaration has the body (fun _ : False => 0) bot. F2 (X
   : EI0) := M, and R := W2 F2 EI, where FT2 gives h the body 0. The
   kernel's check of F2 against FT2 converts M.h's body with 0. thm's term
   names R.h. The closure walks M.h's public declaration, names Top.A.bot,
   which the config does not permit, and thm fails. A closure that walked
   only FT2's h and F1B's h would name nothing and pass thm. *)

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
  Definition h : nat := (fun _ : False => 0) bot.
End FTB.

Module F1B (X : EI0).
  Definition h : nat := 0.
End F1B.

Module WB (H : FTB) (Y : EI0) := H Y.

Module M := WB F1B EI.

Module Type FT2 (X : EI0).
  Definition h : nat := 0.
End FT2.

Module F2 (X : EI0) := M.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R := W2 F2 EI.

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
