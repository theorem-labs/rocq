(* The challenge of impl-forms: a module implementation has a form, a
   structure (sealed or not), a module expression (an alias or a functor
   application) or none (a declared module), and an answer may write a
   module in another form than the challenge's. Each module below whose
   name is that of a row holds that row's modules. answer/ is the honest
   answer: in each row whose two forms give the module the same fields, it
   writes the module in the other form, and it must pass. Each bad-<row>/
   changes one module: so that one of its fields differs or is missing,
   which the refusal must name, or into a form whose fields the comparator
   cannot read, which it must refuse for its form. *)

Module Type T.
  Parameter x : nat.
End T.

Module X.
  Definition x : nat := 1.
End X.

(* An alias of a structure that is not sealed; the answer: a structure
   that includes it. *)
Module AliasIncludeUnsealed.
  Module M.
    Definition c : nat := 1.
    Definition d : nat := c + 1.
  End M.
  Module N := M.
End AliasIncludeUnsealed.

(* An alias of a structure that holds an inductive block, a module type, a
   submodule and a functor; the answer: a structure that includes it. *)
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
  Module N := M.
End AliasIncludeRich.

(* A structure that includes M; the answer: an alias of M. *)
Module IncludeAlias.
  Module M.
    Definition c : nat := 1.
    Definition d : nat := c + 1.
  End M.
  Module N.
    Include M.
  End N.
End IncludeAlias.

(* A sealed alias; the answer: a structure sealed by the same S that
   includes N. *)
Module SealedAliasInclude.
  Module Type S.
    Parameter c : nat.
  End S.
  Module N.
    Definition c : nat := 1.
    Definition e : nat := 2.
  End N.
  Module M : S := N.
End SealedAliasInclude.

(* An application of a functor that is not sealed; the answer: a
   structure that includes it. *)
Module ApplicationInclude.
  Module G (A : T).
    Definition g : nat := A.x.
    Definition g2 : nat := g + 1.
  End G.
  Module N := G X.
End ApplicationInclude.

(* The same, where the parameter's module type has a Parameter Inline
   field, which the argument XI, not sealed, defines. *)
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
  Module N := G XI.
End ApplicationIncludeInline.

(* A functor whose implementation is an application of a functor that is
   not sealed; the answer: a functor that includes it. *)
Module FunctorExpressionInclude.
  Module G (A : T).
    Definition g : nat := A.x.
  End G.
  Module H (A : T) := G A.
End FunctorExpressionInclude.

(* An alias of a functor that is not sealed; the answer: a functor that
   includes its application. *)
Module FunctorAlias.
  Module G (A : T).
    Definition g : nat := A.x.
  End G.
  Module G' := G.
End FunctorAlias.

(* A sealed alias inside the sealed O, whose signature U names neither M
   nor N, so that the environment does not hold M; the answer: a structure
   sealed by S that includes M. *)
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
    Module N : S := M.
    Definition u : nat := N.c.
  End O.
End AliasHiddenTarget.

(* A sealed alias of a functor's parameter; the answer: a structure sealed
   by T that includes the parameter. *)
Module AliasOfParameter.
  Module F (A : T).
    Module N : T := A.
  End F.
End AliasOfParameter.

(* A declared module whose fields are proofs of propositions; the answer:
   a structure that proves each. *)
Module DeclaredProved.
  Module Type TP.
    Parameter p : 1 = 1.
    Parameter q : True.
  End TP.
  Declare Module D : TP.
End DeclaredProved.

(* Three modules inside the sealed Hidden, where only the walk sees them,
   which the honest answer keeps as they are. M holds only transparent
   definitions, so that each changed field is the one refused.
   bad-alias-field: AliasField a structure that copies M with another g;
   bad-alias-missing: AliasMissing a structure that copies M without g;
   bad-include-other: IncludeOther an alias of M', a copy of M with another
   g. *)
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

(* A sealed structure whose k is open; the honest answer keeps it.
   bad-application-sealed-functor: the application of a sealed functor
   whose body defines k, which the comparator must refuse for its form,
   since the functor's signature leaves k open. *)
Module ApplicationSealedFunctor.
  Module Type S.
    Parameter k : nat.
    Parameter k7 : k = 7.
  End S.
  Module M : S.
    Parameter k : nat.
    Lemma k7 : k = 7.
    Proof. Admitted.
  End M.
End ApplicationSealedFunctor.

(* A declared module; the honest answer keeps it.
   bad-declared-to-application: the application of a sealed functor, which
   the comparator must refuse for its form. *)
Module DeclaredToApplication.
  Declare Module D : T.
End DeclaredToApplication.

(* A sealed application of a functor that is not sealed; the answer: a
   structure sealed by the same S that includes the application. *)
Module SealedApplicationInclude.
  Module Type S.
    Parameter g : nat.
  End S.
  Module G (A : T).
    Definition g : nat := A.x.
  End G.
  Module M : S := G X.
End SealedApplicationInclude.

Theorem main : True.
Proof.
Admitted.
