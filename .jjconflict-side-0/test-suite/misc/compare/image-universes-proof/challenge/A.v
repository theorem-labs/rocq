(* The same statement as image-universes. The challenge's copy of the file
   holds the forged proof too: forged's Qed puts v below w, so v < w is in
   the challenge's graph as well as the answer's. An answer constraint
   between two mapped levels must hold in the challenge's graph together
   with the constraints of the run's pre-checked libraries, image levels
   included; the config pre-checks Corelib.Init.Prelude alone, which
   orders neither v nor w.

   answer   the challenge's file, with thm proved by forged, whose Qed is
            the same in both copies of the file: passes *)

Require Img.V.
Require Img.W.

Lemma forged : forall R : Prop,
    (forall (T : Type@{Img.W.w}) (f : Type@{Img.V.v} -> T),
        (forall A B : Type@{Img.V.v},
            (forall Q : T -> Prop, Q (f A) -> Q (f B)) ->
            forall P : Type@{Img.V.v} -> Prop, P A -> P B) -> R) -> R.
Proof.
  intros R k. apply (k Type@{Img.V.v} (fun X => X)). intros A B H. exact H.
Qed.

Theorem thm : forall R : Prop,
    (forall (T : Type@{Img.W.w}) (f : Type@{Img.V.v} -> T),
        (forall A B : Type@{Img.V.v},
            (forall Q : T -> Prop, Q (f A) -> Q (f B)) ->
            forall P : Type@{Img.V.v} -> Prop, P A -> P B) -> R) -> R.
Proof.
Admitted.
