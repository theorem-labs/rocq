(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

open Genarg

(** {5 Location stripping of generic arguments}

    The strippers of {!LocStrip}, at the level of generic arguments: each
    argument type registers the stripper of its globalized value, and that of
    its raw value where a stored object can hold one. An object holds a raw
    value inside a [constr_expr], as an ssreflect view [/ltac:(tac)] does. *)

type 'a strip_fun = 'a -> 'a

val register_strip0 : ('raw, 'glb, 'top) genarg_type -> 'glb strip_fun -> unit
(** Register the stripper of the globalized value of an [ExtraArg]. *)

val register_raw_strip0 : ('raw, 'glb, 'top) genarg_type -> 'raw strip_fun -> unit
(** Register the stripper of the raw value of an [ExtraArg]. *)

val register : ('raw, 'glb, 'top) genarg_type ->
  raw:'raw strip_fun -> glob:'glb strip_fun -> unit
(** Register both. *)

val strip : ('raw, 'glb, 'top) genarg_type -> 'glb strip_fun
(** The stripper of an argument type. Lists, options and pairs are stripped
    component by component. Applying the stripper of an [ExtraArg] with no
    registered stripper raises [LocStrip.Unknown]. *)

val raw_strip : ('raw, 'glb, 'top) genarg_type -> 'raw strip_fun
(** Same for the raw value. *)

val generic_strip : glob_generic_argument strip_fun

val generic_raw_strip : raw_generic_argument strip_fun
