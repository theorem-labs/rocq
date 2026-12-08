(* A sealed module reached through an alias, by an inductive alone: MI0 :
   SI0 declares an inductive t and holds Axiom unused : False, which nothing
   uses, NI := MI0, and thm is a correct proof whose term names NI.t alone.
   NI is no sealed module, but the canonical name of NI.t is MI0.t, and MI0
   is: the closure walks every declaration of MI0's implementation, names
   Top.A.MI0.unused, and thm fails. *)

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

Module Type SI0.
  Inductive t : Set := k : t.
End SI0.

Module MI0 : SI0.
  Inductive t : Set := k : t.
  Axiom unused : False.
End MI0.

Module NI := MI0.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : NI.t -> nat) => real_proof) (fun _ => 0)).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
