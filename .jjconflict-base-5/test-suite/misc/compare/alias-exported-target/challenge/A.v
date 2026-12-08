(* The challenge of alias-exported-target: inside the sealed O, N is an
   alias of M sealed by S, and O's signature U declares M with the type SM,
   which leaves c open. The environment holds O.M as U shows it, c with no
   body; the kernel computed N from M as O's structure holds it, c := 1.
   answer/ is the honest answer, which writes N as a structure sealed by S
   that includes M: its fields are those of the alias, so it must pass. *)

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
  Module N : S := M.
End O.

Theorem main : True.
Proof.
Admitted.
