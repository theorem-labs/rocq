(* The challenge of functor-param-types: the module type of each functor
   parameter must have the same fields in the answer as here, no field
   less and no field more, at every depth. A field more asks more of the
   argument: an answer ParamExtra whose parameter has a field y : 0 = 1
   could prove the false g_false from it. answer/ is the honest answer,
   which keeps each parameter's module type; it must pass. Each
   bad-<row>/ changes one parameter of one functor, or of one functor
   module type, which nothing applies (bad-param-extra also proves g_false
   from it), and must be refused. *)

Module Type T.
  Parameter x : nat.
End T.

Module Type E.
End E.

(* bad-param-extra: a parameter of T with a field y more. *)
Module ParamExtra (A : T).
  Lemma g_false : 0 = 1.
  Proof. Admitted.
End ParamExtra.

(* bad-param-missing: a parameter of T without its field x. *)
Module ParamMissing (A : T).
  Definition k : nat := 0.
End ParamMissing.

(* bad-param-extra-nested: a parameter whose submodule Sub has a field y
   more. *)
Module Type TN.
  Declare Module Sub : T.
End TN.

Module ParamExtraNested (A : TN).
  Definition k : nat := A.Sub.x.
End ParamExtraNested.

(* bad-param-empty-extra: a parameter of T where the challenge's is of the
   empty E. *)
Module ParamEmptyExtra (A : E).
  Definition k : nat := 0.
End ParamEmptyExtra.

(* bad-modtype-param-extra: the parameter of a functor module type, with a
   field y more. *)
Module Type ModtypeParamExtra (B : T).
  Parameter r : nat.
End ModtypeParamExtra.

(* bad-modtype-param-second-extra: the second parameter of a functor module
   type, with a field y more. *)
Module Type ModtypeParamSecond (B : T) (C : T).
  Parameter r : nat.
End ModtypeParamSecond.

(* bad-declared-functor-param-extra: a declared functor inside a sealed
   module, where only the walk sees it, whose module type's parameter has
   a field y more in the answer. *)
Module Type FD (B : T).
  Parameter r : nat.
End FD.

Module Type SHidden.
End SHidden.

Module DeclaredFunctorParamExtra : SHidden.
  Declare Module G : FD.
End DeclaredFunctorParamExtra.

Theorem main : True.
Proof.
Admitted.
