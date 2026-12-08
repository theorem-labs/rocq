(* The statement of image-universes, on two of the IMAGE's levels, v and
   w, which the image leaves apart. P/Pin, a file of the task, puts v below
   w, and P/Shared, another, Requires P/Pin and holds nothing of its own.
   The config's challenge files are A.vo alone, and this file Requires
   neither, so the challenge's load reaches neither. The comparator checks
   each answer constraint between two mapped levels against the
   challenge's graph together with the constraints of the pre-checked
   libraries. A library that a pre-checked one rests on is listed too,
   a challenge file that the config pins, or the image's own, or the run
   is refused.

   answer                       its Qed puts v below w; the config pre-checks
                                P/Shared and P/Pin, and P/Pin holds that
                                order: passes
   refuse-unlisted-dependency   pre-checks P/Shared alone. P/Pin, which
                                P/Shared rests on, is then no pre-checked
                                library, no challenge file and not the
                                image's: the run is refused before any
                                comparison (check_prechecked_deps), so the
                                order of P/Pin is never read as one that a
                                library of the run adds

   P/Pin is a file of the task, under the root Top that the challenge
   stands in for. A library under the root Pre, which the challenge does
   not stand in for, that the config does not pre-check is refused by
   check_open_roots, a refusal of its own. *)

Require Img.V.
Require Img.W.

Theorem thm : forall R : Prop,
    (forall (T : Type@{Img.W.w}) (f : Type@{Img.V.v} -> T),
        (forall A B : Type@{Img.V.v},
            (forall Q : T -> Prop, Q (f A) -> Q (f B)) ->
            forall P : Type@{Img.V.v} -> Prop, P A -> P B) -> R) -> R.
Proof.
Admitted.
