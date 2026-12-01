(* misc/rocqchk_resolver_entries.sh, B9 and B5m: the module alias K := V
   gives the library's resolver and K's own the module-path entry K -> V
   (B9-ok), which makes K.x the constant V.x.
   - B9-forged: K's entry becomes K -> V2, where V2.x is false and K.x is
     true;
   - B9-abstract: KS, sealed by T, gets the entry KS -> V3: KS.p is a
     Parameter of KS's type, with no body to convert with V3.p;
   - B5m-alias: K becomes an alias of W, a module path that nothing
     declares. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module V.
  Definition x : bool := true.
End V.

Module V2.
  Definition x : bool := false.
End V2.

Module K := V.

Module Type T.
  Parameter p : bool.
End T.

Module V3.
  Definition p : bool := true.
End V3.

Module KS : T.
  Definition p : bool := true.
End KS.
