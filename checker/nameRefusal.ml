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
open CheckNames

let cst_parts c = name_parts (Constant.user c) (Constant.canonical c)
let library_name () =
  Option.map quote_dirpath (Mod_checking.current_library ())
(* At the end of a sentence, and after a name. *)
let in_library () = match library_name () with Some l -> ", in library " ^ l | None -> ""
let of_library () = match library_name () with Some l -> " in library " ^ l | None -> ""
let one_line s = hov 0 (str s)

(* [IllFormedConstant]/[IllFormedInductive]: the body goes in the inner
   arms of [Coqchk_main.explain_exn]'s type-error printer, which adds the
   "Type error: " prefix. *)
let explain_ill_formed kind user occ env_can =
  one_line ("IllFormed" ^ kind ^ ": the occurrence " ^ quote_kn user ^
            " has the canonical part " ^ quote_kn occ ^ ", the environment gives " ^
            quote_kn env_can ^ in_library () ^ ".")

let explain_name_error e =
  let sentence s = one_line ("Error: " ^ s ^ in_library () ^ ".") in
  match e with
  | UnknownInductive m ->
    sentence ("the inductive " ^ mind_parts m ^ " is not in the environment")
  | NoPacket (m, i) ->
    sentence ("the inductive " ^ mind_parts m ^ " has no packet " ^ string_of_int i)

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

let explain_registration_refused m i prim reason =
  one_line ("Error: " ^ user_error_text reason ^ ", so the registration of packet " ^
            string_of_int i ^ " of the inductive " ^ mind_parts m ^
            " as the primitive inductive type " ^ prim_ind_string prim ^ " is refused" ^ in_library () ^ ".")

let explain_registration_error = function
  | Mod_checking.InconsistentPrimitiveRegistration ind ->
    one_line ("Error: Inconsistent primitive registration for inductive " ^
              mind_parts ind ^ in_library () ^ ".")
  | Mod_checking.UnknownIndRegistration ind ->
    one_line ("Error: Retroknowledge registration for unknown inductive " ^
              mind_parts ind ^ in_library () ^ ".")
  | Mod_checking.UnknownConstRegistration cst ->
    one_line ("Error: Retroknowledge registration for unknown constant " ^
              cst_parts cst ^ in_library () ^ ".")
  | Mod_checking.IndRegistration { declared; stored; prim } ->
    one_line ("Error: " ^ quote_kn (MutInd.user declared) ^
              " is registered as the primitive inductive type " ^ prim_ind_string prim ^
              ", but the registration gives it the canonical name " ^
              quote_kn (MutInd.canonical stored) ^ ", not " ^
              quote_kn (MutInd.canonical declared) ^ in_library () ^ ".")

(* The inductive index of an incompatible primitive registration. *)
let ind_parts (m, i) = mind_parts m ^ " (packet " ^ string_of_int i ^ ")"

(* [Primred.IncompatibleDeclarations]: a primitive type or inductive type
   registered for two names that differ. *)
let explain_incompatible_declarations (type a)
    (kind : a Primred.action_kind) (c1 : a) (c2 : a) =
  let what, n1, n2 = match kind with
    | Primred.IncompatTypes typ ->
      "primitive type " ^ CPrimitives.prim_type_to_string typ,
      cst_parts c1, cst_parts c2
    | Primred.IncompatInd pit ->
      "primitive inductive type " ^ prim_ind_string (CPrimitives.PIE pit),
      ind_parts c1, ind_parts c2
  in
  one_line ("Error: the registration of the " ^ what ^ " gives it " ^ n1 ^
            ", not " ^ n2 ^ in_library () ^ ".")

(* [Mod_checking.BadConstant]: a constant registration or declaration the
   checker refuses; [why] ends the sentence, without its full stop. *)
let explain_bad_constant cst why =
  one_line ("Error: " ^ quote_kn (Constant.user cst) ^ " " ^ user_error_text why ^
            in_library () ^ ".")
