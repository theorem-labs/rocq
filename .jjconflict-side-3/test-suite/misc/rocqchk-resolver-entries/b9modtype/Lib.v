(* misc/rocqchk_resolver_entries.sh, B9-modtype: a module-path entry keyed
   at a module that the structure declares (row B9's form) renames the
   names in that module's module types too, which no alias check reads.
   Outer2 and Outer3 hold a module type U only. The forged copies give the
   library's resolver Outer2 -> Nowhere, a module path that nothing declares
   (B9-modtype), or Outer2 -> Outer3, a declared module
   (B9-modtype-declared). *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Outer2.
  Module Type U.
    Parameter x : bool.
  End U.
End Outer2.

Module Outer3.
  Module Type U.
    Parameter x : bool.
  End U.
End Outer3.
