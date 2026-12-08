(* The challenge's file with Pre.Shared's level x where the challenge's
   statement has its own level u, and no Universe u. The declaration
   comparison pairs u with x in the level map. The proof puts Type@{x} in
   Type@{Img.Z.z}, which Pre.Shared's x < z allows, so the answer's graph
   orders x below z, which the map reads as u < z. The challenge's graph
   leaves u and z apart, and Pre.Shared's x < z does not count for u: the
   map sends x to u, not to itself, so in the reference graph that order
   is on a node of its own. So thm fails, and the reason names x < z. *)

Require Img.Z.
Require Pre.Shared.

Theorem thm : forall R : Prop,
    (forall (T : Type@{Img.Z.z}) (f : Type@{Pre.Shared.x} -> T),
        (forall A B : Type@{Pre.Shared.x},
            (forall Q : T -> Prop, Q (f A) -> Q (f B)) ->
            forall P : Type@{Pre.Shared.x} -> Prop, P A -> P B) -> R) -> R.
Proof.
  intros R k. apply (k Type@{Pre.Shared.x} (fun X => X)). intros A B H. exact H.
Qed.
