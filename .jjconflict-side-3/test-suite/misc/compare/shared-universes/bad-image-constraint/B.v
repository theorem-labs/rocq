(* The agent's own file asserts an order between two of the image's levels,
   Img.Base.b < Img.Third.t, which the image does not hold. Both are levels
   of shared libraries that both graphs hold, so the level map holds them
   (the seed). The challenge's graph does not order them, so the comparator
   refuses it. *)

Require Img.Glue.
Require Img.Third.

Monomorphic Constraint Img.Base.b < Img.Third.t.

Definition unused := Img.Extra.Other.
