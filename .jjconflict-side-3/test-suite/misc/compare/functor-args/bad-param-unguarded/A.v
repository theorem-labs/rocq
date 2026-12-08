(* A route through a functor parameter's type that keeps a constant whose
   implementation is declared with the guard unchecked: W (H : FTG) (Y : E0)
   := H Y and R := W FG E. FTG gives c the body 0; FG's c is an unguarded
   fixpoint applied to 0, declared with bypass_check(guard), which reduces to
   0, so the kernel's check of FG against FTG, where it types W FG E, computes
   c through that fixpoint. thm is a correct proof whose term names R.c. R's
   type, FTG's, keeps c with the guard checked where its implementation, FG's,
   declares c with unsafe-fixpoint, so R is sealed: the closure walks R's
   implementation, names unsafe-fixpoint on R's c, which the config does not
   tolerate, and thm fails. A closure that did not count a relaxed flag as
   something R's type hides, did not walk R.c's implementation declaration
   and did not walk the reading's steps would read R.c's public declaration,
   FTG's, name no flag, and pass thm; bad-param-unguarded-sibling pins the
   flag rule alone. *)

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type FTG (X : E0).
  Definition c : nat := 0.
End FTG.

Module FG (X : E0).
  #[bypass_check(guard)]
  Definition c : nat :=
    (fix z (n : nat) {struct n} : nat :=
       match n with 0 => 0 | S m => z (S m) end) 0.
End FG.

Module W (H : FTG) (Y : E0) := H Y.

Module R := W FG E.

Theorem thm : exists n : nat, n = n.
Proof.
  exists R.c. reflexivity.
Qed.
