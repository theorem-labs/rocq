(* The challenge of declared-types: a declared module keeps its module
   type, and a module type can hold a module with an implementation, which
   the declared module then keeps too. D is declared with S, which declares
   Sub with SS, and D2 with S2, which implements Sub2. answer/ is the honest
   answer, which keeps both module types; it must pass.
   bad-declared-type-implements: S implements Sub, defining k, which the
   challenge leaves open, and proving k7 from it. bad-declared-type-other-
   body: S2's Sub2 defines f otherwise and proves f_spec from it. Each must
   be refused naming the field: a declared module's implementation is the
   one its type holds. *)

Module Type SS.
  Parameter k : nat.
  Parameter k7 : k = 7.
End SS.

Module Type S.
  Declare Module Sub : SS.
End S.

Declare Module D : S.

Module Type SS2.
  Parameter f : nat -> nat.
  Parameter f_spec : forall n, f n = n + n + 1.
End SS2.

Module Type S2.
  Module Sub2 : SS2.
    Definition f (n : nat) : nat := 2 * n.
    Lemma f_spec : forall n, f n = n + n + 1.
    Proof. Admitted.
  End Sub2.
End S2.

Declare Module D2 : S2.

Theorem main : True.
Proof.
Admitted.
