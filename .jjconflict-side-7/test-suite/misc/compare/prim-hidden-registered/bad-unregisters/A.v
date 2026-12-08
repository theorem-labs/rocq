(* bad-unregisters: the answer's hidden T is a parameter, where the challenge's
   is registered as the primitive type of 63-bit integers. *)

Module Type SNone.
End SNone.

Module M : SNone.
  Parameter T : Set.
End M.

Theorem thm : True.
Proof. exact I. Qed.
