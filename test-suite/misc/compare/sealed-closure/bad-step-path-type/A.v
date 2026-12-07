(* A middle type layer on a step's path: A : SA seals A.P with TPS (q : TQ2,
   h := 2), while inside A's implementation P : TPI seals q with TQI (h :=
   myadd 1 1) and P's implementation defines q with h := 2. R := W2 A.P.q EI
   with FT2 giving h := 2. A.P.q is a step of R's reading, and TQI appears
   only in the implementation type of its strict prefix A.P. thm's term
   names R.h. The closure climbs A.P.q's path, descends A.P's type TPI by q
   and binds Z to EI, names Top.A.myadd, which the config does not permit,
   and thm fails. A closure that walked only where the reading ends (FT2's h
   and A.P.q's implementation h := 2) would name only int, which the config
   permits, and pass thm. *)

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

Module Type EI0.
End EI0.

Module EI : EI0.
End EI.

Module Type TQI.
  Definition h : int := myadd 1%uint63 1%uint63.
End TQI.

Module Type TQ2.
  Definition h : int := 2%uint63.
End TQ2.

Module Type TPI.
  Declare Module q (Z : EI0) : TQI.
End TPI.

Module Type TPS.
  Declare Module q (Z : EI0) : TQ2.
End TPS.

Module Type SA.
  Declare Module P : TPS.
End SA.

Module A : SA.
  Module P : TPI.
    Module q (Z : EI0).
      Definition h : int := 2%uint63.
    End q.
  End P.
End A.

Module Type FT2 (X : EI0).
  Definition h : int := 2%uint63.
End FT2.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R := W2 A.P.q EI.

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
