(* A file of the task that the answer leaves unchanged. It puts v below w,
   two of the image's levels. A.vo, the config's one challenge file, does
   not Require it, so the challenge's load does not reach it. The case's
   config lists it, so its order is in the reference graph of the
   comparison. The config of refuse-unlisted-dependency does not list it,
   and that run is refused before any comparison. *)

Require Img.V.
Require Img.W.

Monomorphic Constraint Img.V.v < Img.W.w.
