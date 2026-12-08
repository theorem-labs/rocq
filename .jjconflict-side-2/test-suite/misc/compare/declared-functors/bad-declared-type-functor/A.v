(* bad-declared-type-functor: the honest answer with the type S of the
   declared D writing R as the application G X of the functor G that S
   writes, where the challenge's S writes R as a structure sealed by SR. *)

Module Type T.
  Parameter x : nat.
End T.

Module X.
  Definition x : nat := 1.
End X.

Module Type E.
End E.

Module Type SR.
  Parameter k : nat.
End SR.

Module Type SP.
  Module G (A : E).
    Parameter k : nat.
  End G.
  Module H (A : E).
    Module R := G A.
  End H.
End SP.

Declare Module P : SP.

Module N.
  Module G (A : E).
    Parameter k : nat.
  End G.
  Module H (A : E).
    Module R.
      Parameter k : nat.
    End R.
  End H.
End N.

Module Type S.
  Module G (A : T).
    Parameter k : nat.
  End G.
  Module R := G X.
End S.

Declare Module D : S.

Module Type S2.
  Module G (A : T).
    Parameter k : nat.
  End G.
  Module R := G X.
End S2.

Module D2 : S2.
  Module G (A : T).
    Parameter k : nat.
  End G.
  Module R : SR.
    Parameter k : nat.
  End R.
End D2.

Theorem main : True.
Proof. exact I. Qed.
