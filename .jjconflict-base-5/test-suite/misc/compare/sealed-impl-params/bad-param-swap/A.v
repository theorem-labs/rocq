(* bad-param-swap: the honest answer with F2's parameters swapped in its
   body, h := B.x and k := A.x where the challenge has A.x and B.x;
   h_spec and k_spec, which no longer hold, stay admitted. A renaming of
   the answer's parameters by another place than their own would pass
   it. *)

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
  Definition h : nat := B.x.
  Definition k : nat := A.x.
  Lemma h_spec : h = A.x.
  Proof. Admitted.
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
