(* misc/rocqchk_name_parts.sh, row A7: the honest library. Every forged
   leaf but tf's and ta's is in an opaque proof: uf's holds f once, ui's the
   inductive C twice, uc1's the constructor c1, uc2's the constructor c2
   (2 of 2), ucase's a match on C, ue's E2 (index 1 in the block of E1 and
   E2), up's the primitive projection p2 (field 1 of 2 of the record P);
   tf's and ta's transparent bodies hold f. Donor.v, appended to this file, declares
   the names that this library lacks. *)
Definition f (x : nat) : nat := x.
Inductive C : Set := c1 | c2.
Inductive E1 : Set := e1 with E2 : Set := e2.
Inductive NR : Set := nr : nat -> nat -> NR.
Set Primitive Projections.
Record P : Set := mkP { p1 : nat; p2 : nat }.
Unset Primitive Projections.
Definition dNR : NR -> NR := fun x => x.
Lemma uf : f 0 = f 0.
Proof. exact eq_refl. Qed.
Definition tf : nat := f 0.
Lemma ui : forall x : C, x = x.
Proof. intro x. exact eq_refl. Qed.
Lemma uc1 : c1 = c1.
Proof. exact eq_refl. Qed.
Lemma uc2 : c2 = c2.
Proof. exact eq_refl. Qed.
Lemma ucase : forall x : C, match x with c1 => True | c2 => True end.
Proof. intro x. destruct x; exact I. Qed.
Lemma ue : E2 -> E2.
Proof. exact (fun x => x). Qed.
Lemma up : forall r : P, r.(p2) = r.(p2).
Proof. intro r. exact eq_refl. Qed.
Definition tp (r : P) : nat := r.(p2).
Definition ta : nat -> nat := f.
