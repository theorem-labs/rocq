(* misc/rocqchk_resolver_entries.sh, IndError-ok and IndError: compiled with
   positivity checking off, this library holds the non-positive inductive
   bad, whose constructor takes an argument of type (bad -> bad); coqc stores
   its mind_typing_flags with check_positive = false, so rocqchk accepts it.
   B includes A, so B's resolver has the honest entry B.x -> A.x. The forged
   copy (forge.ml setpos bad) sets check_positive to true, and rocqchk then
   runs positivity on the stored block and refuses it with InductiveError. *)
Unset Elimination Schemes.
Unset Positivity Checking.
Inductive bad : Prop := badc : forall (_ : (forall (_ : bad), bad)), bad.
Set Positivity Checking.

Module A.
  Definition x : Prop := bad.
End A.

Module B.
  Include A.
End B.
