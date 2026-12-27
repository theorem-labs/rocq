(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

open Names

let valid_id id = Id.is_valid (Id.to_string id)

let valid_dirpath dp = List.for_all valid_id (DirPath.repr dp)

let valid_mbid mbid =
  let _, id, dp = MBId.repr mbid in
  valid_id id && valid_dirpath dp

let rec valid_modpath = function
  | ModPath.MPfile dp -> valid_dirpath dp
  | ModPath.MPbound mbid -> valid_mbid mbid
  | ModPath.MPdot (mp, label) -> valid_modpath mp && valid_id label

let valid_kername kn =
  let mp, label = KerName.repr kn in
  valid_modpath mp && valid_id label

let text_bound = 1024

let quote s = System.bounded_quote text_bound s

let text s = System.bounded_text ~escape:true text_bound s

(* The shared pieces of the refusal messages, so that a change of wording
   lands in every message at once: a kernel name quoted, a name with its
   canonical part, an inductive block with its parts, and a library's
   directory path quoted. *)
let quote_kn kn = quote (KerName.to_string kn)
let quote_id id = quote (Id.to_string id)
let name_parts user can = quote_kn user ^ " (canonical part " ^ quote_kn can ^ ")"
let mind_parts m = name_parts (MutInd.user m) (MutInd.canonical m)
let quote_dirpath dp = quote (DirPath.to_string dp)
