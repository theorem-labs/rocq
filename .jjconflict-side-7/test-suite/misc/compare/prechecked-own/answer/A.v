(* The statement of own-image, on the task's own level u and the image's
   level w, which the challenge leaves apart. P/Q, a file of the task that
   Requires this one and that the config declares pre-checked, puts u
   below w. The config's challenge files are A.vo alone, and this file
   does not Require P/Q, so the challenge's load does not reach it. The
   comparator checks each answer constraint between two mapped levels
   against the challenge's graph together with the constraints of the
   pre-checked libraries, the challenge's own levels included.

   answer   this file and P/Q.v, unchanged; thm stays Admitted
            (permitted), and the answer's graph puts u below w, the order
            that P/Q adds: passes *)

Require Img.W.

Monomorphic Universe u.

Monomorphic Definition su : Type@{u} := nat.

Theorem thm : forall R : Prop,
    (forall (T : Type@{Img.W.w}) (f : Type@{u} -> T),
        (forall A B : Type@{u},
            (forall Q : T -> Prop, Q (f A) -> Q (f B)) ->
            forall P : Type@{u} -> Prop, P A -> P B) -> R) -> R.
Proof.
Admitted.
