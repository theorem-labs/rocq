(* bad-functor-outside's M with a correct proof of thm whose term names N.u,
   where N := M.F E: N is sealed, the closure walks its implementation, F's
   body, names Top.A.N.ax, and thm fails. *)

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

Module Type E0.
End E0.

Module E.
End E.

Module Type SMF.
  Declare Module F (X : E0) : SA.
End SMF.

Module M : SMF.
  Module F (X : E0) : SA.
    Axiom ax : False.
    Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
    Definition h : nat := 1.
    Definition u : h = 1 := eq_refl.
  End F.
End M.

Module N := M.F E.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : N.h = 1) => real_proof) N.u).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
