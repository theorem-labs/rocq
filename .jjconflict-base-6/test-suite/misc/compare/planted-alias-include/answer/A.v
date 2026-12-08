(* The honest answer of planted-alias-include: the challenge with M.c_pos
   and main proved, and N written as a structure that includes M where the
   challenge has the alias N := M. Both forms give N the fields c and
   c_pos of M, so it must pass. *)

Module Type S.
  Parameter c : nat.
  Parameter c_pos : 0 < c.
End S.

Module M : S.
  Definition c : nat := 1.
  Lemma c_pos : 0 < c.
  Proof. exact (le_n 1). Qed.
End M.

Module N.
  Include M.
End N.

Theorem main : 0 < N.c.
Proof. exact N.c_pos. Qed.
