(* The honest answer: the challenge with thm proved. *)

Module Type SNone.
End SNone.

Module M : SNone.
  Primitive T := #int63_type.
End M.

Theorem thm : True.
Proof. exact I. Qed.
