(* The challenge's file, plus a Constraint that puts w below z,
   Img.W.w < Img.Z.z. No pre-checked library holds that order: only this
   file, a library the run checks, adds it. So every theorem fails, and
   the reason names w < z. *)

Require Img.V.
Require Img.W.
Require Img.Z.

Monomorphic Constraint Img.W.w < Img.Z.z.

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
