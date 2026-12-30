(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** {5 Location stripping of globalized terms}

    Each function returns a copy of its argument in which every source
    location is replaced by the fixed value of {!LocStrip}; nothing else
    changes. Generic arguments are stripped through {!Genstrip}. Used for
    the objects that a library compiled with [rocq compile -write-interface]
    stores. *)

open Glob_term

val glob_constr : 'a glob_constr_g -> 'a glob_constr_g
val cases_pattern : 'a cases_pattern_g -> 'a cases_pattern_g
val glob_sort : glob_sort -> glob_sort
val glob_instance : glob_instance -> glob_instance

val uninstantiated_pattern : Pattern.uninstantiated_pattern -> Pattern.uninstantiated_pattern
(** Only [PExtra] can hold a location (a generic argument). *)

(** {6 Locus} *)

val or_var : ('a -> 'b) -> 'a Locus.or_var -> 'b Locus.or_var
val occurrences_expr : Locus.occurrences_expr -> Locus.occurrences_expr
val clause_expr : ('a -> 'b) -> 'a Locus.clause_expr -> 'b Locus.clause_expr
