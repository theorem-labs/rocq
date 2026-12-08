(* A route through a functor parameter's type that keeps a constant whose
   implementation is declared with the guard unchecked, beside a sibling field
   that thm names: W (H : FTG) (Y : E0) := H Y and R := W FG E. FTG gives c
   and d the body 0; FG gives d the body 0 and declares c with
   bypass_check(guard) as an unguarded fixpoint applied to 0. thm's term names
   R.d alone. R's type, FTG's, keeps c with the guard checked where its
   implementation, FG's, declares c with unsafe-fixpoint, so R is sealed: the
   closure walks R's whole implementation, reaches R.c, names unsafe-fixpoint
   on R's c, which the config does not tolerate, and thm fails. A closure that
   did not count a relaxed typing flag of a kept constant as something R's
   type hides would not seal R, would walk only R.d's declarations, name no
   flag, and pass thm. *)

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type FTG (X : E0).
  Definition c : nat := 0.
  Definition d : nat := 0.
End FTG.

Module FG (X : E0).
  #[bypass_check(guard)]
  Definition c : nat :=
    (fix z (n : nat) {struct n} : nat :=
       match n with 0 => 0 | S m => z (S m) end) 0.
  Definition d : nat := 0.
End FG.

Module W (H : FTG) (Y : E0) := H Y.

Module R := W FG E.

Theorem thm : exists n : nat, n = n.
Proof.
  exists R.d. reflexivity.
Qed.
