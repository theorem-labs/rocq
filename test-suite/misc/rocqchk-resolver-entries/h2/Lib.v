(* misc/rocqchk_resolver_entries.sh, H2 (row B8, the honest form, with
   bool for nat; rocq-stdlib
   V9.2.0's FSetAVL, FSetList and FSetWeakList hold the same shape): F's
   body aliases its parameter, E := X, and M := F A applies F to A, which
   includes B. coqc copies A's entries under M.E, so the resolvers of the
   library, of M and of M.E have the entry M.E.extra -> B.extra, a name
   that M.E's type T does not declare, whose target is declared with the
   same label. The forged twins retarget M.E's entry to B.t, another label
   (H2-label), or to Z.extra, which nothing declares (H2-none). *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type T.
  Parameter t : bool.
End T.

Module B.
  Definition t : bool := true.
  Definition extra : bool := false.
End B.

Module A.
  Include B.
End A.

Module F (X : T).
  Module E := X.
End F.

Module M := F A.
