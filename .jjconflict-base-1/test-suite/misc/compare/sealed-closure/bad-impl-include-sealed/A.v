(* bad-impl-include-of-app-false's Include copy in a sealed module, reached
   only through the seal walk: R5 : S5 includes RB and defines k := 0, where
   RB := WB F1B EI. FTB and S5 give h the body 0; F1B gives h the body (fun
   _ : False => 0) bot, where bot : False is the answer's axiom. thm names
   R5.k alone, so the closure reaches R5.h only when walking the sealed R5's
   implementation, in the implementation view, where R5's own declaration of
   h is the copy with the body 0 and the canonical name RB.h. The closure
   walks the implementation declaration of the canonical name RB.h whichever
   declaration it selects, reaches F1B's h, names Top.A.bot, which the
   config does not permit, and thm fails. A closure that neither checked the
   canonical name's implementation declaration in the implementation view
   nor walked its reading steps would read only declarations of h with the
   body 0, R5's copy and S5's, name nothing, and pass thm. *)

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

Module Type S5.
  Definition h : nat := 0.
  Definition k : nat := 0.
End S5.

Module R5 : S5.
  Include RB.
  Definition k : nat := 0.
End R5.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) R5.k).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
