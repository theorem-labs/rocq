(* The challenge of functor-param-deep: the module type of a functor
   parameter must be the same in the answer, with no field more and no
   body more, at every depth. answer/ is the honest answer, which keeps each
   parameter's module type; it must pass. Each bad-<row>/ changes the
   parameter of one functor, which nothing applies, and must be refused.
   bad-param-prop-defined: the answer's TP defines p, a proposition the
   challenge's leaves open, so its ParamPropDefined asks of its argument
   that p be or_introl I, and proves which from that.
   bad-param-modtype-extra: the module type Inner inside the parameter's
   type has a field y more.
   bad-param-functor-extra: the body type of the declared functor G inside
   the parameter's type has a field y more.
   ParamPropProved: the answer's TQ proves the lemma q that the
   challenge's leaves admitted. An opaque proof in a parameter's type asks
   nothing of the argument, so the honest answer passes. *)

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

Module ParamModtypeExtra (A : TM).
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
  Proof. Admitted.
End TQ.

Module ParamPropProved (A : TQ).
  Definition k : nat := 0.
End ParamPropProved.

Theorem main : True.
Proof.
Admitted.
