(* One user name reached with two canonical names: MB : SB declares Axiom
   bot : False, R4 : S4 includes MB, and M_use : S_use defines v as R4.h.
   SB, MB and S4 give h the body 0. thm names M_use.v, which S_use leaves
   without a body, so the closure walks M_use's implementation, which names
   R4.h in the implementation view with the canonical name R4.h, from S4. R4
   is sealed, and walking its implementation reaches R4.h again, with the
   canonical name MB.h. The closure keys its seen sets and node caches on
   both names, so the second R4.h does not collide with the first: the
   closure reaches the sealed MB, walks its whole implementation, names
   Top.A.MB.bot, which the config does not permit, and thm fails. *)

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

Module Type SB.
  Definition h : nat := 0.
End SB.

Module MB : SB.
  Axiom bot : False.
  Definition h : nat := 0.
End MB.

Module Type S4.
  Definition h : nat := 0.
End S4.

Module R4 : S4.
  Include MB.
End R4.

Module Type S_use.
  Parameter v : nat.
End S_use.

Module M_use : S_use.
  Definition v : nat := R4.h.
End M_use.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : nat) => real_proof) M_use.v).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
