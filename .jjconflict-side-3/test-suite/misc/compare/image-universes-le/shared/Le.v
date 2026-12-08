(* An image library that puts v at or below w, and not strictly below. *)

Require Img.V.
Require Img.W.

Monomorphic Constraint Img.V.v <= Img.W.w.
