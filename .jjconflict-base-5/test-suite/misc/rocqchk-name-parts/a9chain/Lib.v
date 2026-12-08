(* misc/rocqchk_name_parts.sh, A9-chain: the chain k0, k2 makes rocqchk bind
   keys, in two sections, so that L, which uses m and n, is discharged
   twice. L's discharged proof holds the global constant gf once, which is
   no key, and its statement holds none. gg is the canonical part a forged
   gf gets. *)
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
Lemma L : d = n.
Proof. exact (let _ : k2 = k2 := eq_refl in let _ := gf m in @eq_refl nat c). Qed.
End S.
End O.
