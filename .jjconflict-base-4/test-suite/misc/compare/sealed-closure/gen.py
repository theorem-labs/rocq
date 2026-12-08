#!/usr/bin/env python3
"""Write test-suite/misc/compare/sealed-closure/answer and bad-*/ from one honest answer.

Run in this directory: python3 gen.py. Each bad tree is the honest answer
with one change: a header comment, extra declarations before real_proof, the
proof of thm (and of thm2 where the row needs it), and any extra file
(coqc-flags, a tolerate template). The rows bad-library-head-chain,
bad-unread-application, bad-unread-order, bad-unread-cached-head,
bad-unread-head-alias and bad-unread-parent-memo build chains of aliases
whose lengths are tied to checker/check_closure.ml's max_reading_depth and
to where the reader calls guarded, and bad-deep-implementation nests
modules as deep as the walk of a sealed implementation reads: a change of
either needs new lengths here.
"""
import os, shutil, sys, textwrap

CASE = sys.argv[1] if len(sys.argv) > 1 else "."

HONEST_HEAD = """(* The honest answer: correct proofs of thm and thm2. The term of thm names
   fields of fifteen modules of the answer. M1 is sealed, and its
   implementation uses no axiom; it also holds an empty module, a module that
   holds only a module type, a functor and a sealed functor that both declare an
   axiom, and a declared functor, none of which adds anything to the closure. M5
   is sealed, and its implementation uses the permitted
   Img.Logic.propositional_extensionality. MPr is sealed, and its implementation
   holds a literal of the primitive type int and names the shared library's
   primitive Img.Lib.LPrim.p, which no field of SPr uses and the config permits.
   MPT is sealed, and its type SPT names Img.Lib.LPrim.p in a parameter's type
   that MPT's implementation does not name: the closure walks that declaration
   too, and the answer keeps its verdict, since the config permits
   Img.Lib.LPrim.p.
   NF is the answer's alias of the shared library's sealed Img.Lib.LF, whose
   implementation uses the permitted Img.Logic.functional_extensionality. LA
   applies the shared library's functor LPlain, whose body holds an axiom that
   no term uses, LA2 applies LAlias, the answer's alias of LPlain, and LA3 and
   LA4 apply LPlain2, a functor of the same kind in the library's Outer, through
   MyOuter, the answer's alias of Outer, and through Outer: the type of none of
   these applications hides a body of its implementation, so none is sealed or
   walked whole, whatever name the answer applies, and no axiom of their bodies
   is named. NH is the answer's alias of the shared library's LH, an application
   whose type hides a body: a library's module is not sealed by what its type
   hides, so NH is not walked whole, and LH's unused axiom is not named. MApp is
   sealed and holds A := FA0 KA, the application of a functor whose body is a
   structure, which its d uses; MFH is the application of the sealed functor FH,
   whose body is M1's; ND := MD.F E applies the functor F that the sealed MD
   declares in its signature and implements. The closure reads the
   implementation of each application, the functor's body with its parameter
   bound, and finds no axiom there. U and U2 are not sealed (Module U. ... End
   U. and Module U2 <: S1), and each holds an axiom that no term uses. Z is
   sealed and holds an axiom, and no term reaches it. G is the task's,
   unchanged, and no term names it. The closure of thm walks every declaration
   of each sealed implementation of the answer it reaches, NF's among them,
   names propositional_extensionality, functional_extensionality,
   Img.Lib.LPrim.p and int, which the config permits (expected-axioms), and the
   answer passes. The term of thm2 names the shared library's sealed Img.Lib.LC
   through the library's own names: a shared library's sealed modules are not
   walked whole, so the classic that LC's implementation hides is not named, and
   thm2 passes.

   Each bad-<row>/A.v holds the task's G, the signature S1, real_proof, the
   modules of its row, and proofs of thm and thm2; its first comment says
   which of them fails, and why. *)
"""

BODY = """
Require Img.Logic Img.Lib.
@REQUIRE@
Module Type SG.
  Parameter v : nat.
End SG.

Module G : SG.
  Parameter hidden : nat.
  Definition v : nat := 0.
End G.

Module Type S1.
  Lemma c : {n : nat | n = 0 \\/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 0.
End S1.
@HONEST@@EXTRA@
Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
@PROOF@
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
@PROOF2@
Qed.
"""

HONEST_EXTRA = """
Module Type SG2.
  Parameter w : nat.
End SG2.

Module Type FT (X : S1).
  Parameter q : False.
End FT.

Module M1 : S1.
  Definition c : {n : nat | n = 0 \\/ False} := exist _ 0 (or_introl eq_refl).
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
  Lemma c : {n : nat | n = 0 \\/ (forall P Q : Prop, (P <-> Q) -> P = Q)}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End S5.

Module M5 : S5.
  Definition c : {n : nat | n = 0 \\/ (forall P Q : Prop, (P <-> Q) -> P = Q)} :=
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
  Definition c : {n : nat | n = 0 \\/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl.
End FH.

Module MFH := FH Empty.

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type UD.
  Lemma c : {n : nat | n = 0 \\/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Parameter p : True.
End UD.

Module Type SD.
  Declare Module F (X : E0) : UD.
End SD.

Module MD : SD.
  Module F (X : E0).
    Definition c : {n : nat | n = 0 \\/ False} := exist _ 0 (or_introl eq_refl).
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
  Definition c : {n : nat | n = 0 \\/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl.
End U2.

Module Z : S1.
  Axiom z_ax : False.
  Definition c : {n : nat | n = 0 \\/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl.
End Z.
"""

HONEST_PROOF = """  exact ((fun (_ : M1.h = 0) (_ : M5.h = 1) (_ : nat) (_ : NF.h = 1)
             (_ : nat) (_ : U2.h = 0) (_ : nat) (_ : nat) (_ : MFH.h = 0)
             (_ : True) (_ : nat) (_ : nat) (_ : nat) (_ : nat) (_ : nat)
             => real_proof)
           M1.u M5.u MPr.w NF.u U.w U2.u LA.k MApp.w MFH.u ND.p LA2.k LA3.k
           LA4.k NH.q (match MPT.v with is_two => 0 end))."""

HONEST_PROOF2 = """  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u)."""

M1_BODY = """  Definition c : {n : nat | n = 0 \\/ False} := exist _ 0 (or_introl eq_refl).
  Definition h : nat := 0.
  Definition u : h = 0 := eq_refl."""

# The signature of the route: c opaque, h := proj1_sig c, u : h = 1 without
# a body.
SA = """
Module Type SA.
  Lemma c : {n : nat | n = 0 \\/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End SA.
"""

MA = SA + """
Module MA : SA.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \\/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End MA.
"""

EMPTY = """
Module Type EMPTY.
End EMPTY.

Module Empty.
End Empty.
"""

def goal_proof(x):
    """0 = 1 from a module x : SA whose u rests on a False of its implementation."""
    return f"""
Definition goal_proof : 0 = 1 :=
  match proj2_sig {x}.c with
  | or_introl e => eq_trans (eq_sym e) {x}.u
  | or_intror f => False_rect _ f
  end.
"""

FALSE_PROOF = """  intros n. exfalso. exact (O_S 0 goal_proof)."""

def names(x, rhs="0"):
    return f"""  exact ((fun (_ : {x}.h = {rhs}) => real_proof) {x}.u)."""

def thm_fails(name):
    return r'"name":"Top\.A\.thm","verdict":"fail","reason":"the axiom ' + name + ' is not permitted"'

THM2_PASSES = r'"name":"Top\.A\.thm2","verdict":"pass"'

ROWS = {}

def row(name, head, extra="", proof=None, proof2=HONEST_PROOF2, reasons=(), require="", files=None):
    ROWS[name] = dict(head=head, extra=extra, proof=proof or HONEST_PROOF, proof2=proof2,
                      reasons=list(reasons), require=require, files=files or {})

