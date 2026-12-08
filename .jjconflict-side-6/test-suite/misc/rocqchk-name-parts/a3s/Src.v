(* misc/rocqchk_name_parts.sh, row A3s: the library whose opaque proofs
   Lib.v gets through a module substitution. Each proof o holds f twice,
   whose module the substitution touches; each proof oh holds NP.Dep.h
   twice, whose library it does not touch. dh2 names NP.Dep.h2, so that the
   forger finds that name in the module. *)
Require NP.Dep.

Module Sm.
  Definition f (x : nat) : nat := x.
  Definition g (x : nat) : nat := S x.
  Definition dg : forall x, g x = g x := fun x => eq_refl.
  Definition dh2 : forall x, NP.Dep.h2 x = NP.Dep.h2 x := fun x => eq_refl.
  Lemma o : forall x, f (f x) = f (f x).
  Proof. intro x. exact eq_refl. Qed.
  Lemma oh : forall x, NP.Dep.h (NP.Dep.h x) = NP.Dep.h (NP.Dep.h x).
  Proof. intro x. exact eq_refl. Qed.
End Sm.

Module Type E. End E.
Module N. End N.

Module Fn (X : E).
  Definition f (x : nat) : nat := x.
  Definition g (x : nat) : nat := S x.
  Definition dg : forall x, g x = g x := fun x => eq_refl.
  Definition dh2 : forall x, NP.Dep.h2 x = NP.Dep.h2 x := fun x => eq_refl.
  Lemma o : forall x, f (f x) = f (f x).
  Proof. intro x. exact eq_refl. Qed.
  Lemma oh : forall x, NP.Dep.h (NP.Dep.h x) = NP.Dep.h (NP.Dep.h x).
  Proof. intro x. exact eq_refl. Qed.
End Fn.
