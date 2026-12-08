(* bad-functor-declared-unused through a sealed functor that applies its
   parameter: Sw (X : FU) (A : E0) : U := X A and N := Sw M.F E, where the
   answer's sealed M declares the functor F in its signature SD and
   implements it as an alias of Outside, beside Axiom unused : False, which
   no term uses. thm is a correct proof whose term names N.p. Sw's body
   applies its parameter X, bound to M.F, so N's head is read through Sw as
   M.F, which lies in M, and N is under M's seal: the closure walks M's
   implementation, names M.unused, and thm fails. A closure that stopped at
   the sealed head Sw would read N as Outside, name nothing, and pass thm. *)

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

Module Type FU (A : E0).
  Include U.
End FU.

Module Outside.
    Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
    Definition p : True := match c with exist _ _ _ => I end.
End Outside.

Module Type SD.
  Declare Module F (X : E0) : U.
End SD.

Module M : SD.
  Axiom unused : False.
  Module F (X : E0) := Outside.
End M.

Module Sw (X : FU) (A : E0) : U := X A.

Module N := Sw M.F E.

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
