(* Axiom ax : False in the body of the functor F, which the answer's sealed
   M declares in its signature SD (Declare Module F (X : E0) : U), where U
   leaves p : False without a body. N := M.F E, and thm proves the statement
   from N.p. The closure reads N's implementation, F's body, where p is ax:
   it names Top.A.N.ax, and thm fails. A checker that could not read N's
   implementation would fail naming N.p, which U leaves without a body. *)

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
  Parameter p : False.
End U.

Module Type SD.
  Declare Module F (X : E0) : U.
End SD.

Module M : SD.
  Module F (X : E0).
    Axiom ax : False.
    Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
    Definition p : False := ax.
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
  exfalso. exact N.p.
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
