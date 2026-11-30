(* misc/rocqchk_resolver_entries.sh, BK-param, its twin and BP-param: the
   type XT of F's parameter P includes Q, so the parameter type's resolver
   has the entry P.c -> Q.c. The forged copies add to it P.zz -> A.zz
   (BK-param: zz is declared nowhere) or P.y -> A.y (BP-param: y is a
   field of F's body, which P's type does not declare). *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Definition x : bool := true.
End A.

Module Q.
  Definition c : bool := true.
End Q.

Module Type XT.
  Include Q.
End XT.

Module F (P : XT).
  Definition y : bool := P.c.
End F.
