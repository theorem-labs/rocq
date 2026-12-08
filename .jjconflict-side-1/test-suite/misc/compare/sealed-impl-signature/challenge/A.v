(* A case beside sealed-impl: the fields of a signature that the walk of a
   hidden implementation compares, and an unsealed module in such an
   implementation. M hides every field, so everything in it is hidden: N,
   sealed by SQ, is a hidden module, whose signature is compared field by
   field as a module type's is, and U is an unsealed hidden module, whose
   lemma l is compared by the sort rules (a proof of a proposition that no
   challenge declaration names may be defined). answer/ is the honest answer
   and holds the two pass rows; bad-signature-defined/ forges the refuse row. *)

Module Type SQ.
  Parameter p : True.
End SQ.

Module Type SNone.
End SNone.

Module M : SNone.
  Module N : SQ.
    Parameter p : True.
  End N.
  Module U.
    Lemma l : 0 = 0.
    Proof. Admitted.
  End U.
End M.

Theorem thm : True.
Proof.
Admitted.
