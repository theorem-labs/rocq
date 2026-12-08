(* A second library of the task, which bad-missing-library leaves out
   (module table: a library root against no such library). It requires the
   pre-checked library Top.A.N0, so that the challenge holds the configured
   theorem Top.A.N0.q0: A.v cannot, since coqc does not load a library
   Top.A.N0 beside A.v's module N0. *)

Require Top.A.N0.

Definition bval : nat := 0.
