(* The challenge of functor-library-heads: M leaves k open. answer/ is the
   honest answer, the challenge with main proved; it must pass.
   bad-application-library-exported-functor: M is the application O.G X of
   the functor of another library, which the walk finds in the environment
   under the sealed O; the comparator must refuse M for its form. *)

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
Proof.
Admitted.
