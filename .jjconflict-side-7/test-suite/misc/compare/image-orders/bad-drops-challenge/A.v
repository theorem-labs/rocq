(* With no tolerance: the challenge's file, with its own u < u2 replaced
   by u2 <= u, plus v < w between two of the image's levels. The
   challenge-to-answer direction fails first, on u < u2, so the answer's
   direction is not read and the reason does not name v < w. *)

Require Img.V.
Require Img.W.
Require Img.L.

Monomorphic Universe u.
Monomorphic Universe u2.

Monomorphic Constraint u2 <= u.
Monomorphic Constraint Img.V.v < Img.W.w.

Monomorphic Definition su : Type@{u} := nat.
Monomorphic Definition su2 : Type@{u2} := nat.

Theorem thm : True.
Proof.
Admitted.

Theorem thm2 : True.
Proof.
Admitted.
