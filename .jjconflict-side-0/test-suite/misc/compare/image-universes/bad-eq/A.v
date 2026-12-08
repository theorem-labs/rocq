(* The challenge's file, plus two opposite Constraints, Img.V.v <= Img.W.w
   and Img.W.w <= Img.V.v, which the kernel merges into v = w. The
   challenge leaves v and w apart, so every theorem fails, and the reason
   names the equality, in either order. *)

Require Img.V.
Require Img.W.

Monomorphic Constraint Img.V.v <= Img.W.w.
Monomorphic Constraint Img.W.w <= Img.V.v.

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
