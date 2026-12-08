(* A functor's parameter bound to an argument whose field comes from an
   Include: Alias includes the answer's sealed Real, whose implementation
   holds Axiom ax : False, and Q := Plus Alias, where Plus (A : T) : SR has
   r := A.v. thm is a correct proof whose term names Q.r. The closure binds
   A to Alias with Alias's resolver, so A.v becomes Alias.v with the
   canonical name Real.v: it walks Real, names Top.A.Real.ax, and thm fails.
   A closure that bound A with no resolver, and did not follow the canonical
   name Real.v that Alias's implementation resolver gives Alias.v, would
   name nothing and pass thm. *)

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

Module Real : T.
  Axiom ax : False.
  Definition v : nat := (fun (_ : False) => 0) ax.
End Real.

Module Alias.
  Include Real.
End Alias.

Module Type SR.
  Parameter r : nat.
End SR.

Module Plus (A : T) : SR.
  Definition r : nat := A.v.
End Plus.

Module Q := Plus Alias.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) Q.r).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
