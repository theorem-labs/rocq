(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** Typed location strippers of reduction expressions (see redStrip.mli). *)

open Genredexpr

(* [Redops.map_red_expr_gen] leaves the occurrences as they are. *)
let red_expr trm cst pat usr r =
  let occs (o, x) = (GlobStrip.occurrences_expr o, x) in
  let r = match r with
    | Simpl (fl, ctx) -> Simpl (fl, Option.map occs ctx)
    | Unfold l -> Unfold (List.map occs l)
    | Pattern l -> Pattern (List.map occs l)
    | CbvVm ctx -> CbvVm (Option.map occs ctx)
    | CbvNative ctx -> CbvNative (Option.map occs ctx)
    | Red | Hnf | Cbv _ | Cbn _ | Lazy _ | Fold _ | ExtraRedExpr _ | UserRed _ -> r
  in
  Redops.map_red_expr_gen trm cst pat usr r

let glob_red_expr usr (r : _ glob_red_expr) : _ glob_red_expr =
  let trm = ConstrStrip.glob_constr_and_expr in
  let cst = GlobStrip.or_var (fun (ev, short) -> (ev, Option.map LocStrip.leaf short)) in
  red_expr trm cst trm usr r

let raw_red_expr usr (r : _ raw_red_expr) : _ raw_red_expr =
  let trm = ConstrStrip.constr_expr in
  red_expr trm (ConstrStrip.or_by_notation LocStrip.leaf) trm usr r
