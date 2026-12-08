(* A route through a functor parameter's type that keeps an inductive whose
   implementation is declared with positivity unchecked: W (H : FTI) (Y : E0)
   := H Y and R := W FI E. FTI keeps the inductive t with its constructor mk;
   FI declares the same t with bypass_check(positivity), so the inductive that
   the kernel's check of FI against FTI, where it types W FI E, takes for
   FTI's t is one whose positivity it never checked. thm is a correct proof
   whose term names R.t through R.mk: it gives its witness with exact, which
   keeps the match (exists would store it reduced to 0). R's type, FTI's,
   keeps t with positivity checked where its implementation, FI's, declares t
   with assumed-positive, so R is sealed: the closure walks R's
   implementation, names assumed-positive on R's t, which the config does not
   tolerate, and thm fails. A closure that did not count a relaxed flag as
   something R's type hides, did not walk R.t's implementation declaration
   and did not walk the reading's steps would read R.t's public declaration,
   FTI's, name no flag, and pass thm; bad-param-positivity-sibling pins the
   flag rule alone. Elimination schemes are off: coqc gives FI's t no t_rect,
   so it would refuse W FI E for the t_rect of FTI that FI lacks. *)

Unset Elimination Schemes.

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type FTI (X : E0).
  Inductive t : Type := mk : t.
End FTI.

Module FI (X : E0).
  #[bypass_check(positivity)]
  Inductive t : Type := mk : t.
End FI.

Module W (H : FTI) (Y : E0) := H Y.

Module R := W FI E.

Theorem thm : exists n : nat, n = n.
Proof.
  exact (ex_intro (fun n => n = n) (match R.mk with R.mk => 0 end) eq_refl).
Qed.
