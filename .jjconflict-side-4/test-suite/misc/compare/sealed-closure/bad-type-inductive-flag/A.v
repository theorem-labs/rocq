(* A relaxed typing flag of an inductive in a seal's type: MVP : SVP holds
   Sub : TSubP, where TSubP declares w with positivity unchecked and Sub
   declares the same w with it checked, and MVP.v matches on Sub.mkw. SVP
   declares only v, so Sub.w is reached in the implementation view, where
   the closure selects Sub's declaration. It walks TSubP's declaration of w
   too, records assumed-positive on Top.A.MVP.Sub.w, which no config
   tolerates, and thm fails. A closure that walked TSubP's declaration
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

Module Type TSubP.
  #[bypass_check(positivity)]
  Inductive w : Type := mkw : w.
End TSubP.

Module Type SVP.
  Parameter v : nat.
End SVP.

Module MVP : SVP.
  Module Sub : TSubP.
    Inductive w : Type := mkw : w.
  End Sub.
  Definition v : nat := match Sub.mkw with Sub.mkw => 0 end.
End MVP.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) MVP.v).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
