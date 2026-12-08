(* A case beside sealed-impl: functors of two
   parameters whose bodies name each parameter, so that an answer parameter
   renamed to the challenge's parameter at another place than its own is
   seen (module table: a functor with n parameters against a functor with n
   parameters, each answer parameter renamed to the challenge's parameter
   at the same place). Every functor of sealed-impl has one parameter.
   answer/ is the honest answer, whose functors' parameters are numbered
   otherwise; each bad-<row>/ forges one refuse row. 07e45e36 compares no
   functor, so the honest answer passes there and each bad row passes
   wrongly there. *)

Module Type T.
  Parameter x : nat.
End T.

(* The module type of D2's second parameter, which names D2's first. The
   answer declares WT before its Pad, so that WT's own parameter is
   numbered alike on both sides. *)
Module Type WT (E : T).
  Parameter w : E.x = E.x.
End WT.

Module Type SF.
  Parameter h : nat.
End SF.

(* h names the first parameter and k the second; the answer proves h_spec
   and k_spec (bad-param-swap, bad-param-swap-second). *)
Module F2 (A : T) (B : T) : SF.
  Definition h : nat := A.x.
  Definition k : nat := B.x.
  Lemma h_spec : h = A.x.
  Proof. Admitted.
  Lemma k_spec : k = B.x.
  Proof. Admitted.
End F2.

(* The module type of the second parameter names the first, so it is
   compared only after the first parameter is renamed; the answer proves
   w2 from the second parameter's field. *)
Module D2 (E : T) (M : WT E) : SF.
  Definition h : nat := E.x.
  Lemma w2 : E.x = E.x.
  Proof. Admitted.
End D2.

Theorem main : True.
Proof.
Admitted.
