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

let is_enabled () = !enabled

let range_size = 100_000_000

(* A part has this many ranges for places, and then as many spare ones. *)
let half_part = 500

type part = {
  mutable number : int;
  mutable places : int; (* how many of its places are given *)
  mutable spares : int;
}

let parts = ref (-1)

let next_number () = incr parts; !parts

(* A part that has no range left goes on in a part that nothing has yet. *)
let make_room part =
  if part.places = half_part || part.spares = half_part then begin
    part.number <- next_number ();
    part.places <- 0;
    part.spares <- 0
  end

type range = { part : part; start : int; mutable used : bool }

let range part index =
  { part; start = (part.number * 2 * half_part + index) * range_size; used = false }

let next_place part =
  make_room part;
  let r = range part part.places in
  part.places <- part.places + 1;
  r

let next_spare part =
  make_room part;
  let r = range part (half_part + part.spares) in
  part.spares <- part.spares + 1;
  r

(* Both get their first value in [enable], and nothing reads them before. *)
let reading = ref { number = 0; places = 0; spares = 0 }

let current = ref (range !reading 0)

let start_part () =
  if !enabled then reading := { number = next_number (); places = 0; spares = 0 }

let enable () =
  enabled := true;
  start_part ();
  current := next_place !reading

type place = range option

let no_place = None

let new_place () = if !enabled then Some (next_place !reading) else None

let another_place = function
  | None -> None
  | Some _ -> new_place ()

let start_range () = if !enabled then current := next_spare !current.part

let enter = function
  | None -> ()
  | Some place when place.used -> current := next_spare place.part
  | Some place -> place.used <- true; current := place

(* [last] is the last number that was taken, from the range that starts at
   [from]. *)
type t = { mutable from : int; mutable last : int }

let make () = { from = 0; last = 0 }

let following c =
  c.last <- c.last + 1;
  c.last

let rec next_in_place c =
  let start = !current.start in
  if c.from <> start then (c.from <- start; c.last <- start);
  if c.last < start + range_size then following c
  else (start_range (); next_in_place c)

let next c = if !enabled then next_in_place c else following c

let next_or_summary c r =
  if !enabled then next c else (incr r; !r)
