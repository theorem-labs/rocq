(* A sealed module reached through a sealed module inside it: O3 : OT3 holds
   a sealed module I3 : IT3 and Axiom ax : False, which nothing uses, and
   thm is a correct proof whose term names O3.I3.g alone. The outermost
   sealed module on that path is O3: the closure walks every declaration of
   O3's implementation, not I3's alone, names Top.A.O3.ax, and thm fails. *)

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

Module Type IT3.
  Parameter g : nat.
End IT3.

Module Type OT3.
  Declare Module I3 : IT3.
End OT3.

Module O3 : OT3.
  Axiom ax : False.
  Module I3 : IT3.
    Definition g : nat := 0.
  End I3.
End O3.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) O3.I3.g).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
