(* The challenge's file, plus a Require of Pre.Shared and a Constraint
   that puts w below Pre.Shared's level x, Img.W.w < Pre.Shared.x.
   Pre.Shared puts x below z, so the answer's graph orders w below z
   through x, a level the map does not hold, and the projection of that
   graph reads Img.W.w < Img.Z.z. Half of that path is this file's
   constraint, which no pre-checked library holds, so every theorem
   fails, and the reason names w < z. *)

Require Img.V.
Require Img.W.
Require Img.Z.
Require Pre.Shared.

Monomorphic Constraint Img.W.w < Pre.Shared.x.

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
