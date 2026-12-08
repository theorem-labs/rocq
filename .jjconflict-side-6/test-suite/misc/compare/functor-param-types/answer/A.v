(* The honest answer of functor-param-types: the challenge with main
   proved. Each functor parameter keeps the challenge's module type, and
   g_false stays admitted. It must pass. *)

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
