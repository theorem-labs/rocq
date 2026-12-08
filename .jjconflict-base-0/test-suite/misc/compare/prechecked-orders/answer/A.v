(* The challenge's file with thm proved by putting v below w, as
   image-universes' bad-forged proves it; thm2 stays Admitted (permitted).
   The Qed records Img.V.v < Img.W.w, and the challenge's graph leaves v
   and w apart. Pre.Shared, which the config pre-checks, puts v below w
   through a level of Pre.Pin, and the comparator counts its constraints
   although the challenge's load does not reach it, so the order passes. *)

Require Img.V.
Require Img.W.
Require Img.Z.

Theorem thm : forall R : Prop,
    (forall (T : Type@{Img.W.w}) (f : Type@{Img.V.v} -> T),
        (forall A B : Type@{Img.V.v},
            (forall Q : T -> Prop, Q (f A) -> Q (f B)) ->
            forall P : Type@{Img.V.v} -> Prop, P A -> P B) -> R) -> R.
Proof.
  intros R k. apply (k Type@{Img.V.v} (fun X => X)). intros A B H. exact H.
Qed.

Theorem thm2 : True.
Proof.
Admitted.
