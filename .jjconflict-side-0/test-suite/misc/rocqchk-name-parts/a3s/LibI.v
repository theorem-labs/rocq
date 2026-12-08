(* misc/rocqchk_name_parts.sh, row A3s (A3s-include): Inc.oh is Src's proof
   Fn.oh under a non-empty stored substitution, by an Include of a functor
   application. A library of its own, so that the case's run checks only
   this read of Fn.oh. *)
Require NP.Src.
Module Inc.
  Include NP.Src.Fn NP.Src.N.
End Inc.
