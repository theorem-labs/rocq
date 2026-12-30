(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** Values whose marshalled bytes depend on the value alone.

    Marshal writes a block that it meets again as a reference to the first
    one, and a block that is equal to another one in full. So the bytes of a
    value also show which of its equal parts were one block in memory, which
    depends on everything that the process did before. *)

exception Unsupported of string
(** The value holds something that this module does not copy: a cycle, a lazy
    value, an object, or a custom block other than an [Int64.t]. The string
    says what. For a closure the functions below fail as Marshal does. *)

val canonical : 'a -> 'a
(** A copy of the value in which two blocks are one block exactly when they
    are equal. Two equal values that can change in place, such as two
    references, are then one: the value must hold none that is changed later. *)

val canonical_with : old:'b -> fresh:'b -> 'a -> 'a
(** The same, with the block [fresh] in the place of the block [old], which
    the value must hold. For a set or a map, whose tree depends on the order
    in which it was filled: [fresh] has the same elements in a tree that
    depends on them alone. *)
