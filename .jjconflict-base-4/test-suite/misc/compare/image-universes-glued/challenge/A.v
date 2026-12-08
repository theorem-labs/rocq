(* The same statement as image-universes, where the image's Glue, which
   the challenge Requires, puts v below w. An answer constraint between two
   mapped levels must hold in the challenge's graph together with the
   constraints of the run's pre-checked libraries, image levels included;
   the config pre-checks Corelib.Init.Prelude alone, which orders neither
   v nor w.

   answer   its Qed puts v below w, and it puts v at or below a level x
            that the map does not hold and x at or below w, which the
            projection onto the mapped levels reads as v <= w. Both of
            the answer's orders hold under Glue's v < w: passes *)

Require Img.Glue.
Require Img.V.
Require Img.W.

Theorem thm : forall R : Prop,
    (forall (T : Type@{Img.W.w}) (f : Type@{Img.V.v} -> T),
        (forall A B : Type@{Img.V.v},
            (forall Q : T -> Prop, Q (f A) -> Q (f B)) ->
            forall P : Type@{Img.V.v} -> Prop, P A -> P B) -> R) -> R.
Proof.
Admitted.
