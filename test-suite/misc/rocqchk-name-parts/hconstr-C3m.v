(* Copy of BET-1602's fixture hconstr-C3m.v, from
   gs://theorem-build-io/results/BET-1602/base-finding-hconstr/bet1602-hchead-c49vr/hconstr-C3m.v
   (the same bytes as bet1602-hcbase-mmjj8/hconstr-C3m.v), sha256
   660e1210ad21facc68800e6136ff59c351a531c7ff01ac5449fb4b18b17b87ae, the
   sha256 that BET-1602's README gives it. Every line after the next one
   is that file, byte for byte; misc/rocqchk_name_parts.sh checks the
   sha256. *)
(* end of the copy's header *)
Section S.
Variable n : nat.
Definition c : nat := n.
Definition d : nat := n.
Lemma A3m : c = c /\ d = d. Proof. exact (conj (@eq_refl nat c) (@eq_refl nat d)). Qed.
End S.
