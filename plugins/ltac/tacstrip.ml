(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** Typed location stripping of Ltac1 tactics, for the objects that a library
    compiled with [rocq compile -write-interface] stores. Same traversal as
    [Tacsubst], but every location is reached. A stored object holds
    globalized tactics, and raw ones inside a [constr_expr]. *)

open Locus
open Tactypes
open Tacexpr

let leaf = LocStrip.leaf

let int_or_var x = GlobStrip.or_var (fun (n : int) -> n) x

(* What differs between the raw and the globalized tactics. *)
type 'a strippers = {
  trm : 'trm -> 'trm;
  pat : 'pat -> 'pat;
  red_pat : 'rpat -> 'rpat;
  reference : 'ref -> 'ref;
  red_expr :
    ('trm, 'cst, 'rpat, int or_var, 'lev Redexpr.user_red_expr) Genredexpr.red_expr_gen ->
    ('trm, 'cst, 'rpat, int or_var, 'lev Redexpr.user_red_expr) Genredexpr.red_expr_gen;
  generic : 'lev Genarg.generic_argument -> 'lev Genarg.generic_argument;
  tac : 'tacexpr -> 'tacexpr;
}
constraint 'a = <
    term:'trm;
    dterm:'trm;
    pattern:'pat;
    red_pattern:'rpat;
    constant:'cst;
    reference:'ref;
    name:Names.lident;
    occvar:int or_var;
    tacexpr:'tacexpr;
    level:'lev
>

let quantified_hypothesis = function
  | AnonHyp n -> AnonHyp n
  | NamedHyp id -> NamedHyp (leaf id)

let bindings trm = function
  | ImplicitBindings l -> ImplicitBindings (List.map trm l)
  | ExplicitBindings l ->
    ExplicitBindings
      (List.map (LocStrip.cast (fun (h, c) -> (quantified_hypothesis h, trm c))) l)
  | NoBindings -> NoBindings

let with_bindings trm (c, bl) = (trm c, bindings trm bl)

let with_bindings_arg trm (clear, c) = (clear, with_bindings trm c)

let rec intro_pattern trm p = LocStrip.cast (intro_pattern_expr trm) p

and intro_pattern_expr trm = function
  | IntroForthcoming b -> IntroForthcoming b
  | IntroNaming n -> IntroNaming n
  | IntroAction a -> IntroAction (intro_pattern_action trm a)

and intro_pattern_action trm = function
  | IntroWildcard -> IntroWildcard
  | IntroOrAndPattern p -> IntroOrAndPattern (or_and_intro_pattern_expr trm p)
  | IntroInjection l -> IntroInjection (List.map (intro_pattern trm) l)
  | IntroApplyOn (c, p) -> IntroApplyOn (LocStrip.cast trm c, intro_pattern trm p)
  | IntroRewrite b -> IntroRewrite b

and or_and_intro_pattern_expr trm = function
  | IntroOrPattern ll -> IntroOrPattern (List.map (List.map (intro_pattern trm)) ll)
  | IntroAndPattern l -> IntroAndPattern (List.map (intro_pattern trm) l)

let or_and_intro_pattern trm p =
  GlobStrip.or_var (LocStrip.cast (or_and_intro_pattern_expr trm)) p

let destruction_arg trm (clear, c) =
  let c = match c with
    | Tactics.ElimOnConstr c -> Tactics.ElimOnConstr (with_bindings trm c)
    | Tactics.ElimOnIdent id -> Tactics.ElimOnIdent (leaf id)
    | Tactics.ElimOnAnonHyp n -> Tactics.ElimOnAnonHyp n
  in
  (clear, c)

let message_token = function
  | MsgString s -> MsgString s
  | MsgInt n -> MsgInt n
  | MsgIdent id -> MsgIdent (leaf id)

let may_eval lv = function
  | ConstrTerm c -> ConstrTerm (lv.trm c)
  | ConstrEval (r, c) -> ConstrEval (lv.red_expr r, lv.trm c)
  | ConstrContext (id, c) -> ConstrContext (leaf id, lv.trm c)
  | ConstrTypeOf c -> ConstrTypeOf (lv.trm c)

let match_pattern pat = function
  | Term p -> Term (pat p)
  | Subterm (ido, p) -> Subterm (ido, pat p)

let match_context_hyps pat = function
  | Hyp (na, mp) -> Hyp (leaf na, match_pattern pat mp)
  | Def (na, mv, mp) -> Def (leaf na, match_pattern pat mv, match_pattern pat mp)

