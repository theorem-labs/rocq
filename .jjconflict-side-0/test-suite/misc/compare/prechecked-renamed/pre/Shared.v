(* The library the config declares pre-checked: compare.sh adds it to the
   config's prechecked list, at its sha256, because pre/Shared.vo exists.
   No challenge file Requires it, so the challenge's load does not reach
   it. It declares a level of its own, x, and puts it below z, one of the
   image's levels. *)

Require Img.Z.

Monomorphic Universe x.

Monomorphic Constraint x < Img.Z.z.
