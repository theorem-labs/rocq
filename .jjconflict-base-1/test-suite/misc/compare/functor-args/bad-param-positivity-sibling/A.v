(* A route through a functor parameter's type that keeps an inductive whose
   implementation is declared with positivity unchecked, beside a sibling
   field that thm names: W (H : FTI) (Y : E0) := H Y and R := W FI E. FTI
   keeps t and gives d the body 0; FI gives d the body 0 and declares t with
   bypass_check(positivity). thm's term names R.d alone. R's type, FTI's,
   keeps t with positivity checked where its implementation, FI's, declares t
   with assumed-positive, so R is sealed: the closure walks R's whole
   implementation, reaches R.t, names assumed-positive on R's t, which the
   config does not tolerate, and thm fails. A closure that did not count a
   relaxed typing flag of a kept inductive as something R's type hides would
   not seal R, would walk only R.d's declarations, name no flag, and pass thm.
   Elimination schemes are off: coqc gives FI's t no t_rect, so it would
   refuse W FI E for the t_rect of FTI that FI lacks. *)

Unset Elimination Schemes.

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type FTI (X : E0).
  Inductive t : Type := mk : t.
  Definition d : nat := 0.
End FTI.

Module FI (X : E0).
  #[bypass_check(positivity)]
  Inductive t : Type := mk : t.
  Definition d : nat := 0.
End FI.

Module W (H : FTI) (Y : E0) := H Y.

Module R := W FI E.

Theorem thm : exists n : nat, n = n.
Proof.
  exists R.d. reflexivity.
Qed.
