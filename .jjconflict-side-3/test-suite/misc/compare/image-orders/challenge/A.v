(* Orders that the answer adds, with no tolerance: an order from one of
   the challenge's own levels to an image level beside an order between
   two image levels, four, five and six orders between image levels, and
   an image order beside a challenge constraint that the answer drops. u
   and u2 are the challenge's own levels, and the challenge puts u below
   u2. v, w and L's levels a1 to a6 and b are the IMAGE's, which the image
   leaves apart. Each bad answer fails every theorem.

   answer               the challenge's file, thm and thm2 Admitted
                        (permitted): passes
   bad-own-and-image    adds u < w and v < w: the reason names both, in
                        sorted order
   bad-four             adds a1 to a4 below b: the reason names all 4
   bad-five             adds a1 to a5 below b: the reason names all 5
   bad-six              adds a1 to a6 below b: the reason names 5 and
                        "(and 1 more)"
   bad-drops-challenge  adds v < w and puts u2 <= u in place of u < u2:
                        the challenge-to-answer direction fails first, on
                        u < u2, and the reason does not name v < w *)

Require Img.V.
Require Img.W.
Require Img.L.

Monomorphic Universe u.
Monomorphic Universe u2.

Monomorphic Constraint u < u2.

Monomorphic Definition su : Type@{u} := nat.
Monomorphic Definition su2 : Type@{u2} := nat.

Theorem thm : True.
Proof.
Admitted.

Theorem thm2 : True.
Proof.
Admitted.
