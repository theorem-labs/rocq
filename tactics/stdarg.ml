(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

open Genarg
open Geninterp

let make0 ?dyn name =
  let wit = Genarg.make0 name in
  let () = register_val0 wit dyn in
  wit

let wit_unit : unit uniform_genarg_type =
  make0 "unit"

let wit_bool : bool uniform_genarg_type =
  make0 "bool"

let wit_int : int uniform_genarg_type =
  make0 "int"

let wit_nat : int uniform_genarg_type =
  make0 "nat"

let wit_string : string uniform_genarg_type =
  make0 "string"

let wit_pre_ident : string uniform_genarg_type =
  make0 "preident"

let wit_int_or_var =
  make0 ~dyn:(val_tag (topwit wit_int)) "int_or_var"

let wit_nat_or_var =
  make0 ~dyn:(val_tag (topwit wit_nat)) "nat_or_var"

let wit_ident =
  make0 "ident"

let wit_identref =
  make0 "identref"

let wit_hyp =
  make0 ~dyn:(val_tag (topwit wit_ident)) "hyp"

let wit_ref = make0 "ref"

let wit_smart_global = make0 ~dyn:(val_tag (topwit wit_ref)) "smart_global"

let wit_sort_quality_or_set = make0 "sort_quality_or_set"

let wit_constr =
  make0 "constr"

let wit_uconstr = make0 "uconstr"

let wit_open_constr = make0 ~dyn:(val_tag (topwit wit_constr)) "open_constr"

let wit_clause_dft_concl  =
  make0 "clause_dft_concl"

let wit_open_binders =
  make0 "open_binders"

(** Aliases for compatibility *)

let wit_integer = wit_int
let wit_natural = wit_nat
let wit_preident = wit_pre_ident
let wit_reference = wit_ref
let wit_global = wit_ref
let wit_clause = wit_clause_dft_concl

let wit_generic_tactic = Gentactic.wit_generic_tactic

(** Registering grammar of generic arguments *)

let () =
  let open Procq in
  register_grammar wit_nat Prim.natural;
  register_grammar wit_int Prim.integer;
  register_grammar wit_string Prim.string;
  register_grammar wit_pre_ident Prim.preident;
  register_grammar wit_identref Prim.identref;
  register_grammar wit_ident Prim.ident;
  register_grammar wit_hyp Prim.hyp;
  register_grammar wit_ref Prim.reference;
  register_grammar wit_smart_global Prim.smart_global;
  register_grammar wit_sort_quality_or_set Constr.sort_quality_or_set;
  register_grammar wit_constr Constr.constr;
  register_grammar wit_open_binders Constr.open_binders;
  ()

(** Location strippers (see Genstrip). [wit_generic_tactic] is registered in
    Gentactic. *)

let () =
  let open Genstrip in
  let register wit ~raw ~glob = register_raw_strip0 wit raw; register_strip0 wit glob in
  let both wit f = register wit ~raw:f ~glob:f in
  let no_loc x = x in
  both wit_unit no_loc;
  both wit_bool no_loc;
  both wit_int no_loc;
  both wit_nat no_loc;
  both wit_string no_loc;
  both wit_pre_ident no_loc;
  both wit_int_or_var (GlobStrip.or_var no_loc);
  both wit_nat_or_var (GlobStrip.or_var no_loc);
  both wit_ident no_loc;
  both wit_identref LocStrip.leaf;
  both wit_hyp LocStrip.leaf;
  let globref = GlobStrip.or_var (LocStrip.located no_loc) in
  register wit_ref ~raw:LocStrip.leaf ~glob:globref;
  register wit_smart_global ~raw:(ConstrStrip.or_by_notation LocStrip.leaf) ~glob:globref;
  register wit_sort_quality_or_set ~raw:no_loc ~glob:no_loc;
  let constr wit = register wit ~raw:ConstrStrip.constr_expr ~glob:ConstrStrip.glob_constr_and_expr in
  constr wit_constr;
  constr wit_uconstr;
  constr wit_open_constr;
  both wit_clause_dft_concl (GlobStrip.clause_expr LocStrip.leaf);
  both wit_open_binders (List.map ConstrStrip.local_binder_expr)
