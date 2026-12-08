(* bad-param-empty-extra: the honest answer with ParamEmptyExtra's
   parameter of T, where the challenge's is of the empty E. It must be
   refused at the parameter, naming x. *)

Module Type T.
  Parameter x : nat.
End T.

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

Module ParamEmptyExtra (A : T).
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

Module Type SHidden.
End SHidden.

Module DeclaredFunctorParamExtra : SHidden.
  Declare Module G : FD.
End DeclaredFunctorParamExtra.

Theorem main : True.
Proof. exact I. Qed.
