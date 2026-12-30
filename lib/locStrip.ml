(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

exception Unknown of { what : string; loc : Loc.t option; owner : string option }

let unknown what = raise (Unknown { what; loc = None; owner = None })

let fixed = Loc.initial Loc.ToplevelInput

let loc _ = fixed

let loc_opt _ = None

(* The innermost location around the value is the one to report. *)
let within loc f x = match f x with
  | y -> y
  | exception Unknown { what; loc = None; owner } when Option.has_some loc ->
    raise (Unknown { what; loc; owner })

let owned owner f x = match f x with
  | y -> y
  | exception Unknown { what; loc; owner = None } ->
    raise (Unknown { what; loc; owner = Some owner })

let cast f x = CAst.make (within x.CAst.loc f x.CAst.v)

let leaf x = CAst.make x.CAst.v

let dast f x = DAst.make (within x.CAst.loc f (DAst.get x))

let located f (loc, x) = (None, within loc f x)
