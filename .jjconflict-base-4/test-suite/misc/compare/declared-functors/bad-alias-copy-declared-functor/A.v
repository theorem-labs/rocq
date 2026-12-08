(* bad-alias-copy-declared-functor: the honest answer with N the alias of
   the declared P, whose type SP writes H.R as the application G A, where
   the challenge's N is a structure whose H.R is a structure. *)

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

Module N := P.

Module Type S.
  Module G (A : T).
    Parameter k : nat.
  End G.
  Module R : SR.
    Parameter k : nat.
  End R.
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
