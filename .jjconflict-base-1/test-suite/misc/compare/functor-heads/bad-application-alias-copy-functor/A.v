(* bad-application-alias-copy-functor: the honest answer with R the
   application N.FF X of a functor in the copy of P.Sub, which the seal SP
   writes with k open, where the challenge's R is a structure that leaves k
   open. The answer's side reads no functor that a type writes. *)

Module Type T.
  Parameter x : nat.
End T.

Module X.
  Definition x : nat := 1.
End X.

Module Type S.
  Parameter k : nat.
  Parameter k7 : k = 7.
End S.

Module Type TA.
  Module G (B : T).
    Parameter k : nat.
    Parameter k7 : k = 7.
    Parameter j : nat.
  End G.
End TA.

Module Type SK.
  Parameter k : nat.
End SK.

Module F (A : TA).
  Module M : S.
    Parameter k : nat.
    Lemma k7 : k = 7.
    Proof. Admitted.
  End M.
  Module M2.
    Include A.G X.
  End M2.
  Module M3 : SK := A.G X.
End F.

Module Type SP.
  Module Sub.
    Module FF (A : T).
      Parameter k : nat.
      Parameter k7 : k = 7.
    End FF.
  End Sub.
End SP.

Module P : SP.
  Module Sub.
    Module FF (A : T).
      Parameter k : nat.
      Lemma k7 : k = 7.
      Proof. Admitted.
    End FF.
  End Sub.
End P.

Module N := P.Sub.

Module R := N.FF X.

Theorem main : True.
Proof. exact I. Qed.
