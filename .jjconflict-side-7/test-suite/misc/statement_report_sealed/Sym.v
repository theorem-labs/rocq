(* Objects for misc/statement_report_sealed.sh, compiled with
   -allow-rewrite-rules: a symbol f whose rewrite rule fires only in the
   kernel's check of MR against SR. SR gives u the type Is2n (f 2) and MR
   gives u the type Is2n 2 and the body is2n; s matches on MR.u and keeps no
   index, so s's term does not name f. The closure walks MR.u's declaration in
   SR beside MR's and names f as an axiom. *)

Symbol f : nat -> nat.
Rewrite Rule fid := f ?n => ?n.

Inductive Is2n : nat -> Type := is2n : Is2n 2.

Module Type SR.
  Parameter u : Is2n (f 2).
End SR.

Module MR : SR.
  Definition u : Is2n 2 := is2n.
End MR.

Definition s : nat := match MR.u with is2n => 0 end.
