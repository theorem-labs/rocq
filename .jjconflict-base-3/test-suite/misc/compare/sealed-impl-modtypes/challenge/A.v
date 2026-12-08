(* Honest rows of the environment walk over module types that 07e45e36
   refuses or stops on: a top-level module type whose admitted lemma's
   type names its own field (the typing environment), and a top-level
   functor module type whose admitted lemma names its parameter, which the
   answer numbers otherwise (the parameter renaming), at the first place
   and, in a functor module type of two parameters, at the second. This
   case is red at 07e45e36 and green at the head. It lives apart from
   sealed-impl so that sealed-impl's honest answer passes at 07e45e36 and
   its bad rows can be shown red there. *)

Module Type T.
  Parameter x : nat.
End T.

(* A top-level module type whose admitted lemma's type names its own field
   w, which no table holds. *)
Module Type MTT.
  Parameter w : nat.
  Lemma w_refl : w = w.
  Proof. Admitted.
End MTT.

(* A top-level functor module type whose admitted lemma names its
   parameter B. *)
Module Type FTT (B : T).
  Lemma r : B.x = B.x.
  Proof. Admitted.
End FTT.

(* A top-level functor module type of two parameters whose admitted lemma
   names its second parameter C, which the answer numbers otherwise (the
   parameter renaming at the second place). *)
Module Type FTT2 (B : T) (C : T).
  Lemma r2 : C.x = C.x.
  Proof. Admitted.
End FTT2.

Theorem thm : True.
Proof.
Admitted.
