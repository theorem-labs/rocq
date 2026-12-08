(* The statement stands on two of the IMAGE's levels, v and w, which the
   image leaves apart. An answer constraint between two mapped levels
   must hold in the challenge's graph together with the constraints of
   the run's pre-checked libraries, image levels included; the config
   pre-checks Corelib.Init.Prelude alone, which orders neither v nor w.
   thm2 stands on no level: each refused answer fails every theorem, thm2
   as well as thm.

   answer       leaves thm and thm2 Admitted (permitted), and puts v below
                a level x that the map does not hold, with no order from x
                to a mapped level: not compared, passes
   bad-forged   its Qed puts v below w: refused, the reason names v < w;
                passes under the answer-universe-constraints tolerance,
                which it records
   bad-routed   puts v below x and x below w: refused, the reason names
                v < w
   bad-le       a Constraint puts v at or below w: refused, the reason
                names v <= w
   bad-eq       two opposite Constraints, v <= w and w <= v, which the
                kernel merges into v = w: refused, the reason names v = w
                or w = v *)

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
