(* A probe beside prim-sealed: the challenge's M registers its hidden T as the
   primitive type of 63-bit integers. The answer's M may declare its hidden T
   as a parameter (bad-unregisters). *)

Module Type SNone.
End SNone.

Module M : SNone.
  Primitive T := #int63_type.
End M.

Theorem thm : True.
Proof.
Admitted.
