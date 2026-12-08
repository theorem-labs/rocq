(* An axiom that only the implementation's type of a field names, where the
   signature gives that field a body (Module M21 : T21 with Definition l :=
   I). The implementation's l has the type (fun _ : bool => True) hb, for
   Axiom hb : bool. thm is a correct proof whose term names M21.l, whose
   environment entry is the signature's. The closure walks every declaration
   of M21's implementation, names Top.A.M21.hb, and thm fails. *)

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

Module Type T21.
  Parameter l : True.
End T21.

Module M21 : T21 with Definition l := I.
  Axiom hb : bool.
  Definition l : (fun _ : bool => True) hb := I.
End M21.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : True) => real_proof) M21.l).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
