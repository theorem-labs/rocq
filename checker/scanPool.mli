(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** The buffers that [MarshalScan] reuses from one scan to the next: a
    buffer made for each scan or snapshot would be garbage in the major
    heap. A worker's GC ([CheckWorkers.tune_gc]) never compacts that heap
    and, from -j 10, lets it hold more garbage before it collects it, and
    the worker of [CheckWorkers.validate_tables] reads every table of the
    run.

    One rule for every pool (the colour state, the stack, the channel's
    chunk, the snapshot): a buffer goes back when its use returns, and a use
    that ends with an exception gives nothing back; the next use takes a new
    buffer, and the old one is garbage. Not back on an exception too,
    because that needs a handler around each use, and a user of
    [MarshalScan.Make] ([Analyze.Make.parse]) holds the state and the stack
    across its calls of [MarshalScan.Make.next]: a refusal there would have
    to give them back from that user. *)

type 'a pool

val take : 'a pool -> int -> 'a
(** [take pool n] hands out the pool's buffer, or a new one when it is
    shorter than [n], and leaves the pool empty, so that no two users ever
    hold the same buffer. *)

val give : 'a pool -> 'a -> unit
(** [give pool b] puts [b] back when it is the longer. *)

val state_pool : Bytes.t pool
(** The colour state of a scan. *)

val chunk_pool : Bytes.t pool
(** The chunk of the channel readers: [MarshalScan.scan_channel]'s, and the
    read-ahead buffer of [Analyze.parse_channel_with_counts]. *)

val snapshot_pool : Bytes.t pool
(** The snapshot of [MarshalScan.with_snapshot_buffer]. *)

type frames = (int, Bigarray.int_elt, Bigarray.c_layout) Bigarray.Array1.t
(** The stack of a scan: the object index and the fields left of each
    frame, in two [frames] of the same length. Not in [array]s: the stack
    of a value nested 2^21 deep, 2 MiB of blocks of one field, doubles past
    [Sys.max_array_length] (2^22 - 1 on 32 bits), the most an [array] can
    hold; a [Bigarray]'s length has no such limit. *)

val stack_pool : (frames * frames) pool
(** The stack of a scan: its object indices and its fields left. *)

val grow_frames : frames -> int -> frames
(** [grow_frames a n] is [frames] of twice [n] entries whose first [n] are
    those of [a]. *)
