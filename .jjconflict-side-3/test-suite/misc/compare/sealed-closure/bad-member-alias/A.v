(* A member of a sealed implementation keeps its canonical name: the sealed
   Outer holds N := Source, an alias of the sealed Source, whose
   implementation declares Axiom ax : False, and thm is a correct proof
   whose term names only Outer.w. The walk of Outer's implementation reaches
   N.v, whose canonical name is Source.v, so it walks Source's
   implementation too, names Top.A.Source.ax, and thm fails. *)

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

Module Type T.
  Definition v : nat := 0.
End T.

Module Source : T.
  Axiom ax : False.
  Definition v : nat := 0.
End Source.

Module Type S.
  Parameter w : nat.
End S.

Module Outer : S.
  Module N := Source.
  Definition w : nat := 0.
End Outer.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) Outer.w).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
