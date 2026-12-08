(* The library the config declares pre-checked: compare.sh adds it to the
   config's prechecked list, at its sha256, because pre/Shared.vo exists.
   It puts v below w, two of the image's levels, and the challenge's file
   Requires it, so its order is in both graphs. *)

Require Img.V.
Require Img.W.

Monomorphic Constraint Img.V.v < Img.W.w.
