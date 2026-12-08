(* misc/rocqchk_resolver_entries.sh, B9-strengthen: the client of Lib.v. *)
Require Import RE.Lib.

Definition use : eq bool K.x V.x := eq_refl bool V.x.
