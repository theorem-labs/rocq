(* The importer of misc/write_interface.sh, compiled against the interface
   of A. *)

Require Import Lib.A.

Lemma imp_lemma : True.
Proof. a_tac. Qed.

Definition imp_def := a_note + 1.
