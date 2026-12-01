(* misc/rocqchk_name_parts.sh, row A6-recarg-client: the honest library,
   checked with its honest client Client.v. A forged tree gives T's own
   label the canonical part T2 (a kernel name that dT2 names). No
   declaration here is a fixpoint (no elimination schemes). *)
Unset Elimination Schemes.
Inductive T : Set := leaf : T | node : T -> T.
Inductive T2 : Set := leaf2 : T2 | node2 : T2 -> T2.
Definition dT2 : T2 -> T2 := fun x => x.
