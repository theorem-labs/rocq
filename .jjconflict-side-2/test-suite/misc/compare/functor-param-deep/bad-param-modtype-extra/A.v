(* bad-param-modtype-extra: the honest answer with ParamModtypeExtra's
   parameter of TMX, whose module type Inner has a field y more. *)

Module Type T.
  Parameter x : nat.
End T.

Module Type TP.
  Parameter p : True \/ True.
End TP.

Module ParamPropDefined (A : TP).
  Lemma which : A.p = or_introl I.
  Proof. Admitted.
End ParamPropDefined.

Module Type TM.
  Module Type Inner.
    Parameter z : nat.
  End Inner.
End TM.

Module Type TMX.
  Module Type Inner.
    Parameter z : nat.
    Parameter y : nat.
  End Inner.
End TMX.

Module ParamModtypeExtra (A : TMX).
  Definition k : nat := 0.
End ParamModtypeExtra.

Module Type FTB (B : T).
  Parameter r : nat.
End FTB.

Module Type TG.
  Declare Module G : FTB.
End TG.

Module ParamFunctorExtra (A : TG).
  Definition k : nat := 0.
End ParamFunctorExtra.

Module Type TQ.
  Lemma q : True \/ True.
  Proof. left. exact I. Qed.
End TQ.

Module ParamPropProved (A : TQ).
  Definition k : nat := 0.
End ParamPropProved.

Theorem main : True.
Proof. exact I. Qed.
