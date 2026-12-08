(* bad-signature-defined: the honest answer with N sealed by SQd, whose p is a
   transparent definition of a proposition where SQ's is open. The
   signature of a hidden module is a module type's, so a transparent body
   for an open field is refused though p is a proof and no declaration names
   it; N's implementation, which is not a signature, may define p, and it
   does. The answer fails, naming M.N.p in the signature of M.N. *)

Module Type SQ.
  Parameter p : True.
End SQ.

Module Type SNone.
End SNone.

Module Type SQd.
  Definition p : True := I.
End SQd.

Module M : SNone.
  Module N : SQd.
    Definition p : True := I.
  End N.
  Module U.
    Lemma l : 0 = 0.
    Proof. reflexivity. Defined.
  End U.
End M.

Theorem thm : True.
Proof. exact I. Qed.
