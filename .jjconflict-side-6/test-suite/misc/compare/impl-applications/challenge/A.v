(* The challenge of impl-applications: module expressions whose fields the
   comparator computes again from the expression as the kernel computed
   them, written in another form by the honest answer, answer/, which must
   pass. PartialApplicationInclude and SealedPartialApplication apply a
   functor of two parameters to one argument, so that the result keeps the
   second parameter, which the comparator renames to the module's own; the
   second one seals that result with a functor type of another parameter.
   InlineHidden and InlineExported apply a functor whose parameter's type
   has a Parameter Inline field, so that the application inlines the
   argument's definition: in InlineHidden the argument lies inside a sealed
   module, which the environment does not hold; in InlineExported the seal
   declares it with no body, so the environment holds it with none, while
   the kernel inlined the definition the structure holds. *)

Module Type T.
  Parameter x : nat.
End T.

Module X.
  Definition x : nat := 1.
End X.

Module Type TI.
  Parameter Inline xi : nat.
End TI.

Module PartialApplicationInclude.
  Module G2 (A : T) (B : T).
    Definition g : nat := A.x + B.x.
  End G2.
  Module M := G2 X.
End PartialApplicationInclude.

Module SealedPartialApplication.
  Module G2 (A : T) (B : T).
    Definition g : nat := A.x + B.x.
  End G2.
  Module Type SG.
    Parameter g : nat.
  End SG.
  Module Type FS (C : T).
    Parameter g : nat.
  End FS.
  Module M : FS := G2 X.
End SealedPartialApplication.

Module Type SH.
End SH.

Module InlineHidden : SH.
  Module XI.
    Definition xi : nat := 4.
  End XI.
  Module G (A : TI).
    Definition g : nat := A.xi.
  End G.
  Module N := G XI.
End InlineHidden.

Module Type UX.
  Declare Module XI : TI.
End UX.

Module InlineExported : UX.
  Module XI.
    Definition xi : nat := 4.
  End XI.
  Module G (A : TI).
    Definition g : nat := A.xi.
  End G.
  Module N := G XI.
End InlineExported.

Theorem main : True.
Proof.
Admitted.
