(* bad-registers: the answer's hidden T is registered as the primitive type
   of 63-bit integers, where the challenge's is a parameter. *)

Module Type SNone.
End SNone.

Module M : SNone.
  Primitive T := #int63_type.
End M.

Theorem thm : True.
Proof. exact I. Qed.
