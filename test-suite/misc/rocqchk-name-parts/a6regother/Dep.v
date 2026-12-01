(* misc/rocqchk_name_parts.sh, row A6-register-other: the earlier library,
   compiled with -noinit, whose B Lib.v registers as the primitive bool. N.B
   has the label B too. *)
Unset Elimination Schemes.

Inductive True : Prop := I.
Inductive False : Prop := .

Inductive B : Set := true | false.

Module N.
  Inductive B : Set := u1 | u2 (_ : False).
End N.
