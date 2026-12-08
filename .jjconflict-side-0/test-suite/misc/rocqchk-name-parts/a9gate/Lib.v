(* misc/rocqchk_name_parts.sh, A9-gate: C3m's shape (misc/rocqchk_section_lets.sh),
   with the chain k0, k2 that makes rocqchk bind keys, in two sections, so
   that A3m, which uses m and n, is discharged twice. Its discharged proof
   holds the global constant gf five times, which is no key: a forged gf
   meets only the leaf gate. gg is the canonical part a forged gf gets. *)
Definition gf (x : nat) : nat := x.
Definition gg (x : nat) : nat := S x.
Definition dgg : forall x, gg x = gg x := fun x => eq_refl.
Section O.
Variable m : nat.
Section S.
Variable n : nat.
Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.
Definition c : nat := n.
Definition d : nat := n.
Lemma A3m : c = c /\ d = d /\ gf m = gf m.
Proof.
  exact (let _ : k2 = k2 := eq_refl in
         conj (@eq_refl nat c) (conj (@eq_refl nat d) (@eq_refl nat (gf m)))).
Qed.
End S.
End O.
