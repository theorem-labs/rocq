(* misc/rocqchk_resolver_entries.sh, B9-strengthen: V.x is a Parameter, and
   the module alias K := V gives the library's resolver the module-path
   entry K -> V, so that K.x is the constant V.x. Client.v uses K.x as
   V.x. *)
Unset Elimination Schemes.
Inductive bool : Set := true | false.

Inductive eq (A : Type) (x : A) : forall _ : A, Prop :=
| eq_refl : eq A x x.

Module V.
  Parameter x : bool.
End V.

Module K := V.
