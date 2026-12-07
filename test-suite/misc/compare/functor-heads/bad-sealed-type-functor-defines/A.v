(* bad-sealed-type-functor-defines: the honest answer with F's M3 a
   structure sealed by SK that defines j := 3, where the challenge's M3 is
   the application A.G X sealed by SK, whose j is open. The seal SK hides j,
   so only the fields the challenge's side reads from TA's G show it. *)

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
  Module M3 : SK.
    Parameter k : nat.
    Parameter k7 : k = 7.
    Definition j : nat := 3.
  End M3.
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

Module R.
  Parameter k : nat.
  Lemma k7 : k = 7.
  Proof. Admitted.
End R.

Theorem main : True.
Proof. exact I. Qed.
