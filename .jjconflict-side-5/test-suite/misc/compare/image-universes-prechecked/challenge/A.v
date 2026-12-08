(* The same statement as image-universes, where Pre.Shared, a library that
   the config declares pre-checked and the challenge's file Requires, puts
   v below w. An answer constraint between two mapped levels must hold in
   the challenge's graph together with the constraints of the run's
   pre-checked libraries, Corelib.Init.Prelude and Pre.Shared here, image
   levels included.

   answer   its Qed puts v below w, an order that Pre.Shared already puts
            in both graphs; thm2 stays Admitted (permitted): passes *)

Require Pre.Shared.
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
