(* misc/rocqchk_resolver_entries.sh, H4 (row B8m, the honest form, with
   bool for nat): F's body
   aliases its parameter, E := X, and M := F A applies F to A, which holds
   the alias K := Q. coqc copies A's entries under M.E, so the library's
   resolver has the module-path entry M.E.K -> Q, at a path that no module
   is at (M.E's type T declares no K), whose target is declared with
   another last label. The forged twins retarget it, in the library's
   resolver, to Z, which nothing declares (H4-none), to the root of RE.Nope,
   a library that the environment does not hold (H4-root-none), and to the
   library's own root (H4-root-self); H4-leaf gives the constant leaf Q.q
   of d4's body the user part M.E.K.q, a name below the entry's key, and
   the canonical part Q.q. This library requires nothing, so the libraries
   that rocqchk loads before it are none. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type T.
End T.

Module Q.
  Definition q : bool := true.
End Q.

Module A.
  Module K := Q.
End A.

Module F (X : T).
  Module E := X.
End F.

Module M := F A.

Definition d4 : bool := Q.q.
