(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** {5 Location stripping of concrete syntax and notations}

    Each function returns a copy of its argument in which every source
    location is replaced by the fixed value of {!LocStrip}; nothing else
    changes. Used for the objects that a library compiled with
    [rocq compile -write-interface] stores.

    Generic arguments are stripped through {!Genstrip}. *)

open Constrexpr

val or_by_notation : ('a -> 'a) -> 'a or_by_notation -> 'a or_by_notation
val constr_expr : constr_expr -> constr_expr
val local_binder_expr : local_binder_expr -> local_binder_expr

(** Globalized terms paired with their source *)

val glob_constr_and_expr : Genintern.glob_constr_and_expr -> Genintern.glob_constr_and_expr
val glob_constr_pattern_and_expr :
  Genintern.glob_constr_pattern_and_expr -> Genintern.glob_constr_pattern_and_expr

(** Notations *)

val interpretation : Notation_term.interpretation -> Notation_term.interpretation
