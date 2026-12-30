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

let enable () = enabled := true

let is_enabled () = !enabled

let start_part () = if !enabled then incr part

let bound = 1_000_000

type t = { mutable last : int }

let make () = { last = 0 }

let next c =
  c.last <- max (c.last + 1) (!part * bound + 1);
  c.last
