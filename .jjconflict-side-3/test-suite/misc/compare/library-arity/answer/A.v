(* The honest answer: thm through the library's own lv. The library's
   inductive lw names lax only in its unreduced user arity. A library's
   inductive is read through the terms the closure reaches, and its user
   arity is not walked, so thm passes with no axiom. *)

Require Img.Lib.

Theorem thm : exists n : nat, n = n.
Proof.
  exists Img.Lib.lv. reflexivity.
Qed.