let inversion_strength trm = function
  | NonDepInversion (k, ids, p) ->
    NonDepInversion (k, List.map leaf ids, Option.map (or_and_intro_pattern trm) p)
  | DepInversion (k, c, p) ->
    DepInversion (k, Option.map trm c, Option.map (or_and_intro_pattern trm) p)
  | InversionUsing (c, ids) -> InversionUsing (trm c, List.map leaf ids)

let clause cl = GlobStrip.clause_expr leaf cl

let induction_clause trm (c, (eqn, as_), cl) =
  (destruction_arg trm c,
   (Option.map leaf eqn, Option.map (or_and_intro_pattern trm) as_),
   Option.map clause cl)

let atomic (lv : 'a strippers) (t : 'a gen_atomic_tactic_expr) : 'a gen_atomic_tactic_expr =
  let trm = lv.trm in
  match t with
  | TacIntroPattern (ev, l) -> TacIntroPattern (ev, List.map (intro_pattern trm) l)
  | TacApply (a, ev, cb, cl) ->
    TacApply (a, ev, List.map (with_bindings_arg trm) cb,
              List.map (fun (na, p) -> (leaf na, Option.map (intro_pattern trm) p)) cl)
  | TacElim (ev, cb, cbo) ->
    TacElim (ev, with_bindings_arg trm cb, Option.map (with_bindings trm) cbo)
  | TacCase (ev, cb) -> TacCase (ev, with_bindings_arg trm cb)
  | TacMutualFix (id, n, l) ->
    TacMutualFix (id, n, List.map (fun (id, n, c) -> (id, n, trm c)) l)
  | TacMutualCofix (id, l) ->
    TacMutualCofix (id, List.map (fun (id, c) -> (id, trm c)) l)
  | TacAssert (ev, b, otac, p, c) ->
    TacAssert (ev, b, Option.map (Option.map lv.tac) otac,
               Option.map (intro_pattern trm) p, trm c)
  | TacGeneralize cl ->
    TacGeneralize
      (List.map (fun ((occs, c), na) -> ((GlobStrip.occurrences_expr occs, trm c), na)) cl)
  | TacLetTac (ev, na, c, cl, b, eqpat) ->
    TacLetTac (ev, na, trm c, clause cl, b, Option.map leaf eqpat)
  | TacInductionDestruct (isrec, ev, (l, el)) ->
    TacInductionDestruct
      (isrec, ev, (List.map (induction_clause trm) l, Option.map (with_bindings trm) el))
  | TacReduce (r, cl) -> TacReduce (lv.red_expr r, clause cl)
  | TacChange (check, op, c, cl) ->
    TacChange (check, Option.map lv.red_pat op, trm c, clause cl)
  | TacRewrite (ev, l, cl, by) ->
    TacRewrite (ev, List.map (fun (b, m, c) -> (b, m, with_bindings_arg trm c)) l,
                clause cl, Option.map lv.tac by)
  | TacInversion (s, h) -> TacInversion (inversion_strength trm s, quantified_hypothesis h)

let rec tactic (lv : 'a strippers) (t : 'a gen_tactic_expr) : 'a gen_tactic_expr =
  LocStrip.cast (tactic_r lv) t

and tactic_r : 'a strippers -> 'a gen_tactic_expr_r -> 'a gen_tactic_expr_r = fun lv t ->
  let tac = tactic lv in
  match t with
  | TacAtom t -> TacAtom (atomic lv t)
  | TacThen (t1, t2) -> TacThen (tac t1, tac t2)
  | TacDispatch tl -> TacDispatch (List.map tac tl)
  | TacExtendTac (tf, t, tl) ->
    TacExtendTac (Array.map tac tf, tac t, Array.map tac tl)
  | TacThens (t, tl) -> TacThens (tac t, List.map tac tl)
  | TacThens3parts (t1, tf, t2, tl) ->
    TacThens3parts (tac t1, Array.map tac tf,
                    tac t2, Array.map tac tl)
  | TacFirst l -> TacFirst (List.map tac l)
  | TacSolve l -> TacSolve (List.map tac l)
  | TacTry t -> TacTry (tac t)
  | TacOr (t1, t2) -> TacOr (tac t1, tac t2)
  | TacOnce t -> TacOnce (tac t)
  | TacExactlyOnce t -> TacExactlyOnce (tac t)
  | TacIfThenCatch (t, tt, te) ->
    TacIfThenCatch (tac t, tac tt, tac te)
  | TacOrelse (t1, t2) -> TacOrelse (tac t1, tac t2)
  | TacDo (n, t) -> TacDo (int_or_var n, tac t)
  | TacTimeout (n, t) -> TacTimeout (int_or_var n, tac t)
  | TacTime (s, t) -> TacTime (s, tac t)
  | TacRepeat t -> TacRepeat (tac t)
  | TacProgress t -> TacProgress (tac t)
  | TacAbstract (t, ido) -> TacAbstract (tac t, ido)
  | TacId l -> TacId (List.map message_token l)
  | TacFail (g, n, l) -> TacFail (g, int_or_var n, List.map message_token l)
  | TacLetIn (r, l, t) ->
    TacLetIn (r, List.map (fun (na, a) -> (leaf na, tactic_arg lv a)) l, tac t)
  | TacMatch (lz, t, rules) -> TacMatch (lz, tac t, List.map (match_rule lv) rules)
  | TacMatchGoal (lz, lr, rules) -> TacMatchGoal (lz, lr, List.map (match_rule lv) rules)
  | TacFun (vars, body) -> TacFun (vars, tac body)
  | TacArg a -> TacArg (tactic_arg lv a)
  | TacSelect (s, t) -> TacSelect (s, tac t)
  | TacML (e, l) -> TacML (e, List.map (tactic_arg lv) l)
  | TacAlias (kn, l) -> TacAlias (kn, List.map (tactic_arg lv) l)

