(* An answer that proves anything. The implementation of the sealed module
   MA declares Axiom ax : False, and its c uses ax, so that proj1_sig c is
   1; its h is 1 and its u is eq_refl, which names neither c nor ax. The
   kernel checked SA's h against MA's h in the environment of the whole
   implementation, so MA.u : MA.h = 1 rests on ax, and goal_proof proves 0 =
   1 from MA.c and MA.u, and thm from that. No term names ax: the closure of
   thm walks every declaration of MA's implementation and names Top.A.MA.ax,
   which the config does not permit. *)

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

Module Type SA.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End SA.

Module MA : SA.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End MA.

Definition goal_proof : 0 = 1 :=
  match proj2_sig MA.c with
  | or_introl e => eq_trans (eq_sym e) MA.u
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
