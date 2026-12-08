(* An answer's primitive that only an implementation's inductive arity
   names, where the functor parameter's type keeps the inductive: RIA := WIA
   FIA EIA, where WIA (H : FTIA) (Y : EIA0) := H Y. FTIA declares w : Set;
   FIA declares w with arity (fun _ : Is2 (myadd 1 1) => Set) is2, whose
   reduced mind_arity_ctxt is empty while its unreduced mind_user_arity
   computes myadd 1 1. RIA's type keeps w with default flags and hides
   nothing, so RIA is not sealed. thm matches on RIA.mkw and keeps the match
   with exact. The closure selects RIA.w's public declaration and also walks
   its implementation declaration, including mind_user_arity, names
   Top.A.myadd, which the config does not permit, and thm fails. A closure
   that walked only mind_arity_ctxt would name nothing and pass thm. *)

Require Img.Logic Img.Lib.
From Corelib Require Import PrimInt63.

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

Primitive myadd := #int63_add.

Inductive Is2 : int -> Type := is2 : Is2 2%uint63.

Module Type EIA0.
End EIA0.

Module EIA : EIA0.
End EIA.

Module Type FTIA (X : EIA0).
  Inductive w : Set := mkw : w.
End FTIA.

Module FIA (X : EIA0).
  Inductive w : (fun _ : Is2 (myadd 1%uint63 1%uint63) => Set) is2 := mkw : w.
End FIA.

Module WIA (H : FTIA) (Y : EIA0) := H Y.

Module RIA := WIA FIA EIA.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) (match RIA.mkw with RIA.mkw => 0 end)).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
