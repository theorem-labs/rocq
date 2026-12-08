(* A relaxed typing flag of a seal's type, on a declaration the closure does
   not select: SGF2 gives u the type IsZ (an unguarded fixpoint applied to
   0), declared with the guard check off, and the sealed MGF2 gives u the
   type IsZ 0 and the body isz. The kernel's check of MGF2 against SGF2
   computes that fixpoint. thm matches on MGF2.u and keeps no index; MGF2.u
   has no public body, so the closure selects its implementation's
   declaration, whose flags are the default. The closure walks SGF2's
   declaration of u too, records unsafe-fixpoint on Top.A.MGF2.u, which no
   config tolerates, and thm fails. A closure that walked SGF2's declaration
   without its flags would pass thm. *)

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

Inductive IsZ : nat -> Type := isz : IsZ 0.

Unset Guard Checking.

Module Type SGF2.
  Parameter u : IsZ ((fix z (n : nat) {struct n} : nat :=
                        match n with 0 => 0 | S m => z (S m) end) 0).
End SGF2.

Set Guard Checking.

Module MGF2 : SGF2.
  Definition u : IsZ 0 := isz.
End MGF2.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) (match MGF2.u with isz => 0 end)).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
