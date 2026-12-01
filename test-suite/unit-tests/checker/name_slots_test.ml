(* The inventory of the slots of a .vo file that hold a name with a user
   part and a canonical part, or a delta resolver. The walk goes through
   the formats that rocqchk validates a .vo
   file against (checker/values.ml: v_lib, v_libsum, v_opaquetable,
   v_vmlib), through Values.kind, and cuts its recursion at the first
   repeat of a value on the current path: a slot of a module nested in a
   structure, of a term in a term, or of a pattern in a pattern, has the
   path of the outer one's. It lists the path to every node of the sum
   "cst|mind" (a Constant.t or a MutInd.t) and to every node of the tuple
   "delta_resolver". A path is the root's name, then one step for each
   enclosing tuple (name.field) and sum (name#constructor.field, the
   constructor counted among the non-constant ones, as its block tag);
   arrays, lists, options and annotations add no step.

   Two maps classify the paths: cst_rows gives each "cst|mind" path a row
   "A6: every stored part that holds a name", or
   term_leaf (rows A1 to A5); resolver_rows gives each "delta_resolver"
   path its owner rule "Resolvers the walk visits", or
   a resolver the walk does not visit. The test fails for a path that a map lacks, for a map
   entry that no path reaches, for a path that a map holds twice and for a
   row that is not one of those tables'. So a change of the format that
   adds, moves or removes a slot fails here until the maps say which check
   reads it. *)

open OUnit
open Utest
open Coq_checklib

let tests = ref []
let add_test name test = tests := mk_test name (TestCase test) :: !tests

(* {1 The walk} *)

let roots =
  [ ("v_lib", Values.v_lib); ("v_libsum", Values.v_libsum);
    ("v_opaquetable", Values.v_opaquetable); ("v_vmlib", Values.v_vmlib) ]

