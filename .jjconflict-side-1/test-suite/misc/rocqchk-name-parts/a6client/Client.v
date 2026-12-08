(* misc/rocqchk_name_parts.sh, row A6-recarg-client: the honest client of
   Lib.v. size is a fixpoint over T whose recursive call is on u, a
   subterm of its argument by T's recursive-argument tree: the guard
   (kernel/inductive.ml, match_inductive) compares the match's inductive
   with the tree's label by canonical part. *)
Require Import NP.Lib.
Fixpoint size (t : T) : nat := match t with leaf => 0 | node u => S (size u) end.
