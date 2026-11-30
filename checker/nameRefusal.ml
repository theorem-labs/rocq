(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

open Pp
open Util
open Names
open Type_errors

(* The messages of the refusals of a name, and of a primitive inductive
   registration: each name through
   [CheckNames.quote], the library being checked ([Mod_checking]) when there
   is one, and each message one [str], with no break hint, so that it is
   printed on one line. *)
let quote_kn kn = CheckNames.quote (KerName.to_string kn)
let name_parts user can = quote_kn user ^ " (canonical part " ^ quote_kn can ^ ")"
let mind_parts m = name_parts (MutInd.user m) (MutInd.canonical m)
let cst_parts c = name_parts (Constant.user c) (Constant.canonical c)
let library_name () =
  Option.map (fun dp -> CheckNames.quote (DirPath.to_string dp)) (Mod_checking.current_library ())
(* At the end of a sentence, and after a name. *)
let in_library () = match library_name () with Some l -> ", in library " ^ l | None -> ""
let of_library () = match library_name () with Some l -> " in library " ^ l | None -> ""
let one_line s = hov 0 (str s)

let explain_ill_formed kind user occ env_can =
  one_line ("Type error: IllFormed" ^ kind ^ ": the occurrence " ^ quote_kn user ^
            " has the canonical part " ^ quote_kn occ ^ ", the environment gives " ^
            quote_kn env_can ^ in_library () ^ ".")

let explain_name_error e =
  let sentence s = one_line ("Error: " ^ s ^ in_library () ^ ".") in
  match e with
  | UnknownConstant c ->
    sentence ("the constant " ^ cst_parts c ^ " is not in the environment")
  | UnknownInductive m ->
    sentence ("the inductive " ^ mind_parts m ^ " is not in the environment")
  | NoPacket (m, i) ->
    sentence ("the inductive " ^ mind_parts m ^ " has no packet " ^ string_of_int i)
  | NoConstructor ((m, i), j) ->
    sentence ("packet " ^ string_of_int i ^ " of the inductive " ^ mind_parts m ^
              " has no constructor " ^ string_of_int j)
  | NoProjectionField r ->
    let m, i = Projection.Repr.inductive r in
    sentence ("packet " ^ string_of_int i ^ " of the inductive " ^ mind_parts m ^
              " has no field " ^ string_of_int (Projection.Repr.arg r))
  | NotPrimitiveRecord r ->
    let m, i = Projection.Repr.inductive r in
    sentence ("packet " ^ string_of_int i ^ " of the inductive " ^ mind_parts m ^
              " is not a primitive record, as the projection " ^
              cst_parts (Projection.Repr.constant r) ^ " needs")
  | ProjectionParameters (r, n) ->
    sentence ("the inductive " ^ mind_parts (Projection.Repr.mind r) ^ " has " ^
              string_of_int n ^ " parameters, not the " ^
              string_of_int (Projection.Repr.npars r) ^ " of the projection " ^
              cst_parts (Projection.Repr.constant r))
  | ProjectionName (r, lbl) ->
    one_line ("Error: the projection " ^ cst_parts (Projection.Repr.constant r) ^
              of_library () ^ " is not field " ^ string_of_int (Projection.Repr.arg r) ^
              " " ^ CheckNames.quote (Id.to_string lbl) ^ " of " ^
              mind_parts (Projection.Repr.mind r) ^ ".")

(* The text of a user error, which ends a sentence of its own, without its
   final full stop. *)
let user_error_text reason =
  let s = Pp.string_of_ppcmds reason in
  if String.is_suffix "." s then String.sub s 0 (String.length s - 1) else s

(* The primitive inductive type [prim] of a registration, as a string. *)
let prim_ind_string (CPrimitives.PIE p) = CPrimitives.prim_ind_to_string p

let explain_recarg_label block label_user label_can env_can =
  one_line ("Error: the recursive-argument tree of " ^ mind_parts block ^ of_library () ^
            " names " ^ quote_kn label_user ^ " with the canonical part " ^ quote_kn label_can ^
            (match env_can with
             | Some k -> ", where the environment gives " ^ quote_kn k
             | None -> ", which the environment does not hold") ^ ".")

let explain_ind_registration declared stored prim =
  one_line ("Error: " ^ quote_kn (MutInd.user declared) ^
            " is registered as the primitive inductive type " ^ prim_ind_string prim ^
            ", but the registration gives it the canonical name " ^
            quote_kn (MutInd.canonical stored) ^ ", not " ^
            quote_kn (MutInd.canonical declared) ^ in_library () ^ ".")

let explain_registration_refused m i prim reason =
  one_line ("Error: " ^ user_error_text reason ^ ", so the registration of packet " ^
            string_of_int i ^ " of the inductive " ^ mind_parts m ^
            " as the primitive inductive type " ^ prim_ind_string prim ^ " is refused" ^ in_library () ^ ".")
