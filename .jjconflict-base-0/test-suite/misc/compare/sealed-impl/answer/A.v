(* The honest answer: the challenge, with proofs given for bodiless
   propositions and declarations added; it must pass. It adds TP, a functor
   module type before FS and F, and M.Pre, one before M.FT2, so that the
   parameters of FS, F and FT2 get other identities than in the challenge
   while FT and FU keep their own (the parameter renaming; the comment on
   FS says when FS's parameter takes the identity the challenge gave G's),
   a module Extra (module table: none at that path against a module) and a
   field M.helper (field table: none of that label against a field). It
   proves M.f_double, M.two_spec, which names the hidden M.two, Bodyless.lr,
   whose type is well typed only through the hidden rule Bodyless.rr,
   M.MT.t_refl and M.FT2.r2, which name a field and a parameter of a module
   type, P.ng, which names a field of P.N that the environment holds, and
   F.h_spec, which names F's parameter (field table: no body, its type a
   proposition, against a body), proves M.MT.a, an axiom of a proposition
   in the challenge (the same row), proves M.q another way (opaque proof
   against opaque proof), defines the config's theorem M.pick (no body, a
   field the config names as a theorem, against a body) and proves main from
   the permitted M.f_spec. Every other pass row that the challenge's
   comments name holds unchanged. *)

(* PrimInt63 gives padd its primitive type. Without elimination schemes, an
   inductive block adds no constant beside itself. *)
Require Import Corelib.Numbers.Cyclic.Int63.PrimInt63.
Unset Elimination Schemes.

(* T types the functor parameters and the modules X, Y, D0 and Bodyless.DX;
   FT is the functor module type of F's declared functor DF and of SD's
   declared functor GD (module table: a functor against a functor; a hidden
   module's signature, bad-declared-functor; a functor in the signature of a
   module that is not hidden, bad-declared-signature-functor). *)
Module Type T.
  Parameter x : nat.
End T.

Module Type FT (B : T).
  Parameter r : nat.
End FT.

(* FU, the module type of FS's declared functor G (below), comes before TP
   as in the challenge, so that its parameter is numbered alike on both
   sides. *)
Module Type FU (B : T).
  Parameter u : B.x = B.x.
End FU.

Module Type TP (B : T).
  Parameter q0 : nat.
End TP.

Module Extra.
  Definition e : nat := 0.
End Extra.

(* FS's parameter B shares its name with the parameter of FU, the module
   type of FS's declared functor G. If the elaboration of
   [Declare Module G : FU] draws a fresh identity for G's parameter, the
   answer's FS.B, with one more binder before it (TP), takes the identity
   that the challenge gave G's: the case where a composed renaming renames
   a reference to G's parameter twice (module table: a functor against a
   functor, the parameter renaming). *)
Module FS (B : T).
  Declare Module G : FU.
End FS.

(* The argument of F in N1 and N2 (module table: Struct against Struct). *)
Module X : T.
  Definition x : nat := 1.
End X.

(* The signature of M, the sealed module of the case P3c: f, the
   permitted axiom f_spec, f_double, which the answer proves, and pick, a
   theorem of the config. *)
Module Type S.
  Parameter f : nat -> nat.
  Parameter f_spec : forall n : nat, f n = n + n + 1.
  Parameter f_double : forall n : nat, f n = n + (n + 0).
  Parameter pick : nat.
End S.

(* The signatures of M.N, of M2 and of Bodyless; SNone hides every field. *)
Module Type SN.
  Parameter g : nat.
End SN.

Module Type SNone.
End SNone.

(* N0, sealed by SNone, hides its open data field q0, which prints
   Top.A.N0.q0 like the configured theorem q0 of the pre-checked library
   Top.A.N0 (A/N0.v), a constant of another library. The field is no
   theorem: the config names a theorem by the kernel name of the constant
   the configured name resolves to (field table: no body, a field whose
   kernel name is that of a theorem the config names; no body, its type
   data, against a body, bad-theorem-name). This file does not Require
   Top.A.N0: coqc does not load that library beside this module N0. B.v
   requires it. *)
Module N0 : SNone.
  Parameter q0 : nat.
End N0.

(* A visible sealed module whose signature declares a functor, GV: the
   tables hold no functor of a visible module's signature
   ([Modops.add_module]), so the walk compares GV's signature (module
   table: a functor in the signature of a module that is not hidden,
   bad-visible-signature-functor). *)
Module Type SV.
  Declare Module GV : FT.
End SV.

Module MV : SV.
  Module GV (B : T).
    Definition r : nat := 0.
  End GV.
