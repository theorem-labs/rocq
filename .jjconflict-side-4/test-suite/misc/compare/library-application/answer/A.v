(* The honest answer: thm through Img.Lib.FThZ.q and thm21 through
   Img.Lib.O21.y, both by the library's own names. The closure does not
   read the library's applications of a functor whose body is a structure,
   so it names the objects the config permits for each theorem
   (expected-axioms). *)

Require Img.Lib.

Theorem thm : exists n : nat, n = n.
Proof.
  exists Img.Lib.FThZ.q. reflexivity.
Qed.

Theorem thm21 : exists n : nat, n = n.
Proof.
  exists Img.Lib.O21.y. reflexivity.
Qed.
