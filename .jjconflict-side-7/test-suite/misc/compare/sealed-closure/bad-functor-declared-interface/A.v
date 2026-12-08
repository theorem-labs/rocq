(* bad-functor-declared-unused's route with bad-signature-check's content. U
   gives c an opaque body, h the body proj1_sig c and u : h = 1 no body; F
   declares Axiom ax : False and a c that uses it, so that proj1_sig c is 1,
   and its h is 1 and its u is eq_refl. goal_proof proves 0 = 1 from N.c and
   N.u, where N := M.F E. N is sealed (its head lies in the sealed M, and
   its type hides the bodies that F's body gives), and the closure reads its
   implementation, F's body: it walks N, names Top.A.N.ax, and thm fails. A
   closure that did not walk N would read N.c's public body and N.u's body
   eq_refl, name nothing, and pass thm. *)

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

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type U.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End U.

Module Type SD.
  Declare Module F (X : E0) : U.
End SD.

Module M : SD.
  Module F (X : E0).
    Axiom ax : False.
    Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
    Definition h : nat := 1.
    Definition u : h = 1 := eq_refl.
  End F.
End M.

Module N := M.F E.

Definition goal_proof : 0 = 1 :=
  match proj2_sig N.c with
  | or_introl e => eq_trans (eq_sym e) N.u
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
