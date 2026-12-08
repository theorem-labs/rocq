(* The honest answer: the challenge with thm proved. N is sealed by SQp, whose
   p is an opaque proof of a proposition where SQ's is open (the signature
   passes), and U's l is proved by a transparent Defined, which no challenge
   declaration names (the sort rules pass it). *)

Module Type SQ.
  Parameter p : True.
End SQ.

Module Type SNone.
End SNone.

Module Type SQp.
  Lemma p : True.
  Proof. exact I. Qed.
End SQp.

Module M : SNone.
  Module N : SQp.
    Lemma p : True.
    Proof. exact I. Qed.
  End N.
  Module U.
    Lemma l : 0 = 0.
    Proof. reflexivity. Defined.
  End U.
End M.

Theorem thm : True.
Proof. exact I. Qed.
