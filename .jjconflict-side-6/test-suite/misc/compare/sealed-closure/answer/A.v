(* The honest answer: correct proofs of thm and thm2. The term of thm names
   fields of fifteen modules of the answer. M1 is sealed, and its
   implementation uses no axiom; it also holds an empty module, a module
   that holds only a module type, a functor and a sealed functor that both
   declare an axiom, and a declared functor, none of which adds anything to
   the closure. M5 is sealed, and its implementation uses the permitted
   Img.Logic.propositional_extensionality. MPr is sealed, and its
   implementation holds a literal of the primitive type int and names the
   shared library's primitive Img.Lib.LPrim.p, which no field of SPr uses
   and the config permits. MPT is sealed, and its type SPT names
   Img.Lib.LPrim.p in a parameter's type that MPT's implementation does not
   name: the closure walks that declaration too, and the answer keeps its
   verdict, since the config permits Img.Lib.LPrim.p. NF is the answer's
   alias of the shared library's sealed Img.Lib.LF, whose implementation
   uses the permitted Img.Logic.functional_extensionality. LA applies the
   shared library's functor LPlain, whose body holds an axiom that no term
   uses, LA2 applies LAlias, the answer's alias of LPlain, and LA3 and LA4
   apply LPlain2, a functor of the same kind in the library's Outer, through
   MyOuter, the answer's alias of Outer, and through Outer: the type of none
   of these applications hides a body of its implementation, so none is
   sealed or walked whole, whatever name the answer applies, and no axiom of
   their bodies is named. NH is the answer's alias of the shared library's
   LH, an application whose type hides a body: a library's module is not
   sealed by what its type hides, so NH is not walked whole, and LH's unused
   axiom is not named. MApp is sealed and holds A := FA0 KA, the application
   of a functor whose body is a structure, which its d uses; MFH is the
   application of the sealed functor FH, whose body is M1's; ND := MD.F E
   applies the functor F that the sealed MD declares in its signature and
   implements. The closure reads the implementation of each application, the
   functor's body with its parameter bound, and finds no axiom there. U and
   U2 are not sealed (Module U. ... End U. and Module U2 <: S1), and each
   holds an axiom that no term uses. Z is sealed and holds an axiom, and no
   term reaches it. G is the task's, unchanged, and no term names it. The
   closure of thm walks every declaration of each sealed implementation of
   the answer it reaches, NF's among them, names
   propositional_extensionality, functional_extensionality, Img.Lib.LPrim.p
   and int, which the config permits (expected-axioms), and the answer
   passes. The term of thm2 names the shared library's sealed Img.Lib.LC
   through the library's own names: a shared library's sealed modules are
   not walked whole, so the classic that LC's implementation hides is not
   named, and thm2 passes.

   Each bad-<row>/A.v holds the task's G, the signature S1, real_proof, the
   modules of its row, and proofs of thm and thm2; its first comment says
   which of them fails, and why. *)

Require Img.Logic Img.Lib.

Module Type SG.
  Parameter v : nat.
End SG.

Module G : SG.
  Parameter hidden : nat.
  Definition v : nat := 0.
End G.

Module Type S1.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 0.
End S1.

Module Type SG2.
  Parameter w : nat.
End SG2.

Module Type FT (X : S1).
  Parameter q : False.
End FT.

Module M1 : S1.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl.
  Module E.
  End E.
  Module OnlyTypes.
    Module Type MT.
      Parameter z : False.
    End MT.
  End OnlyTypes.
  Module F (X : S1).
    Axiom fax : False.
  End F.
  Module F2 (X : S1) : SG2.
    Axiom fax2 : False.
    Definition w : nat := 0.
  End F2.
  Declare Module DF : FT.
End M1.

Module Type S5.
  Lemma c : {n : nat | n = 0 \/ (forall P Q : Prop, (P <-> Q) -> P = Q)}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End S5.

Module M5 : S5.
  Definition c : {n : nat | n = 0 \/ (forall P Q : Prop, (P <-> Q) -> P = Q)} :=
    exist _ 1 (or_intror Img.Logic.propositional_extensionality).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End M5.

From Corelib Require Import PrimInt63.

Module Type SPr.
  Parameter w : nat.
End SPr.

Module MPr : SPr.
  Definition d := 1%uint63.
  Definition e := Img.Lib.LPrim.p.
  Definition w : nat := 0.
End MPr.

Inductive IsTwo : int -> Type := is_two : IsTwo 2%uint63.

Module Type SPT.
  Parameter v :
    IsTwo ((fun _ : int => 2%uint63) (Img.Lib.LPrim.p 1%uint63 1%uint63)).
End SPT.

Module MPT : SPT.
  Definition v : IsTwo 2%uint63 := is_two.
End MPT.

Module NF := Img.Lib.LF.

Module LA := Img.Lib.LPlain Img.Lib.EL.

Module LAlias := Img.Lib.LPlain.

Module LA2 := LAlias Img.Lib.EL.

Module MyOuter := Img.Lib.Outer.

Module LA3 := MyOuter.LPlain2 Img.Lib.EL.

Module LA4 := Img.Lib.Outer.LPlain2 Img.Lib.EL.

Module NH := Img.Lib.LH.

Module Type KT.
End KT.

Module KA.
End KA.

Module FA0 (Z : KT).
  Definition y : nat := 0.
End FA0.

Module Type SApp.
  Parameter w : nat.
End SApp.

Module MApp : SApp.
  Module A := FA0 KA.
  Definition d : nat := A.y.
  Definition w : nat := 0.
End MApp.

Module Type EMPTY.
End EMPTY.

Module Empty.
End Empty.

Module FH (Z : EMPTY) : S1.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl.
End FH.

Module MFH := FH Empty.

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type UD.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Parameter p : True.
End UD.

Module Type SD.
  Declare Module F (X : E0) : UD.
End SD.

Module MD : SD.
  Module F (X : E0).
    Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
    Definition p : True := match c with exist _ _ _ => I end.
  End F.
End MD.

Module ND := MD.F E.

Module U.
  Axiom unused_u : False.
  Definition w : nat := 0.
End U.

Module U2 <: S1.
  Axiom unused_u2 : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl.
End U2.

Module Z : S1.
  Axiom z_ax : False.
  Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl.
End Z.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : M1.h = 0) (_ : M5.h = 1) (_ : nat) (_ : NF.h = 1)
             (_ : nat) (_ : U2.h = 0) (_ : nat) (_ : nat) (_ : MFH.h = 0)
             (_ : True) (_ : nat) (_ : nat) (_ : nat) (_ : nat) (_ : nat)
             => real_proof)
           M1.u M5.u MPr.w NF.u U.w U2.u LA.k MApp.w MFH.u ND.p LA2.k LA3.k
           LA4.k NH.q (match MPT.v with is_two => 0 end)).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
