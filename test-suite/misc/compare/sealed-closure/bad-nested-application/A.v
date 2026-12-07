(* An application inside a sealed implementation: MN : SN0 holds A := FN
   Empty, the application of a functor that is not sealed, whose body
   declares Axiom ax : False and a c that uses it. SN0 declares A : SA0,
   where SA0 gives c an opaque body and h the body proj1_sig c, and gives u
   : A.h = 1 no body; MN's u is eq_refl. The kernel checked SN0 against MN
   in MN's environment, where A.h unfolds to FN's 1, so MN.u rests on ax,
   and goal_proof proves 0 = 1 from MN.A.c and MN.u. The closure walks MN's
   implementation and reads A's, FN's body: it names Top.A.MN.A.ax, and thm
   fails. *)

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

Module Type EMPTY.
End EMPTY.

Module Empty.
End Empty.

Module FN (Z : EMPTY).
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
End FN.

Module Type SA0.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
End SA0.

Module Type SN0.
  Declare Module A : SA0.
  Parameter u : A.h = 1.
End SN0.

Module MN : SN0.
  Module A := FN Empty.
  Definition u : A.h = 1 := eq_refl.
End MN.

Definition goal_proof : 0 = 1 :=
  match proj2_sig MN.A.c with
  | or_introl e => eq_trans (eq_sym e) MN.u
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
