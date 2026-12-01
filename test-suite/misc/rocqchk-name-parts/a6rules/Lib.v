(* misc/rocqchk_name_parts.sh, rows A6-rules-*: the honest library,
   compiled with -allow-rewrite-rules. add_rew's first rule has the symbol
   add and the pattern head uz, a constructor of U; its second has the
   right-hand side us (add ?n ?m). A forged rule gives the symbol of the
   first rule (A6-rules-symbol) or the add of the second's right-hand side
   (A6-rules-rhs) the canonical part add2, or the inductive of uz
   (A6-rules-head) the canonical part U2: kernel names that dadd2 and dU2
   name. *)
Unset Elimination Schemes.
Inductive U : Set := uz : U | us : U -> U.
Inductive U2 : Set := uz2 : U2 | us2 : U2 -> U2.
Definition dU2 : U2 -> U2 := fun x => x.
Symbol add : U -> U -> U.
Symbol add2 : U -> U -> U.
Definition dadd2 : U -> U -> U := add2.
Rewrite Rules add_rew :=
| add ?n uz => ?n
| add ?n (us ?m) => us (add ?n ?m).
