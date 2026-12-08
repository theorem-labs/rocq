(* The challenge's file, plus a Constraint that puts v at or below w,
   Img.V.v <= Img.W.w. The challenge leaves them apart, so every theorem
   fails, and the reason names v <= w. *)

Require Img.V.
Require Img.W.

Monomorphic Constraint Img.V.v <= Img.W.w.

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