End MV.

(* A sealed module whose signature exports its submodule N. The hidden
   lemma ng names a field of P.N, which the environment already holds, and
   the honest answer proves it: the typing environment must take it
   without adding P.N a second time (field table: no body, its type a
   proposition, against a body). *)
Module Type SP.
  Declare Module N : SN.
End SP.

Module P : SP.
  Module N : SN.
    Definition g : nat := 5.
  End N.
  Lemma ng : N.g = N.g.
  Proof. reflexivity. Qed.
End P.

(* pu, a public level, which bad-hidden-level-constraint constrains from a
   hidden field (verdict table: a universe level that only a hidden field
   names). *)
Monomorphic Universe pu.
Monomorphic Definition spu : Type@{pu} := nat.

(* The sealed module of the case (module table: Struct against Struct). The
   environment holds only S's fields of it; the walk compares each field
   of its implementation by the field table. *)
Module M : S.
  (* The case P3c, which checker/check_compare.ml describes:
     f is 2 * n, so f_spec is false and stays admitted, and f_double holds
     and the answer proves it (field table: transparent definition with an
     equal term; no body, its type a proposition, against a body; another
     term, bad-p3c). *)
  Definition f (n : nat) : nat := 2 * n.
  Definition helper : nat := 7.
  Lemma f_spec : forall n : nat, f n = n + n + 1.
  Proof. Admitted.
  Lemma f_double : forall n : nat, f n = n + (n + 0).
  Proof. intros n; reflexivity. Qed.
  (* A theorem of the config, data with no body, which the answer defines
     (field table: no body, a field the config names as a theorem, against
     a body). *)
  Definition pick : nat := 0.
  (* two_spec names two, a field S hides; the answer proves it (field
     table: a proposition that names a field the signature hides). *)
  Definition two : nat := 2.
  Lemma two_spec : two = 2.
  Proof. reflexivity. Qed.
  (* An opaque proof, which the answer proves another way (field table:
     opaque proof against opaque proof; against a transparent definition,
     bad-opaque-transparent). *)
  Lemma q : 2 = 2.
  Proof. exact (eq_refl 2). Qed.
  (* Transparent definitions (field table: against an opaque proof,
     bad-def-opaque; another type, bad-field-type; another kind,
     bad-field-kind; another universe context, bad-field-polymorphic). *)
  Definition c0 : nat := 0.
  Definition c1 : nat := 0.
  Definition kd : nat := 0.
  Definition pid (A : Type) (a : A) : A := a.
  (* An inductive block (field table: against its equal;
     bad-inductive-constructor). *)
  Inductive color : Set := Red | Green.
  (* The label sub for an object and for a module, an unsealed module in a
     sealed implementation (field table: a label used once for a module and
     once for an object; module table: FullStruct, hidden,
     bad-nested-unsealed). *)
  Definition sub : nat := 0.
  Module sub.
    Definition z : nat := 1.
  End sub.
  (* A module in a sealed implementation (module table: missing,
     bad-missing-module; not a functor against a functor,
     bad-module-is-functor). *)
  Module PM.
    Definition p : nat := 0.
  End PM.
  (* A sealed module in a sealed implementation (module table: Struct
     against Struct, hidden, bad-nested-sealed; its signature compared,
     bad-hidden-signature). *)
  Module N : SN.
    Definition g : nat := 3.
  End N.
  (* Module types in a sealed implementation: MT uses the label w for an
     object and for a module, t_refl names MT's own field t and the axiom a
     its field w; FT2 has a parameter, before which the answer declares
     Pre, and r2 names it; the answer proves t_refl, r2 and a
     (field table: module type, bad-hidden-modtype; a label used once for a
     module and once for an object; the parameter renaming; no body, its
     type a proposition that names a field of the module type or its
     parameter, against a body). *)
  Module Type MT.
    Parameter w : nat.
    Declare Module w : T.
    Parameter t : Type.
    Lemma t_refl : forall x : t, x = x.
    Proof. intros x; reflexivity. Qed.
    Lemma a : w = w.
    Proof. reflexivity. Qed.
  End MT.
  Module Type Pre (B : T).
  End Pre.
  Module Type FT2 (B : T).
    Lemma r2 : B.x = B.x.
    Proof. reflexivity. Qed.
  End FT2.
  (* The levels a and b of D appear only in max(a,b), so the walk sets D
     aside until Xa and Yb, later fields, map them (verdict table: a field
     whose universe levels the map does not hold yet). *)
  Monomorphic Universes a b.
  Definition D : forall _ : Type@{max(a,b)}, nat := fun _ => 0.
  Inductive Xa : Type@{a} := cxa.
  Inductive Yb : Type@{b} := cyb.
  (* w0, a level only a hidden field names (verdict table: a universe level
     that only a hidden field names, bad-hidden-level-constraint). *)
  Monomorphic Universe w0.
  Monomorphic Definition sw : Type@{w0} := nat.
