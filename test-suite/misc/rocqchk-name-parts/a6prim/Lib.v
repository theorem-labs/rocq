(* misc/rocqchk_name_parts.sh, row A6-recprim: the honest library. The
   recursive-argument tree of AT names the primitive array type, a
   RecArgPrim label. A forged tree gives that label the canonical part
   make, a kernel name of the same module that dmake names. No
   declaration here is a fixpoint (no elimination schemes). *)
From Corelib Require Import PrimArray.
Unset Elimination Schemes.
Inductive AT : Set := anode : array AT -> AT.
Definition dmake := @make.
