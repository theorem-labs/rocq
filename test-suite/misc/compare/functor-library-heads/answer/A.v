(* The honest answer of functor-library-heads: the challenge with main
   proved. It must pass. *)

Require Import Top.B.

Module X.
  Definition x : nat := 1.
End X.

Module Type S.
  Parameter k : nat.
  Parameter k7 : k = 7.
End S.

Module M : S.
  Parameter k : nat.
  Lemma k7 : k = 7.
  Proof. Admitted.
End M.

Theorem main : True.
Proof. exact I. Qed.
