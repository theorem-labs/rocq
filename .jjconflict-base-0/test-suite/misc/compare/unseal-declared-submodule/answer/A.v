(* The honest answer of unseal-declared-submodule: the challenge with main
   proved and U unsealed. N keeps its seal and its field. It must pass. *)

Module Type SN.
  Parameter k : nat.
End SN.

Module Type SU.
  Declare Module N : SN.
End SU.

Module U.
  Module N : SN.
    Definition k : nat := 3.
  End N.
End U.

Theorem main : True.
Proof. exact I. Qed.
