(* With the tolerance: the honest answer, with the challenge's own u < u2
   replaced by u2 <= u. The challenge-to-answer direction fails first, so
   the tolerance does not apply and no flag is recorded. *)

Require Img.V.
Require Img.W.

Monomorphic Universe u.
Monomorphic Universe u2.

Monomorphic Constraint u2 <= u.

Monomorphic Definition su : Type@{u} := nat.
Monomorphic Definition su2 : Type@{u2} := nat.

Theorem thm : forall R : Prop,
    (forall (T : Type@{Img.W.w}) (f : Type@{Img.V.v} -> T),
        (forall A B : Type@{Img.V.v},
            (forall Q : T -> Prop, Q (f A) -> Q (f B)) ->
            forall P : Type@{Img.V.v} -> Prop, P A -> P B) -> R) -> R.
Proof.
  intros R k. apply (k Type@{Img.V.v} (fun X => X)). intros A B H. exact H.
Qed.

Theorem thm2 : True.
Proof.
Admitted.
