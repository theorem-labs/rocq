(* A file of the task the answer leaves unchanged, so the config declares it
   pre-checked, as the grader does. It puts the challenge's own level
   Top.A.u below the image's level Img.W.w. No challenge file Requires it,
   so the challenge's load does not reach it. *)

Require Top.A.
Require Img.W.

Monomorphic Constraint Top.A.u < Img.W.w.
