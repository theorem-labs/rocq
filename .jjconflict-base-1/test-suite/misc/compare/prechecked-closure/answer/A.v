(* The challenge's file with thm proved by putting v below w, as
   prechecked-orders' answer proves it. The Qed records Img.V.v < Img.W.w,
   and the challenge's graph leaves v and w apart. P/Pin puts v below w,
   and the comparator counts that order only under a config that lists
   P/Pin: the case's config does, and the answer passes;
   refuse-unlisted-dependency lists P/Shared alone, and the run is
   refused. *)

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
