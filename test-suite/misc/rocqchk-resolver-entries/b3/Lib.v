(* misc/rocqchk_resolver_entries.sh, B3: the forged copies give N's resolver
   the entry N.ax -> A.ax (B3-axiom) or N.op -> A.op (B3-opaque), an alias
   of a field whose body is no definition: an axiom, an opaque proof. *)
Require Import Corelib.Init.Ltac.
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module A.
  Axiom ax : bool.
  Lemma op : bool.
  Proof. exact true. Qed.
End A.

Module N.
  Axiom ax : bool.
  Lemma op : bool.
  Proof. exact true. Qed.
End N.
