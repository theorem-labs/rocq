(* bad-functor-declared-unused through an alias of the functor: FG := M.F
   and N := FG E. N's head FG names M.F, which lies in M, so N is under M's
   seal, the closure names M.unused, and thm fails. A closure that did not
   follow FG to M.F would read N.p's body from N's implementation, name
   nothing, and pass thm. *)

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
  Parameter p : True.
End U.

Module Type SD.
  Declare Module F (X : E0) : U.
End SD.

Module M : SD.
  Axiom unused : False.
  Module F (X : E0).
    Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
    Definition p : True := match c with exist _ _ _ => I end.
  End F.
End M.

Module FG := M.F.

Module N := FG E.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : True) => real_proof) N.p).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
