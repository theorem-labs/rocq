(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** Typed location strippers of concrete syntax and notations
    (see constrStrip.mli). *)

open Constrexpr
open Notation_term

let leaf = LocStrip.leaf

let or_by_notation f (x : 'a or_by_notation) : 'a or_by_notation =
  LocStrip.cast (function
      | AN a -> AN (f a)
      | ByNotation n -> ByNotation n) x

(** Universes and sorts *)

let sort_name_expr = function
  | (CSProp | CProp | CSet | CRawType _) as s -> s
  | CType q -> CType (leaf q)

let univ_level_expr (l : univ_level_expr) : univ_level_expr =
  Glob_ops.map_glob_sort_gen sort_name_expr l

let qvar_expr = function
  | CQVar q -> CQVar (leaf q)
  | CQAnon loc -> CQAnon (LocStrip.loc_opt loc)
  | CRawQVar _ as q -> q

let quality_expr = function
  | CQConstant _ as q -> q
  | CQualVar q -> CQualVar (qvar_expr q)

let relevance_expr = function
  | (CRelevant | CIrrelevant) as r -> r
  | CRelevanceVar q -> CRelevanceVar (qvar_expr q)

let relevance_info_expr r = Option.map relevance_expr r

let sort_expr ((q, s) : sort_expr) : sort_expr =
  (Option.map qvar_expr q,
   Glob_ops.map_glob_sort_gen (List.map (fun (n, k) -> (sort_name_expr n, k))) s)

let instance_expr ((qs, us) : instance_expr) : instance_expr =
  (List.map quality_expr qs, List.map univ_level_expr us)

(** Terms *)

let rec cases_pattern_expr (p : cases_pattern_expr) : cases_pattern_expr =
  LocStrip.cast cases_pattern_expr_r p

and cases_pattern_expr_r = function
  | CPatAlias (p, na) -> CPatAlias (cases_pattern_expr p, leaf na)
  | CPatCstr (q, l1, l2) ->
    CPatCstr (leaf q, Option.map (List.map cases_pattern_expr) l1,
              List.map cases_pattern_expr l2)
  | CPatAtom q -> CPatAtom (Option.map leaf q)
  | CPatOr l -> CPatOr (List.map cases_pattern_expr l)
  | CPatNotation (sc, ntn, subst, args) ->
    CPatNotation (sc, ntn, cases_pattern_notation_substitution subst,
                  List.map cases_pattern_expr args)
  | CPatPrim _ as p -> p
  | CPatRecord l -> CPatRecord (List.map (fun (q, p) -> (leaf q, cases_pattern_expr p)) l)
  | CPatDelimiters (d, s, p) -> CPatDelimiters (d, s, cases_pattern_expr p)
  | CPatCast (p, c) -> CPatCast (cases_pattern_expr p, constr_expr c)

and kinded_cases_pattern_expr ((p, bk) : kinded_cases_pattern_expr) =
  (cases_pattern_expr p, bk)

and cases_pattern_notation_substitution (l1, l2, l3) =
  (List.map cases_pattern_expr l1,
   List.map (List.map cases_pattern_expr) l2,
   List.map kinded_cases_pattern_expr l3)

and constr_expr (c : constr_expr) : constr_expr = LocStrip.cast constr_expr_r c

and ref_inst (q, inst) = (leaf q, Option.map instance_expr inst)

and app_arg (c, e) = (constr_expr c, Option.map leaf e)

and constr_expr_r = function
  | CRef (q, inst) -> CRef (leaf q, Option.map instance_expr inst)
  | CFix (x, l) -> CFix (leaf x, List.map fix_expr l)
  | CCoFix (x, l) -> CCoFix (leaf x, List.map cofix_expr l)
  | CProdN (bl, c) -> CProdN (List.map local_binder_expr bl, constr_expr c)
  | CLambdaN (bl, c) -> CLambdaN (List.map local_binder_expr bl, constr_expr c)
  | CLetIn (na, b, t, c) ->
    CLetIn (leaf na, constr_expr b, Option.map constr_expr t, constr_expr c)
  | CAppExpl (r, args) -> CAppExpl (ref_inst r, List.map constr_expr args)
  | CApp (f, args) -> CApp (constr_expr f, List.map app_arg args)
  | CProj (expl, r, args, c) ->
    CProj (expl, ref_inst r, List.map app_arg args, constr_expr c)
  | CRecord l -> CRecord (List.map (fun (q, c) -> (leaf q, constr_expr c)) l)
  | CCases (st, rt, tms, brs) ->
    CCases (st, Option.map constr_expr rt, List.map case_expr tms,
            List.map branch_expr brs)
  | CLetTuple (nas, (na, rt), b, c) ->
    CLetTuple (List.map leaf nas, (Option.map leaf na, Option.map constr_expr rt),
               constr_expr b, constr_expr c)
  | CIf (c, (na, rt), b1, b2) ->
    CIf (constr_expr c, (Option.map leaf na, Option.map constr_expr rt),
         constr_expr b1, constr_expr b2)
  | CHole _ as c -> c (* glob_evar_kind holds no location *)
  | CGenarg g -> CGenarg (Genstrip.generic_raw_strip g)
  | CGenargGlob g -> CGenargGlob (Genstrip.generic_strip g)
  | CPatVar _ as c -> c
  | CEvar (ev, args) ->
    CEvar (leaf ev, List.map (fun (x, c) -> (leaf x, constr_expr c)) args)
  | CSort s -> CSort (sort_expr s)
  | CCast (c, k, t) -> CCast (constr_expr c, k, constr_expr t)
  | CNotation (sc, ntn, subst) -> CNotation (sc, ntn, constr_notation_substitution subst)
  | CGeneralization (bk, c) -> CGeneralization (bk, constr_expr c)
  | CPrim _ as c -> c
  | CDelimiters (d, s, c) -> CDelimiters (d, s, constr_expr c)
  | CArray (inst, t, def, ty) ->
    CArray (Option.map instance_expr inst, Array.map constr_expr t,
            constr_expr def, constr_expr ty)

and case_expr ((c, na, p) : case_expr) : case_expr =
  (constr_expr c, Option.map leaf na, Option.map cases_pattern_expr p)

and branch_expr (b : branch_expr) : branch_expr =
  LocStrip.cast (fun (pats, c) ->
      (List.map (List.map cases_pattern_expr) pats, constr_expr c)) b

and fix_expr ((x, r, ord, bl, t, c) : fix_expr) : fix_expr =
  (leaf x, relevance_info_expr r, Option.map fixpoint_order_expr ord,
   List.map local_binder_expr bl, constr_expr t, constr_expr c)

and cofix_expr ((x, r, bl, t, c) : cofix_expr) : cofix_expr =
  (leaf x, relevance_info_expr r, List.map local_binder_expr bl,
   constr_expr t, constr_expr c)

and fixpoint_order_expr (o : fixpoint_order_expr) : fixpoint_order_expr =
  LocStrip.cast (function
      | CStructRec x -> CStructRec (leaf x)
      | CWfRec (x, c) -> CWfRec (leaf x, constr_expr c)
      | CMeasureRec (x, m, r) ->
        CMeasureRec (Option.map leaf x, constr_expr m, Option.map constr_expr r)) o

and local_binder_expr = function
  | CLocalAssum (nas, r, bk, t) ->
    CLocalAssum (List.map leaf nas, relevance_info_expr r, bk, constr_expr t)
  | CLocalDef (na, r, b, t) ->
    CLocalDef (leaf na, relevance_info_expr r, constr_expr b, Option.map constr_expr t)
  | CLocalPattern p -> CLocalPattern (cases_pattern_expr p)

and constr_notation_substitution (l1, l2, l3, l4) =
  (List.map constr_expr l1,
   List.map (List.map constr_expr) l2,
   List.map kinded_cases_pattern_expr l3,
   List.map (List.map local_binder_expr) l4)

(** Globalized terms paired with their source *)

let glob_constr_and_expr ((c, e) : Genintern.glob_constr_and_expr) : Genintern.glob_constr_and_expr =
  (GlobStrip.glob_constr c, Option.map constr_expr e)

let glob_constr_pattern_and_expr ((ids, c, p) : Genintern.glob_constr_pattern_and_expr)
  : Genintern.glob_constr_pattern_and_expr =
  (ids, glob_constr_and_expr c, GlobStrip.uninstantiated_pattern p)

(** Notations (no location of their own; [glob_sort], [cases_pattern] and
    generic arguments can hold some) *)

let rec notation_constr (c : notation_constr) : notation_constr =
  let f = notation_constr in
  match c with
  | NRef (r, inst) -> NRef (r, Option.map GlobStrip.glob_instance inst)
  | NVar _ as c -> c
  | NApp (h, args) -> NApp (f h, List.map f args)
  | NProj ((cst, inst), args, c) ->
    NProj ((cst, Option.map GlobStrip.glob_instance inst), List.map f args, f c)
  | NHole _ as c -> c (* glob_evar_kind holds no location *)
  | NGenarg g -> NGenarg (Genstrip.generic_strip g)
  | NList (x, y, it, ter, assoc) -> NList (x, y, f it, f ter, assoc)
  | NLambda (na, t, b) -> NLambda (na, Option.map f t, f b)
  | NProd (na, t, b) -> NProd (na, Option.map f t, f b)
  | NBinderList (x, y, it, ter, assoc) -> NBinderList (x, y, f it, f ter, assoc)
  | NLetIn (na, b, t, c) -> NLetIn (na, f b, Option.map f t, f c)
  | NCases (st, rt, tms, brs) ->
    NCases (st, Option.map f rt,
            List.map (fun (tm, p) -> (f tm, p)) tms,
            List.map (fun (pats, c) -> (List.map GlobStrip.cases_pattern pats, f c)) brs)
  | NLetTuple (nas, (na, rt), b, c) -> NLetTuple (nas, (na, Option.map f rt), f b, f c)
  | NIf (c, (na, rt), b1, b2) -> NIf (f c, (na, Option.map f rt), f b1, f b2)
  | NRec (fk, ids, decls, tys, bodies) ->
    NRec (fk, ids,
          Array.map (List.map (fun (na, b, t) -> (na, Option.map f b, f t))) decls,
          Array.map f tys, Array.map f bodies)
  | NSort s -> NSort (GlobStrip.glob_sort s)
  | NCast (c, k, t) -> NCast (f c, k, f t)
  | (NInt _ | NFloat _ | NString _) as c -> c
  | NArray (t, def, ty) -> NArray (Array.map f t, f def, f ty)

(* The variable metadata (scopes, entry levels, binder sets, instance
   types) holds no location. *)
let interpretation ((vars, c) : interpretation) : interpretation =
  (vars, notation_constr c)
