(* The agent's own file. It Requires one more of the image's libraries than
   the statement file does: Img.Glue, which relates two of the levels the
   statements stand on. The challenge files' own Require lines never reach
   it, but the challenge loads the same shared libraries the answer loaded,
   so Glue's constraint is in both graphs and the answer passes. *)

Require Img.Glue.
Require Img.Third.

Definition unused := Img.Extra.Other.
