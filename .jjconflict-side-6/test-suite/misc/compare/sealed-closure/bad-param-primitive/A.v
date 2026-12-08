(* An answer's primitive behind a functor parameter's type: R := WP F1 EP,
   where WP (H : FTP) (Y : E0P) := H Y and F1's body holds Primitive p :=
   #int63_add and h := 2. FTP gives p an opaque body and h the body p 1 1,
   so the kernel's check of F1 against FTP, where it types WP F1 EP,
   computes h through the primitive p. thm is a correct proof whose term
   names R.h. R's type shows h and drops nothing, and leaves p opaque where
   its implementation gives the primitive, so R is sealed: the closure walks
   R's implementation and names Top.A.R.p, a primitive of the answer, which
   the config does not permit, and thm fails. A closure that neither took a
   primitive as a body nor walked the reading's steps in the implementation
   view would not seal R, would read R.h and R.p's opaque public body, name
   only int, which the config permits, and pass thm;
   bad-param-primitive-sibling pins the primitive rule of sealing alone. *)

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
End FTP.

Module F1 (X : E0P).
  Primitive p := #int63_add.
  Definition h : int := 2%uint63.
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
  exact ((fun (_ : int) => real_proof) R.h).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
