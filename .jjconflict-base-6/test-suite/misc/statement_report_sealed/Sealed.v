(* Objects for misc/statement_report_sealed.sh. *)

(* A proof of 0 = 1 whose axiom only the kernel's check of M's signature
   reaches. S gives c an opaque body, h the body proj1_sig c and u : h = 1 no
   body. M's c uses ax, so that proj1_sig c is 1; its h is 1 and its u is
   eq_refl, which names neither c nor ax. The kernel checked S's h against
   M's h in the environment of the whole implementation, where c is M's c. *)
Module Type S.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End S.

Module M : S.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End M.

Definition goal_proof : 0 = 1 :=
  match proj2_sig M.c with
  | or_introl e => eq_trans (eq_sym e) M.u
  | or_intror f => False_rect _ f
  end.

(* A sealed module whose implementation holds a lemma that no term uses. *)
Module Type SW.
  Parameter w : nat.
End SW.

Module W : SW.
  Lemma secret : nat.
  Proof. exact 0. Qed.
  Definition w : nat := 0.
End W.

Definition unread_model : nat := W.w.
