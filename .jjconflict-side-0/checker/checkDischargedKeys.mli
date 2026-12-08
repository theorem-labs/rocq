(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** The key search of [CheckDischarged] (checkDischargedKeys.ml). A term is
    under the named block of [n] variables: its Rel [r] at depth [k],
    [k < r <= k + n], is the variable at position [k + n - r], from 0. *)

(** Raised wherever the check falls back to the stock check. *)
exception Fallback

(** Raised by the leaf gate ([CheckDischarged.leaf_gate], and [find_keys]
    for the terms that it reads); the check falls back as on [Fallback]. *)
exception Leaf_clash

(** Raised by [find_keys] on a native cast in its roots; the check falls
    back as on [Fallback]. *)
exception Native_cast

type key = Names.Constant.t * int array
(** A section constant and the Rels, at depth 0, of the variables that it
    is applied to first. *)

module KeyTbl : Hashtbl.S with type key = key
module CstTbl : Hashtbl.S with type key = Names.Constant.t

type binding = {
  key : key;
  value : Constr.t; (** under the named block *)
  typ : Constr.types; (** under the named block *)
  relevance : Sorts.relevance;
}

type search
(** The key search of one body. *)

val search : Environ.env -> Cooking.cooking_info list -> int -> search
(** [search env ci n]: the key search of a body with cooking information
    [ci], in [env], under a named block of [n] variables. *)

val key_of : search -> int -> Constr.t -> key option
(** [key_of ks k c]: the key that [c], at depth [k], starts with, if any. *)

val has_key : search -> Constr.t -> bool
(** Whether a key occurs in a term at depth 0. *)

val find_keys : search -> in_key_path:(Names.Constant.t -> bool) -> Environ.env
  -> Constr.rel_context -> Constr.t list
  -> int KeyTbl.t * binding array * (unit -> unit) * int
(** [find_keys ks ~in_key_path env ctx roots]: the keys to bind with the
    index of their binding, the bindings in order, the [spend] of the
    budget, and a fresh copy of the whole budget, for the leaf gate of
    [CheckDischarged], for the named block [ctx] (in [env]) and [roots];
    [in_key_path c] tells whether [c] names the module path of the keys'
    constants, which [find_keys] refuses in the terms that it reads but the
    roots. Raises [Fallback], [Leaf_clash] or [Native_cast]. *)
