(* bad-signature-check's route through a library's functor that re-exports
   its parameter: R := ReW Img.Lib.LRe ReA, where ReW (H : ReFSA) (Y : ReT2)
   := H Y and LRe (X : TRE) holds Include X. ReFSA gives c an opaque body, h
   the body proj1_sig c and u : h = 1 no body; ReA's c uses Axiom ax :
   False. The kernel checked ReA against ReT2, whose h is proj1_sig c, which
   unfolds ReA.c. goal_proof proves 0 = 1 from R.c and R.u. R's type,
   ReFSA's, hides the bodies that its implementation, ReA's fields, gives,
   so R is sealed, the closure walks R's implementation, reaches ReA.c and
   names Top.A.ReA.ax, and thm fails. A closure that looked only at where
   R's head ends, in the library's LRe, would walk nothing: R.u's
   implementation is ReA.u, eq_refl, and thm would pass. *)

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

Module ReW (H : ReFSA) (Y : ReT2) := H Y.

Module R := ReW Img.Lib.LRe ReA.

Definition goal_proof : 0 = 1 :=
  match proj2_sig R.c with
  | or_introl e => eq_trans (eq_sym e) R.u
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
