(* bad-param-primitive reached through a sibling field R.d: R := WP F1 EP,
   where WP (H : FTP) (Y : E0P) := H Y, F1 holds Primitive p := #int63_add,
   h := 2 and d := 2, and FTP gives p an opaque body, h the body p 1 1 and d
   the body 2. The kernel's check of F1 against FTP computes h through p.
   thm is a correct proof whose term names R.d alone. Every declaration of
   R.d on the public, implementation and step paths gives 2 and names only
   int, which the config permits. R's type shows h and d and drops nothing,
   and leaves p opaque where its implementation gives the primitive, so R is
   sealed: the closure walks R's whole implementation, reaches R.p, names
   Top.A.R.p, which the config does not permit, and thm fails. A closure
   that took a primitive as no body would not seal R, would walk only R.d's
   declarations, name only int, and pass thm. *)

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

Module Type E0P.
End E0P.

Module EP : E0P.
End EP.

Module Type FTP (X : E0P).
  Lemma p : int -> int -> int.
  Proof. exact (fun _ _ => 0%uint63). Qed.
  Definition h : int := p 1%uint63 1%uint63.
  Definition d : int := 2%uint63.
End FTP.

Module F1 (X : E0P).
  Primitive p := #int63_add.
  Definition h : int := 2%uint63.
  Definition d : int := 2%uint63.
End F1.

Module WP (H : FTP) (Y : E0P) := H Y.

Module R := WP F1 EP.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : int) => real_proof) R.d).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
