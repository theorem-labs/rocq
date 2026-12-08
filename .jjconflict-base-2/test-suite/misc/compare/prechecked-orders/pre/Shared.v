(* One of the two libraries the config declares pre-checked: compare.sh
   adds it to the config's prechecked list, at its sha256, because
   pre/Shared.vo exists. No challenge file Requires it, so the challenge's
   load does not reach it. It puts v below y, a level of Pre.Pin, and y
   below w, two of the image's levels, and its own level x below z,
   another of the image's. *)

Require Img.V.
Require Img.W.
Require Img.Z.
Require Pre.Pin.

Monomorphic Universe x.

Monomorphic Constraint Img.V.v < Pre.Pin.y.
Monomorphic Constraint Pre.Pin.y < Img.W.w.
Monomorphic Constraint x < Img.Z.z.
