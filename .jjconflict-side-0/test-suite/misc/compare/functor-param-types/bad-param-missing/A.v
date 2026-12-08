(* bad-param-missing: the honest answer with ParamMissing's parameter of
   T0, which is T without its field x. It must be refused at the
   parameter, naming x as missing. *)

Module Type T.
  Parameter x : nat.
End T.

Module Type T0.
End T0.

Module Type E.
End E.

Module ParamExtra (A : T).
  Lemma g_false : 0 = 1.
  Proof. Admitted.
End ParamExtra.

Module ParamMissing (A : T0).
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

Module Type SHidden.
End SHidden.

Module DeclaredFunctorParamExtra : SHidden.
  Declare Module G : FD.
End DeclaredFunctorParamExtra.

Theorem main : True.
Proof. exact I. Qed.
