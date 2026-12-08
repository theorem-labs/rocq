(* misc/rocqchk_resolver_entries.sh, B7-reason-leaf, B8-reason-leaf and
   B8m-reason-leaf: why rows B7, B8 and B8m accept an entry whose key no
   declaration holds. This library holds, as coqc writes them, one entry of
   each row whose target is declared with the same label: TG.F.x -> BX.x in
   TG's resolver (H3b's shape, row B7), M2.E.extra -> B.extra in M2.E's
   (H2's shape, row B8), and N2.F -> N.F in N2's (H1's shape, row B8m).
   Each forged copy gives the one constant leaf of an opaque proof (l7,
   l8, l8m) the entry's key as its user part (TG.F.x, M2.E.extra, N2.F.y)
   and the entry's target as its canonical part (BX.x, B.extra, N.F.y): no
   declaration has that user part, so the leaf is refused as row A7
   refuses an unknown name, whatever the entry says. *)
Require Import Corelib.Init.Ltac.
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Module Type S0.
End S0.

Module Type T0.
End T0.

Module Type TF.
  Declare Module F (X : S0) : T0.
End TF.

Module BX.
  Definition x : bool := true.
End BX.

Module G (X : S0).
  Include BX.
End G.

Module Type TG := TF with Module F := G.

Module Type T.
  Parameter t : bool.
End T.

Module B.
  Definition t : bool := true.
  Definition extra : bool := false.
End B.

Module A.
  Include B.
End A.

Module FE (X : T).
  Module E := X.
End FE.

Module M2 := FE A.

Module M.
  Module Type U.
  End U.
  Module F (X : S0).
    Definition y : bool := true.
  End F.
End M.

Module N := M.
Module N2 := N.

Definition yy : bool := true.

Lemma l7 : bool.
Proof. exact BX.x. Qed.

Lemma l8 : bool.
Proof. exact B.extra. Qed.

Lemma l8m : bool.
Proof. exact yy. Qed.
