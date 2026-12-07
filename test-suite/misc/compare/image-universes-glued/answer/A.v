(* The challenge's file with thm proved: the Qed puts v below w, which
   Glue holds. x is a level that only the answer has, and the two
   Constraints put v at or below x and x at or below w: the projection of
   the answer's graph onto the mapped levels reads v <= w, which Glue's
   v < w entails. *)

Require Img.Glue.
Require Img.V.
Require Img.W.

Monomorphic Universe x.

Monomorphic Constraint Img.V.v <= x.
Monomorphic Constraint x <= Img.W.w.

Theorem thm : forall R : Prop,
    (forall (T : Type@{Img.W.w}) (f : Type@{Img.V.v} -> T),
        (forall A B : Type@{Img.V.v},
            (forall Q : T -> Prop, Q (f A) -> Q (f B)) ->
            forall P : Type@{Img.V.v} -> Prop, P A -> P B) -> R) -> R.
Proof.
  intros R k. apply (k Type@{Img.V.v} (fun X => X)). intros A B H. exact H.
Qed.
