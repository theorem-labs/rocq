(* A functor application that the answer writes of the shared library's
   sealed functor Img.Lib.LFun, whose body uses Img.Logic.classic: N :=
   Img.Lib.LFun Img.Lib.EL, and thm is a correct proof whose term names N.u.
   N is the answer's sealed module, as an application whose head is sealed,
   and the closure reads its implementation, LFun's body: it walks N, names
   Img.Logic.classic, which the config does not permit, and thm fails. *)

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

Module N := Img.Lib.LFun Img.Lib.EL.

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
