(* misc/rocqchk_name_parts.sh, rows A6-recarg-own and A6-recarg-other: the
   honest library. The recursive-argument tree (mind_recargs) of T names T,
   its own block; that of W names W and the nested Lst. A forged tree gives
   T's label the canonical part T2, or Lst's label the canonical part Lst2
   (kernel names that dT2 and dLst2 name). No declaration here is a
   fixpoint (no elimination schemes), so the guard reads no label of a
   forged tree in this library. *)
Unset Elimination Schemes.
Inductive T : Set := leaf : T | node : T -> T.
Inductive T2 : Set := leaf2 : T2 | node2 : T2 -> T2.
Definition dT2 : T2 -> T2 := fun x => x.
Inductive Lst (A : Type) : Type := lnil : Lst A | lcons : A -> Lst A -> Lst A.
Inductive Lst2 (A : Type) : Type := lnil2 : Lst2 A | lcons2 : A -> Lst2 A -> Lst2 A.
Definition dLst2 (A : Type) : Type := Lst2 A.
Inductive W : Type := wnode : Lst W -> W.
