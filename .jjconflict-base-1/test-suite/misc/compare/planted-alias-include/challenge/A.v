(* The challenge of planted-alias-include: N is an alias of the sealed
   module M, and main is stated through N. answer/ is the honest answer:
   it proves M.c_pos and main, and writes N as a structure that includes
   M, which gives N the same fields as the alias does. The comparator must
   compare the two forms of N field by field, and pass it. *)

Module Type S.
  Parameter c : nat.
  Parameter c_pos : 0 < c.
End S.

Module M : S.
  Definition c : nat := 1.
  Lemma c_pos : 0 < c.
  Proof. Admitted.
End M.

Module N := M.

Theorem main : 0 < N.c.
Proof.
Admitted.
