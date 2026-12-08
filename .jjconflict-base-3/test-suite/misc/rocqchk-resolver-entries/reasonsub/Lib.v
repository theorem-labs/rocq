(* misc/rocqchk_resolver_entries.sh, B8-reason-subtypes: why row B8 accepts
   an entry whose key no declaration holds. M := F A is H2's shape, so the
   resolvers of the library, of M and of M.E have the entry M.E.extra ->
   B.extra, B.extra : bool, which M.E's type T does not declare. G's
   parameter type T2 declares extra : unit, and R := G A2 applies G to A2,
   which has it. The forged copy makes R the application G M.E, which
   would give the key M.E.extra a declaration, G's Y.extra : unit, unlike
   its target's type: rocqchk's Mod_checking.check_mexpr checks M.E
   against T2 with Subtyping.check_subtypes first, and M.E declares no
   extra. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.
Inductive unit : Set := tt.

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

Module Type T2.
  Parameter t : bool.
  Parameter extra : unit.
End T2.

Module G (Y : T2).
  Definition use : unit := Y.extra.
End G.

Module A2.
  Definition t : bool := true.
  Definition extra : unit := tt.
End A2.

Module R := G A2.
