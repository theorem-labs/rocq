(* bad-application-modtype-functor: the honest answer with
   ApplicationSealedFunctor.M the application P.FF X, where P is sealed by
   SP, a module type that writes FF as a functor whose k is open, and P's
   own FF defines k := 7 and proves k7. The environment holds P.FF as SP
   writes it, a functor whose implementation is its type, but that is the
   seal's specification of FF, not its implementation; the comparator must
   refuse M for its form. *)

Module Type T.
  Parameter x : nat.
End T.

Module X.
  Definition x : nat := 1.
End X.

Module AliasIncludeUnsealed.
  Module M.
    Definition c : nat := 1.
    Definition d : nat := c + 1.
  End M.
  Module N.
    Include M.
  End N.
End AliasIncludeUnsealed.

Module AliasIncludeRich.
  Module M.
    Inductive color : Set := red | green.
    Module Type MT.
      Parameter t : nat.
    End MT.
    Module Sub.
      Definition s : nat := 2.
    End Sub.
    Module Fn (A : T).
      Definition fa : nat := A.x.
    End Fn.
  End M.
  Module N.
    Include M.
  End N.
End AliasIncludeRich.

Module IncludeAlias.
  Module M.
    Definition c : nat := 1.
    Definition d : nat := c + 1.
  End M.
  Module N := M.
End IncludeAlias.

Module SealedAliasInclude.
  Module Type S.
    Parameter c : nat.
  End S.
  Module N.
    Definition c : nat := 1.
    Definition e : nat := 2.
  End N.
  Module M : S.
    Include N.
  End M.
End SealedAliasInclude.

Module ApplicationInclude.
  Module G (A : T).
    Definition g : nat := A.x.
    Definition g2 : nat := g + 1.
  End G.
  Module N.
    Include G X.
  End N.
End ApplicationInclude.

Module ApplicationIncludeInline.
  Module Type TI.
    Parameter Inline xi : nat.
  End TI.
  Module XI.
    Definition xi : nat := 4.
  End XI.
  Module G (A : TI).
    Definition g : nat := A.xi.
  End G.
  Module N.
    Include G XI.
  End N.
End ApplicationIncludeInline.

Module FunctorExpressionInclude.
  Module G (A : T).
    Definition g : nat := A.x.
  End G.
  Module H (A : T).
    Include G A.
  End H.
End FunctorExpressionInclude.

Module FunctorAlias.
  Module G (A : T).
    Definition g : nat := A.x.
  End G.
  Module G' (A : T).
    Include G A.
  End G'.
End FunctorAlias.

Module AliasHiddenTarget.
  Module Type S.
    Parameter c : nat.
  End S.
  Module Type U.
    Parameter u : nat.
  End U.
  Module O : U.
    Module M.
      Definition c : nat := 1.
    End M.
    Module N : S.
      Include M.
    End N.
    Definition u : nat := N.c.
  End O.
End AliasHiddenTarget.

Module AliasOfParameter.
  Module F (A : T).
    Module N : T.
      Include A.
    End N.
  End F.
End AliasOfParameter.

Module DeclaredProved.
  Module Type TP.
    Parameter p : 1 = 1.
    Parameter q : True.
  End TP.
  Module D : TP.
    Definition p : 1 = 1 := eq_refl.
    Lemma q : True.
    Proof. exact I. Qed.
  End D.
End DeclaredProved.

Module Type SHidden.
End SHidden.

Module Hidden : SHidden.
  Module M.
    Definition f : nat := 1.
    Definition g : nat := 2.
  End M.
  Module AliasField := M.
  Module AliasMissing := M.
  Module IncludeOther.
    Include M.
  End IncludeOther.
End Hidden.

Module ApplicationSealedFunctor.
  Module Type S.
    Parameter k : nat.
    Parameter k7 : k = 7.
  End S.
  Module Type SP.
    Module FF (A : T).
      Parameter k : nat.
      Parameter k7 : k = 7.
    End FF.
  End SP.
  Module P : SP.
    Module FF (A : T).
      Definition k : nat := 7.
      Lemma k7 : k = 7.
      Proof. reflexivity. Qed.
    End FF.
  End P.
  Module M := P.FF X.
End ApplicationSealedFunctor.

Module DeclaredToApplication.
  Declare Module D : T.
End DeclaredToApplication.

Module SealedApplicationInclude.
  Module Type S.
    Parameter g : nat.
  End S.
  Module G (A : T).
    Definition g : nat := A.x.
  End G.
  Module M : S.
    Include G X.
  End M.
End SealedApplicationInclude.

Theorem main : True.
Proof. exact I. Qed.
