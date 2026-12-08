(* bad-alias-copy-sealed-functor: the honest answer with N the alias of
   O, a module sealed by SP whose own G defines k := 7, where the
   challenge's N is a structure whose H.R is a structure that leaves k
   open. The copy of a sealed module is made from its seal, so the
   comparator must refuse N.H.R for its form. *)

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

Module O : SP.
  Module G (A : E).
    Definition k : nat := 7.
  End G.
  Module H (A : E).
    Module R := G A.
  End H.
End O.

Module N := O.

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
