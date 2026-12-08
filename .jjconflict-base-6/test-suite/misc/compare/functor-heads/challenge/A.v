(* The challenge of functor-heads: functors that a module type writes, so
   that their signature is the type's specification of the functor and not
   its implementation. On the answer's side the comparator reads the
   signature of a functor as its implementation only where it reached the
   functor through implementations alone. answer/ is the honest answer,
   the challenge with main proved; it must pass.
   bad-application-parameter-functor: F's M is the application A.G X of a
   functor that the parameter's type TA writes, where the challenge's M
   leaves k open.
   bad-application-alias-copy-functor: R is the application N.FF X, where N
   is the copy of P.Sub, a module that the seal SP writes, with its functor
   FF, and the challenge's R is a structure that leaves k open. Each must be
   refused for the form of its module.
   F's M2 is the application A.G X in the challenge and a structure that
   includes it in the honest answer: on the challenge's side the comparator
   reads a functor that a type writes, since those fields are what the
   kernel gave the challenge's module, so the honest answer passes.
   bad-sealed-type-functor-defines: F's M3, the application A.G X sealed
   by SK, which hides G's j, written as a structure that defines j; the
   comparator must refuse j. *)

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
  Module M2 := A.G X.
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

Module R.
  Parameter k : nat.
  Lemma k7 : k = 7.
  Proof. Admitted.
End R.

Theorem main : True.
Proof.
Admitted.