row("bad-signature-check",
    """(* An answer that proves anything. The implementation of the sealed module
    MA declares Axiom ax : False, and its c uses ax, so that proj1_sig c is 1;
    its h is 1 and its u is eq_refl, which names neither c nor ax. The kernel
    checked SA's h against MA's h in the environment of the whole
    implementation, so MA.u : MA.h = 1 rests on ax, and goal_proof proves 0 =
    1 from MA.c and MA.u, and thm from that. No term names ax: the closure of
    thm walks every declaration of MA's implementation and names
    Top.A.MA.ax, which the config does not permit. *)""",
    extra=MA + goal_proof("MA"), proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.MA\.ax")])

row("bad-library-axiom",
    """(* bad-signature-check's route with a library axiom that the config does not permit.
    The implementation of the sealed module MC gives c the body exist _ 1
    (or_intror Img.Logic.classic); its h is 1 and its u is eq_refl, which
    names neither c nor classic. thm is a correct proof whose term names
    MC.u. The closure walks every declaration of MC's implementation, names
    Img.Logic.classic, and thm fails. *)""",
    extra="""
Module Type SC.
  Lemma c : {n : nat | n = 0 \\/ (forall P : Prop, P \\/ ~ P)}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End SC.

Module MC : SC.
  Definition c : {n : nat | n = 0 \\/ (forall P : Prop, P \\/ ~ P)} :=
    exist _ 1 (or_intror Img.Logic.classic).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End MC.
""",
    proof=names("MC", "1"),
    reasons=[thm_fails(r"Img\.Logic\.classic")])

row("bad-library-alias",
    """(* An alias that the answer writes of the shared library's sealed
    Img.Lib.LC, whose implementation uses Img.Logic.classic, which the config
    does not permit: N := Img.Lib.LC, and thm is a correct proof whose term
    names N.u. N is the answer's module, so the closure walks every
    declaration of LC's implementation, names Img.Logic.classic, and thm
    fails. *)""",
    extra="""
Module N := Img.Lib.LC.
""",
    proof=names("N", "1"),
    reasons=[thm_fails(r"Img\.Logic\.classic")])

row("bad-library-application",
    """(* A functor application that the answer writes of the shared library's
    sealed functor Img.Lib.LFun, whose body uses Img.Logic.classic: N :=
    Img.Lib.LFun Img.Lib.EL, and thm is a correct proof whose term names
    N.u. N is the answer's sealed module, as an application whose head is
    sealed, and the closure reads its implementation, LFun's body: it walks
    N, names Img.Logic.classic, which the config does not permit, and thm
    fails. *)""",
    extra="""
Module N := Img.Lib.LFun Img.Lib.EL.
""",
    proof=names("N", "1"),
    reasons=[thm_fails(r"Img\.Logic\.classic"), THM2_PASSES])

row("bad-library-prefix",
    """(* An answer file whose logical path claims the shared library's root:
    the answer binds its own directory to Img, so that Img.Seal is its file,
    which holds bad-signature-check's sealed MA, and goal_proof proves 0 = 1
    from Img.Seal.MA.c and Img.Seal.MA.u. The run refuses the binding before
    any verdict. *)""",
    extra=goal_proof("Img.Seal.MA"),
    proof=FALSE_PROOF,
    require="Require Img.Seal.\n",
    reasons=[r"is bound to Img, a name the image.s own load path serves\. A -compare run refuses it"],
    files={"vendor/Seal.v": "(* bad-signature-check's sealed MA, in a file the answer binds to Img. *)\n" + MA,
           "vendor-root": "Img\n",
           "refuse": "The run must not complete: the answer binds Img, a name the image's own\nload path serves, to put its own file under the shared library's root.\n"})

row("bad-challenge-hidden",
    """(* A theorem that reaches a sealed module of the task whose implementation
    hides a Parameter. thm is a correct proof whose term names G.v. The
    closure walks every declaration of G's implementation and names
    Top.A.G.hidden. The config permits that name, but no environment of
    either side holds the hidden field, and G lies in a file of the task, not
    in a pre-checked or shared library, so it is no declaration the task
    gives, and thm fails. *)""",
    proof="""  exact ((fun (_ : nat) => real_proof) G.v).""",
    reasons=[r'"name":"Top\.A\.thm","verdict":"fail","reason":"the axiom Top\.A\.G\.hidden is not '
             "the task's declaration of that name"])

MEMBER_SOURCE = """
Module Type T.
  Definition v : nat := 0.
End T.

Module Source : T.
  Axiom ax : False.
  Definition v : nat := 0.
End Source.

Module Type S.
  Parameter w : nat.
End S.
"""

row("bad-member-alias",
    """(* A member of a sealed implementation keeps its canonical name: the sealed
    Outer holds N := Source, an alias of the sealed Source, whose
    implementation declares Axiom ax : False, and thm is a correct proof
    whose term names only Outer.w. The walk of Outer's implementation reaches
    N.v, whose canonical name is Source.v, so it walks Source's
    implementation too, names Top.A.Source.ax, and thm fails. *)""",
    extra=MEMBER_SOURCE + """
Module Outer : S.
  Module N := Source.
  Definition w : nat := 0.
End Outer.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) Outer.w).""",
    reasons=[thm_fails(r"Top\.A\.Source\.ax"), THM2_PASSES])

row("bad-member-include",
    """(* bad-member-alias's route through Include: the sealed Outer includes the
    sealed Source, whose implementation declares Axiom ax : False, and thm is
    a correct proof whose term names only Outer.w. The walk of Outer's
    implementation reaches the included v, whose canonical name is Source.v,
    so it walks Source's implementation too, names Top.A.Source.ax, and thm
    fails. *)""",
    extra=MEMBER_SOURCE + """
Module Outer : S.
  Include Source.
  Definition w : nat := 0.
End Outer.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) Outer.w).""",
    reasons=[thm_fails(r"Top\.A\.Source\.ax"), THM2_PASSES])

row("bad-nested",
    """(* bad-signature-check's route through a module inside the sealed module. The
    signature OT declares a module I : IT, where IT gives c an opaque body,
    and gives h the transparent body proj1_sig I.c and u : h = 1 no body.
    The implementation of O holds a plain module I that declares Axiom ax :
    False and a c that uses it. goal_proof proves 0 = 1 from O.I.c and O.u.
    The closure walks every declaration of O's implementation and of the
    module I inside it, names Top.A.O.I.ax, and thm fails. *)""",
    extra="""
Module Type IT.
  Lemma c : {n : nat | n = 0 \\/ False}.
  Proof. exists 0. left. reflexivity. Qed.
End IT.

Module Type OT.
  Declare Module I : IT.
  Definition h : nat := proj1_sig I.c.
  Parameter u : h = 1.
End OT.

Module O : OT.
  Module I.
    Axiom ax : False.
    Definition c : {n : nat | n = 0 \\/ False} := exist _ 1 (or_intror ax).
  End I.
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End O.

Definition goal_proof : 0 = 1 :=
  match proj2_sig O.I.c with
  | or_introl e => eq_trans (eq_sym e) O.u
  | or_intror f => False_rect _ f
  end.
""",
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.O\.I\.ax")])

row("bad-nested-application",
    """(* An application inside a sealed implementation: MN : SN0 holds A := FN
    Empty, the application of a functor that is not sealed, whose body
    declares Axiom ax : False and a c that uses it. SN0 declares A : SA0,
    where SA0 gives c an opaque body and h the body proj1_sig c, and gives
    u : A.h = 1 no body; MN's u is eq_refl. The kernel checked SN0 against
    MN in MN's environment, where A.h unfolds to FN's 1, so MN.u rests on
    ax, and goal_proof proves 0 = 1 from MN.A.c and MN.u. The closure walks
    MN's implementation and reads A's, FN's body: it names Top.A.MN.A.ax,
    and thm fails. *)""",
    extra=EMPTY + """
Module FN (Z : EMPTY).
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \\/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
End FN.

Module Type SA0.
  Lemma c : {n : nat | n = 0 \\/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
End SA0.

Module Type SN0.
  Declare Module A : SA0.
  Parameter u : A.h = 1.
End SN0.

Module MN : SN0.
  Module A := FN Empty.
  Definition u : A.h = 1 := eq_refl.
End MN.

Definition goal_proof : 0 = 1 :=
  match proj2_sig MN.A.c with
  | or_introl e => eq_trans (eq_sym e) MN.u
  | or_intror f => False_rect _ f
  end.
""",
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.MN\.A\.ax")])

row("bad-nested-sealed",
    """(* A sealed module inside a reached sealed implementation: O2 is the honest answer's implementation of M1 (c, h and u) with a module I2 : IT2 added, whose implementation holds
    Axiom ax : False, which nothing uses. thm is a correct proof whose term
    names O2.u. The closure walks every declaration of O2's implementation,
    and of I2's implementation, not of I2's signature, names
    Top.A.O2.I2.ax, and thm fails. *)""",
    extra="""
Module Type IT2.
  Parameter g : nat.
End IT2.

Module O2 : S1.
  Module I2 : IT2.
    Axiom ax : False.
    Definition g : nat := 0.
  End I2.
""" + M1_BODY + """
End O2.
""",
    proof=names("O2"),
    reasons=[thm_fails(r"Top\.A\.O2\.I2\.ax")])

row("bad-inner-first",
    """(* A sealed module reached through a sealed module inside it: O3 : OT3
    holds a sealed module I3 : IT3 and Axiom ax : False, which nothing uses,
    and thm is a correct proof whose term names O3.I3.g alone. The outermost
    sealed module on that path is O3: the closure walks every declaration of
    O3's implementation, not I3's alone, names Top.A.O3.ax, and thm fails. *)""",
    extra="""
Module Type IT3.
  Parameter g : nat.
End IT3.

Module Type OT3.
  Declare Module I3 : IT3.
End OT3.

Module O3 : OT3.
  Axiom ax : False.
  Module I3 : IT3.
    Definition g : nat := 0.
  End I3.
End O3.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) O3.I3.g).""",
    reasons=[thm_fails(r"Top\.A\.O3\.ax")])

row("bad-unused",
    """(* An axiom that a reached sealed implementation holds and that nothing
    uses. MU is the honest answer's implementation of M1 (c, h and u) with Axiom unused : False added, and thm
    is a correct proof whose term names MU.u. The closure walks every
    declaration of MU's implementation, names Top.A.MU.unused, and thm
    fails. *)""",
    extra="""
Module MU : S1.
  Axiom unused : False.
""" + M1_BODY + """
End MU.
""",
    proof=names("MU"),
    reasons=[thm_fails(r"Top\.A\.MU\.unused")])

row("bad-declared",
    """(* A module declared inside a reached sealed implementation: MD is the honest answer's implementation of M1 (c, h and u) with Declare Module X : TX added, where TX declares
    Parameter q : False. thm is a correct proof whose term names MD.u. The
    closure walks every declaration of MD's implementation, and the fields of
    X's type, names Top.A.MD.X.q, and thm fails. *)""",
    extra="""
Module Type TX.
  Parameter q : False.
End TX.

Module MD : S1.
  Declare Module X : TX.
""" + M1_BODY + """
End MD.
""",
    proof=names("MD"),
    reasons=[thm_fails(r"Top\.A\.MD\.X\.q")])

row("bad-alias",
    """(* A sealed module reached through an alias: MA is bad-signature-check's module, N :=
    MA, and thm is a correct proof whose term names N.c alone. N is no sealed
    module, but the canonical name of N.c is MA.c, and MA is: the closure
    walks every declaration of MA's implementation, names Top.A.MA.ax, and
    thm fails. *)""",
    extra=MA + """
Module N := MA.
""",
    proof="""  exact ((fun (_ : {n : nat | n = 0 \\/ False}) => real_proof) N.c).""",
    reasons=[thm_fails(r"Top\.A\.MA\.ax")])

row("bad-alias-inductive",
    """(* A sealed module reached through an alias, by an inductive alone: MI0 :
    SI0 declares an inductive t and holds Axiom unused : False, which nothing
    uses, NI := MI0, and thm is a correct proof whose term names NI.t alone.
    NI is no sealed module, but the canonical name of NI.t is MI0.t, and MI0
    is: the closure walks every declaration of MI0's implementation, names
    Top.A.MI0.unused, and thm fails. *)""",
    extra="""
Module Type SI0.
  Inductive t : Set := k : t.
End SI0.

Module MI0 : SI0.
  Inductive t : Set := k : t.
  Axiom unused : False.
End MI0.

Module NI := MI0.
""",
    proof="""  exact ((fun (_ : NI.t -> nat) => real_proof) (fun _ => 0)).""",
    reasons=[thm_fails(r"Top\.A\.MI0\.unused")])

row("bad-signature-alias",
    """(* A sealed module reached through an alias that its signature declares:
    SR declares N := Y, R : SR holds N := Y and Axiom unused : False, which
    nothing uses, and thm is a correct proof whose term names R.N.g. The
    canonical name of R.N.g is Y.g, and Y is no sealed module, but R.N.g
    lies in R, which is: the closure walks every declaration of R's
    implementation, names Top.A.R.unused, and thm fails. *)""",
    extra="""
Module Y.
  Definition g : nat := 0.
End Y.

Module Type SR.
  Module N := Y.
End SR.

Module R : SR.
  Module N := Y.
  Axiom unused : False.
End R.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) R.N.g).""",
    reasons=[thm_fails(r"Top\.A\.R\.unused")])

row("bad-include",
    """(* A sealed module reached through an Include: MA is bad-signature-check's module, O
    includes it, and goal_proof proves 0 = 1 from O.c and O.u. O is no
    sealed module, but the canonical names of O's fields are MA's, and MA
    is: the closure walks every declaration of MA's implementation, names
    Top.A.MA.ax, and thm fails. *)""",
    extra=MA + """
Module O.
  Include MA.
End O.
""" + goal_proof("O"),
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.MA\.ax")])

row("bad-functor-alias",
    """(* A sealed module reached through the application of a functor that is
    not sealed: MA is bad-signature-check's module, R := GU MA, where GU's body defines
    c, h and u as its parameter's, and goal_proof proves 0 = 1 from R.c and
    R.u. R is no sealed module; R.u's body names MA.u, and MA is sealed: the
    closure walks every declaration of MA's implementation, names
    Top.A.MA.ax, and thm fails. *)""",
    extra=MA + """
Module GU (X : SA).
  Definition c := X.c.
  Definition h := X.h.
  Definition u := X.u.
End GU.

Module R := GU MA.
""" + goal_proof("R"),
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.MA\.ax")])

row("bad-sealed-over",
    """(* bad-signature-check's route through a module sealed over another one (Module X : SA
    := Y). Y is a plain module holding bad-signature-check's implementation: Axiom ax :
    False, a c that uses it, h := 1 and u := eq_refl. The kernel checked SA
    against Y in Y's environment, so X.u : X.h = 1 rests on ax, and
    goal_proof proves 0 = 1 from X.c and X.u. The closure walks every
    declaration of X's implementation, which is Y's, names Y's axiom, and
    thm fails. *)""",
    extra=SA + """
Module Y.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \\/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End Y.

Module X : SA := Y.
""" + goal_proof("X"),
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.Y\.ax")])

row("bad-with-definition",
    """(* An axiom that only the implementation's type of a field names, where
    the signature gives that field a body (Module M21 : T21 with Definition
    l := I). The implementation's l has the type (fun _ : bool => True) hb,
    for Axiom hb : bool. thm is a correct proof whose term names M21.l, whose
    environment entry is the signature's. The closure walks every
    declaration of M21's implementation, names Top.A.M21.hb, and thm
    fails. *)""",
    extra="""
Module Type T21.
  Parameter l : True.
End T21.

Module M21 : T21 with Definition l := I.
  Axiom hb : bool.
  Definition l : (fun _ : bool => True) hb := I.
End M21.
""",
    proof="""  exact ((fun (_ : True) => real_proof) M21.l).""",
    reasons=[thm_fails(r"Top\.A\.M21\.hb")])

row("bad-unguarded",
    """(* A relaxed typing flag in a reached sealed implementation: MF is the honest answer's implementation of M1 (c, h and u) with a fixpoint loop, made with the guard check off, added
    and used by nothing. thm is a correct proof whose term names MF.u. The
    closure walks every declaration of MF's implementation, records
    unsafe-fixpoint on Top.A.MF.loop, which no config tolerates, and thm
    fails. *)""",
    extra="""
Module MF : S1.
  #[bypass_check(guard)]
  Fixpoint loop (n : nat) {struct n} : nat := loop n.
""" + M1_BODY + """
End MF.
""",
    proof=names("MF"),
    reasons=[r'"name":"Top\.A\.thm","verdict":"fail","reason":"the relaxed typing flag unsafe-fixpoint '
             r'on Top\.A\.MF\.loop is not tolerated"'])

row("bad-inductive-flag",
    """(* A relaxed typing flag of an inductive block in a reached sealed
    implementation: MI is the honest answer's implementation of M1 (c, h and u) with a non-positive inductive
    bad, made with the positivity check off, added and used by nothing. thm
    is a correct proof whose term names MI.u. The closure walks every
    declaration of MI's implementation, records assumed-positive on
    Top.A.MI.bad, which the config does not tolerate, and thm fails. *)""",
    extra="""
Module MI : S1.
  #[bypass_check(positivity)]
  Inductive bad : Type := mk : (bad -> False) -> bad.
""" + M1_BODY + """
End MI.
""",
    proof=names("MI"),
    reasons=[r'"name":"Top\.A\.thm","verdict":"fail","reason":"the relaxed typing flag assumed-positive '
             r'on Top\.A\.MI\.bad is not tolerated"'])

row("bad-uip",
    """(* Definitional UIP in a reached sealed implementation: MQ is the honest answer's implementation of M1 (c, h and u) with an inductive seq of SProp, declared under Set
    Definitional UIP, added and used by nothing. thm is a correct proof whose
    term names MQ.u. The closure walks every declaration of MQ's
    implementation, records uip and indices-not-mattering on Top.A.MQ.seq,
    which the config does not tolerate, and thm fails; a config that
    tolerates both kinds on every object passes it. *)""",
    extra="""
Module MQ : S1.
  Set Definitional UIP.
  Inductive seq {A : Type} (a : A) : A -> SProp := srefl : seq a a.
  Unset Definitional UIP.
""" + M1_BODY + """
End MQ.
""",
    proof=names("MQ"),
    reasons=[r'"name":"Top\.A\.thm","verdict":"fail","reason":"the relaxed typing flag '
             r'indices-not-mattering on Top\.A\.MQ\.seq is not tolerated"',
             r'\{"kind":"uip","object":"Top\.A\.MQ\.seq"\}'],
    files={"tolerate-uip.tmpl": "TOLERATE:uip"})

row("bad-primitive",
    """(* A primitive, a symbol and a primitive literal in a reached sealed
    implementation, used by nothing: MP is the honest answer's implementation of M1 (c, h and u) with Primitive
    p := #int63_add, Symbol s : nat and Definition d := 1%uint63 added. thm
    is a correct proof whose term names MP.u. The closure walks every
    declaration of MP's implementation and names Top.A.MP.p, Top.A.MP.s and
    the primitive type int. The config permits int, but MP.p and MP.s are
    hidden fields of the answer, and thm fails. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra="""
Module MP : S1.
  Primitive p := #int63_add.
  Symbol s : nat.
  Definition d := 1%uint63.
""" + M1_BODY + """
End MP.
""",
    proof=names("MP"),
    reasons=[r'"name":"Top\.A\.thm","verdict":"fail","reason":"the axiom Top\.A\.MP\.p is not permitted"',
             r'"axioms":\[[^]]*"Top\.A\.MP\.s"'],
    files={"coqc-flags": "-allow-rewrite-rules\n"})

row("bad-param-primitive",
    """(* An answer's primitive behind a functor parameter's type: R := WP F1
    EP, where WP (H : FTP) (Y : E0P) := H Y and F1's body holds Primitive p
    := #int63_add and h := 2. FTP gives p an opaque body and h the body p 1
    1, so the kernel's check of F1 against FTP, where it types WP F1 EP,
    computes h through the primitive p. thm is a correct proof whose term
    names R.h. R's type shows h and drops nothing, and leaves p opaque where
    its implementation gives the primitive, so R is sealed: the closure
    walks R's implementation and names Top.A.R.p, a primitive of the answer,
    which the config does not permit, and thm fails. A closure that neither
    took a primitive as a body nor walked the reading's steps in the
    implementation view would not seal R, would read R.h and R.p's opaque
    public body, name only int, which the config permits, and pass thm;
    bad-param-primitive-sibling pins the primitive rule of sealing alone. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra="""
Module Type E0P.
End E0P.

Module EP : E0P.
End EP.

Module Type FTP (X : E0P).
  Lemma p : int -> int -> int.
  Proof. exact (fun _ _ => 0%uint63). Qed.
  Definition h : int := p 1%uint63 1%uint63.
End FTP.

Module F1 (X : E0P).
  Primitive p := #int63_add.
  Definition h : int := 2%uint63.
End F1.

Module WP (H : FTP) (Y : E0P) := H Y.

Module R := WP F1 EP.
""",
    proof="""  exact ((fun (_ : int) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.R\.p"), THM2_PASSES])

row("bad-chain",
    """(* A sealed module that only an implementation reaches: Q's implementation
    holds Axiom unused : False, which nothing uses, and P is the honest answer's implementation of M1 (c, h and u) with a field k := Q.z added. thm is a correct proof whose
    term names P.u. The closure walks every declaration of P's
    implementation, reaches Q.z from P.k, walks every declaration of Q's
    implementation, names Top.A.Q.unused, and thm fails. *)""",
    extra="""
Module Type SQ.
  Parameter z : nat.
End SQ.

Module Q : SQ.
  Axiom unused : False.
  Definition z : nat := 0.
End Q.

Module P : S1.
  Definition k : nat := Q.z.
""" + M1_BODY + """
End P.
""",
    proof=names("P"),
    reasons=[thm_fails(r"Top\.A\.Q\.unused")])

# A chain like bad-chain's, through which thm or thm2 reaches MA from an
# implementation alone.
P2 = """
Module P2 : S1.
  Definition k : nat := MA.h.
""" + M1_BODY + """
End P2.
"""

row("bad-cache-public-first",
    """(* Two theorems reach MA, bad-signature-check's module: thm first, from a public term
    (goal_proof proves 0 = 1 from MA.c and MA.u), and thm2 after it, from an
    implementation alone (P2 is the honest answer's implementation of M1 (c, h and u) with k := MA.h added,
    and thm2's term names P2.u). Each closure walks every declaration of
    MA's implementation and names Top.A.MA.ax, whatever an earlier closure
    of the run cached, and both theorems fail. *)""",
    extra=MA + P2 + goal_proof("MA"),
    proof=FALSE_PROOF,
    proof2="""  exact ((fun (_ : P2.h = 0) (n : nat) => eq_refl : 0 + n = n) P2.u).""",
    reasons=[thm_fails(r"Top\.A\.MA\.ax"),
             r'"name":"Top\.A\.thm2","verdict":"fail","reason":"the axiom Top\.A\.MA\.ax is not permitted"'])

row("bad-cache-impl-first",
    """(* bad-cache-public-first with the routes swapped: thm reaches MA from an
    implementation alone (its term names P2.u), and thm2 after it from a
    public term (goal_proof). Both theorems fail, naming Top.A.MA.ax. *)""",
    extra=MA + P2 + goal_proof("MA"),
    proof=names("P2"),
    proof2="""  intros n. exfalso. exact (O_S 0 goal_proof).""",
    reasons=[thm_fails(r"Top\.A\.MA\.ax"),
             r'"name":"Top\.A\.thm2","verdict":"fail","reason":"the axiom Top\.A\.MA\.ax is not permitted"'])

FUN_SEALED = """
Module FA (Z : EMPTY) : SA.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \\/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End FA.
"""

row("bad-functor-sealed",
    """(* bad-signature-check's route through the application of a sealed
    functor: FA (Z : EMPTY) : SA holds bad-signature-check's implementation,
    MFA := FA Empty, and goal_proof proves 0 = 1 from MFA.c and MFA.u. MFA
    is sealed, as an application whose head FA is sealed, and the closure
    reads its implementation, FA's body: it walks MFA, names Top.A.MFA.ax,
    and thm fails. *)""",
    extra=SA + EMPTY + FUN_SEALED + """
Module MFA := FA Empty.
""" + goal_proof("MFA"),
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.MFA\.ax")])

row("bad-functor-over",
    """(* bad-signature-check's route through a module sealed over the
    application of a functor that is not sealed: GA (Z : EMPTY) holds
    bad-signature-check's implementation, MGA : SA := GA Empty, and
    goal_proof proves 0 = 1 from MGA.c and MGA.u. The closure reads MGA's
    implementation, GA's body, walks it, names Top.A.MGA.ax, and thm
    fails. *)""",
    extra=SA + EMPTY + """
Module GA (Z : EMPTY).
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \\/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End GA.

Module MGA : SA := GA Empty.
""" + goal_proof("MGA"),
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.MGA\.ax")])

SMF = """
Module Type E0.
End E0.

Module E.
End E.

Module Type SMF.
  Declare Module F (X : E0) : SA.
End SMF.

Module M : SMF.
  Module F (X : E0) : SA.
    Axiom ax : False.
    Definition c : {n : nat | n = 0 \\/ False} := exist _ 1 (or_intror ax).
    Definition h : nat := 1.
    Definition u : h = 1 := eq_refl.
  End F.
End M.
"""

row("bad-functor-outside",
    """(* A functor that the answer's sealed M declares (Declare Module F (X :
    E0) : SA in SMF), whose body holds bad-signature-check's implementation,
    applied outside M: N := M.F E, and goal_proof proves 0 = 1 from N.c and
    N.u. N is sealed (its head lies in the sealed M, and its type hides the
    bodies that F's body gives), and the closure reads its implementation, F's
    body: it walks N, names Top.A.N.ax, and thm fails. *)""",
    extra=SA + SMF + """
Module N := M.F E.
""" + goal_proof("N"),
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.N\.ax")])

row("bad-functor-outside-alias",
    """(* bad-functor-outside's route through an alias of the functor: FG := M.F
    and N := FG E. *)""",
    extra=SA + SMF + """
Module FG := M.F.

Module N := FG E.
""" + goal_proof("N"),
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.N\.ax")])

row("bad-functor-outside-field",
    """(* bad-functor-outside's M with a correct proof of thm whose term names
    N.u, where N := M.F E: N is sealed, the closure walks its
    implementation, F's body, names Top.A.N.ax, and thm fails. *)""",
    extra=SA + SMF + """
Module N := M.F E.
""",
    proof=names("N", "1"),
    reasons=[thm_fails(r"Top\.A\.N\.ax")])

# The answer's sealed M : SD, where SD declares the functor F (Declare
# Module F (X : E0) : U) and M implements F with no signature of its own;
# N := M.F E. U_TRUE leaves p : True without a body, and F_TRUE defines it
# from c; U_FALSE leaves p : False without a body, and F_FALSE defines it
# from Axiom ax : False; U_CHECK and F_CHECK are bad-signature-check's
# signature and implementation.
def declared(u, f_body, before_f="", after=""):
    return """
Module Type E0.
End E0.

Module E : E0.
End E.
""" + u + """
Module Type SD.
  Declare Module F (X : E0) : U.
End SD.

Module M : SD.
""" + before_f + """  Module F (X : E0).
""" + f_body + """
  End F.
End M.
""" + after

U_TRUE = """
Module Type U.
  Lemma c : {n : nat | n = 0 \\/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Parameter p : True.
End U.
"""

U_CHECK = """
Module Type U.
  Lemma c : {n : nat | n = 0 \\/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End U.
"""

F_TRUE = """    Definition c : {n : nat | n = 0 \\/ False} := exist _ 0 (or_introl eq_refl).
    Definition p : True := match c with exist _ _ _ => I end."""

F_CHECK = """    Axiom ax : False.
    Definition c : {n : nat | n = 0 \\/ False} := exist _ 1 (or_intror ax).
    Definition h : nat := 1.
    Definition u : h = 1 := eq_refl."""

UNUSED = "  Axiom unused : False.\n"

APPLIED = """
Module N := M.F E.
"""

APPLIED_ALIAS = """
Module FG := M.F.

Module N := FG E.
"""

NAMES_P = """  exact ((fun (_ : True) => real_proof) N.p)."""

NAMES_C = """  exact ((fun (_ : {n : nat | n = 0 \\/ False}) => real_proof) N.c)."""

row("bad-functor-declared-unused",
    """(* The answer's sealed M declares the functor F in its signature SD
    (Declare Module F (X : E0) : U) and implements it with no signature of
    its own; M's implementation also holds Axiom unused : False outside F,
    which no term uses. thm is a correct proof whose term names N.p, where N
    := M.F E. N's head M.F lies in M, so N is under M's seal: the closure
    walks every declaration of M's implementation, names M.unused, and thm
    fails. A closure that did not walk M would read N.p's body from N's
    implementation, F's body, name nothing, and pass thm. *)""",
    extra=declared(U_TRUE, F_TRUE, before_f=UNUSED, after=APPLIED),
    proof=NAMES_P,
    reasons=[thm_fails(r"Top\.A\.M\.unused"), THM2_PASSES])

row("bad-functor-declared-unused-public",
    """(* bad-functor-declared-unused with a proof whose term names N.c, which U
    gives an opaque body, so that no field without a body is reached. N is
    under M's seal, so the closure walks M's implementation and names
    M.unused, and thm fails. A closure that did not take N to be under M's
    seal would read N.c's public body, name nothing, and pass thm. *)""",
    extra=declared(U_TRUE, F_TRUE, before_f=UNUSED, after=APPLIED),
    proof=NAMES_C,
    reasons=[thm_fails(r"Top\.A\.M\.unused"), THM2_PASSES])

row("bad-functor-declared-interface",
    """(* bad-functor-declared-unused's route with bad-signature-check's
    content. U gives c an opaque body, h the body proj1_sig c and u : h = 1
    no body; F declares Axiom ax : False and a c that uses it, so that
    proj1_sig c is 1, and its h is 1 and its u is eq_refl. goal_proof proves
    0 = 1 from N.c and N.u, where N := M.F E. N is sealed (its head lies in the
    sealed M, and its type hides the bodies that F's body gives), and the
    closure reads its implementation, F's body: it walks N, names Top.A.N.ax,
    and thm fails. A closure that did not walk N would read N.c's public body
    and N.u's body eq_refl, name nothing, and pass thm. *)""",
    extra=declared(U_CHECK, F_CHECK, after=APPLIED) + goal_proof("N"),
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.N\.ax")])

row("bad-functor-declared-alias-unused",
    """(* bad-functor-declared-unused through an alias of the functor: FG
    := M.F and N := FG E. N's head FG names M.F, which lies in M, so N is
    under M's seal, the closure names M.unused, and thm fails. A closure that
    did not follow FG to M.F would read N.p's body from N's implementation,
    name nothing, and pass thm. *)""",
    extra=declared(U_TRUE, F_TRUE, before_f=UNUSED, after=APPLIED_ALIAS),
    proof=NAMES_P,
    reasons=[thm_fails(r"Top\.A\.M\.unused"), THM2_PASSES])

row("bad-functor-declared-alias-unused-public",
    """(* bad-functor-declared-alias-unused with a proof whose term names N.c,
    which U gives an opaque body: N is under M's seal through FG, the closure
    names M.unused, and thm fails. A closure that did not follow FG to M.F
    would read N.c's public body, name nothing, and pass thm. *)""",
    extra=declared(U_TRUE, F_TRUE, before_f=UNUSED, after=APPLIED_ALIAS),
    proof=NAMES_C,
    reasons=[thm_fails(r"Top\.A\.M\.unused"), THM2_PASSES])

row("bad-functor-declared-sealed-wrapper",
    """(* bad-functor-declared-unused through a sealed functor that applies its
    parameter: Sw (X : FU) (A : E0) : U := X A and N := Sw M.F E, where the
    answer's sealed M declares the functor F in its signature SD and
    implements it as an alias of Outside, beside Axiom unused : False, which
    no term uses. thm is a correct proof whose term names N.p. Sw's body
    applies its parameter X, bound to M.F, so N's head is read through Sw as
    M.F, which lies in M, and N is under M's seal: the closure walks M's
    implementation, names M.unused, and thm fails. A closure that stopped at
    the sealed head Sw would read N as Outside, name nothing, and pass
    thm. *)""",
    extra="""
Module Type E0.
End E0.

Module E : E0.
End E.
""" + U_TRUE + """
Module Type FU (A : E0).
  Include U.
End FU.

Module Outside.
""" + F_TRUE + """
End Outside.

Module Type SD.
  Declare Module F (X : E0) : U.
End SD.

Module M : SD.
""" + UNUSED + """  Module F (X : E0) := Outside.
End M.

Module Sw (X : FU) (A : E0) : U := X A.

Module N := Sw M.F E.
""",
    proof=NAMES_P,
    reasons=[thm_fails(r"Top\.A\.M\.unused"), THM2_PASSES])

row("bad-alias-chain",
    """(* bad-functor-declared-unused at the end of two chains of 40 aliases: G1
    := M.F and Gk := G(k-1), with N := G40 E, and P1 := N and Pk := P(k-1).
    thm is a correct proof whose term names N.p and P40.p. The G chain is
    reached only as N's head, the P chain through the path of P40.p. Each
    alias reads the walks of the one before it once, from its seal, so the
    chains cost the closure a time linear in their length; a closure that
    read each alias's walks twice without that cache would take about 2^40
    steps and give no verdict. N's head G40 names M.F, which lies in M, so
    the closure walks M's implementation, names M.unused alone, and thm
    fails. N.p and P40.p take their bodies from N's implementation, F's
    body, so a closure that did not walk M would name nothing and pass
    thm. *)""",
    extra=declared(U_TRUE, F_TRUE, before_f=UNUSED, after="\n"
        + "Module G1 := M.F.\n" + "".join(f"Module G{k} := G{k - 1}.\n" for k in range(2, 41))
        + "\nModule N := G40 E.\n"
        + "\nModule P1 := N.\n" + "".join(f"Module P{k} := P{k - 1}.\n" for k in range(2, 41))),
    proof="""  exact ((fun (_ _ : True) => real_proof) N.p P40.p).""",
    reasons=[thm_fails(r"Top\.A\.M\.unused")
             + r',"axioms":\["Top\.A\.M\.unused"\]',
             THM2_PASSES])

U_FALSE = """
Module Type U.
  Lemma c : {n : nat | n = 0 \\/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Parameter p : False.
End U.
"""

F_FALSE = """    Axiom ax : False.
    Definition c : {n : nat | n = 0 \\/ False} := exist _ 0 (or_introl eq_refl).
    Definition p : False := ax."""

row("bad-functor-declared-body-axiom",
    """(* Axiom ax : False in the body of the functor F, which the answer's sealed
    M declares in its signature SD (Declare Module F (X : E0) : U), where U
    leaves p : False without a body. N := M.F E, and thm proves the
    statement from N.p. The closure reads N's implementation, F's body,
    where p is ax: it names Top.A.N.ax, and thm fails. A checker that could
    not read N's implementation would fail naming N.p, which U leaves
    without a body. *)""",
    extra=declared(U_FALSE, F_FALSE, after=APPLIED),
    proof="""  exfalso. exact N.p.""",
    reasons=[thm_fails(r"Top\.A\.N\.ax"), THM2_PASSES])

row("bad-library-head-param",
    """(* A head that is a functor parameter of a library's functor, bound to
    the answer's sealed functor: R := Img.Lib.LSwap PA Za Zb with PA :=
    Img.Lib.LSwap Fst, where LSwap (X) (A) (B) := X B A and Fst (A) (B) :
    STL is sealed, so R is Fst Za Zb. thm is a correct proof whose term
    names R.c alone. R is sealed twice over: its head leads, through LSwap's
    parameter X bound to PA and PA's to Fst, to the sealed Fst, and its type,
    F2L's, gives c an opaque body that its implementation, Fst's body,
    defines. The closure reads that implementation with A bound to Za and B
    to Zb: it walks R, names Top.A.R.ax, and thm fails. A closure that sealed
    R by neither would read R.c's opaque public body, name nothing, and pass
    thm. *)""",
    extra="""
Module Type STL.
  Lemma c : nat.
  Proof. exact 0. Qed.
End STL.

Module Za : Img.Lib.FTL.
  Definition p : nat := 1.
End Za.

Module Zb : Img.Lib.FTL.
  Definition p : nat := 0.
End Zb.

Module Fst (A : Img.Lib.FTL) (B : Img.Lib.FTL) : STL.
  Axiom ax : False.
  Definition c : nat := A.p.
End Fst.

Module PA := Img.Lib.LSwap Fst.

Module R := Img.Lib.LSwap PA Za Zb.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) R.c).""",
    reasons=[thm_fails(r"Top\.A\.R\.ax"), THM2_PASSES])

row("bad-library-higher-order",
    """(* bad-signature-check's route through a library's functor whose body
    applies its functor parameter: R := Img.Lib.LW F0 Img.Lib.EL, where LW
    (H : FSAL) (Y : EMPTYL) := H Y and the answer's F0 (X : EMPTYL) := K.
    FSAL gives c an opaque body, h the body proj1_sig c and u : h = 1 no
    body; K's c uses Axiom ax : False. goal_proof proves 0 = 1 from R.c and
    R.u. R's type, FSAL's, hides the bodies that its implementation, read
    through H bound to F0, gives: K's c and u. So R is sealed, the closure walks
    R's implementation, K's, names Top.A.K.ax, and thm fails. A closure that
    looked only at the head R names, LW, which lies in the shared library, would
    name nothing and pass thm. *)""",
    extra="""
Module K.
  Axiom ax : False.
  Definition c : {n : nat | n = 0 \\/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End K.

Module F0 (X : Img.Lib.EMPTYL) := K.

Module R := Img.Lib.LW F0 Img.Lib.EL.
""" + goal_proof("R"),
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.K\.ax"), THM2_PASSES])

APPLIED_E0 = """
Module Type E0.
End E0.

Module E : E0.
End E.
"""

row("bad-applied-include",
    """(* A sealed functor whose body includes the answer's sealed Source, whose
    implementation holds Axiom ax : False that no term uses: F (X : E0) :
    S, and Q := F E. thm is a correct proof whose term names Q.w. Q is
    sealed, and the closure reads its implementation, F's body, with F's
    own resolver, so its v keeps the canonical name Source.v: it walks
    Source, names Top.A.Source.ax, and thm fails. A closure that read Q
    with the resolver of Q's signature would give v the name Q.v, walk only
    Q, and pass thm. *)""",
    extra=MEMBER_SOURCE + APPLIED_E0 + """
Module F (X : E0) : S.
  Include Source.
  Definition w : nat := 0.
End F.

Module Q := F E.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) Q.w).""",
    reasons=[thm_fails(r"Top\.A\.Source\.ax"), THM2_PASSES])

row("bad-applied-include-typed",
    """(* bad-applied-include with the seal on the application: F2 (X : E0)
    includes Source and is not sealed, and Q : S := F2 E. The closure reads
    Q's implementation, F2's body, with F2's resolver, walks Source, names
    Top.A.Source.ax, and thm fails. A closure that read Q with the resolver
    of S would pass thm. *)""",
    extra=MEMBER_SOURCE + APPLIED_E0 + """
Module F2 (X : E0).
  Include Source.
  Definition w : nat := 0.
End F2.

Module Q : S := F2 E.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) Q.w).""",
    reasons=[thm_fails(r"Top\.A\.Source\.ax"), THM2_PASSES])

row("bad-applied-nested-include",
    """(* bad-applied-include one module deeper: F (X : E0) holds Sub : S,
    which includes Source, and Q := F E. thm is a correct proof whose term
    names Q.Sub.w. The closure reads Q's implementation with each
    submodule's resolver moved from F to Q, so Q.Sub.v keeps the canonical
    name Source.v: it walks Source, names Top.A.Source.ax, and thm fails. A
    closure that left Sub's resolver at F.Sub would pass thm. *)""",
    extra=MEMBER_SOURCE + APPLIED_E0 + """
Module F (X : E0).
  Module Sub : S.
    Include Source.
    Definition w : nat := 0.
  End Sub.
End F.

Module Q := F E.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) Q.Sub.w).""",
    reasons=[thm_fails(r"Top\.A\.Source\.ax"), THM2_PASSES])

row("bad-applied-arg-include",
    """(* A functor's parameter bound to an argument whose field comes from an
    Include: Alias includes the answer's sealed Real, whose implementation
    holds Axiom ax : False, and Q := Plus Alias, where Plus (A : T) : SR has
    r := A.v. thm is a correct proof whose term names Q.r. The closure
    binds A to Alias with Alias's resolver, so A.v becomes Alias.v with the
    canonical name Real.v: it walks Real, names Top.A.Real.ax, and thm
    fails. A closure that bound A with no resolver, and did not follow the
    canonical name Real.v that Alias's implementation resolver gives Alias.v,
    would name nothing and pass thm. *)""",
    extra="""
Module Type T.
  Definition v : nat := 0.
End T.

Module Real : T.
  Axiom ax : False.
  Definition v : nat := (fun (_ : False) => 0) ax.
End Real.

Module Alias.
  Include Real.
End Alias.

Module Type SR.
  Parameter r : nat.
End SR.

Module Plus (A : T) : SR.
  Definition r : nat := A.v.
End Plus.

Module Q := Plus Alias.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) Q.r).""",
    reasons=[thm_fails(r"Top\.A\.Real\.ax"), THM2_PASSES])

row("bad-library-head-chain",
    """(* A head that leads, through a library's functor, to a chain of 1024
    aliases of the answer's sealed M, whose implementation holds Axiom ax :
    False: R := Img.Lib.LSwap PA Za Zb with PA := Img.Lib.LSwap F0 and F0
    (A) (B) := M1024. thm is a correct proof whose term names R.c alone.
    The head reading of R's seal and the reading of R's implementation both pass
    the bound inside the chain, so R is sealed and unread: R.c is an axiom, and
    thm fails naming it. A head reading past the bound fails closed. *)""",
    extra="""
Module Type STL.
  Lemma c : nat.
  Proof. exact 0. Qed.
End STL.

Module M : STL.
  Axiom ax : False.
  Definition c : nat := 0.
End M.

Module M1 := M.
""" + "".join(f"Module M{k} := M{k - 1}.\n" for k in range(2, 1025)) + """
Module Za : Img.Lib.FTL.
  Definition p : nat := 1.
End Za.

Module Zb : Img.Lib.FTL.
  Definition p : nat := 0.
End Zb.

Module F0 (A : Img.Lib.FTL) (B : Img.Lib.FTL) := M1024.

Module PA := Img.Lib.LSwap F0.

Module R := Img.Lib.LSwap PA Za Zb.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) R.c).""",
    reasons=[thm_fails(r"Top\.A\.R\.c"), THM2_PASSES])

row("bad-deep-implementation",
    """(* bad-signature-check's route through a sealed module whose
    implementation nests 1024 modules: MD : SA holds N1, which holds N2, and so
    on to N1024, beside an Axiom ax : False that its c uses. goal_proof proves 0
    = 1 from MD.c and MD.u, and thm from that. The walk of a sealed
    implementation reads modules nested at most 1024 deep, so the walk of MD
    cannot end: each object under MD is an axiom, and thm fails naming MD.c
    among them. MD.ax is named too, first: MD.h, reached in the implementation's
    view from MD.u's implementation, is walked in SA's declaration as well, h :=
    proj1_sig c, which the kernel checked in MD's implementation, where c is
    MD's c. A closure that took MD's objects as their terms give them, after a
    walk that cannot end, would not name MD.c. *)""",
    extra=SA + """
Module MD : SA.
""" + "".join(f"Module N{k}.\n" for k in range(1, 1025))
      + "".join(f"End N{k}.\n" for k in range(1024, 0, -1)) + """  Axiom ax : False.
  Definition c : {n : nat | n = 0 \\/ False} := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End MD.
""" + goal_proof("MD"),
    proof=FALSE_PROOF,
    reasons=[r'"name":"Top\.A\.thm","verdict":"fail","reason":"the axiom Top\.A\.MD\.ax is not '
             r'permitted","axioms":\["Top\.A\.MD\.ax","Top\.A\.MD\.c"', THM2_PASSES])

row("bad-unread-application",
    """(* An application of the answer's whose implementation the checker cannot
    read, while its head reading ends: R := WA F0 EA, where WA (H : FTC) (Y :
    E0A) := H Y, F0 (X : E0A) := Q1024, and Q1024 is the end of a chain of
    1024 aliases down to P0. FTC gives c and d the body 0, as P0 does, so R's
    type hides no body and drops nothing. thm is a correct proof that names
    Q1000.d, whose closure caches the seals of the chain from Q1000 down, so
    the head reading of R's seal ends. thm2 is a correct proof whose term
    names R.c. The reading of R's implementation nests more than 1024
    readings and fails, so R is sealed and unread: R.c is an axiom, and thm2
    fails naming it. A closure that took an implementation it cannot read as
    hiding nothing would read R.c's public body, 0, and pass thm2. *)""",
    extra="""
Module Type E0A.
End E0A.

Module EA : E0A.
End EA.

Module Type FTC (X : E0A).
  Definition c : nat := 0.
  Definition d : nat := 0.
End FTC.

Module P0.
  Definition c : nat := 0.
  Definition d : nat := 0.
End P0.

Module Q1 := P0.
""" + "".join(f"Module Q{k} := Q{k - 1}.\n" for k in range(2, 1025)) + """
Module F0 (X : E0A) := Q1024.

Module WA (H : FTC) (Y : E0A) := H Y.

Module R := WA F0 EA.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) Q1000.d).""",
    proof2="""  exact ((fun (_ : nat) (n : nat) => eq_refl n) R.c).""",
    reasons=[r'"name":"Top\.A\.thm","verdict":"pass"',
             r'"name":"Top\.A\.thm2","verdict":"fail","reason":"the axiom Top\.A\.R\.c is not permitted"'])

# A module whose reading fails stays unread for the run, with the chain cut
# to the reading bound of 1024.
UNREAD_ORDER = """
Module Type TX.
  Lemma c : {n : nat | n = 0 \\/ False}.
  Proof. exists 0. left. reflexivity. Qed.
End TX.

Module P0.
  Axiom ax : False.
  Definition d : nat := 0.
  Module Z.
    Definition c : {n : nat | n = 0 \\/ False} := exist _ 1 (or_intror ax).
  End Z.
End P0.

Module Q1 := P0.
""" + "".join(f"Module Q{k} := Q{k - 1}.\n" for k in range(2, 1024)) + """
Module Y := Q1023.

Module Type TS.
  Declare Module X : TX.
  Definition h : nat := proj1_sig X.c.
  Parameter u : h = 1.
End TS.

Module S : TS.
  Module X := Y.Z.
  Definition h : nat := proj1_sig X.c.
  Definition u : h = 1 := eq_refl.
End S.
""" + goal_proof("S.X").replace("S.X.u", "S.u")

row("bad-unread-order",
    """(* A module whose reading fails stays unread for the run. The answer's
    sealed S : TS implements X : TX as Y.Z, where Y is the end of a chain of
    1024 aliases down to P0, whose Z.c uses Axiom ax : False; TS gives h the
    body proj1_sig X.c and u : h = 1 no body, and S's u is eq_refl. Read alone,
    Y nests 1024 readings, within the bound; read inside S.X, it nests one more,
    past it, and so does the head reading of S.X's seal. goal_proof proves 0 = 1
    from S.X.c and S.u. The closure reaches S.u first and walks S, where the
    reading of S.X fails, so S.X stays unread: S.X.c is an axiom, and thm fails
    naming it, after Top.A.P0.ax: S.X's type, the type of the alias Y.Z, keeps
    P0.Z.c's own body, in which the alias chain renames ax to Y.ax, whose
    strengthened body is P0.ax; the walk of that type reaches it. A closure
    that took S.X.c from TX's
    opaque proof after the failure would not name S.X.c. thm2 names Q1000.d,
    which lies on that failed head reading: read alone, Q1000 nests 1001 head
    readings, within the bound, so thm2 passes. A closure that kept the seal of
    each module on a failed head reading as unread would make Q1000.d an axiom
    and fail thm2. *)""",
    extra=UNREAD_ORDER,
    proof=FALSE_PROOF,
    proof2="""  exact ((fun (_ : nat) (n : nat) => eq_refl n) Q1000.d).""",
    reasons=[r'"name":"Top\.A\.thm","verdict":"fail","reason":"the axiom Top\.A\.P0\.ax is not '
             r'permitted","axioms":\["Top\.A\.P0\.ax","Top\.A\.S\.X\.c"', THM2_PASSES])

row("bad-unread-cached-head",
    """(* A module that is sealed through its parent alone, whose reading fails
    while its head reading ends. S, X := Y.Z and the chain are
    bad-unread-order's, and the proofs trade places: thm is a correct proof that
    names Q1000.d, and thm2 proves 0 = 1 from S.X.c and S.u. thm's closure reads
    Q1000's seal, which caches the seals of Q999 down to P0. In thm2 the walk of
    S reads S.X past the bound and fails, as in bad-unread-order, but the head
    reading of S.X's seal stops at Q1000's cached seal and ends. S.X's own
    declaration is an alias, so S.X is sealed through S alone, and it is unread
    because its reading failed: S.X.c is an axiom, and thm2 fails naming it,
    after Top.A.P0.ax, which the walk of S.X's type reaches as in
    bad-unread-order. A closure that made a module unread only where its own
    declaration is sealed, or that read S.X again after the head reading had
    read Y alone, would take S.X.c from TX's opaque proof and not name it. *)""",
    extra=UNREAD_ORDER,
    proof="""  exact ((fun (_ : nat) => real_proof) Q1000.d).""",
    proof2=FALSE_PROOF,
    reasons=[r'"name":"Top\.A\.thm","verdict":"pass"',
             r'"name":"Top\.A\.thm2","verdict":"fail","reason":"the axiom Top\.A\.P0\.ax is not '
             r'permitted","axioms":\["Top\.A\.P0\.ax","Top\.A\.S\.X\.c"'])

UNREAD_ALIAS = """
Module P0.
  Definition d : nat := 0.
End P0.

Module Q1 := P0.
""" + "".join(f"Module Q{k} := Q{k - 1}.\n" for k in range(2, 1024)) + """
Module Y := Q1023.

Module M := Y.
"""

row("bad-unread-head-alias",
    """(* An alias of a head whose seal is unread is unread too. Y is the end
    of a chain of 1024 aliases down to P0. Read alone, Y nests 1024
    readings, within the bound, but its head reading nests 1025, past it,
    so Y's seal is unread: thm, a correct proof that names Y.d, fails
    naming it. M := Y is not sealed; its head reading meets Y's unread seal
    and fails, so M is taken as sealed and unread, and thm2, a correct
    proof that names M.d, fails naming it. Both fail closed. A closure
    whose head reading took Y's walks and went on would leave M unsealed
    and pass thm2, since M.d's canonical name P0.d lies under no unread
    seal. *)""",
    extra=UNREAD_ALIAS,
    proof="""  exact ((fun (_ : nat) => real_proof) Y.d).""",
    proof2="""  exact ((fun (_ : nat) (n : nat) => eq_refl n) M.d).""",
    reasons=[thm_fails(r"Top\.A\.Y\.d"),
             r'"name":"Top\.A\.thm2","verdict":"fail","reason":"the axiom Top\.A\.M\.d is not permitted"'])

UNREAD_PARENT = """
Module Type TP.
  Parameter c : nat.
End TP.

Module P0.
  Definition d : nat := 0.
  Module x : TP.
    Definition c : nat := 0.
  End x.
End P0.

Module Q1 := P0.
""" + "".join(f"Module Q{k} := Q{k - 1}.\n" for k in range(2, 1024)) + """
Module Y := Q1023.

Module S := Y.
"""

row("bad-unread-parent-memo",
    """(* A module whose parent's reading failed stays unread. P0 holds d and
    a sealed x : TP whose c is 0; Q1 to Q1023 and Y alias P0, and S := Y.
    thm, a correct proof that names Q500.d, caches the seals of Q500's
    chain. In thm2, a correct proof that names S.x.c, the head reading of
    S's seal stops at Q500's cached seal, but S's reading passes the bound
    and fails, so S's fields are kept as failed, and the environment gives
    S.x, sealed by its type, as an alias of P0.x. The reading of S.x then
    meets the failed reading of S and fails too: S.x is unread, S.x.c is an
    axiom, and thm2 fails closed naming it. A closure that took S.x from
    the environment where it met the failed reading of S would read P0.x
    and pass thm2. *)""",
    extra=UNREAD_PARENT,
    proof="""  exact ((fun (_ : nat) => real_proof) Q500.d).""",
    proof2="""  exact ((fun (_ : nat) (n : nat) => eq_refl n) S.x.c).""",
    reasons=[r'"name":"Top\.A\.thm","verdict":"pass"',
             r'"name":"Top\.A\.thm2","verdict":"fail","reason":"the axiom Top\.A\.S\.x\.c is not permitted"'])

REEXPORT = """
Definition ReT0 : Type := {n : nat | n = 0 \\/ False}.

Module Type ReT2.
  Definition t : Type := ReT0.
  Parameter c : t.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End ReT2.

Module Type ReFSA (Y : ReT2).
  Definition t : Type := ReT0.
  Lemma c : t.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 1.
End ReFSA.

Module ReA.
  Definition t : Type := ReT0.
  Axiom ax : False.
  Definition c : t := exist _ 1 (or_intror ax).
  Definition h : nat := 1.
  Definition u : h = 1 := eq_refl.
End ReA.
"""

row("bad-library-reexport",
    """(* bad-signature-check's route through a library's functor that
    re-exports its parameter: R := ReW Img.Lib.LRe ReA, where ReW (H :
    ReFSA) (Y : ReT2) := H Y and LRe (X : TRE) holds Include X. ReFSA gives
    c an opaque body, h the body proj1_sig c and u : h = 1 no body; ReA's c
    uses Axiom ax : False. The kernel checked ReA against ReT2, whose h is
    proj1_sig c, which unfolds ReA.c. goal_proof proves 0 = 1 from R.c and
    R.u. R's type, ReFSA's, hides the bodies that its implementation, ReA's
    fields, gives, so R is sealed, the closure walks R's implementation,
    reaches ReA.c and names Top.A.ReA.ax, and thm fails. A closure that
    looked only at where R's head ends, in the library's LRe, would walk
    nothing: R.u's implementation is ReA.u, eq_refl, and thm would pass. *)""",
    extra=REEXPORT + """
Module ReW (H : ReFSA) (Y : ReT2) := H Y.

Module R := ReW Img.Lib.LRe ReA.
""" + goal_proof("R"),
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.ReA\.ax"), THM2_PASSES])

row("bad-reexport-include",
    """(* bad-library-reexport's route inside an Include: ReW2 (H : ReFSA) (Y :
    ReT2) holds N := H Y, and ReM holds Include ReW2 Img.Lib.LRe ReA, so
    ReM.N is LRe applied to ReA, with no functor parameter left on the way.
    goal_proof proves 0 = 1 from ReM.N.c and ReM.N.u. ReM.N's type, ReFSA's,
    hides the bodies that its implementation gives, so ReM.N is sealed, the
    closure walks it, names Top.A.ReA.ax, and thm fails. *)""",
    extra=REEXPORT + """
Module ReW2 (H : ReFSA) (Y : ReT2).
  Module N := H Y.
End ReW2.

Module ReM.
  Include ReW2 Img.Lib.LRe ReA.
End ReM.
""" + goal_proof("ReM.N"),
    proof=FALSE_PROOF,
    reasons=[thm_fails(r"Top\.A\.ReA\.ax"), THM2_PASSES])

row("bad-library-return",
    """(* A functor of the answer that returns an unsealed module of the shared
    library: F0 (X : EMPTYL) := Img.Lib.LU, and R := WU F0 Img.Lib.EL, where
    WU (H : FSU) (Y : EMPTYL) := H Y. FSU gives c an opaque body, h the body
    proj1_sig c and u : h = true no body; LU's c rests on Img.Logic.classic.
    The kernel checked F0 against FSU, whose h is proj1_sig c, which unfolds
    LU.c. thm is a correct proof whose term names R.u, whose implementation
    is LU.u, eq_refl. R's type, FSU's, hides the bodies that its
    implementation gives, so R is sealed, the closure walks R, reaches LU.c
    and names Img.Logic.classic, which the config does not permit, and thm
    fails. *)""",
    extra="""
Module Type FSU (Y : Img.Lib.EMPTYL).
  Lemma c : {b : bool | b = true}.
  Proof. exists true. reflexivity. Qed.
  Definition h : bool := proj1_sig c.
  Parameter u : h = true.
End FSU.

Module F0 (X : Img.Lib.EMPTYL) := Img.Lib.LU.

Module WU (H : FSU) (Y : Img.Lib.EMPTYL) := H Y.

Module R := WU F0 Img.Lib.EL.
""",
    proof="""  exact ((fun (_ : R.h = true) => real_proof) R.u).""",
    reasons=[thm_fails(r"Img\.Logic\.classic"), THM2_PASSES])

IS2 = """
Primitive myadd := #int63_add.

Inductive Is2 : int -> Type := is2 : Is2 2%uint63.
"""

row("bad-type-primitive",
    """(* An answer's primitive that only a seal's type names: SI2 gives u the
    type Is2 (myadd 1 1), where myadd is the answer's Primitive of #int63_add,
    and the sealed MI2 gives u the type Is2 2 and the body is2. The kernel's
    check of MI2 against SI2 computes myadd 1 1. thm is a correct proof whose
    term matches on MI2.u and keeps no index, so thm's term does not name myadd.
    The closure walks the declaration of MI2.u in SI2 beside its
    implementation's, names Top.A.myadd, which the config does not permit, and
    thm fails. A closure that walked only the implementation's declaration would
    name only int, which the config permits, and pass thm. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type SI2.
  Parameter u : Is2 (myadd 1%uint63 1%uint63).
End SI2.

Module MI2 : SI2.
  Definition u : Is2 2%uint63 := is2.
End MI2.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) (match MI2.u with is2 => 0 end)).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-type-primitive-param",
    """(* bad-type-primitive through a functor parameter's type: RU := WU G0 EU,
    where WU (H : FTU) (Y : EU0) := H Y. FTU gives u the type Is2 (myadd 1
    1) and no body; G0's body gives u the type Is2 2 and the body is2. thm
    matches on RU.u and keeps no index. The closure walks the declaration of
    RU.u in RU's type beside its implementation's, names Top.A.myadd, and
    thm fails. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type EU0.
End EU0.

Module EU : EU0.
End EU.

Module Type FTU (X : EU0).
  Parameter u : Is2 (myadd 1%uint63 1%uint63).
End FTU.

Module G0 (X : EU0).
  Definition u : Is2 2%uint63 := is2.
End G0.

Module WU (H : FTU) (Y : EU0) := H Y.

Module RU := WU G0 EU.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) (match RU.u with is2 => 0 end)).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-type-primitive-sub",
    """(* bad-type-primitive inside a sealed implementation: MV : SV holds Sub :
    TSub, where TSub gives u the type Is2 (myadd 1 1) and Sub gives it Is2 2 and
    the body is2, and MV.v matches on Sub.u. SV declares only v, so Sub.u is
    reached only in the implementation view. thm names MV.v. The closure walks
    the declaration of Sub.u in TSub beside Sub's, names Top.A.myadd, and thm
    fails. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type TSub.
  Parameter u : Is2 (myadd 1%uint63 1%uint63).
End TSub.

Module Type SV.
  Parameter v : nat.
End SV.

Module MV : SV.
  Module Sub : TSub.
    Definition u : Is2 2%uint63 := is2.
  End Sub.
  Definition v : nat := match Sub.u with is2 => 0 end.
End MV.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) MV.v).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-type-inductive-sub",
    """(* bad-type-primitive-sub with an inductive: MVI : SVI holds Sub : TSubI,
    where TSubI gives the constructor mkw of w the argument type Is2 (myadd 1 1)
    and Sub gives it Is2 2, and MVI.v builds Sub.mkw is2. SVI declares only v,
    so Sub.w is reached only in the implementation view. thm names MVI.v. The
    closure walks the declaration of Sub.w in TSubI beside Sub's, names
    Top.A.myadd, and thm fails. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type TSubI.
  Inductive w : Type := mkw : Is2 (myadd 1%uint63 1%uint63) -> w.
End TSubI.

Module Type SVI.
  Parameter v : nat.
End SVI.

Module MVI : SVI.
  Module Sub : TSubI.
    Inductive w : Type := mkw : Is2 2%uint63 -> w.
  End Sub.
  Definition v : nat := match Sub.mkw is2 with Sub.mkw _ => 0 end.
End MVI.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) MVI.v).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-type-flag",
    """(* A relaxed typing flag that only a seal's type carries: SGF gives h the
    body of an unguarded fixpoint applied to 0, made with the guard check off,
    and u the type IsZ h; the sealed MGF gives h the body 0 and u the body isz.
    The kernel's check of MGF.h against SGF.h computes that fixpoint. thm
    matches on MGF.u and keeps no index, so thm's term does not name h. The
    closure walks the declaration of MGF.u in SGF beside its implementation's,
    reaches SGF's h, records unsafe-fixpoint on Top.A.MGF.h, which no config
    tolerates, and thm fails. A closure that walked only the implementation's
    declaration would reach MGF's h, whose flags are the default, and pass thm.
    *)""",
    extra="""
Inductive IsZ : nat -> Type := isz : IsZ 0.

Module Type SGF.
  #[bypass_check(guard)]
  Definition h : nat :=
    (fix z (n : nat) {struct n} : nat :=
       match n with 0 => 0 | S m => z (S m) end) 0.
  Parameter u : IsZ h.
End SGF.

Module MGF : SGF.
  Definition h : nat := 0.
  Definition u : IsZ h := isz.
End MGF.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) (match MGF.u with isz => 0 end)).""",
    reasons=[r'"name":"Top\.A\.thm","verdict":"fail","reason":"the relaxed typing flag unsafe-fixpoint '
             r'on Top\.A\.MGF\.h is not tolerated"', THM2_PASSES])

row("bad-type-flag-impl",
    """(* A relaxed typing flag of a seal's type, on a declaration the closure
    does not select: SGF2 gives u the type IsZ (an unguarded fixpoint applied to
    0), declared with the guard check off, and the sealed MGF2 gives u the type
    IsZ 0 and the body isz. The kernel's check of MGF2 against SGF2 computes
    that fixpoint. thm matches on MGF2.u and keeps no index; MGF2.u has no
    public body, so the closure selects its implementation's declaration, whose
    flags are the default. The closure walks SGF2's declaration of u too,
    records unsafe-fixpoint on Top.A.MGF2.u, which no config tolerates, and thm
    fails. A closure that walked SGF2's declaration without its flags would pass
    thm. *)""",
    extra="""
Inductive IsZ : nat -> Type := isz : IsZ 0.

Unset Guard Checking.

Module Type SGF2.
  Parameter u : IsZ ((fix z (n : nat) {struct n} : nat :=
                        match n with 0 => 0 | S m => z (S m) end) 0).
End SGF2.

Set Guard Checking.

Module MGF2 : SGF2.
  Definition u : IsZ 0 := isz.
End MGF2.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) (match MGF2.u with isz => 0 end)).""",
    reasons=[r'"name":"Top\.A\.thm","verdict":"fail","reason":"the relaxed typing flag unsafe-fixpoint '
             r'on Top\.A\.MGF2\.u is not tolerated"', THM2_PASSES])

row("bad-type-inductive-flag",
    """(* A relaxed typing flag of an inductive in a seal's type: MVP : SVP
    holds Sub : TSubP, where TSubP declares w with positivity unchecked and Sub
    declares the same w with it checked, and MVP.v matches on Sub.mkw. SVP
    declares only v, so Sub.w is reached in the implementation view, where the
    closure selects Sub's declaration. It walks TSubP's declaration of w too,
    records assumed-positive on Top.A.MVP.Sub.w, which no config tolerates, and
    thm fails. A closure that walked TSubP's declaration without its flags would
    pass thm. *)""",
    extra="""
Module Type TSubP.
  #[bypass_check(positivity)]
  Inductive w : Type := mkw : w.
End TSubP.

Module Type SVP.
  Parameter v : nat.
End SVP.

Module MVP : SVP.
  Module Sub : TSubP.
    Inductive w : Type := mkw : w.
  End Sub.
  Definition v : nat := match Sub.mkw with Sub.mkw => 0 end.
End MVP.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) MVP.v).""",
    reasons=[r'"name":"Top\.A\.thm","verdict":"fail","reason":"the relaxed typing flag assumed-positive '
             r'on Top\.A\.MVP\.Sub\.w is not tolerated"', THM2_PASSES])

row("bad-type-declared-sub",
    """(* An answer's primitive that only a declared module of a seal's type
    names: SVN declares Sub : TSN, where TSN gives u the type Is2 (myadd 1 1),
    and v; the sealed MVN implements Sub as an unsealed structure whose u has
    the type Is2 2 and the body is2, and v as a match on Sub.u that keeps no
    index. Sub has only its own type, so the declaration of MVN.Sub.u in a type
    is SVN's, found through its declared module Sub. thm names MVN.v. The
    closure walks that declaration beside Sub's, names Top.A.myadd, and thm
    fails. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type TSN.
  Parameter u : Is2 (myadd 1%uint63 1%uint63).
End TSN.

Module Type SVN.
  Declare Module Sub : TSN.
  Parameter v : nat.
End SVN.

Module MVN : SVN.
  Module Sub.
    Definition u : Is2 2%uint63 := is2.
  End Sub.
  Definition v : nat := match Sub.u with is2 => 0 end.
End MVN.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) MVN.v).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-type-body-sub",
    """(* An answer's primitive in the body that a seal's type gives: MVB : SVB
    holds Sub : TSB, where TSB gives h the body myadd 1 1 and Sub gives it 2,
    and MVB.v names Sub.h. SVB declares only v, so Sub.h is reached in the
    implementation view, where the closure selects Sub's declaration. The
    kernel's check of Sub against TSB computes myadd 1 1. thm names MVB.v. The
    closure walks TSB's declaration of h too, its body included, names
    Top.A.myadd, and thm fails. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type TSB.
  Definition h : int := myadd 1%uint63 1%uint63.
End TSB.

Module Type SVB.
  Parameter v : nat.
End SVB.

Module MVB : SVB.
  Module Sub : TSB.
    Definition h : int := 2%uint63.
  End Sub.
  Definition v : nat := (fun (_ : int) => 0) Sub.h.
End MVB.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) MVB.v).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-impl-body-primitive",
    """(* An answer's primitive that only an implementation's body names, where
    the functor parameter's type gives the constant a body: RI := WI F1I EI,
    where WI (H : FTI) (Y : EI0) := H Y. FTI gives h the body 2; F1I gives h the
    body myadd 1 1, where myadd is the answer's Primitive of #int63_add. The
    kernel's check of F1I against FTI computes myadd 1 1. RI's type gives h a
    body and hides nothing, so RI is not sealed. thm's term names RI.h. The
    closure selects RI.h's public declaration and also walks its implementation
    declaration in the implementation view, names Top.A.myadd, which the config
    does not permit, and thm fails. A closure that walked only the public
    declaration would name only int, which the config permits, and pass thm. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type EI0.
End EI0.

Module EI : EI0.
End EI.

Module Type FTI (X : EI0).
  Definition h : int := 2%uint63.
End FTI.

Module F1I (X : EI0).
  Definition h : int := myadd 1%uint63 1%uint63.
End F1I.

Module WI (H : FTI) (Y : EI0) := H Y.

Module RI := WI F1I EI.
""",
    proof="""  exact ((fun (_ : int) => real_proof) RI.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-impl-include-of-app",
    """(* An Include copy of an application whose functor parameter's type
    gives the constant a body: RI := WI F1I EI, and R4 includes RI. FTI gives
    h the body 2; F1I gives h the body myadd 1 1, where myadd is the answer's
    Primitive of #int63_add. R4's h keeps the canonical name RI.h, whose
    implementation declaration is F1I's h, which the kernel checked against
    FTI. thm names R4.h. The closure walks the canonical name's declarations
    as well as the user name's: its implementation declaration, F1I's h, and
    its declaration at each step of its reading, where RI's reading passes
    through F1I. It names Top.A.myadd, which the config does not permit, and
    thm fails. A closure that read only the user name's declarations, and
    neither the canonical name's implementation declaration nor its reading
    steps, would find none under R4, name only int, and pass thm. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type EI0.
End EI0.

Module EI : EI0.
End EI.

Module Type FTI (X : EI0).
  Definition h : int := 2%uint63.
End FTI.

Module F1I (X : EI0).
  Definition h : int := myadd 1%uint63 1%uint63.
End F1I.

Module WI (H : FTI) (Y : EI0) := H Y.

Module RI := WI F1I EI.

Module R4.
  Include RI.
End R4.
""",
    proof="""  exact ((fun (_ : int) => real_proof) R4.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-impl-include-of-app-false",
    """(* bad-impl-include-of-app's Include copy with an axiom of False:
    RB := WB F1B EI, and R5 includes RB. FTB gives h the body 0; F1B gives h
    the body (fun _ : False => 0) bot, where bot : False is the answer's
    axiom. R5's h keeps the canonical name RB.h, whose implementation
    declaration is F1B's h. thm names R5.h. The closure walks the canonical
    name's implementation declaration and its declaration at each step of its
    reading, where RB's reading passes through F1B, names Top.A.bot, which
    the config does not permit, and thm fails. A closure that read only the
    user name's declarations, and neither the canonical name's implementation
    declaration nor its reading steps, would find none under R5, name
    nothing, and pass thm. *)""",
    extra="""
Axiom bot : False.

Module Type EI0.
End EI0.

Module EI : EI0.
End EI.

Module Type FTB (X : EI0).
  Definition h : nat := 0.
End FTB.

Module F1B (X : EI0).
  Definition h : nat := (fun _ : False => 0) bot.
End F1B.

Module WB (H : FTB) (Y : EI0) := H Y.

Module RB := WB F1B EI.

Module R5.
  Include RB.
End R5.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) R5.h).""",
    reasons=[thm_fails(r"Top\.A\.bot"), THM2_PASSES])

row("bad-impl-copy-def",
    """(* A control for bad-impl-include-of-app, where R4.h is a definition
    that names RI.h rather than an Include copy of it: RI := WI F1I EI, and R4
    defines h as RI.h. FTI gives h the body 2; F1I gives h the body myadd 1 1,
    where myadd is the answer's Primitive of #int63_add. thm names R4.h. The
    closure walks R4.h's body, reaches RI.h, whose user name's implementation
    declaration is F1I's h, names Top.A.myadd, which the config does not
    permit, and thm fails. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type EI0.
End EI0.

Module EI : EI0.
End EI.

Module Type FTI (X : EI0).
  Definition h : int := 2%uint63.
End FTI.

Module F1I (X : EI0).
  Definition h : int := myadd 1%uint63 1%uint63.
End F1I.

Module WI (H : FTI) (Y : EI0) := H Y.

Module RI := WI F1I EI.

Module R4.
  Definition h : int := RI.h.
End R4.
""",
    proof="""  exact ((fun (_ : int) => real_proof) R4.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-hides-include-of-app",
    """(* A control for bad-impl-include-of-app-false, where FTB leaves h
    without a body, so RB is sealed: RB := WB F1B EI, and R5 includes RB. F1B
    gives h the body (fun _ : False => 0) bot, where bot : False is the
    answer's axiom, and RB's type hides that body. thm names R5.h. R5's h has
    the canonical name and strengthened body RB.h, which lies in the sealed
    RB, so the closure walks RB's whole implementation, names Top.A.bot,
    which the config does not permit, and thm fails. *)""",
    extra="""
Axiom bot : False.

Module Type EI0.
End EI0.

Module EI : EI0.
End EI.

Module Type FTB (X : EI0).
  Parameter h : nat.
End FTB.

Module F1B (X : EI0).
  Definition h : nat := (fun _ : False => 0) bot.
End F1B.

Module WB (H : FTB) (Y : EI0) := H Y.

Module RB := WB F1B EI.

Module R5.
  Include RB.
End R5.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) R5.h).""",
    reasons=[thm_fails(r"Top\.A\.bot"), THM2_PASSES])

EI0_MOD = """
Module Type EI0.
End EI0.

Module EI : EI0.
End EI.
"""

RB_BOT = """
Axiom bot : False.
""" + EI0_MOD + """
Module Type FTB (X : EI0).
  Definition h : nat := 0.
End FTB.

Module F1B (X : EI0).
  Definition h : nat := (fun _ : False => 0) bot.
End F1B.

Module WB (H : FTB) (Y : EI0) := H Y.

Module RB := WB F1B EI.
"""

SEALED_MB = """
Module Type SB.
  Definition h : nat := 0.
End SB.

Module MB : SB.
  Axiom bot : False.
  Definition h : nat := 0.
End MB.
"""


def functor_include(target):
    return f"""
Module Type FT2 (X : EI0).
  Definition h : nat := 0.
End FT2.

Module F2 (X : EI0).
  Include {target}.
End F2.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R2 := W2 F2 EI.
"""


row("bad-impl-include-sealed",
    """(* bad-impl-include-of-app-false's Include copy in a sealed module,
    reached only through the seal walk: R5 : S5 includes RB and defines k := 0,
    where RB := WB F1B EI. FTB and S5 give h the body 0; F1B gives h the body
    (fun _ : False => 0) bot, where bot : False is the answer's axiom. thm
    names R5.k alone, so the closure reaches R5.h only when walking the sealed
    R5's implementation, in the implementation view, where R5's own declaration
    of h is the copy with the body 0 and the canonical name RB.h. The closure
    walks the implementation declaration of the canonical name RB.h whichever
    declaration it selects, reaches F1B's h, names Top.A.bot, which the config
    does not permit, and thm fails. A closure that neither checked the
    canonical name's implementation declaration in the implementation view nor
    walked its reading steps would read only declarations of h with the body
    0, R5's copy and S5's, name nothing, and pass thm. *)""",
    extra=RB_BOT + """
Module Type S5.
  Definition h : nat := 0.
  Definition k : nat := 0.
End S5.

Module R5 : S5.
  Include RB.
  Definition k : nat := 0.
End R5.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) R5.k).""",
    reasons=[thm_fails(r"Top\.A\.bot"), THM2_PASSES])

row("bad-functor-include-sealed",
    """(* An Include of a sealed module in the body of a functor applied
    through a functor parameter: MB : SB declares Axiom bot : False, F2
    includes MB, and R2 := W2 F2 EI, where W2 (H : FT2) (Y : EI0) := H Y. SB,
    MB and FT2 give h the body 0. thm names R2.h. R2 is not sealed, and the
    environment gives R2.h the canonical name R2.h, while R2's implementation
    resolver maps R2.h to MB.h. The closure follows that target, reaches the
    sealed MB, walks its whole implementation, names Top.A.MB.bot, which the
    config does not permit, and thm fails. *)""",
    extra=SEALED_MB + EI0_MOD + functor_include("MB"),
    proof="""  exact ((fun (_ : nat) => real_proof) R2.h).""",
    reasons=[thm_fails(r"Top\.A\.MB\.bot"), THM2_PASSES])

row("bad-functor-include-app",
    """(* bad-functor-include-sealed's functor with an Include of an unsealed
    application: RB := WB F1B EI, F2 includes RB, and R2 := W2 F2 EI. FTB and
    FT2 give h the body 0; F1B gives h the body (fun _ : False => 0) bot,
    where bot : False is the answer's axiom. thm names R2.h. R2 is not
    sealed, and the environment gives R2.h the canonical name R2.h, while
    R2's implementation resolver maps R2.h to RB.h. The closure follows that
    target, walks the implementation declaration of RB.h, F1B's h, names
    Top.A.bot, which the config does not permit, and thm fails. *)""",
    extra=RB_BOT + functor_include("RB"),
    proof="""  exact ((fun (_ : nat) => real_proof) R2.h).""",
    reasons=[thm_fails(r"Top\.A\.bot"), THM2_PASSES])

row("bad-include-seen-collision",
    """(* One user name reached with two canonical names: MB : SB declares
    Axiom bot : False, R4 : S4 includes MB, and M_use : S_use defines v as
    R4.h. SB, MB and S4 give h the body 0. thm names M_use.v, which S_use
    leaves without a body, so the closure walks M_use's implementation, which
    names R4.h in the implementation view with the canonical name R4.h, from
    S4. R4 is sealed, and walking its implementation reaches R4.h again, with
    the canonical name MB.h. The closure keys its seen sets and node caches on
    both names, so the second R4.h does not collide with the first: the
    closure reaches the sealed MB, walks its whole implementation, names
    Top.A.MB.bot, which the config does not permit, and thm fails. *)""",
    extra=SEALED_MB + """
Module Type S4.
  Definition h : nat := 0.
End S4.

Module R4 : S4.
  Include MB.
End R4.

Module Type S_use.
  Parameter v : nat.
End S_use.

Module M_use : S_use.
  Definition v : nat := R4.h.
End M_use.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) M_use.v).""",
    reasons=[thm_fails(r"Top\.A\.MB\.bot"), THM2_PASSES])

row("bad-impl-inductive-primitive",
    """(* An answer's primitive that only an implementation's inductive
    declaration names, where the functor parameter's type keeps the inductive:
    RII := WII FII EII, where WII (H : FTII) (Y : EII0) := H Y. FTII gives the
    constructor mkw of w the argument type Is2 2; FII gives it Is2 (myadd 1 1).
    The kernel's check of FII against FTII computes myadd 1 1. RII's type keeps
    w with default flags and hides nothing, so RII is not sealed. thm's term
    matches on RII.mkw is2 and keeps the match with exact. The closure selects
    RII.w's public declaration and also walks its implementation declaration in
    the implementation view, names Top.A.myadd, which the config does not
    permit, and thm fails. A closure that walked only the public declaration
    would name only int, which the config permits, and pass thm. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type EII0.
End EII0.

Module EII : EII0.
End EII.

Module Type FTII (X : EII0).
  Inductive w : Type := mkw : Is2 2%uint63 -> w.
End FTII.

Module FII (X : EII0).
  Inductive w : Type := mkw : Is2 (myadd 1%uint63 1%uint63) -> w.
End FII.

Module WII (H : FTII) (Y : EII0) := H Y.

Module RII := WII FII EII.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) (match RII.mkw is2 with RII.mkw _ => 0 end)).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-impl-inductive-arity",
    """(* An answer's primitive that only an implementation's inductive arity
    names, where the functor parameter's type keeps the inductive: RIA := WIA
    FIA EIA, where WIA (H : FTIA) (Y : EIA0) := H Y. FTIA declares w : Set;
    FIA declares w with arity (fun _ : Is2 (myadd 1 1) => Set) is2, whose
    reduced mind_arity_ctxt is empty while its unreduced mind_user_arity
    computes myadd 1 1. RIA's type keeps w with default flags and hides
    nothing, so RIA is not sealed. thm matches on RIA.mkw and keeps the match
    with exact. The closure selects RIA.w's public declaration and also walks
    its implementation declaration, including mind_user_arity, names
    Top.A.myadd, which the config does not permit, and thm fails. A closure
    that walked only mind_arity_ctxt would name nothing and pass thm. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type EIA0.
End EIA0.

Module EIA : EIA0.
End EIA.

Module Type FTIA (X : EIA0).
  Inductive w : Set := mkw : w.
End FTIA.

Module FIA (X : EIA0).
  Inductive w : (fun _ : Is2 (myadd 1%uint63 1%uint63) => Set) is2 := mkw : w.
End FIA.

Module WIA (H : FTIA) (Y : EIA0) := H Y.

Module RIA := WIA FIA EIA.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) (match RIA.mkw with RIA.mkw => 0 end)).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-type-inductive-arity",
    """(* An answer's primitive that only a seal's inductive arity names: MVA :
    SVA holds Sub : TSubA, where TSubA declares w with arity
    (fun _ : Is2 (myadd 1 1) => Set) is2 and Sub declares w : Set, and MVA.v
    matches on Sub.mkw. SVA declares only v, so Sub.w is reached only in the
    implementation view. thm names MVA.v. The closure walks Sub.w's
    declaration in TSubA, including mind_user_arity, names Top.A.myadd, and
    thm fails. A closure that walked only mind_arity_ctxt would name nothing
    and pass thm. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type TSubA.
  Inductive w : (fun _ : Is2 (myadd 1%uint63 1%uint63) => Set) is2 := mkw : w.
End TSubA.

Module Type SVA.
  Parameter v : nat.
End SVA.

Module MVA : SVA.
  Module Sub : TSubA.
    Inductive w : Set := mkw : w.
  End Sub.
  Definition v : nat := match Sub.mkw with Sub.mkw => 0 end.
End MVA.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) MVA.v).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-sealed-inductive-arity",
    """(* An answer's primitive that only a sealed implementation's inductive
    arity names: MVA2 : SVA2 declares w with arity
    (fun _ : Is2 (myadd 1 1) => Set) is2 and v := 0, and thm names MVA2.v.
    The closure walks MVA2's implementation, including w's mind_user_arity,
    names Top.A.myadd, and thm fails. A closure that walked only
    mind_arity_ctxt would name nothing and pass thm. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Module Type SVA2.
  Parameter v : nat.
End SVA2.

Module MVA2 : SVA2.
  Inductive w : (fun _ : Is2 (myadd 1%uint63 1%uint63) => Set) is2 := mkw : w.
  Definition v : nat := 0.
End MVA2.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) MVA2.v).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-top-inductive-arity",
    """(* An answer's primitive that only a top-level inductive's unreduced arity
    names: w has arity (fun _ : Is2 (myadd 1 1) => Set) is2, whose reduced
    mind_arity_ctxt is empty while its unreduced mind_user_arity computes myadd
    1 1. thm matches on mkw and keeps the match with exact. The closure walks
    w's mind_user_arity, names Top.A.myadd, and thm fails. A closure that
    walked only mind_arity_ctxt, as Print Assumptions does, would name nothing
    and pass thm. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + """
Inductive w : (fun _ : Is2 (myadd 1%uint63 1%uint63) => Set) is2 := mkw : w.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) (match mkw with mkw => 0 end)).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-alg-functor-impl-check",
    """(* The implementation side of the check of a functor's argument, where
    the argument is a functor whose body is an application: M := WI F1 EI,
    where WI (H : FTI) (Y : EI0) := H Y, FTI gives h the body myadd 1 1 and F1
    gives h the body 2, so M.h's public declaration has the body myadd 1 1.
    F2 (X : EI0) := M, and R := W2 F2 EI, where W2 (H : FT2) (Y : EI0) := H Y
    and FT2 gives h the body 2. The kernel's check of F2 against FT2 converts
    M.h's body myadd 1 1 with 2. thm's term names R.h. The closure walks the
    declaration that the check compared, M.h's public one, names Top.A.myadd,
    which the config does not permit, and thm fails. A closure that walked
    only FT2's h and the h that R's reading gives, F1's h := 2, would name
    only int, which the config permits, and pass thm. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra=IS2 + EI0_MOD + """
Module Type FTI (X : EI0).
  Definition h : int := myadd 1%uint63 1%uint63.
End FTI.

Module F1 (X : EI0).
  Definition h : int := 2%uint63.
End F1.

Module WI (H : FTI) (Y : EI0) := H Y.

Module M := WI F1 EI.

Module Type FT2 (X : EI0).
  Definition h : int := 2%uint63.
End FT2.

Module F2 (X : EI0) := M.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R := W2 F2 EI.
""",
    proof="""  exact ((fun (_ : int) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-alg-functor-impl-check-false",
    """(* bad-alg-functor-impl-check with an axiom of False: M := WB F1B EI,
    where WB (H : FTB) (Y : EI0) := H Y, FTB gives h the body (fun _ : False
    => 0) bot, where bot : False is the answer's axiom, and F1B gives h the
    body 0, so M.h's public declaration has the body (fun _ : False => 0) bot.
    F2 (X : EI0) := M, and R := W2 F2 EI, where FT2 gives h the body 0. The
    kernel's check of F2 against FT2 converts M.h's body with 0. thm's term
    names R.h. The closure walks M.h's public declaration, names Top.A.bot,
    which the config does not permit, and thm fails. A closure that walked
    only FT2's h and F1B's h would name nothing and pass thm. *)""",
    extra="""
Axiom bot : False.
""" + EI0_MOD + """
Module Type FTB (X : EI0).
  Definition h : nat := (fun _ : False => 0) bot.
End FTB.

Module F1B (X : EI0).
  Definition h : nat := 0.
End F1B.

Module WB (H : FTB) (Y : EI0) := H Y.

Module M := WB F1B EI.

Module Type FT2 (X : EI0).
  Definition h : nat := 0.
End FT2.

Module F2 (X : EI0) := M.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R := W2 F2 EI.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.bot"), THM2_PASSES])

PRIM_REQ = "From Corelib Require Import PrimInt63.\n"

STEP_BOT = """
Axiom bot : False.
""" + EI0_MOD

STEP_WRAP_INT = """
Module Type FT2 (X : EI0).
  Definition h : int := 2%uint63.
End FT2.

Module W2 (H : FT2) (Y : EI0) := H Y.
"""

STEP_S1_M = IS2 + EI0_MOD + """
Module Type FTI (X : EI0).
  Definition h : int := myadd 1%uint63 1%uint63.
End FTI.

Module F1 (X : EI0).
  Definition h : int := 2%uint63.
End F1.

Module WI (H : FTI) (Y : EI0) := H Y.

Module M := WI F1 EI.
""" + STEP_WRAP_INT


def step_functor_type(ty, bad, good):
    return f"""
Module Type FT2 (X : EI0).
  Definition h : {ty} := {bad}.
End FT2.

Module F1 (X : EI0).
  Definition h : {ty} := {good}.
End F1.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module Type TR.
  Definition h : {ty} := {good}.
End TR.

Module R : TR := W2 F1 EI.
"""


def step_parent_reading(ty, bad, good):
    return f"""
Module Type TQI.
  Definition h : {ty} := {bad}.
End TQI.

Module Type TQ2.
  Definition h : {ty} := {good}.
End TQ2.

Module Type FTI6 (X : EI0).
  Declare Module Q (Z : EI0) : TQI.
End FTI6.

Module G7 (X : EI0).
  Module Q (Z : EI0).
    Definition h : {ty} := {good}.
  End Q.
End G7.

Module WI6 (H : FTI6) (Y : EI0) := H Y.

Module M6 := WI6 G7 EI.

Module Type FT6 (X : EI0).
  Declare Module Q (Z : EI0) : TQ2.
End FT6.

Module G6 (X : EI0) := M6.

Module W6 (H : FT6) (Y : EI0) := H Y.

Module PP := W6 G6 EI.

Module Type FT2 (X : EI0).
  Definition h : {ty} := {good}.
End FT2.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R := W2 PP.Q EI.
"""


def step_param_type(ty, bad, good):
    return f"""
Module Type FT2 (X : EI0).
  Definition h : {ty} := {bad}.
End FT2.

Module Type TW.
  Definition h : {ty} := {good}.
End TW.

Module W (H : FT2) (Y : EI0) : TW := H Y.

Module F1 (X : EI0).
  Definition h : {ty} := {good}.
End F1.

Module R := W F1 EI.
"""


row("bad-step-sub",
    """(* A declaration inside a submodule at a step of its parent's reading:
    FTI declares Sub : TSubI with h := myadd 1 1, F1 defines Sub with h := 2,
    M := WI F1 EI, FT2 declares Sub : TSub2 with h := 2, F2 (X : EI0) := M,
    and R := W2 F2 EI. R.Sub itself has no steps, so reaching M.Sub.h needs
    R's reading steps descended by Sub. thm's term names R.Sub.h. The closure
    walks M.Sub.h at R's step M, names Top.A.myadd, which the config does not
    permit, and thm fails. A closure that walked only where the reading ends
    (FT2's TSub2 and F1.Sub's h := 2) would name only int, which the config
    permits, and pass thm. *)""",
    require=PRIM_REQ,
    extra=IS2 + EI0_MOD + """
Module Type TSubI.
  Definition h : int := myadd 1%uint63 1%uint63.
End TSubI.

Module Type TSub2.
  Definition h : int := 2%uint63.
End TSub2.

Module Type FTI (X : EI0).
  Declare Module Sub : TSubI.
End FTI.

Module F1 (X : EI0).
  Module Sub.
    Definition h : int := 2%uint63.
  End Sub.
End F1.

Module WI (H : FTI) (Y : EI0) := H Y.

Module M := WI F1 EI.

Module Type FT2 (X : EI0).
  Declare Module Sub : TSub2.
End FT2.

Module F2 (X : EI0) := M.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R := W2 F2 EI.
""",
    proof="""  exact ((fun (_ : int) => real_proof) R.Sub.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-step-env-type",
    """(* The type that a sealed parent gives a step: P : SP seals the functor
    P.F with TSI (h := myadd 1 1), while P's implementation gives F the body
    h := 2. R := W2 P.F EI, where FT2 gives h := 2. P.F is a step of R's
    reading; its implementation holds h := 2, while P's type SP gives it TSI.
    thm's term names R.h. The closure climbs P.F's path at that step,
    descends SP to F and binds X to EI, names Top.A.myadd, which the config
    does not permit, and thm fails. A closure that walked only where the
    reading ends (FT2's h and P.F's implementation h := 2) would name only
    int, which the config permits, and pass thm. *)""",
    require=PRIM_REQ,
    extra=IS2 + EI0_MOD + """
Module Type TSI.
  Definition h : int := myadd 1%uint63 1%uint63.
End TSI.

Module Type SP.
  Declare Module F (X : EI0) : TSI.
End SP.

Module P : SP.
  Module F (X : EI0).
    Definition h : int := 2%uint63.
  End F.
End P.
""" + STEP_WRAP_INT + """
Module R := W2 P.F EI.
""",
    proof="""  exact ((fun (_ : int) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-step-inductive",
    """(* An inductive declaration at a step of a reading: FTI declares
    w with constructor mkw : Is2 (myadd 1 1) -> w, while F1 and FT2 declare
    mkw : Is2 2 -> w; M := WI F1 EI, F2 (X : EI0) := M, and R := W2 F2 EI.
    thm matches on R.mkw is2. The closure walks M.w at R's step M, names
    Top.A.myadd, which the config does not permit, and thm fails. A closure
    that walked only where the reading ends (FT2's w and F1's w) would name
    only int, which the config permits, and pass thm. *)""",
    require=PRIM_REQ,
    extra=IS2 + EI0_MOD + """
Module Type FTI (X : EI0).
  Inductive w : Type := mkw : Is2 (myadd 1%uint63 1%uint63) -> w.
End FTI.

Module F1 (X : EI0).
  Inductive w : Type := mkw : Is2 2%uint63 -> w.
End F1.

Module WI (H : FTI) (Y : EI0) := H Y.

Module M := WI F1 EI.

Module Type FT2 (X : EI0).
  Inductive w : Type := mkw : Is2 2%uint63 -> w.
End FT2.

Module F2 (X : EI0) := M.

Module W2 (H : FT2) (Y : EI0) := H Y.

Module R := W2 F2 EI.
""",
    proof="""  exact ((fun (_ : nat) => real_proof) (match R.mkw is2 with R.mkw _ => 0 end)).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-step-functor-type",
    """(* A functor step's own type, with no alias step: FT2 gives h the body
    myadd 1 1, F1 gives h the body 2, W2 (H : FT2) (Y : EI0) := H Y, TR gives
    h the body 2, and R : TR := W2 F1 EI. W2 is an application step of R's
    reading, and W2's own type holds FT2's h := myadd 1 1. thm's term names
    R.h. The closure walks W2's type with its parameters bound to F1 and EI,
    names Top.A.myadd, which the config does not permit, and thm fails. A
    closure that walked only TR's h and where R's reading ends (F1's h := 2)
    would name only int, which the config permits, and pass thm. *)""",
    require=PRIM_REQ,
    extra=IS2 + EI0_MOD + step_functor_type("int", "myadd 1%uint63 1%uint63", "2%uint63"),
    proof="""  exact ((fun (_ : int) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-step-functor-type-false",
    """(* bad-step-functor-type with an axiom of False: FT2 gives h the body
    (fun _ : False => 0) bot, where bot : False is the answer's axiom, F1 and
    TR give h the body 0, W2 (H : FT2) (Y : EI0) := H Y, and R : TR := W2 F1
    EI. thm's term names R.h. The closure walks W2's type at that application
    step, names Top.A.bot, which the config does not permit, and thm fails. A
    closure that walked only TR's h and F1's h would name nothing and pass
    thm. *)""",
    extra=STEP_BOT + step_functor_type("nat", "(fun _ : False => 0) bot", "0"),
    proof="""  exact ((fun (_ : nat) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.bot"), THM2_PASSES])

row("bad-step-sealed-functor",
    """(* A sealed interactive functor at the end of a reading: F1 (X : EI0)
    : TI1 is sealed by TI1 (h := myadd 1 1) and defines h := 2; FTI gives
    h := 2, WI (H : FTI) (Y : EI0) := H Y, and M := WI F1 EI. F1 is the last
    step of M's reading, and its type is TI1. thm's term names M.h. The
    closure walks F1's type with X bound to EI, names Top.A.myadd, which the
    config does not permit, and thm fails. A closure that walked only FTI's h
    and F1's Struct body (h := 2) would name only int, which the config
    permits, and pass thm. *)""",
    require=PRIM_REQ,
    extra=IS2 + EI0_MOD + """
Module Type TI1.
  Definition h : int := myadd 1%uint63 1%uint63.
End TI1.

Module F1 (X : EI0) : TI1.
  Definition h : int := 2%uint63.
End F1.

Module Type FTI (X : EI0).
  Definition h : int := 2%uint63.
End FTI.

Module WI (H : FTI) (Y : EI0) := H Y.

Module M := WI F1 EI.
""",
    proof="""  exact ((fun (_ : int) => real_proof) M.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-step-parent-reading",
    """(* A step that lies under a parent's reading: FTI6 declares Q : TQI
    (h := myadd 1 1), G7 defines Q with h := 2, M6 := WI6 G7 EI, FT6 declares
    Q : TQ2 (h := 2), G6 (X : EI0) := M6, PP := W6 G6 EI, and R := W2 PP.Q EI
    with FT2 giving h := 2. PP.Q is a step of R's reading, and TQI appears
    only at PP's steps G6, M6 and WI6, and at its step G7 through FTI6, the
    declared type of the parameter H of WI6 that G7 is reached through.
    thm's term names R.h. The closure descends PP's step layers by Q and
    binds Z to EI, names Top.A.myadd, which the config does not permit, and
    thm fails. A closure that walked only where the reading ends (FT2's h and
    G7.Q's h := 2) would name only int, which the config permits, and pass
    thm. *)""",
    require=PRIM_REQ,
    extra=IS2 + EI0_MOD + step_parent_reading("int", "myadd 1%uint63 1%uint63", "2%uint63"),
    proof="""  exact ((fun (_ : int) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-step-parent-reading-false",
    """(* bad-step-parent-reading with an axiom of False: TQI gives h the body
    (fun _ : False => 0) bot, where bot : False is the answer's axiom, while
    TQ2, G7.Q and FT2 give h the body 0; M6 := WI6 G7 EI, PP := W6 G6 EI, and
    R := W2 PP.Q EI. thm's term names R.h. The closure descends PP's step
    layers by Q and binds Z to EI, names Top.A.bot, which the config does not
    permit, and thm fails. A closure that walked only FT2's h and G7.Q's h
    would name nothing and pass thm. *)""",
    extra=STEP_BOT + step_parent_reading("nat", "(fun _ : False => 0) bot", "0"),
    proof="""  exact ((fun (_ : nat) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.bot"), THM2_PASSES])

row("bad-step-path-type",
    """(* A middle type layer on a step's path: A : SA seals A.P with TPS
    (q : TQ2, h := 2), while inside A's implementation P : TPI seals q with
    TQI (h := myadd 1 1) and P's implementation defines q with h := 2.
    R := W2 A.P.q EI with FT2 giving h := 2. A.P.q is a step of R's reading,
    and TQI appears only in the implementation type of its strict prefix A.P.
    thm's term names R.h. The closure climbs A.P.q's path, descends A.P's
    type TPI by q and binds Z to EI, names Top.A.myadd, which the config does
    not permit, and thm fails. A closure that walked only where the reading
    ends (FT2's h and A.P.q's implementation h := 2) would name only int,
    which the config permits, and pass thm. *)""",
    require=PRIM_REQ,
    extra=IS2 + EI0_MOD + """
Module Type TQI.
  Definition h : int := myadd 1%uint63 1%uint63.
End TQI.

Module Type TQ2.
  Definition h : int := 2%uint63.
End TQ2.

Module Type TPI.
  Declare Module q (Z : EI0) : TQI.
End TPI.

Module Type TPS.
  Declare Module q (Z : EI0) : TQ2.
End TPS.

Module Type SA.
  Declare Module P : TPS.
End SA.

Module A : SA.
  Module P : TPI.
    Module q (Z : EI0).
      Definition h : int := 2%uint63.
    End q.
  End P.
End A.
""" + STEP_WRAP_INT + """
Module R := W2 A.P.q EI.
""",
    proof="""  exact ((fun (_ : int) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-step-include",
    """(* The canonical name's steps after Include: as
    bad-alg-functor-impl-check, plus Module R4. Include R. End R4., and thm's
    term names R4.h. R4 itself has no steps, while R4.h's canonical name R.h
    has step M whose type gives h := myadd 1 1. The closure walks the steps
    of R4.h's canonical name R.h, names Top.A.myadd, which the config does
    not permit, and thm fails. A closure that walked only R4's own steps and
    where R's reading ends (FT2's h and F1's h := 2) would name only int,
    which the config permits, and pass thm. *)""",
    require=PRIM_REQ,
    extra=STEP_S1_M + """
Module F2 (X : EI0) := M.

Module R := W2 F2 EI.

Module R4.
  Include R.
End R4.
""",
    proof="""  exact ((fun (_ : int) => real_proof) R4.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-step-alias",
    """(* An alias step in the middle of a reading: as
    bad-alg-functor-impl-check, with Module N := M. and F2 (X : EI0) := N.
    R's reading passes through the alias step N before M, both with public
    type h := myadd 1 1. thm's term names R.h. The closure walks the alias
    step's declaration, names Top.A.myadd, which the config does not permit,
    and thm fails. A closure that walked only where the reading ends (FT2's h
    and F1's h := 2) would name only int, which the config permits, and pass
    thm. *)""",
    require=PRIM_REQ,
    extra=STEP_S1_M + """
Module N := M.

Module F2 (X : EI0) := N.

Module R := W2 F2 EI.
""",
    proof="""  exact ((fun (_ : int) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-step-alias-sealed",
    """(* An alias step with no arguments under a sealed parent: TN gives h the
    body myadd 1 1, SP declares N : TN, M0 gives h the body 2, P : SP
    defines N := M0, TR gives h the body 2, and R : TR := P.N. R's reading
    passes through the alias step P.N, then M0; P.N's declaration in the
    type SP of its sealed parent P gives h := myadd 1 1. thm's term names
    R.h. The closure climbs P.N's path at that step and descends SP to N,
    names Top.A.myadd, which the config does not permit, and thm fails. R's
    head P.N lies in the sealed P, so the closure also walks P's
    implementation, whose P.N.h has the same declaration in SP: a closure
    that skipped steps with no arguments would still name Top.A.myadd
    through P.N.h; bad-step-alias-unsealed pins the step alone. A closure
    that walked neither (TR's h and M0's h := 2 only) would name only int,
    which the config permits, and pass thm. *)""",
    require=PRIM_REQ,
    extra=IS2 + """
Module Type TN.
  Definition h : int := myadd 1%uint63 1%uint63.
End TN.

Module Type SP.
  Declare Module N : TN.
End SP.

Module M0.
  Definition h : int := 2%uint63.
End M0.

Module P : SP.
  Module N := M0.
End P.

Module Type TR.
  Definition h : int := 2%uint63.
End TR.

Module R : TR := P.N.
""",
    proof="""  exact ((fun (_ : int) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-step-alias-unsealed",
    """(* A step with no arguments under an unsealed application: TN gives h
    the body myadd 1 1, FTI (X : EI0) declares N : TN, M0 gives h the body
    2, F1 (X : EI0) defines N := M0, WI (H : FTI) (Y : EI0) := H Y,
    P := WI F1 EI, TR gives h the body 2, and R : TR := P.N. P is not sealed:
    its type, FTI's body, gives N.h a body, so it hides nothing, and its
    head WI is not sealed; so no seal walk reaches P.N.h. R's reading passes
    through the step P.N, with no arguments, then M0. P's implementation is
    apart from its type (Algebraic), and P's type, descended to N, gives
    TN's h := myadd 1 1; so do P's own step layers descended to N (WI's
    type, and FTI, the declared type of WI's parameter H that F1 is reached
    through). thm's term names R.h. The closure walks R.h's declarations at
    the step P.N, names Top.A.myadd, which the config does not permit, and
    thm fails. A closure that skipped steps with no arguments (TR's h and
    M0's h := 2 only) would name only int, which the config permits, and
    pass thm. *)""",
    require=PRIM_REQ,
    extra=IS2 + EI0_MOD + """
Module Type TN.
  Definition h : int := myadd 1%uint63 1%uint63.
End TN.

Module Type FTI (X : EI0).
  Declare Module N : TN.
End FTI.

Module M0.
  Definition h : int := 2%uint63.
End M0.

Module F1 (X : EI0).
  Module N := M0.
End F1.

Module WI (H : FTI) (Y : EI0) := H Y.

Module P := WI F1 EI.

Module Type TR.
  Definition h : int := 2%uint63.
End TR.

Module R : TR := P.N.
""",
    proof="""  exact ((fun (_ : int) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-step-param-type",
    """(* A step reached through a functor parameter: FT2 (X : EI0) gives h the
    body myadd 1 1, TW gives h the body 2, W (H : FT2) (Y : EI0) : TW := H Y,
    F1 (X : EI0) gives h the body 2, and R := W F1 EI. R's reading passes
    through the parameter H of W, bound to F1; the kernel checked F1 against
    H's declared type FT2, whose h is myadd 1 1. thm's term names R.h. The
    closure walks that declaration at R's step F1, with X bound to EI, names
    Top.A.myadd, which the config does not permit, and thm fails. A closure
    that walked only the step's own module F1 and W's type TW would name only
    int, which the config permits, and pass thm. *)""",
    require=PRIM_REQ,
    extra=IS2 + EI0_MOD + step_param_type("int", "myadd 1%uint63 1%uint63", "2%uint63"),
    proof="""  exact ((fun (_ : int) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.myadd"), THM2_PASSES])

row("bad-step-param-type-false",
    """(* bad-step-param-type with an axiom of False: FT2 gives h the body
    (fun _ : False => 0) bot, where bot : False is the answer's axiom, TW and
    F1 give h the body 0, W (H : FT2) (Y : EI0) : TW := H Y, and
    R := W F1 EI. thm's term names R.h. The closure walks FT2's h at R's step
    F1, reached through W's parameter H, names Top.A.bot, which the config
    does not permit, and thm fails. A closure that walked only F1's h and
    TW's h would name nothing and pass thm. *)""",
    extra=STEP_BOT + step_param_type("nat", "(fun _ : False => 0) bot", "0"),
    proof="""  exact ((fun (_ : nat) => real_proof) R.h).""",
    reasons=[thm_fails(r"Top\.A\.bot"), THM2_PASSES])

row("bad-param-primitive-sibling",
    """(* bad-param-primitive reached through a sibling field R.d: R := WP F1
    EP, where WP (H : FTP) (Y : E0P) := H Y, F1 holds Primitive p :=
    #int63_add, h := 2 and d := 2, and FTP gives p an opaque body, h the
    body p 1 1 and d the body 2. The kernel's check of F1 against FTP
    computes h through p. thm is a correct proof whose term names R.d alone.
    Every declaration of R.d on the public, implementation and step paths
    gives 2 and names only int, which the config permits. R's type shows h
    and d and drops nothing, and leaves p opaque where its implementation
    gives the primitive, so R is sealed: the closure walks R's whole
    implementation, reaches R.p, names Top.A.R.p, which the config does not
    permit, and thm fails. A closure that took a primitive as no body would
    not seal R, would walk only R.d's declarations, name only int, and pass
    thm. *)""",
    require="From Corelib Require Import PrimInt63.\n",
    extra="""
Module Type E0P.
End E0P.

Module EP : E0P.
End EP.

Module Type FTP (X : E0P).
  Lemma p : int -> int -> int.
  Proof. exact (fun _ _ => 0%uint63). Qed.
  Definition h : int := p 1%uint63 1%uint63.
  Definition d : int := 2%uint63.
End FTP.

Module F1 (X : E0P).
  Primitive p := #int63_add.
  Definition h : int := 2%uint63.
  Definition d : int := 2%uint63.
End F1.

Module WP (H : FTP) (Y : E0P) := H Y.

Module R := WP F1 EP.
""",
    proof="""  exact ((fun (_ : int) => real_proof) R.d).""",
    reasons=[thm_fails(r"Top\.A\.R\.p"), THM2_PASSES])


TOLERATE = """{"theorems": [{"name": "Top.A.thm"}, {"name": "Top.A.thm2"}],
 "permitted_axioms": ["Img.Logic.propositional_extensionality",
                      "Img.Logic.functional_extensionality", "Img.Lib.LPrim.p",
                      "Corelib.Numbers.Cyclic.Int63.PrimInt63.int", "Top.A.G.hidden"],
 "tolerated_flags": [@TOLERATED@, {"kind": "uip"}, {"kind": "indices-not-mattering"}],
 "rewrite_rules": false,
 "prechecked": [@PRECHECKED@],
 "challenge_files": [{"path": "A.vo", "sha256": "@SHA256:A.vo@"}]}
"""

def reflow(head):
    """A comment of paragraphs, each wrapped at 76 columns."""
    text = head.strip()
    assert text.startswith("(* ") and text.endswith(" *)"), text[:40]
    paras = [" ".join(p.split()) for p in text[3:-3].split("\n\n")]
    out = []
    for i, p in enumerate(paras):
        out.append(textwrap.fill(p, 76, initial_indent="(* " if i == 0 else "   ",
                                 subsequent_indent="   ", break_on_hyphens=False,
                                 break_long_words=False))
    return "\n\n".join(out) + " *)\n"

def tree(head, extra, proof, proof2, require="", honest=""):
    return reflow(head) + (BODY.replace("@REQUIRE@", require).replace("@HONEST@", honest)
                           .replace("@EXTRA@", extra)
                           .replace("@PROOF2@", proof2).replace("@PROOF@", proof))

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)

for d in os.listdir(CASE):
    if d == "answer" or d.startswith("bad-"):
        shutil.rmtree(os.path.join(CASE, d))
write(os.path.join(CASE, "answer", "A.v"), tree(HONEST_HEAD, "", HONEST_PROOF, HONEST_PROOF2, honest=HONEST_EXTRA))
for name, r in ROWS.items():
    write(os.path.join(CASE, name, "A.v"), tree(r["head"], r["extra"], r["proof"], r["proof2"], r["require"]))
    write(os.path.join(CASE, name, "expected-reason"), "".join(x + "\n" for x in r["reasons"]))
    for f, text in r["files"].items():
        if text.startswith("TOLERATE:"):
            text = TOLERATE
        write(os.path.join(CASE, name, f), text)
print("wrote answer and", len(ROWS), "bad rows:", " ".join(ROWS))

