(* The statement of image-universes, on two of the IMAGE's levels, v and
   w, which the image leaves apart. Pre.Shared, a library that the config
   declares pre-checked and that no challenge file Requires, puts v below
   w through y, a level of Pre.Pin, and its own level x below z, a third
   image level. The comparator checks each answer constraint between two
   mapped levels against the challenge's graph together with the
   constraints of the pre-checked libraries, where y and x, levels the map
   does not hold, are nodes of their own and a path through one still
   counts. The config lists Pre.Pin, pre-checked too, after Pre.Shared, so
   Pre.Shared's constraints name y before any listed library declares it.
   thm2 stands on no level: each refused answer fails every theorem, thm2
   as well as thm.

   answer          its Qed puts v below w, an order that only Pre.Shared
                   holds; thm2 stays Admitted (permitted): passes
   bad-submission  a Constraint of its own puts w below z, an order that
                   no pre-checked library holds: refused, the reason names
                   w < z
   bad-half-path   Requires Pre.Shared and puts w below x, so that w < x,
                   the answer's half, and x < z, Pre.Shared's half, order
                   w below z through x, a level the map does not hold:
                   refused, the reason names w < z *)

Require Img.V.
Require Img.W.
Require Img.Z.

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
