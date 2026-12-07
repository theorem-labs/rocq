(* The statement of image-universes, on the task's own level u and the
   image's level z, which the challenge leaves apart. Pre.Shared, a library
   that the config declares pre-checked and that no challenge file
   Requires, declares a level x of its own and puts it below z. The
   comparator checks each answer constraint between two mapped levels
   against the challenge's graph together with the constraints of the
   pre-checked libraries, where a level of those constraints counts as the
   challenge's only where the level map sends the answer's level to itself.
   The map is the answer's choice: an answer that states thm on x where the
   challenge states it on u maps u to x, and Pre.Shared's x < z then does
   not count as u < z.

   answer        the challenge's file, thm Admitted (permitted): passes
   bad-renamed   states thm on Pre.Shared.x where the challenge has u, so
                 that the map pairs u with x, and proves it with
                 Pre.Shared's x < z: refused, the reason names x < z *)

Require Img.Z.

Monomorphic Universe u.

Theorem thm : forall R : Prop,
    (forall (T : Type@{Img.Z.z}) (f : Type@{u} -> T),
        (forall A B : Type@{u},
            (forall Q : T -> Prop, Q (f A) -> Q (f B)) ->
            forall P : Type@{u} -> Prop, P A -> P B) -> R) -> R.
Proof.
Admitted.
