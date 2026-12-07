(* The honest answer leaves thm and thm2 Admitted; the config permits those
   axioms. It also declares x, a level only the answer has, and lift
   records Img.V.v < Top.A.x. No compared declaration names x, so x is not
   in the level map and that order is not compared. *)

Require Img.V.
Require Img.W.

Monomorphic Universe x.

Monomorphic Definition lift : Type@{x} := Type@{Img.V.v}.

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
