(* A sealed functor whose body includes the answer's sealed Source, whose
   implementation holds Axiom ax : False that no term uses: F (X : E0) : S,
   and Q := F E. thm is a correct proof whose term names Q.w. Q is sealed,
   and the closure reads its implementation, F's body, with F's own
   resolver, so its v keeps the canonical name Source.v: it walks Source,
   names Top.A.Source.ax, and thm fails. A closure that read Q with the
   resolver of Q's signature would give v the name Q.v, walk only Q, and
   pass thm. *)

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

Module Type E0.
End E0.

Module E : E0.
End E.

Module F (X : E0) : S.
  Include Source.
  Definition w : nat := 0.
End F.

Module Q := F E.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) Q.w).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
