(* misc/rocqchk_resolver_entries.sh, H3b (row B7, the honest form, with
   bool for nat): T declares
   a functor F, and T' is T with Module F := G, where G includes B. T''s
   resolver has the entry T'.F.x -> B.x, a name in the body of the nested
   functor T'.F, whose target is declared with the same label. The forged
   twins retarget it to bool, another label (H3b-label), or to Z.x, which
   nothing declares (H3b-none). *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type S0.
End S0.

Module Type T0.
End T0.

Module Type T.
  Declare Module F (X : S0) : T0.
End T.

Module B.
  Definition x : bool := true.
End B.

Module G (X : S0).
  Include B.
End G.

Module Type T' := T with Module F := G.
