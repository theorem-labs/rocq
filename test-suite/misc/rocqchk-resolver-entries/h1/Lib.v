(* misc/rocqchk_resolver_entries.sh, H1 (row B8m, the honest form that
   rocq-stdlib V9.2.0's
   Structures.OrdersEx holds): N2 := N, an alias of an alias of M, which
   holds a module type U and a functor F. coqc gives N2's resolver and the
   library's the module-path entries N2.U -> N.U and N2.F -> N.F, at the
   own paths of a nested module type and functor, whose targets are
   declared with the same last label. The forged twins retarget N2's entry
   N2.U to N.F, a declared functor of another last label, which row B8m's
   rule accepts (H1-label), or to Z.U, which nothing declares (H1-none). *)
Unset Elimination Schemes.

Module Type S0.
End S0.

Module M.
  Module Type U.
  End U.
  Module F (X : S0).
  End F.
End M.

Module N := M.
Module N2 := N.
