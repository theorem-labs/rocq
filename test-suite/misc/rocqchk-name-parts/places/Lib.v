(* misc/rocqchk_name_parts.sh, rows A1 to A4: the honest library. f and g
   are declared names; a forged leaf keeps the user part f and gets the
   canonical part g, a kernel name that dg's type holds. *)
Definition f (x : nat) : nat := x.
Definition g (x : nat) : nat := S x.
Definition dg : forall x, g x = g x := fun x => eq_refl.

(* type: t's type holds f twice. *)
Definition t : forall x, f x = f x := fun x => eq_refl.

(* A4: the one f of t1's type, after t, whose type holds f. *)
Definition t1 : forall x, f x = x := fun x => eq_refl.

(* body: b's body holds f twice. *)
Definition b (x : nat) : Prop := f x = f x.

(* opaque: o's proof, fun x => @eq_refl nat (f (f x)), holds f twice. *)
Lemma o : forall x, f (f x) = f (f x).
Proof. intro x. exact eq_refl. Qed.

(* ind: the type of mkI holds f twice. *)
Inductive IP : Type := mkI : f 0 = f 0 -> IP.

(* modtype: the field t of a module type. *)
Module Type MT.
  Parameter f : nat -> nat.
  Parameter g : nat -> nat.
  Parameter t : forall x, f x = f x.
  Parameter dg : forall x, g x = g x.
End MT.

(* fbody: the field t of a functor's body. *)
Module F (X : MT).
  Definition f (x : nat) : nat := x.
  Definition g (x : nat) : nat := S x.
  Definition t : forall x, f x = f x := fun x => eq_refl.
  Definition dg : forall x, g x = g x := fun x => eq_refl.
End F.

(* fparam: the field t of the type of a functor's parameter. *)
Module FP (X : MT).
  Definition z : nat := 0.
End FP.

(* sealed: the field t of the implementation of a sealed module. *)
Module M : MT.
  Definition f (x : nat) : nat := x.
  Definition g (x : nat) : nat := S x.
  Definition t : forall x, f x = f x := fun x => eq_refl.
  Definition dg : forall x, g x = g x := fun x => eq_refl.
End M.

(* Ind and Construct leaves in opaque proofs: oi's proof,
   fun x y : C => @eq_refl C x, holds C three times; oc's,
   @eq_refl (C * C) (c1, c1), holds the constructor c1 twice. A forged leaf
   gets the canonical part D, which dD's type holds. *)
Inductive C : Set := c1 | c2.
Inductive D : Set := d1 | d2.
Definition dD : D -> D := fun x => x.
Lemma oi : forall x y : C, x = x.
Proof. intros x y. exact eq_refl. Qed.
Lemma oc : (c1, c1) = (c1, c1).
Proof. exact eq_refl. Qed.

(* A3i: oi3's proof holds pid at the instance Set, then at v. *)
Polymorphic Definition pid@{u} (A : Type@{u}) (a : A) : A := a.
Polymorphic Definition pid2@{u} (A : Type@{u}) (a : A) : A := a.
Definition dpid2 : nat := pid2@{Set} nat 0.
Universe v.
Lemma oi3 : True.
Proof. exact (let _ := pid@{Set} nat 0 in let _ := pid@{v} nat 0 in I). Qed.

(* A1-proj: pp's body holds the primitive projection r1 twice. *)
Set Primitive Projections.
Record R : Set := mkR { r1 : nat; r2 : nat }.
Unset Primitive Projections.
Definition pp (r : R) : nat := r.(r1) + r.(r1).
