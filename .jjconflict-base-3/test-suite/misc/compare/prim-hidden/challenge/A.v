(* A probe beside prim-sealed: the challenge's M hides its field T, a
   parameter. The answer's M may register its own hidden T as the primitive
   type of 63-bit integers (bad-registers), which gives the answer literals
   of a type the challenge leaves abstract. *)

Module Type SNone.
End SNone.

Module M : SNone.
  Parameter T : Set.
End M.

Theorem thm : True.
Proof.
Admitted.
