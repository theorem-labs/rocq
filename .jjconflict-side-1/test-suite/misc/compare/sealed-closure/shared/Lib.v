(* Sealed modules of a library root of the image. In each, the signature
   gives c an opaque body, h the transparent body proj1_sig c, and u : h = 1
   no body. The implementation's c is exist _ 1 (or_intror ax) for a library
   axiom ax, its h is 1 and its u is eq_refl, which names neither c nor ax.
   The kernel checked the signature's h against the implementation's h in
   the environment of the whole implementation, where c is the
   implementation's c, so u rests on ax through that check, and no term
   names the link. LF's axiom is functional_extensionality, which the config
   permits; LC's is classic, which it does not. A shared library's sealed
   modules are not walked whole: the closure walks LF or LC whole only
   through an alias or a functor application that the answer writes. *)

Require Img.Logic.

Definition funext : Prop :=
  forall (A B : Type) (f g : A -> B), (forall x, f x = g x) -> f = g.

Module Type SF.
  Lemma c : {n : nat | n = 0 \/ funext}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End SF.

Module LF : SF.
  Definition c : {n : nat | n = 0 \/ funext} :=
    exist _ 1 (or_intror Img.Logic.functional_extensionality).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End LF.

Module Type SC.
  Lemma c : {n : nat | n = 0 \/ (forall P : Prop, P \/ ~ P)}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End SC.

Module LC : SC.
  Definition c : {n : nat | n = 0 \/ (forall P : Prop, P \/ ~ P)} :=
    exist _ 1 (or_intror Img.Logic.classic).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End LC.

(* A sealed functor of a library root whose body is LC's: an application
   that the answer writes of it is the answer's sealed module. *)

Module Type EMPTYL.
End EMPTYL.

Module EL.
End EL.

Module LFun (X : EMPTYL) : SC.
  Definition c : {n : nat | n = 0 \/ (forall P : Prop, P \/ ~ P)} :=
    exist _ 1 (or_intror Img.Logic.classic).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End LFun.

(* An unsealed functor of a library root whose body holds an axiom that no
   term uses: an application that the answer writes of it is not walked
   whole. *)

Module LPlain (X : EMPTYL).
  Axiom unused_l : False.
  Definition k : nat := 0.
End LPlain.

(* A module of a library root that holds a functor of the same kind: an
   application that the answer writes of it is not walked whole, whether the
   answer names it through its own alias of Outer or through Outer. *)

Module Outer.
  Module LPlain2 (X : EMPTYL).
    Axiom unused_o : False.
    Definition k : nat := 0.
  End LPlain2.
End Outer.

(* A functor of a library root whose body applies its functor parameter:
   an application that the answer writes of it is read through that
   parameter to the argument bound to it. *)

Module Type FTL.
  Parameter p : nat.
End FTL.

Module Type F2L (A : FTL) (B : FTL).
  Lemma c : nat.
  Proof. exact 0. Qed.
End F2L.

Module LSwap (X : F2L) (A : FTL) (B : FTL) := X B A.

(* A functor of a library root whose body is the application of its functor
   parameter: an application that the answer writes of it, given a functor of
   the answer's, is the answer's sealed module where its type, FSAL, hides a
   body that the answer's functor gives. *)

Module Type FSAL (X : EMPTYL).
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End FSAL.

Module LW (H : FSAL) (Y : EMPTYL) := H Y.

(* A module of a library root that applies a functor through a parameter
   whose type hides a body: LH := LHW LHF EL, where LHF (X : EMPTYL) := LHK,
   and FTLH leaves q opaque and drops LHK's axiom lh_ax. A library's module
   is not sealed by what its type hides, so an alias that the answer writes
   of LH is not walked whole, and lh_ax is not named. *)

Module Type FTLH (X : EMPTYL).
  Lemma q : nat.
  Proof. exact 0. Qed.
End FTLH.

Module LHK.
  Axiom lh_ax : nat.
  Definition q : nat := 0.
End LHK.

Module LHF (X : EMPTYL) := LHK.

Module LHW (H : FTLH) (Y : EMPTYL) := H Y.

Module LH := LHW LHF EL.

(* A functor of a library root that re-exports its parameter, and an
   unsealed module of a library root whose c rests on classic. An
   application that the answer writes of either, through a functor
   parameter whose type hides the bodies they give, is the answer's sealed
   module. *)

Module Type TRE.
  Parameter t : Type.
  Parameter c : t.
  Parameter h : nat.
  Parameter u : h = 1.
End TRE.

Module LRe (X : TRE).
  Include X.
End LRe.

Module LU.
  Definition c : {b : bool | b = true} :=
    exist _ true
      (match Img.Logic.classic True with
       | or_introl _ => eq_refl
       | or_intror _ => eq_refl
       end).
  Definition h : bool := true.
  Definition u : h = true := eq_refl.
End LU.

(* A sealed module of a library root whose signature exports the primitive
   p, which the config permits. *)

From Corelib Require Import PrimInt63.

Module Type SLP.
  Parameter p : int -> int -> int.
End SLP.

Module LPrim : SLP.
  Primitive p := #int63_add.
End LPrim.
