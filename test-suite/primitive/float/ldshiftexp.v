Require Import ListDef FloatClass PrimInt63 PrimFloat.

Notation "[ x ; y ; .. ; z ]" := (cons x (cons y .. (cons z nil) ..))
  (format "[ '[' x ; '/' y ; '/' .. ; '/' z ']' ]") : list_scope.

Local Open Scope list_scope.
Local Open Scope float_scope.

(* These are raw unsigned shifts, not signed exponents.  The exponent bias is
   2101; shifts above 4202 are clamped before subtracting the bias. *)
Definition raw_shifts : list int :=
  [0; 1; 2; 3; 4; 2100; 2101; 2102; 4198; 4199;
   4201; 4202; 4203; 4611686018427387904; 9223372036854775807]%uint63.

(* Leibniz equality distinguishes the two zeros, unlike IEEE equality.
   For NaN results, check the class rather than an IEEE equality or a payload. *)
Definition same_float (actual expected : float) : bool :=
  match classify expected with
  | NaN => match classify actual with NaN => true | _ => false end
  | _ => PrimFloat.Leibniz.eqb actual expected
  end.

(* Each pair is checked independently by ordinary kernel conversion and by a
   VM cast.  The proof has type [true = true], not the assertion's unreduced
   type, so the VM cast cannot take the syntactically-identical-type shortcut. *)
Ltac check_ldshiftexp x shift expected :=
  let assertion := constr:(same_float (ldshiftexp x shift) expected = true) in
  let kernel := fresh "kernel" in
  assert (kernel : assertion) by exact (eq_refl true : assertion);
  clear kernel;
  let vm := fresh "vm" in
  assert (vm : assertion) by exact (eq_refl true <: assertion);
  clear vm.

Ltac check_ldshiftexp_results x shifts expected :=
  lazymatch shifts with
  | nil =>
      lazymatch expected with
      | nil => idtac
      | _ => fail "Too many expected ldshiftexp results"
      end
  | cons ?shift ?shifts' =>
      lazymatch expected with
      | cons ?result ?expected' =>
          check_ldshiftexp x shift result;
          check_ldshiftexp_results x shifts' expected'
      | _ => fail "Missing expected ldshiftexp result"
      end
  end.

Ltac check_row x expected :=
  let shifts := (eval cbv delta [raw_shifts] in raw_shifts) in
  check_ldshiftexp_results x shifts expected.

(* Each row supplies 15 literal expected results in [raw_shifts] order.
   Line groups correspond to shifts 0..4, 2100..2102, 4198..4199, then the
   remaining five shifts.  No expected value is computed with ldshiftexp.
   Twelve rows, fifteen shifts, two evaluators: 360 arithmetic assertions. *)
Goal True.
  (* ARITH-one *)
  check_row 1
    [0; 0; 0; 0; 0;
     0.5; 1; 2;
     infinity; infinity;
     infinity; infinity; infinity; infinity; infinity].

  (* ARITH-neg-1-5 *)
  check_row (-1.5)
    [-0; -0; -0; -0; -0;
     -0.75; -1.5; -3;
     neg_infinity; neg_infinity;
     neg_infinity; neg_infinity; neg_infinity; neg_infinity; neg_infinity].

  (* ARITH-max-norm *)
  check_row 0x1.fffffffffffffp+1023
    [0; 0; 0; 0x1p-1074; 0x1p-1073;
     0x1.fffffffffffffp+1022; 0x1.fffffffffffffp+1023; infinity;
     infinity; infinity;
     infinity; infinity; infinity; infinity; infinity].

  (* ARITH-min-norm *)
  check_row 0x1p-1022
    [0; 0; 0; 0; 0;
     0x0.8p-1022; 0x1p-1022; 0x1p-1021;
     infinity; infinity;
     infinity; infinity; infinity; infinity; infinity].

  (* ARITH-max-subn *)
  check_row 0x0.fffffffffffffp-1022
    [0; 0; 0; 0; 0;
     0x0.8p-1022; 0x0.fffffffffffffp-1022; 0x1.ffffffffffffep-1022;
     infinity; infinity;
     infinity; infinity; infinity; infinity; infinity].

  (* ARITH-min-subn *)
  check_row 0x1p-1074
    [0; 0; 0; 0; 0;
     0; 0x1p-1074; 0x1p-1073;
     0x1p+1023; infinity;
     infinity; infinity; infinity; infinity; infinity].

  (* ARITH-neg-min-subn *)
  check_row (-0x1p-1074)
    [-0; -0; -0; -0; -0;
     -0; -0x1p-1074; -0x1p-1073;
     -0x1p+1023; neg_infinity;
     neg_infinity; neg_infinity; neg_infinity; neg_infinity; neg_infinity].

  (* ARITH-pzero *)
  check_row 0
    [0; 0; 0; 0; 0;
     0; 0; 0;
     0; 0;
     0; 0; 0; 0; 0].

  (* ARITH-nzero *)
  check_row (-0)
    [-0; -0; -0; -0; -0;
     -0; -0; -0;
     -0; -0;
     -0; -0; -0; -0; -0].

  (* ARITH-pinf *)
  check_row infinity
    [infinity; infinity; infinity; infinity; infinity;
     infinity; infinity; infinity;
     infinity; infinity;
     infinity; infinity; infinity; infinity; infinity].

  (* ARITH-ninf *)
  check_row neg_infinity
    [neg_infinity; neg_infinity; neg_infinity; neg_infinity; neg_infinity;
     neg_infinity; neg_infinity; neg_infinity;
     neg_infinity; neg_infinity;
     neg_infinity; neg_infinity; neg_infinity; neg_infinity; neg_infinity].

  (* ARITH-nan *)
  check_row nan
    [nan; nan; nan; nan; nan;
     nan; nan; nan;
     nan; nan;
     nan; nan; nan; nan; nan].
  exact I.
Qed.

Section Stuck.
  Variable f : float.
  Variable shift : int.

  (* Keep an identity application on the expected type so VM conversion runs
     even though the primitive must remain stuck on a variable argument. *)

  (* STUCK-float *)
  Check (eq_refl (ldshiftexp f 2101%uint63) <:
    (fun x : float => x) (ldshiftexp f 2101%uint63) =
    ldshiftexp f 2101%uint63).

  (* STUCK-shift *)
  Check (eq_refl (ldshiftexp 1 shift) <:
    (fun x : float => x) (ldshiftexp 1 shift) = ldshiftexp 1 shift).

  (* STUCK-both *)
  Check (eq_refl (ldshiftexp f shift) <:
    (fun x : float => x) (ldshiftexp f shift) = ldshiftexp f shift).
End Stuck.
