(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** What a module's implementation declares, where the environment holds an
    interface instead. See mod_impl.ml. *)

val functor_result : Mod_declarations.module_signature -> Mod_declarations.structure_body
(** The result structure of a signature: its body, past every functor
    parameter. *)

val defines_constant : Environ.env -> Names.Constant.t -> bool
(** Does the implementation give this constant a body? [false] where it
    declares it as a parameter or an axiom, and where no implementation
    leads to it, so that a caller that reports assumed constants keeps every
    name it is unsure of. A field of a functor application is read in the
    functor's body. Raises a user error where the walk stops before it has
    read an implementation it needs (mod_impl.ml says where). *)

val application_axioms :
  Environ.env -> Names.ModPath.t -> Mod_declarations.module_body -> Names.Constant.t list
(** The constants of the implementation of the module at this path, whose
    body is the one given, and of the modules it implements under it, that
    have no body, named under the path: for [Module R := F A] or
    [Module R : T := F A], those F's body declares without one, which are R's
    axioms under the names Print Assumptions prints for them. For an
    application of a functor that has no body, the constants without a body
    in the application's type and in the result type of each functor it
    followed to it, which can be more names than Print Assumptions prints.
    Raises a user error where the walk stops before it has read a body it
    needs (mod_impl.ml says where). *)

val debug_counts : Environ.env -> unit
(** With [-d checker-summary], print how many steps the walk took for this
    environment, against the most it takes (mod_impl.ml says what a step
    is). *)
