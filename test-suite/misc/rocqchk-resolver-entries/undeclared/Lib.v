(* misc/rocqchk_resolver_entries.sh, B8: the forged copies give a resolver
   an entry whose key no structure of its owner declares, with a target
   that the rule of rows B8 and B8m refuses (nothing declares it), or a
   key the walk refuses whatever its target, and B8-mp an entry that row
   B8m's rule accepts:
   - B8-label: A's resolver, A.v -> B.v (v is declared nowhere);
   - B8-constructor: the library's resolver, a1 -> B.a1 (a1 is a
     constructor of I1; B declares no a1);
   - B8-packet: the library's resolver, I2 -> B.I2 (I2 is the second
     packet of the block I1; B declares no I2);
   - B8-outside: A's resolver, B.x -> Z.x (B.x, a field of B, is not under
     A; nothing declares Z.x);
   - B8-mp: the library's resolver, the module-path entry Nope -> B (no
     module Nope; B, a declared module, has another last label, which row
     B8m's rule accepts);
   - B8-mp-prefix: A's resolver, the module-path entry from the library's
     path, a strict prefix of A's, to C. Mod_subst.find_prefix then gives
     A.x the canonical part C.A.x, which converts with it;
   - B8-hash: A's resolver, A.x -> Z.x with a stored hash that is not
     A.x's (nothing declares Z.x). *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Inductive I1 : Set := a1 : I1
with I2 : Set := a2 : I2.

Module B.
  Definition x : bool := true.
End B.

Module C.
  Module A.
    Definition x : bool := true.
  End A.
End C.

Module A.
  Definition x : bool := true.
End A.
