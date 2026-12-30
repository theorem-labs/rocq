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

    [rocq compile -write-interface] cuts the numbers of a file in parts of
    1000 ranges, and a range has 10^8 numbers. The first 500 ranges of a part
    are the places of its commands, and the others are spare.

    A command outside proofs has a part of its own, and so have the statement
    of a proof and the command that ends it. The commands inside a proof have
    their places in the part of its statement, in the order in which they are
    read. Rocq runs such a command two times, in the proof and for the file
    around it, and gives each of them a place. A proof step, a query such as
    [Check], and a command under [Fail] or [Succeed] have none: they go on in
    the range that they find. Only the end of a proof under [Fail] or [Succeed],
    such as [Fail Qed], starts a spare range, and what follows it goes on there.

    A command takes its numbers from its place, whether the counters are
    before that place or after it: the document runs its commands in an order
    that a query in a proof can change. If a command runs again, or takes all
    the numbers of its range, it goes on in the next spare range of its part.
    So each range is entered one time, no number is given twice, and how many
    numbers a proof step takes moves no number of a command.

    A part that has no range left goes on in a part that nothing has yet.

    Without the option a counter gives 1, 2, 3 and so on. *)

val enable : unit -> unit

val is_enabled : unit -> bool

val start_part : unit -> unit
(** The places given from now on are those of a new part. *)

type place

val no_place : place

val new_place : unit -> place
(** The next place of the part that was started last. *)

val another_place : place -> place
(** A new place for a second run of the command that has this one: none if it
    has none. *)

val enter : place -> unit
(** The numbers taken from now on are those of the place, or of a spare range
    of its part if it was entered before. Nothing changes for [no_place]. *)

val start_range : unit -> unit
(** The numbers taken from now on are those of a spare range of the part that
    they were taken from. The end of a proof calls it before it declares what
    the proof proves, so [Proof t], whose tactics run in its place, gives the
    declaration the numbers that [Qed] gives it. *)

type t

val make : unit -> t

val next : t -> int

val next_or_summary : t -> int ref -> int
(** [next c] under the option, and the next number of the reference [r]
    without it. [r] is in the summary, which is not set back after an opaque
    proof of a file that [Load] reads or of a [Proof term] command, so it
    counts what the proof took. *)
