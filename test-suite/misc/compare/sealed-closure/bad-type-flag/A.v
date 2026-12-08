(* A relaxed typing flag that only a seal's type carries: SGF gives h the
   body of an unguarded fixpoint applied to 0, made with the guard check
   off, and u the type IsZ h; the sealed MGF gives h the body 0 and u the
   body isz. The kernel's check of MGF.h against SGF.h computes that
   fixpoint. thm matches on MGF.u and keeps no index, so thm's term does not
   name h. The closure walks the declaration of MGF.u in SGF beside its
   implementation's, reaches SGF's h, records unsafe-fixpoint on
   Top.A.MGF.h, which no config tolerates, and thm fails. A closure that
   walked only the implementation's declaration would reach MGF's h, whose
   flags are the default, and pass thm. *)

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

Module Type SGF.
  #[bypass_check(guard)]
  Definition h : nat :=
    (fix z (n : nat) {struct n} : nat :=
       match n with 0 => 0 | S m => z (S m) end) 0.
  Parameter u : IsZ h.
End SGF.

Module MGF : SGF.
  Definition h : nat := 0.
  Definition u : IsZ h := isz.
End MGF.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) (match MGF.u with isz => 0 end)).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
