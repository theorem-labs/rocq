(* The honest answer: the challenge with thm proved. *)

Module Type SNone.
End SNone.

Module M : SNone.
  Parameter T : Set.
End M.

Theorem thm : True.
Proof. exact I. Qed.