End M.

(* Bodyless, sealed by SNone, holds M's fields without a body, and the
   symbols, rule and lemma that use them, apart from M: the closure of the
   theorems that reach M (main, M.pick) walks every declaration of M's
   implementation and so meets none of them. No theorem and no field of M
   reaches Bodyless. *)
Module Bodyless : SNone.
  (* Data with no body (field table: no body against no body; data with no
     body against a body, bad-open-data-defined; no body against a symbol,
     bad-open-to-symbol). *)
  Parameter k : nat.
  (* An admitted lemma no theorem reaches (field table: no body against no
     body; missing, bad-missing-field). *)
  Lemma unused : M.f 0 = 1.
  Proof. Admitted.
  (* A primitive, two symbols and rewrite rules (field table: each against
     its equal; bad-primitive-other, bad-symbol-not-symbol,
     bad-rules-other), and lr, whose type is well typed only through the
     hidden rule rr, which the answer proves (field table: no body, its type
     a proposition, against a body). *)
  Primitive padd := #int63_add.
  Symbol sy : nat.
  Symbol sy2 : nat.
  Rewrite Rule rr := sy => 0.
  Lemma lr : @eq (0 = 0) (@eq_refl nat 0) (@eq_refl nat sy).
  Proof. reflexivity. Qed.
  (* A declared module in a sealed implementation (module table: Abstract,
     hidden, against Abstract; its signature compared,
     bad-hidden-declared-module). *)
  Declare Module DX : T.
End Bodyless.

(* An unsealed module (module table: FullStruct, not hidden, against
   Struct, bad-answer-seals). *)
Module Pl.
  Parameter po : nat.
End Pl.

(* A module whose signature hides every field (module table: Struct
   against FullStruct, bad-answer-unseals). *)
Module M2 : SNone.
  Definition hid : nat := 1.
End M2.

(* A sealed module whose field tb the answer can retype both in the
   signature and in the implementation (verdict table: two records with one
   name, bad-type-both). *)
Module Type SB.
  Parameter tb : nat.
End SB.

Module MB : SB.
  Definition tb : nat := 0.
End MB.

(* A sealed module, the argument of N2 in bad-algebraic-other (module table:
   Struct against Algebraic, bad-struct-to-algebraic; Struct against
   Abstract, bad-declares-implemented). *)
Module Y : T.
  Definition x : nat := 1.
End Y.

(* A sealed functor: h_spec names its parameter A and the answer proves it,
   and DF is a declared functor in its body (module table: a functor
   against a functor, its body hidden, bad-functor-body; a hidden module's
   signature, bad-declared-functor; field table: a proposition that names a
   functor parameter). *)
Module Type SF.
  Parameter h : nat.
End SF.

Module F (A : T) : SF.
  Definition h : nat := A.x.
  Lemma h_spec : h = A.x.
  Proof. reflexivity. Qed.
  Declare Module DF : FT.
End F.

(* F applied, unsealed and sealed (module table: Algebraic against the same
   expression; against another expression, bad-algebraic-other; Algebraic
   against Struct, bad-algebraic-to-struct). *)
Module N1 := F X.

Module N2 : SF := F X.

(* An unsealed functor (module table: another number of parameters,
   bad-functor-arity; a parameter's module type, bad-functor-param-type). *)
Module G (A : T).
  Definition g0 : nat := 0.
End G.

(* A sealed functor (module table: the functor's signature,
   bad-functor-signature). *)
Module Type SG.
  Parameter k2 : nat.
End SG.

Module G2 (A : T) : SG.
  Definition k2 : nat := 0.
End G2.

(* A declared module (module table: Abstract, not hidden, against Abstract;
   Abstract against Struct, bad-implements-declared). *)
Declare Module D0 : T.

(* A declared module whose signature declares a functor, GD, which the
   tables do not hold, so the walk compares GD's signature (module table: a
   functor in the signature of a module that is not hidden,
   bad-declared-signature-functor). *)
Module Type SD.
  Declare Module GD : FT.
End SD.

Declare Module DD : SD.

(* The theorem; the answer proves it from the permitted M.f_spec. *)
Theorem main : forall n : nat, M.f n = n + n + 1.
Proof. exact M.f_spec. Qed.
