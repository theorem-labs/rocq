(* bad-param-swap-second: the honest answer with k := A.x where the
   challenge has B.x, F2's second parameter; k_spec, which no longer
   holds, stays admitted. A renaming that renames the second parameter
   to the first would pass it. *)

Module Type T.
  Parameter x : nat.
End T.

Module Type WT (E : T).
  Parameter w : E.x = E.x.
End WT.

Module Type Pad (C : T) (D : T) (P : T).
End Pad.

Module Type SF.
  Parameter h : nat.
End SF.

Module F2 (A : T) (B : T) : SF.
  Definition h : nat := A.x.
  Definition k : nat := A.x.
  Lemma h_spec : h = A.x.
  Proof. reflexivity. Qed.
  Lemma k_spec : k = B.x.
  Proof. Admitted.
End F2.

Module D2 (E : T) (M : WT E) : SF.
  Definition h : nat := E.x.
  Lemma w2 : E.x = E.x.
  Proof. exact M.w. Qed.
End D2.

Theorem main : True.
Proof. exact I. Qed.
