(* misc/rocqchk_resolver_entries.sh, B6: an enclosing module's entry for a
   field of a nested non-functor module.
   - B6-ok (honest), the shape of misc/rocqchk-nested-resolver/with: XT
     includes Q, S declares X : XT, and M : S with Module X := Bm. M's
     resolver has S's entry M.X.c -> Q.c, while X's own resolver maps X to
     Bm, so that X's own gives Bm.c; Bm.c is Q.c, so the alias converts.
   - B6-label: the forged copy gives A's resolver A.X.d -> A.X.c, another
     label (both are false);
   - B6-target-later: A.X.d -> A.Y.d, which converts (both are false) but
     is declared after A.X. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Q.
  Definition c : bool := true.
End Q.

Module Type XT.
  Include Q.
End XT.

Module Type S.
  Declare Module X : XT.
End S.

Module Bm.
  Definition c : bool := Q.c.
End Bm.

Module M : S with Module X := Bm.
  Module X := Bm.
End M.

Module A.
  Module X.
    Definition c : bool := false.
    Definition d : bool := false.
  End X.
  Module Y.
    Definition d : bool := false.
  End Y.
End A.
