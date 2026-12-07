(* The challenge of unseal-declared-submodule: U is sealed by SU, which
   declares the module N. answer/ is the honest answer, which removes U's
   seal and changes nothing else: the challenge's signature of U declares
   N with no implementation, the answer's holds N's structure, so the two
   signatures differ in the form of N and not in its fields. It must
   pass. *)

Module Type SN.
  Parameter k : nat.
End SN.

Module Type SU.
  Declare Module N : SN.
End SU.

Module U : SU.
  Module N : SN.
    Definition k : nat := 3.
  End N.
End U.

Theorem main : True.
Proof.
Admitted.
