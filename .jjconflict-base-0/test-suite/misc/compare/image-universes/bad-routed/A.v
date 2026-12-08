(* The honest answer, with x also put below w: lower records
   Top.A.x < Img.W.w. The answer's graph then orders v below w through x, a
   level the map does not hold. The comparator compares the projection of
   that graph onto the mapped levels, which reads Img.V.v < Img.W.w, and
   refuses it. *)

Require Img.V.
Require Img.W.

Monomorphic Universe x.

Monomorphic Definition lift : Type@{x} := Type@{Img.V.v}.
Monomorphic Definition lower : Type@{Img.W.w} := Type@{x}.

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
