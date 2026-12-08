(* The quality version of bug_22947.v (BET-895). In this fork, variance
   inference also infers the variance of sort qualities. [Q] occurs nested, as
   an argument of [list], which is a CONV position: [Q@{s;u}] and [Q@{s';u'}]
   must be convertible there, so the quality [s], as the level [u], is
   invariant. *)
Set Universe Polymorphism.
Set Polymorphic Inductive Cumulativity.
Set Warnings "-register-all".

Fail Inductive Q@{+s;u} : Type@{u+1} := qbar : Type@{s;u} -> list Q -> Q.

Inductive Q@{s;u} : Type@{u+1} := qbar : Type@{s;u} -> list Q -> Q.

Section S.
  Universe u.

  Fail Definition h (T : Prop) (l0 : list Q@{Prop;u}) : list Q@{Type;u} :=
    match (qbar@{Prop;u} T l0 : Q@{Type;u}) with qbar _ l => l end.

  Fail Definition h' (T : Prop) (l0 : list Q@{Prop;u}) : list Q@{Type;u} := l0.
End S.

(* The nested occurrence may come before the argument which makes [s]
   relevant. *)
Fail Inductive Q'@{+s;u} : Type@{u+1} := qbar' : list Q' -> Type@{s;u} -> Q'.

(* With no nested occurrence, [s] stays covariant. *)
Inductive Qd@{+s;u} : Type@{u+1} := qdbar : Type@{s;u} -> Qd.

Check fun (x : Qd@{Prop;Set}) => x : Qd@{Type;Set}.
