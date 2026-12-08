(* The same statement as image-universes, where the image's Le, which the
   challenge Requires, puts v at or below w. An answer constraint between
   two mapped levels must hold in the challenge's graph together with the
   constraints of the run's pre-checked libraries, image levels included;
   the config pre-checks Corelib.Init.Prelude alone, which orders neither
   v nor w, and v <= w does not give v < w. thm2 stands on no level: each
   refused answer fails every theorem, thm2 as well as thm.

   answer       the challenge's file, thm and thm2 Admitted (permitted):
                passes
   bad-forged   its Qed puts v below w: refused, the reason names v < w *)

Require Img.Le.
Require Img.V.
Require Img.W.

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
