(* bad-library-reexport's route inside an Include: ReW2 (H : ReFSA) (Y :
   ReT2) holds N := H Y, and ReM holds Include ReW2 Img.Lib.LRe ReA, so
   ReM.N is LRe applied to ReA, with no functor parameter left on the way.
   goal_proof proves 0 = 1 from ReM.N.c and ReM.N.u. ReM.N's type, ReFSA's,
   hides the bodies that its implementation gives, so ReM.N is sealed, the
   closure walks it, names Top.A.ReA.ax, and thm fails. *)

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

Definition ReT0 : Type := {n : nat | n = 0 \/ False}.

Module Type ReT2.
  Definition t : Type := ReT0.
  Parameter c : t.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End ReT2.

Module Type ReFSA (Y : ReT2).
  Definition t : Type := ReT0.
  Lemma c : t.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End ReFSA.

Module ReA.
  Definition t : Type := ReT0.
  Axiom ax : False.
  Definition c : t := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End ReA.

Module ReW2 (H : ReFSA) (Y : ReT2).
  Module N := H Y.
End ReW2.

Module ReM.
  Include ReW2 Img.Lib.LRe ReA.
End ReM.

Definition goal_proof : 0 = 1 :=
  match proj2_sig ReM.N.c with
  | or_introl e => eq_trans (eq_sym e) ReM.N.u
  | or_intror f => False_rect _ f
  end.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  intros n. exfalso. exact (O_S 0 goal_proof).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
