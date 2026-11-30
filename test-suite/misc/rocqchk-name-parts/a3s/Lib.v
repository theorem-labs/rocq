(* misc/rocqchk_name_parts.sh, row A3s: Inst.o and Inst.oh are Src's proofs
   under a non-empty stored substitution, by a functor application. Inc, an
   Include of the module Sm, stores its fields o and oh as definitions, not
   as Src's proofs. *)
Require NP.Src.
Module Inc.
  Include NP.Src.Sm.
End Inc.
Module Inst := NP.Src.Fn NP.Src.N.
