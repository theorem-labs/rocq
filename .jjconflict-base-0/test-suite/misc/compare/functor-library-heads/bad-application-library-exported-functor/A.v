(* bad-application-library-exported-functor: the honest answer with M the
   application O.G X, where O.G is the functor of Top.B under the sealed O,
   whose implementation defines k := 7, and the challenge's M leaves k
   open. *)

Require Import Top.B.

Module X.
  Definition x : nat := 1.
End X.

Module Type S.
  Parameter k : nat.
  Parameter k7 : k = 7.
End S.

Module M := O.G X.

Theorem main : True.
Proof. exact I. Qed.
