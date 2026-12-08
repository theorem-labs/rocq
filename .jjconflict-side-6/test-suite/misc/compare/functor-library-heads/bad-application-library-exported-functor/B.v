(* A library of the task that A.v requires: O is sealed by U, which writes
   the functor G with k open, and O's own G defines k := 7 and proves k7.
   The environment holds O.G as U writes it. *)

Module Type T.
  Parameter x : nat.
End T.

Module Type U.
  Module G (A : T).
    Parameter k : nat.
    Parameter k7 : k = 7.
  End G.
End U.

Module O : U.
  Module G (A : T).
    Definition k : nat := 7.
    Lemma k7 : k = 7.
    Proof. reflexivity. Qed.
  End G.
End O.
