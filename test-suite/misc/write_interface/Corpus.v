(* The corpus of misc/write_interface.sh: each kind of object that can store
   a source position and that a file can declare with Corelib alone. Add Ring
   and Add Field need the standard library, and a declared reduction holds a
   position only where a plugin defines the reduction. *)

Universe corpus_u.

Inductive color := Red | Green | Blue.

Record point := { px : nat; py : nat }.

Definition origin := {| px := 0; py := 0 |}.

Definition color_to_nat (c : color) : nat :=
  match c with Red => 0 | Green => 1 | Blue => 2 end.

Coercion color_to_nat : color >-> nat.

Arguments color_to_nat !c.

Scheme color_rect_dep := Induction for color Sort Type.

Lemma color_cases : forall c : color, c = Red \/ c <> Red.
Proof.
  intros c; destruct c.
  - left; reflexivity.
  - right; discriminate.
  - right; discriminate.
Qed.

Lemma plus_zero : forall n, n + 0 = n.
Proof.
  intros n; induction n as [|n IHn]; simpl.
  - reflexivity.
  - rewrite IHn; reflexivity.
Qed.

Notation "p +++ q" := (Build_point (px p + px q) (py p + py q))
  (at level 50, left associativity).

Notation zero := origin.

Notation shift p := (p +++ {| px := 1; py := 1 |}).

Ltac solve_easy := first [ reflexivity | assumption | exact I | discriminate ].

Ltac count_down n := lazymatch n with 0 => idtac | S ?m => count_down m end.

Tactic Notation "use" constr(x) := exact x.

Ltac redefined := idtac.
#[global] Ltac redefined ::= solve_easy.

Notation "p *** q" := (Build_point (px p * px q) (py p * py q))
  (at level 40, left associativity, format "'[' p  ***  q ']'").

Notation "'by_ltac'" := ltac:(exact I).

Notation switched_off := origin.
Disable Notation switched_off.

#[global] Generalizable Variables gen_A gen_B.

Record num := mk_num { num_uint : Number.uint }.
Declare Scope num_scope.
Number Notation num mk_num num_uint : num_scope.

#[export] Obligation Tactic := solve_easy.

#[export] Set Firstorder Solver solve_easy.

Declare Reduction corpus_red := cbv beta delta [origin].

Class Default (A : Type) := { default : A }.

#[export] Instance default_nat : Default nat := { default := 0 }.

#[export] Instance default_color : Default color.
Proof. exact {| default := Red |}. Qed.

Create HintDb corpus_db.
#[export] Hint Extern 1 (_ = _) => reflexivity : corpus_db.
#[export] Hint Resolve color_cases : corpus_db.
#[export] Hint Unfold origin : corpus_db.
#[export] Hint Constructors color : corpus_db.
#[export] Hint Rewrite plus_zero : corpus_rw.
#[export] Hint Rewrite plus_zero using solve_easy : corpus_rw.

Section Sec.
  Variable A : Type.
  Variable a : A.

  Lemma with_using : A.
  Proof using a. exact a. Qed.

  Lemma without_using : A -> A.
  Proof. intros x; exact x. Qed.

  Definition sec_def := a.
End Sec.

Module Type T.
  Parameter t : Type.
  Parameter v : t.
End T.

Module F (X : T).
  Definition w := X.v.
  Lemma w_eq : w = X.v.
  Proof. reflexivity. Qed.
  Ltac use_v := exact X.v.
  Notation ww := w.
End F.

Module N <: T.
  Definition t := nat.
  Definition v := 0.
End N.

Module FN := F N.

Lemma uses_all : shift zero = {| px := 1; py := 1 |} /\ True.
Proof.
  split.
  - reflexivity.
  - solve_easy.
Qed.

From Ltac2 Require Import Ltac2.

Ltac2 exact_true () := exact I.

Ltac2 make_term () := constr:(fun (x : nat) => x + 1).

Ltac2 Type corpus_record := { field1 : int; field2 : constr }.

Ltac2 Notation "true_by_ltac2" := exact_true ().

Ltac2 Notation "true_term" := constr:(I).

Ltac2 Abbreviation true_abbreviation := exact_true.

Ltac2 mutable corpus_mutable () := constr:(0).
Ltac2 Set corpus_mutable := fun () => constr:(1).

Ltac2 call_ltac1 () := ltac1:(solve_easy).

Lemma ltac2_lemma : True.
Proof. true_by_ltac2. Qed.

Set Default Proof Mode "Classic".

Ltac calls_ltac2 := ltac2:(exact_true ()).

Lemma ltac1_lemma : True.
Proof. calls_ltac2. Qed.

From Corelib Require Import ssreflect.

Ltac ssr_intro := move=> ?.

Lemma ssr_lemma (P Q : Prop) : P -> Q -> P.
Proof. by move=> p _. Qed.

Ltac ssr_views := move=> /ltac:(idtac) /ltac:(guard 1 = 1) /ltac:(exact (fun H => H))
  /ltac:(let x := eval cbv beta delta [origin] in origin in exact (fun H : x = x => H)).

Lemma color_view (c : color) : c = Red -> Red = c.
Proof. by move=> ->. Qed.

Hint View for move/ color_view.
