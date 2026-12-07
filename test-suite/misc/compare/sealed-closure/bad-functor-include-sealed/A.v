(* An Include of a sealed module in the body of a functor applied through a
   functor parameter: MB : SB declares Axiom bot : False, F2 includes MB,
   and R2 := W2 F2 EI, where W2 (H : FT2) (Y : EI0) := H Y. SB, MB and FT2
   give h the body 0. thm names R2.h. R2 is not sealed, and the environment
   gives R2.h the canonical name R2.h, while R2's implementation resolver
   maps R2.h to MB.h. The closure follows that target, reaches the sealed
   MB, walks its whole implementation, names Top.A.MB.bot, which the config
   does not permit, and thm fails. *)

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

Module Type SB.
  Definition h : nat := 0.
End SB.

Module MB : SB.
  Axiom bot : False.
  Definition h : nat := 0.
End MB.

Module Type EI0.
End EI0.

Module EI : EI0.
End EI.

Module Type FT2 (X : EI0).
  Definition h : nat := 0.
End FT2.

Module F2 (X : EI0).
  Include MB.
End F2.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R2 := W2 F2 EI.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) R2.h).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
