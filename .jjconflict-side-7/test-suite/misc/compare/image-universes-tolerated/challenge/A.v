(* An order between two image levels that the answer adds, in a run of two
   theorems, and that order beside a challenge constraint that the answer
   drops, under the answer-universe-constraints tolerance. The statement
   of thm stands on two of the IMAGE's levels, v and w, which the image
   leaves apart. u and u2 are the challenge's own levels, and the
   challenge puts u below u2.

   answer               its Qed puts v below w, which the challenge leaves
                        apart. The config tolerates
                        answer-universe-constraints, so it passes, and
                        every theorem records the flag naming v < w
   fail-config          the same answer without the tolerance: refused,
                        the reason names v < w
   bad-drops-challenge  also drops the challenge's own u < u2, so the
                        challenge-to-answer direction fails first and the
                        tolerance does not apply: refused on u < u2, no
                        flag *)

Require Img.V.
Require Img.W.

Monomorphic Universe u.
Monomorphic Universe u2.

Monomorphic Constraint u < u2.

Monomorphic Definition su : Type@{u} := nat.
Monomorphic Definition su2 : Type@{u2} := nat.

Theorem thm : forall R : Prop,
    (forall (T : Type@{Img.W.w}) (f : Type@{Img.V.v} -> T),
        (forall A B : Type@{Img.V.v},
            (forall Q : T -> Prop, Q (f A) -> Q (f B)) ->
            forall P : Type@{Img.V.v} -> Prop, P A -> P B) -> R) -> R.
Proof.
Admitted.

Theorem thm2 : True.
Proof.
Admitted.
