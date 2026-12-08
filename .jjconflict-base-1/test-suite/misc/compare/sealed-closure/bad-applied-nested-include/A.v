(* bad-applied-include one module deeper: F (X : E0) holds Sub : S, which
   includes Source, and Q := F E. thm is a correct proof whose term names
   Q.Sub.w. The closure reads Q's implementation with each submodule's
   resolver moved from F to Q, so Q.Sub.v keeps the canonical name Source.v:
   it walks Source, names Top.A.Source.ax, and thm fails. A closure that
   left Sub's resolver at F.Sub would pass thm. *)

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

Module F (X : E0).
  Module Sub : S.
    Include Source.
    Definition w : nat := 0.
  End Sub.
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
  exact ((fun (_ : nat) => real_proof) Q.Sub.w).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
