(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

let enabled = ref false

let part = ref 0

let range = ref 0

let enable () = enabled := true

let is_enabled () = !enabled

let start_part () = if !enabled then (incr part; range := 0)

let start_range () = if !enabled then incr range

let range_size = 1_000_000_000

let part_size = 1000 * range_size

type t = { mutable last : int }

let make () = { last = 0 }

let next c =
  c.last <- max (c.last + 1) (!part * part_size + !range * range_size + 1);
  c.last

let next_or_summary c r =
  if !enabled then next c else (incr r; !r)
