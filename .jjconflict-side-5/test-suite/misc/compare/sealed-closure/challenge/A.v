(* The closure of a theorem walks every declaration of the implementation of
   each sealed module of the answer that it reaches: the kernel checks a
   sealed module's signature in the environment of the whole implementation,
   so the signature can rest on a declaration that no term names. The shared
   library's sealed modules are walked whole only through an alias or a
   functor application that the answer writes. The task states thm and thm2.
   G is a sealed module of the task whose implementation hides a Parameter,
   which the config permits by name and which is still no declaration the
   task gives (bad-challenge-hidden). *)

Require Img.Logic Img.Lib.

Module Type SG.
  Parameter v : nat.
End SG.

Module G : SG.
  Parameter hidden : nat.
  Definition v : nat := 0.
End G.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
Admitted.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
Admitted.
