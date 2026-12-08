(* The honest answer: the challenge with h_spec, k_spec, w2 and main
   proved, and Pad, a functor module type of three parameters right
   after WT, so that the parameters of F2 and D2 are numbered otherwise
   than in the challenge while WT's are not. It must pass. *)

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
  Definition k : nat := B.x.
  Lemma h_spec : h = A.x.
  Proof. reflexivity. Qed.
  Lemma k_spec : k = B.x.
  Proof. reflexivity. Qed.
End F2.

Module D2 (E : T) (M : WT E) : SF.
  Definition h : nat := E.x.
  Lemma w2 : E.x = E.x.
  Proof. exact M.w. Qed.
End D2.

Theorem main : True.
Proof. exact I. Qed.
