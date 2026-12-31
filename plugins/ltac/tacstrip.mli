(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** Typed location stripping of Ltac1 values (see [LocStrip]). Each function
    returns a copy in which every location is replaced and nothing else
    differs. Linking this module registers the [Genstrip] strippers of the
    arguments of [Tacarg], raw and globalized. *)

open Tacexpr
open Tactypes

val strip_tactic : glob_tactic_expr -> glob_tactic_expr

val with_bindings : ('a -> 'a) -> 'a with_bindings -> 'a with_bindings
(** Given the stripper of the terms. *)
