(* The challenge's file, plus six orders between the image's levels, a1
   to a6 below b. The reason names 5, then "(and 1 more)". *)

Require Img.V.
Require Img.W.
Require Img.L.

Monomorphic Universe u.
Monomorphic Universe u2.

Monomorphic Constraint u < u2.
Monomorphic Constraint Img.L.a1 < Img.L.b.
Monomorphic Constraint Img.L.a2 < Img.L.b.
Monomorphic Constraint Img.L.a3 < Img.L.b.
Monomorphic Constraint Img.L.a4 < Img.L.b.
Monomorphic Constraint Img.L.a5 < Img.L.b.
Monomorphic Constraint Img.L.a6 < Img.L.b.

Monomorphic Definition su : Type@{u} := nat.
Monomorphic Definition su2 : Type@{u2} := nat.

Theorem thm : True.
Proof.
Admitted.

Theorem thm2 : True.
Proof.
Admitted.
