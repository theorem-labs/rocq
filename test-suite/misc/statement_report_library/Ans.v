(* Objects for misc/statement_report_library.sh: the answer's library, bound
   with -Q. own_proof proves 0 = 1 through the answer's own sealed MA,
   lib_proof through the library's MA by the library's own names,
   alias_proof through N, the answer's alias of the library's MA,
   link_proof through LibL.Seal.MA, whose file user-contrib reaches only
   through a link to a directory outside it, and file_proof through
   LibF.Seal.MA, whose directory lies in user-contrib and whose Seal.vo is a
   link to a file outside it. *)

Require LibS.Seal LibL.Seal LibF.Seal.

Module Type SA.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End SA.

Module MA : SA.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End MA.

Definition own_proof : 0 = 1 :=
  match proj2_sig MA.c with
  | or_introl e => eq_trans (eq_sym e) MA.u
  | or_intror f => False_rect _ f
  end.

Definition lib_proof : 0 = 1 :=
  match proj2_sig LibS.Seal.MA.c with
  | or_introl e => eq_trans (eq_sym e) LibS.Seal.MA.u
  | or_intror f => False_rect _ f
  end.

Module N := LibS.Seal.MA.

Definition alias_proof : 0 = 1 :=
  match proj2_sig N.c with
  | or_introl e => eq_trans (eq_sym e) N.u
  | or_intror f => False_rect _ f
  end.

Definition link_proof : 0 = 1 :=
  match proj2_sig LibL.Seal.MA.c with
  | or_introl e => eq_trans (eq_sym e) LibL.Seal.MA.u
  | or_intror f => False_rect _ f
  end.

Definition file_proof : 0 = 1 :=
  match proj2_sig LibF.Seal.MA.c with
  | or_introl e => eq_trans (eq_sym e) LibF.Seal.MA.u
  | or_intror f => False_rect _ f
  end.
