(* The honest answer of alias-exported-target: the challenge with main
   proved and O's N written as a structure sealed by S that includes M. It
   must pass. *)

Module Type S.
  Parameter c : nat.
End S.

Module Type SM.
  Parameter c : nat.
End SM.

Module Type U.
  Declare Module M : SM.
End U.

Module O : U.
  Module M.
    Definition c : nat := 1.
  End M.
  Module N : S.
    Include M.
  End N.
End O.

Theorem main : True.
Proof. exact I. Qed.
