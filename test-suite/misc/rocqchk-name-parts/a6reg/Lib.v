(* misc/rocqchk_name_parts.sh, row A6-register-own: the honest library,
   compiled with -noinit, so that no other library registers bool; the
   shape of misc/rocqchk-register-ind-canonical/label/Lib.v (BET-1505). It
   registers its own B as the primitive bool. The forged library stores
   that registration with the canonical part of N.B, which has the label B
   too and whose second constructor takes a proof of False. names names B
   and N.B, so that forge.ml takes their kernel names from the file. *)
Unset Elimination Schemes.

Inductive True : Prop := I.
Inductive False : Prop := .

Inductive B : Set := true | false.

Module N.
  Inductive B : Set := u1 | u2 (_ : False).
End N.

Register B as kernel.ind_bool.

Definition names (_ : B) : N.B := N.u1.
