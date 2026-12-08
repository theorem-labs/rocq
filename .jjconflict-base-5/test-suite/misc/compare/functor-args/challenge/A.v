(* A functor entered again with its arguments in another order: in R :=
   Swap PA Za Zb, where Swap (X) (A) (B) := X B A, PA := Swap Fst2 and Fst2
   (A) (B) := A, Swap's body applies PA to B and A, so Swap is entered again
   with A := Zb and B := Za, and R is Za. R's type is F2's, so the kernel's
   names of R's fields are R's own, and only the reading of R's
   implementation finds Za. The closure binds each parameter to the module
   that the argument in its position names where the application is
   written, read through the parameters already bound there. The task
   states thm; the answers build the modules. *)

Theorem thm : exists n : nat, n = n.
Proof.
Admitted.
