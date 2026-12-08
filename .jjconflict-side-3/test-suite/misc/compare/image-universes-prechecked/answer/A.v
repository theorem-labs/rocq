(* The challenge's file with thm proved by putting v below w; thm2 stays
   Admitted (permitted). Pre.Shared already puts v below w in both graphs,
   so the order that the Qed uses is not one that the answer adds. *)

Require Pre.Shared.
Require Img.V.
Require Img.W.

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
