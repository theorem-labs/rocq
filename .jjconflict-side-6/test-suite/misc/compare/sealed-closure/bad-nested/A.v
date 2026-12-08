(* bad-signature-check's route through a module inside the sealed module.
   The signature OT declares a module I : IT, where IT gives c an opaque
   body, and gives h the transparent body proj1_sig I.c and u : h = 1 no
   body. The implementation of O holds a plain module I that declares Axiom
   ax : False and a c that uses it. goal_proof proves 0 = 1 from O.I.c and
   O.u. The closure walks every declaration of O's implementation and of the
   module I inside it, names Top.A.O.I.ax, and thm fails. *)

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

Module Type IT.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
End IT.

Module Type OT.
  Declare Module I : IT.
  Definition h : nat := proj1_sig I.c.
  Parameter u : h = 1.
End OT.

Module O : OT.
  Module I.
    Axiom ax : False.
    Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  End I.
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End O.

Definition goal_proof : 0 = 1 :=
  match proj2_sig O.I.c with
  | or_introl e => eq_trans (eq_sym e) O.u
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
