(* A relaxed guard on a helper that only an implementation's body names, where
   the functor parameter's type gives the constant a body: W (H : FTG) (Y : E0)
   := H Y and R := W FG E. FTG gives c the body 0; FG gives c the body bad,
   where bad is an unguarded fixpoint applied to 0, declared with
   bypass_check(guard). The kernel's check of FG against FTG converts bad with
   0 through that fixpoint. R's type gives c a body and FG.c's own flags are
   the default, so R is not sealed. thm's term names R.c. The closure selects
   R.c's public declaration and also walks its implementation declaration in
   the implementation view, reaches bad, names unsafe-fixpoint on Top.A.bad,
   which no config tolerates, and thm fails. A closure that walked only the
   public declaration would name no flag and pass thm. *)

#[bypass_check(guard)]
Definition bad : nat :=
  (fix z (n : nat) {struct n} : nat :=
     match n with 0 => 0 | S m => z (S m) end) 0.

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type FTG (X : E0).
  Definition c : nat := 0.
End FTG.

Module FG (X : E0).
  Definition c : nat := bad.
End FG.

Module W (H : FTG) (Y : E0) := H Y.

Module R := W FG E.

Theorem thm : exists n : nat, n = n.
Proof.
  exists R.c. reflexivity.
Qed.