and tactic_arg : 'a strippers -> 'a gen_tactic_arg -> 'a gen_tactic_arg = fun lv a ->
  match a with
  | TacGeneric (q, arg) -> TacGeneric (q, lv.generic arg)
  | ConstrMayEval c -> ConstrMayEval (may_eval lv c)
  | Reference r -> Reference (lv.reference r)
  | TacCall c ->
    TacCall (LocStrip.cast (fun (f, l) -> (lv.reference f, List.map (tactic_arg lv) l)) c)
  | TacFreshId l -> TacFreshId (List.map (GlobStrip.or_var (fun (s : string) -> s)) l)
  | Tacexp t -> Tacexp (lv.tac t)
  | TacPretype c -> TacPretype (lv.trm c)
  | TacNumgoals -> TacNumgoals

and match_rule lv = function
  | Pat (hyps, mp, t) ->
    Pat (List.map (match_context_hyps lv.pat) hyps, match_pattern lv.pat mp, tactic lv t)
  | All t -> All (tactic lv t)

let rec glob : g_dispatch strippers = {
  trm = ConstrStrip.glob_constr_and_expr;
  pat = ConstrStrip.glob_constr_pattern_and_expr;
  red_pat = ConstrStrip.glob_constr_and_expr;
  reference = (fun r -> GlobStrip.or_var (LocStrip.located (fun kn -> kn)) r);
  red_expr = Redexpr.strip_glob_red_expr;
  generic = Genstrip.generic_strip;
  tac = (fun t -> tactic glob t);
}

let rec raw : r_dispatch strippers = {
  trm = ConstrStrip.constr_expr;
  pat = ConstrStrip.constr_expr;
  red_pat = ConstrStrip.constr_expr;
  reference = LocStrip.leaf;
  red_expr = Redexpr.strip_raw_red_expr;
  generic = Genstrip.generic_raw_strip;
  tac = (fun t -> tactic raw t);
}

let strip_tactic t = tactic glob t

(** Registering *)

let () =
  let open Tacarg in
  let register wit ~raw ~glob =
    Genstrip.register_raw_strip0 wit raw;
    Genstrip.register_strip0 wit glob
  in
  let r = raw.trm and g = glob.trm in
  register wit_intropattern ~raw:(intro_pattern r) ~glob:(intro_pattern g) [@warning "-3"];
  register wit_simple_intropattern ~raw:(intro_pattern r) ~glob:(intro_pattern g);
  register wit_quant_hyp ~raw:quantified_hypothesis ~glob:quantified_hypothesis;
  register wit_constr_with_bindings ~raw:(with_bindings r) ~glob:(with_bindings g);
  register wit_open_constr_with_bindings ~raw:(with_bindings r) ~glob:(with_bindings g);
  register wit_bindings ~raw:(bindings r) ~glob:(bindings g);
  register wit_tactic ~raw:(tactic raw) ~glob:strip_tactic;
  register wit_ltac_in_term ~raw:(tactic raw) ~glob:(fun (used, t) -> (used, strip_tactic t));
  register wit_ltac ~raw:(tactic raw) ~glob:strip_tactic;
  register wit_destruction_arg ~raw:(destruction_arg r) ~glob:(destruction_arg g)
