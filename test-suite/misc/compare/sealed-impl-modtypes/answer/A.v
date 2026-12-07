(* The honest answer: the challenge with MTT.w_refl, FTT.r, FTT2.r2 and thm
   proved, and Pre0 and Pre2, functor module types right before FTT and
   FTT2, so that their parameters are numbered otherwise than in the
   challenge. It must pass:
   w_refl is a proposition only in an environment that holds MTT's field
   w, and the types of r and r2 are the challenge's only after the
   parameter renaming, r2's at the second place.
   These are honest rows of the environment walk over module types that
   07e45e36 refuses or stops on, so this case is red there and green at
   the head; they live apart from sealed-impl so that sealed-impl's honest
   answer passes at 07e45e36 and its bad rows can be shown red there. *)

Module Type T.
  Parameter x : nat.
End T.

(* A top-level module type whose lemma, admitted in the challenge, has a
   type that names its own field w, which no table holds. *)
Module Type MTT.
  Parameter w : nat.
  Lemma w_refl : w = w.
  Proof. reflexivity. Qed.
End MTT.

Module Type Pre0 (B : T).
End Pre0.

(* A top-level functor module type whose lemma, admitted in the challenge,
   names its parameter B. *)
Module Type FTT (B : T).
  Lemma r : B.x = B.x.
  Proof. reflexivity. Qed.
End FTT.

Module Type Pre2 (B : T) (C : T) (D : T).
End Pre2.

(* A top-level functor module type of two parameters whose lemma, admitted
   in the challenge, names its second parameter C. *)
Module Type FTT2 (B : T) (C : T).
  Lemma r2 : C.x = C.x.
  Proof. reflexivity. Qed.
End FTT2.

Theorem thm : True.
Proof. exact I. Qed.