(* The paths to the "cst|mind" nodes and to the "delta_resolver" nodes, in
   the walk's order. *)
let cst_paths, resolver_paths =
  let csts = ref [] and resolvers = ref [] in
  let rec go ancestors path v =
    if not (List.exists (Values.equal v) ancestors) then begin
      let ancestors = v :: ancestors in
      let here () = String.concat " " (List.rev path) in
      match Values.kind v with
      | Values.Sum ("cst|mind", _, _) -> csts := here () :: !csts
      | Values.Tuple (name, fields) ->
        if String.equal name "delta_resolver" then resolvers := here () :: !resolvers;
        Array.iteri (fun i f -> go ancestors (Printf.sprintf "%s.%d" name i :: path) f) fields
      | Values.Sum (name, _, constructors) ->
        Array.iteri
          (fun c fields ->
            Array.iteri (fun i f -> go ancestors (Printf.sprintf "%s#%d.%d" name c i :: path) f) fields)
          constructors
      | Values.Array v | Values.List v | Values.Opt v | Values.Annot (_, v) -> go ancestors path v
      | Values.Any | Values.Fail _ | Values.Int | Values.String | Values.Int64 | Values.Float64 -> ()
    end
  in
  List.iter (fun (name, v) -> go [] [ name ] v) roots;
  (List.rev !csts, List.rev !resolvers)

(* {1 The rows} *)

(* The rows a "cst|mind" path may have: term_leaf, and the A6 rows below
   (every stored part that holds a name) that a path
   reaches, by their row name or, for a row with none, by its stored
   part. *)
let term_leaf = "a term leaf: rows A1 to A5"
let block_term = "A6-block"
let recarg = "A6-recarg"
let recprim = "A6-recprim"
let proj = "A6-proj"
(* One slot holds the inductive of every stored Register_ind; the two rows
   are the two cases of its value: an inductive of the checked library, an
   inductive of an earlier library. *)
let register_ind = "A6-register-own and A6-register-other"
let register_type = "A6-register-type"
let rules = "A6-rules"
let opaque_sub = "A6-opaque-sub"
let body_code = "A6 table, no check: const_body_code (BCalias, relocations)"
let oracle = "A6 table, no check: conv_oracle keys"
let algebraic = "A6 table, no check: mind_template, mind_reloc_tbl, mod_type_alg"
let resolvers = "A6 table: delta resolvers (the resolver rows below)"

let cst_row_names =
  [ term_leaf; block_term; recarg; recprim; proj; register_ind; register_type; rules; opaque_sub;
    body_code; oracle; algebraic; resolvers ]
(* The rules a "delta_resolver" path may have: the owner rules below
   (the resolvers the walk visits), and unvisited_resolver, a resolver the walk does not visit. *)
let module_body_resolver = "module_body's resolver"
let module_type_body_resolver = "module_type_body's resolver"
let struct_resolver = "module_impl's Struct resolver"
let unvisited_resolver = "substitution_repr's resolvers, which the walk does not visit"

let resolver_row_names = [ module_body_resolver; module_type_body_resolver; struct_resolver; unvisited_resolver ]

(* {1 The maps} *)

(* [at // steps]: the path [at] followed by [steps]. *)
let ( // ) at steps = at ^ " " ^ steps

let entries at l = List.map (fun (p, r) -> (at // p, r)) l

(* The names of a term (a "constr" node) at the path [at]: a Const, an
   Ind, a Construct, a match's inductive, a projection's inductive, each
   with the row [row], and a projection's own name, with the row
   [proj_row] ([row] by default). *)
let term_names ?proj_row at row =
  let proj_row = match proj_row with Some r -> r | None -> row in
  entries at
    [ ("constr#10.0 punivs.0", row); ("constr#11.0 punivs.0 inductive.0", row);
      ("constr#12.0 punivs.0 constructor.0 inductive.0", row);
      ("constr#13.0 case_info.0 inductive.0", row);
      ("constr#16.0 projection.0 projection_repr.0 inductive.0", row);
      ("constr#16.0 projection.0 projection_repr.3", proj_row) ]

(* A term that rocqchk types (a constant's type and body, an opaque proof).
   A projection's own name is row A6-proj there. *)
let checked_term at = term_names ~proj_row:proj at term_leaf

(* A stored term of an inductive block (mind_arity_ctxt, mind_user_arity,
   PrimRecord tys, mind_user_lc, mind_nf_lc, mind_params_ctxt):
   CheckInductive.check_inductive compares it with the rebuilt block by
   Constr.equal (canonical parts only) and then walks every stored term
   with Typeops.check_names (row A6-block). A projection's own
   name is row A6-proj there. *)
let block_checked_term at = term_names ~proj_row:proj at block_term
let rel_decls = [ "rel_declaration#0.1"; "rel_declaration#1.1"; "rel_declaration#1.2" ]
let named_decls = [ "named_declaration#0.1"; "named_declaration#1.1"; "named_declaration#1.2" ]

(* The body of an inlined delta hint of the resolver at the path [at]. *)
let hint_body at = at // "delta_resolver.2 Map.t#0.2 Map.t#0.2 delta_hint#0.1 univ_abstracted.0"

(* The term of a with_declaration (a module_alg_expr's With) of the
   module_expr at the path [at]: under mod_type_alg and typ_expr_alg, which
   rocqchk ignores, or under an Algebraic implementation, which it refuses
   (checker/mod_checking.ml, check_mexpr: "Unsupported 'with' constraint
   in module implementation") before it reads the term. *)
let with_term at = at // "module_expr#0.0 module_alg_expr#2.1 with_declaration#1.1 *.0"

(* The keys of the conversion oracle of the typing_flags at [at]. *)
let oracle_keys at =
  entries (at // "typing_flags.4")
    [ ("oracle.1 Map.t#0.2 Map.t#0.1", oracle);
      ("oracle.2 Map.t#0.2 Map.t#0.1 projection_repr.0 inductive.0", oracle);
      ("oracle.2 Map.t#0.2 Map.t#0.1 projection_repr.3", oracle);
      ("oracle.4 *.1 Set.t#0.1", oracle);
      ("oracle.5 *.1 Set.t#0.1 projection_repr.0 inductive.0", oracle);
      ("oracle.5 *.1 Set.t#0.1 projection_repr.3", oracle) ]

(* A constant field of the structure at [sfb]. Its opaque proof's
   substitutions and cooking information are row A6-opaque-sub. *)
let constant_body sfb =
  let cb i = sfb // "struct_field_body#0.0" // Printf.sprintf "constant_body.%d" i in
  let opaque = cb 2 // "constant_def#2.0" in
  checked_term (cb 3)
  @ checked_term (cb 2 // "constant_def#1.0")
  @ term_names (hint_body (opaque // "opaque#0.0 substitution_repr#0.0 Map.t#0.2")) opaque_sub
  @ List.concat_map
      (fun d -> term_names (opaque // "opaque#0.1 cooking_info.1 abstr_info.0" // d) opaque_sub)
      named_decls
  @ [ (opaque // "opaque#0.1 cooking_info.0 expand_info.0 Map.t#0.2 Map.t#0.1", opaque_sub);
      (opaque // "opaque#0.1 cooking_info.0 expand_info.1 Map.t#0.2 Map.t#0.1", opaque_sub);
      (cb 5 // "pbody_code#0.2 vm_patches.0 vm_reloc#0.0 inductive.0", body_code);
      (cb 5 // "pbody_code#0.2 vm_patches.0 vm_reloc#1.0", body_code);
      (cb 5 // "pbody_code#1.0", body_code) ]
  @ oracle_keys (cb 8)

(* An inductive block field of the structure at [sfb]. *)
let mutual_inductive_body sfb =
  let mib i = sfb // "struct_field_body#1.0" // Printf.sprintf "mutual_inductive_body.%d" i in
  let packet i = mib 0 // Printf.sprintf "one_inductive_body.%d" i in
  List.concat_map (fun d -> block_checked_term (packet 1 // d)) rel_decls
  @ block_checked_term (packet 3)
  @ block_checked_term (packet 4 // "record_info#0.3")
  @ block_checked_term (packet 6)
  @ List.concat_map (fun d -> block_checked_term (packet 10 // "*.0" // d)) rel_decls
  @ block_checked_term (packet 10 // "*.1")
  @ [ (packet 13 // "wf_paths#1.0 recarg#0.0 recarg_type#0.0 inductive.0", recarg);
      (packet 13 // "wf_paths#1.0 recarg#0.0 recarg_type#1.0", recprim) ]
  @ List.concat_map (fun d -> block_checked_term (mib 6 // d)) rel_decls
  @ oracle_keys (mib 12)
(* A rewrite rule field of the structure at [sfb]: each rule's symbol, the
   names of its left-hand side's patterns (a PHSymbol, PHInd or PHConstr
   head; a PECase; a PEProj) and the names of its right-hand side. *)
let rewrite_rules_body sfb =
  let rule = sfb // "struct_field_body#2.0 rewrite_rules_body.0" in
  let lhs = rule // "*.1 rewrite_rule.1 *.1" in
  let heads at =
    entries (at // "pattern_argument#1.0 head*elims.0")
      [ ("head_pattern#2.0", rules); ("head_pattern#3.0 inductive.0", rules);
        ("head_pattern#4.0 constructor.0 inductive.0", rules) ]
  in
  [ (rule // "*.0", rules) ]
  @ heads (lhs // "pattern_elimination#0.0")
  @ [ (lhs // "pattern_elimination#1.0 inductive.0", rules) ]
  @ heads (lhs // "pattern_elimination#1.1")
  @ heads (lhs // "pattern_elimination#1.2")
  @ [ (lhs // "pattern_elimination#2.0 projection_repr.0 inductive.0", rules);
      (lhs // "pattern_elimination#2.0 projection_repr.3", rules) ]
  @ term_names (rule // "*.1 rewrite_rule.2") rules

(* The module type whose fields are at [at] // "module_type_body.<i>": its
   typ_expr_alg and its own resolver. *)
let module_type_body at =
  term_names (with_term (at // "module_type_body.2")) algebraic
  @ term_names (hint_body (at // "module_type_body.3")) resolvers

(* The fields of the structure at [sfb]: its nested modules are the walk's
   repeats of module_body. *)
let struct_fields sfb =
  constant_body sfb @ mutual_inductive_body sfb @ rewrite_rules_body sfb
  @ module_type_body (sfb // "struct_field_body#4.0")

let lib = "v_lib library.0"
let root = lib // "compiled.1"

(* The fields of the library's root module, in its Struct implementation's
   structure and in its NoFunctor signature's. *)
let impl_struc = root // "module_body.0 when_mod_body#0.0 module_impl#1.1 label*sfb.1"
let sign_struc = root // "module_body.1 module_sign#0.0 label*sfb.1"

let cst_rows =
  struct_fields impl_struc
  @ struct_fields sign_struc
  (* the root module's Algebraic implementation, its Struct
     implementation's resolver, its MoreFunctor signature's parameter type,
     its mod_type_alg and its own resolver *)
  @ term_names (with_term (root // "module_body.0 when_mod_body#0.0 module_impl#0.0")) algebraic
  @ term_names (hint_body (root // "module_body.0 when_mod_body#0.0 module_impl#1.0")) resolvers
  @ module_type_body (root // "module_body.1 module_sign#1.1")
  @ term_names (with_term (root // "module_body.2")) algebraic
  @ term_names (hint_body (root // "module_body.3")) resolvers
  (* the library's stored registrations *)
  @ [ (lib // "compiled.6 retro_action#0.1 inductive.0", register_ind);
      (lib // "compiled.6 retro_action#1.1", register_type) ]
  (* the table of opaque proofs *)
  @ checked_term "v_opaquetable *.0 *.0"

let resolver_rows =
  let substitution sfb =
    sfb // "struct_field_body#0.0 constant_body.2 constant_def#2.0 opaque#0.0 substitution_repr#0.0 Map.t#0.2"
  in
  [ (root // "module_body.3", module_body_resolver);
    (root // "module_body.0 when_mod_body#0.0 module_impl#1.0", struct_resolver);
    (root // "module_body.1 module_sign#1.1 module_type_body.3", module_type_body_resolver);
    (impl_struc // "struct_field_body#4.0 module_type_body.3", module_type_body_resolver);
    (sign_struc // "struct_field_body#4.0 module_type_body.3", module_type_body_resolver);
    (substitution impl_struc, unvisited_resolver);
    (substitution sign_struc, unvisited_resolver) ]

(* {1 The checks} *)

let lines l = String.concat "" (List.map (fun s -> "\n  " ^ s) l)

(* The tests of the map [rows] of the paths [paths] to [what] nodes, whose
   rows must be among [names]. *)
let check what paths rows names =
  let mem p = List.mem_assoc p rows in
  add_test (Printf.sprintf "every %s path has a row" what) (fun () ->
      let missing = List.filter (fun p -> not (mem p)) paths in
      assert_bool
        (Printf.sprintf "%d of the %d %s paths have no row:%s" (List.length missing)
           (List.length paths) what (lines missing))
        (missing = []));
  add_test (Printf.sprintf "every %s map entry is a path" what) (fun () ->
      let stale = List.filter (fun (p, _) -> not (List.mem p paths)) rows in
      assert_bool
        (Printf.sprintf "%d %s map entries are no path:%s" (List.length stale) what
           (lines (List.map fst stale)))
        (stale = []));
  add_test (Printf.sprintf "no %s path has two rows" what) (fun () ->
      let twice = List.filter (fun (p, _) -> List.length (List.filter (fun (q, _) -> q = p) rows) > 1) rows in
      assert_bool
        (Printf.sprintf "%s map entries for one path:%s" what (lines (List.map fst twice)))
        (twice = []));
  add_test (Printf.sprintf "every %s row is a row of the table above" what) (fun () ->
      let unknown = List.filter (fun (_, r) -> not (List.mem r names)) rows in
      assert_bool
        (Printf.sprintf "%s map entries with an unknown row:%s" what
           (lines (List.map (fun (p, r) -> p ^ " -> " ^ r) unknown)))
        (unknown = []))

let () =
  let show what paths rows =
    Printf.printf "%d %s paths, %d map entries\n" (List.length paths) what (List.length rows);
    List.iter
      (fun p ->
        Printf.printf "%s\t%s\t%s\n" what p
          (match List.assoc_opt p rows with Some r -> r | None -> "NO ROW"))
      paths
  in
  show "cst|mind" cst_paths cst_rows;
  show "delta_resolver" resolver_paths resolver_rows;
  flush stdout;
  check "cst|mind" cst_paths cst_rows cst_row_names;
  check "delta_resolver" resolver_paths resolver_rows resolver_row_names

let () = run_tests __FILE__ (open_log_out_ch __FILE__) (List.rev !tests)
