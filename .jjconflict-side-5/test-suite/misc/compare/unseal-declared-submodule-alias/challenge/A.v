(* The challenge of unseal-declared-submodule-alias: U is sealed by SU,
   which declares the module N, and U's N is an alias of M sealed by SN.
   answer/ is the honest answer, which removes U's seal and changes nothing
   else: the challenge's signature of U declares N with no implementation,
   the answer's holds N's alias, so the two signatures differ in the form
   of N and not in its fields. It must pass. *)

Module Type SN.
  Parameter k : nat.
End SN.

Module Type SU.
  Declare Module N : SN.
End SU.

Module M.
  Definition k : nat := 3.
End M.

Module U : SU.
  Module N : SN := M.
End U.

Theorem main : True.
Proof.
Admitted.
