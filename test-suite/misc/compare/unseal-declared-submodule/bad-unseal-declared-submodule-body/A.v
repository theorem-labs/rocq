(* bad-unseal-declared-submodule-body: the honest answer, with U unsealed,
   where N defines k as 4 and the challenge's N defines it as 3. N keeps
   its seal, so the environment holds k with no body on both sides; only
   the comparison of N's implementation sees the other body, and it must
   refuse k. *)

Module Type SN.
  Parameter k : nat.
End SN.

Module Type SU.
  Declare Module N : SN.
End SU.

Module U.
  Module N : SN.
    Definition k : nat := 4.
  End N.
End U.

Theorem main : True.
Proof. exact I. Qed.
