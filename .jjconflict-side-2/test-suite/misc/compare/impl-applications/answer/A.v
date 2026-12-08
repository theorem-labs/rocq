(* The honest answer of impl-applications: the challenge with main proved,
   and each application written as a structure that includes it, under
   the parameter the application leaves. It must pass. *)

Module Type T.
  Parameter x : nat.
End T.

Module X.
  Definition x : nat := 1.
End X.

Module Type TI.
  Parameter Inline xi : nat.
End TI.

Module PartialApplicationInclude.
  Module G2 (A : T) (B : T).
    Definition g : nat := A.x + B.x.
  End G2.
  Module M (B : T).
    Include G2 X B.
  End M.
End PartialApplicationInclude.

Module SealedPartialApplication.
  Module G2 (A : T) (B : T).
    Definition g : nat := A.x + B.x.
  End G2.
  Module Type SG.
    Parameter g : nat.
  End SG.
  Module Type FS (C : T).
    Parameter g : nat.
  End FS.
  Module M (B : T) : SG.
    Include G2 X B.
  End M.
End SealedPartialApplication.

Module Type SH.
End SH.

Module InlineHidden : SH.
  Module XI.
    Definition xi : nat := 4.
  End XI.
  Module G (A : TI).
    Definition g : nat := A.xi.
  End G.
  Module N.
    Include G XI.
  End N.
End InlineHidden.

Module Type UX.
  Declare Module XI : TI.
End UX.

Module InlineExported : UX.
  Module XI.
    Definition xi : nat := 4.
  End XI.
  Module G (A : TI).
    Definition g : nat := A.xi.
  End G.
  Module N.
    Include G XI.
  End N.
End InlineExported.

Theorem main : True.
Proof. exact I. Qed.
