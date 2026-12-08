(* The challenge's file, plus u < w, from one of the challenge's own
   levels to one of the image's, and v < w, between two of the image's.
   The reason names both, in sorted order. *)

Require Img.V.
Require Img.W.
Require Img.L.

Monomorphic Universe u.
Monomorphic Universe u2.

Monomorphic Constraint u < u2.
Monomorphic Constraint u < Img.W.w.
Monomorphic Constraint Img.V.v < Img.W.w.

Monomorphic Definition su : Type@{u} := nat.
Monomorphic Definition su2 : Type@{u2} := nat.

Theorem thm : True.
Proof.
Admitted.

Theorem thm2 : True.
Proof.
Admitted.
