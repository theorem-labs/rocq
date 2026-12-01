(* misc/rocqchk_name_parts.sh, row A6-register-other: the honest library,
   compiled with -noinit after Dep.v. It registers Dep's B, an inductive of
   an earlier library, as the primitive bool. The forged library stores
   that registration with the canonical part of Dep's N.B. names names B and
   N.B, so that forge.ml takes their kernel names from the file. *)
Require Import NP.Dep.

Register B as kernel.ind_bool.

Definition names (_ : B) : N.B := N.u1.
