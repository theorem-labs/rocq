(* The honest answer of unseal-declared-submodule-alias: the challenge with
   main proved and U unsealed. N stays the alias of M sealed by SN. It must
   pass. *)

Module Type SN.
  Parameter k : nat.
End SN.

Module Type SU.
  Declare Module N : SN.
End SU.

Module M.
  Definition k : nat := 3.
End M.

Module U.
  Module N : SN := M.
End U.

Theorem main : True.
Proof. exact I. Qed.
