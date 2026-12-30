(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** Counters whose numbers an edit of an opaque proof does not move, for the
    names that a library stores: its fresh universe levels, sort variables
    and hint keys.

    [rocq compile -write-interface] cuts the commands of a file in parts, and
    a counter gives each part its own range of 1000000 numbers: the [k]-th
    number of part [p] is [p * 1000000 + k]. The [Qed] of a proof and each
    declaration after it start a part, so what the proof takes moves no
    number of theirs.

    A counter only grows, so no number is given twice and the order of the
    numbers is the order in which they were made. A part that takes more than
    1000000 numbers runs on into the ranges after its own: the parts that
    start there continue from its last number, and move with it, up to the
    first part whose range it did not reach.

    Without the option there is one part, number 0, and a counter gives 1, 2,
    3 and so on. *)

val enable : unit -> unit

val is_enabled : unit -> bool

val start_part : unit -> unit
(** The numbers taken from now on belong to a new part. Does nothing unless
    {!enable} was called. *)

type t

val make : unit -> t

val next : t -> int
