(* misc/rocqchk_resolver_entries.sh, H7 (row B8m, the honest form):
   H4's shape with the alias
   K := Corelib.Init.Peano, a library's root, in A. coqc gives the
   library's resolver the module-path entry M.E.K -> Corelib.Init.Peano,
   at a path that no module is at (M.E's type T declares no K), whose
   target is the root of a library of the environment. The forged twins
   retarget it, in the library's resolver, to Z, which nothing declares
   (H7-none); add the entry Corelib.Init.Peano -> A, keyed at that root,
   outside the resolver's owner (H7-key-root); and give the constant leaf
   Corelib.Init.Peano.lt of l7's opaque proof the user part M.E.K.lt, a
   name below the entry's key, and the canonical part
   Corelib.Init.Peano.lt (H7-leaf). *)
Require Corelib.Init.Peano.
Require Import Corelib.Init.Ltac.

Module Type T.
End T.

Module A.
  Module K := Corelib.Init.Peano.
End A.

Module F (X : T).
  Module E := X.
End F.

Module M := F A.

Lemma l7 : forall n m : Corelib.Init.Datatypes.nat, Prop.
Proof. exact Corelib.Init.Peano.lt. Qed.
