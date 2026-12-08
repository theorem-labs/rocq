(* A library root of the image that declares an inductive whose user arity
   names the library's axiom lax, which its reduced arity does not; lv
   matches on lmkw. A library's inductive is read through the terms the
   closure reaches, and its user arity is not walked: the closure walks
   mind_user_arity only for an inductive outside the libraries the answer
   cannot write. *)

Axiom lax : nat.

Inductive lw : (fun _ : nat => Set) lax := lmkw : lw.

Definition lv : nat := match lmkw with lmkw => 0 end.
