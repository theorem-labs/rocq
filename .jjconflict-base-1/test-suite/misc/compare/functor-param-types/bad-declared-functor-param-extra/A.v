(* bad-declared-functor-param-extra: the honest answer with the declared
   functor DeclaredFunctorParamExtra.G of FD', whose parameter is of T',
   which has T's field x and a field y : 0 = 1 more. G lies inside a
   sealed module, where only the walk sees it. It must be refused at G's
   parameter, naming y. *)

Module Type T.
  Parameter x : nat.
End T.

Module Type T'.
  Parameter x : nat.
  Parameter y : 0 = 1.
End T'.

Module Type E.
End E.

Module ParamExtra (A : T).
  Lemma g_false : 0 = 1.
  Proof. Admitted.
End ParamExtra.

Module ParamMissing (A : T).
  Definition k : nat := 0.
End ParamMissing.

Module Type TN.
  Declare Module Sub : T.
End TN.

Module ParamExtraNested (A : TN).
  Definition k : nat := A.Sub.x.
End ParamExtraNested.

Module ParamEmptyExtra (A : E).
  Definition k : nat := 0.
End ParamEmptyExtra.

Module Type ModtypeParamExtra (B : T).
  Parameter r : nat.
End ModtypeParamExtra.

Module Type ModtypeParamSecond (B : T) (C : T).
  Parameter r : nat.
End ModtypeParamSecond.

Module Type FD (B : T).
  Parameter r : nat.
End FD.

Module Type FD' (B : T').
  Parameter r : nat.
End FD'.

Module Type SHidden.
End SHidden.

Module DeclaredFunctorParamExtra : SHidden.
  Declare Module G : FD'.
End DeclaredFunctorParamExtra.

Theorem main : True.
Proof. exact I. Qed.
