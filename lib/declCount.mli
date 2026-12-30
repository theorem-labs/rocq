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
    a part in ranges. Every part and range has numbers of its own: the [k]-th
    number of range [r] of part [p] is [p * 10^12 + r * 10^9 + k].

    - Outside proofs, each command starts a part.
    - A proof has two parts, whatever stands in it: one for its statement and
      its script, and one from the command that ends it on. Rocq then runs
      some commands of the script again, which take their numbers in the first
      range of the second part, and what the proof declares takes its own in
      the next range.
    - Inside a proof, each command that is no proof step starts a range. Rocq
      keeps what some of them make while the proof is open, such as a
      definition, a nested lemma, or any command of a file that [Load] reads.
    - A query, such as [Check], and a command under [Fail] or [Succeed] start
      nothing.

    So the script of a proof moves no number of what follows the proof, nor of
    a command that stands in it. A command that is added to a proof or removed
    from it moves those of the later commands of the same proof.

    A counter only grows, so no number is given twice and the order of the
    numbers is the order in which they were made. A range that takes more than
    10^9 numbers, or a part with more than 1000 ranges, runs on into the
    numbers after its own, which then move with it.

    Without the option a counter gives 1, 2, 3 and so on. *)

val enable : unit -> unit

val is_enabled : unit -> bool

val start_part : unit -> unit
(** The numbers taken from now on belong to a new part. *)

val start_range : unit -> unit
(** The numbers taken from now on belong to a new range of the same part. *)

type t

val make : unit -> t

val next : t -> int

val next_or_summary : t -> int ref -> int
(** [next c] under the option, and the next number of the reference [r]
    without it. [r] is in the summary, which is not set back after an opaque
    proof of a file that [Load] reads or of a [Proof term] command, so it
    counts what the proof took. *)
