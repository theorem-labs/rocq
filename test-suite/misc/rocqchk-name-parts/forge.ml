(* Forge the .vo files of misc/rocqchk_name_parts.sh: give one name that a
   term holds (a leaf: see the type leaf of misc/rocqchk_forge_lib.ml)
   another user half, canonical half, index, field or stored hash, or give
   one name that another stored part holds (row A6: a recursive-argument
   tree, a rewrite rule, a Register_ind action) another half. The
   helpers, and the value layouts they rely on, are those of
   misc/rocqchk_forge_lib.ml.

   DECL is a declaration, as decl_of_string reads it: a field of the
   library (t), or one that steps reach (T:MT/t, a field of the module type
   MT; F:F/t, of the body of the functor F; P:FP/t, of the type of the first
   parameter of the functor FP; S:M/t, of the Struct implementation of the
   module M; M:Sm/o, of the module Sm). WHERE is type, body, opaque or
   lc<k> (decl_edits). KIND is const, ind, construct, projind, projname or
   case, and LABEL the label of the user half of the leaf's name. The leaf is
   the Nth (from 1) of KIND whose name has a user half labelled LABEL, in the
   order of map_constr, counted over the terms of WHERE (each of
   mind_user_lc and mind_nf_lc on its own for lc<k>). Each command but count
   writes OUT only when every term holds that leaf, and prints, for each
   term, one line

     forging DECL WHERE (TERM): KIND leaf N of M labelled LABEL: BEFORE -> AFTER

   where BEFORE and AFTER are the leaf's name as user="U" canonical="C", its
   halves as rocqchk prints them (rocq_kn_to_string), quoted as
   CheckNames.quote quotes them, then the field that int changes.

   Commands:
     forge.ml leaf SRC OUT DECL WHERE KIND LABEL N USER CANONICAL [DONOR]
       the leaf gets the user half USER and the canonical half CANONICAL:
       = keeps the leaf's own half; a label is the kernel name, hash
       included, labelled so that a constant of the structure of DECL in
       DONOR (SRC by default) names, a constant for const and projname, a
       mutual inductive (in an Ind node) for the other kinds, in the module
       path of the leaf's user half (find_kn). DONOR is a library compiled
       at the same file name and logical path, so its kernel names are
       those of SRC. When USER and CANONICAL are one label, the name is
       Same of that kernel name;
     forge.ml int SRC OUT DECL WHERE KIND LABEL N FIELD VALUE
       the leaf's integer FIELD becomes VALUE: index (the inductive's
       index in its block: ind, construct, projind, projname, case),
       constructor (construct, from 1), npars and arg (projind, projname:
       the projection's number of parameters and its field, from 0);
     forge.ml hash SRC OUT DECL WHERE KIND LABEL N user|canonical DELTA
       the leaf's name becomes Dual of its halves, the user (or canonical)
       half with its stored hash plus DELTA;
     forge.ml count SRC DECL WHERE KIND LABEL
       prints "leaves: M", the number of leaves of KIND labelled LABEL in
       the terms of WHERE, and writes nothing;
     forge.ml recarg SRC OUT DECL KIND LABEL N USER CANONICAL
       the Nth name of KIND labelled LABEL in the recursive-argument trees
       (mind_recargs) of the packets of the inductive DECL, packet by
       packet in the order of map_recarg_sites, gets the halves USER and
       CANONICAL as leaf gives them (from SRC). KIND is ind, the inductive
       of a RecArgInd label, or const, the constant of a RecArgPrim label;
     forge.ml rules SRC OUT DECL PART KIND LABEL N USER CANONICAL
       the same in the rewrite rules DECL, rule by rule: PART symbol, the
       rules' symbols (KIND const); lhs, the names of their left-hand
       sides' patterns (map_elim; KIND const for PHSymbol, ind for PHInd,
       construct for PHConstr, case for PECase, projind and projname for
       PEProj); rhs, the leaves of their right-hand sides;
     forge.ml register SRC OUT USER CANONICAL
       the one stored Register_ind action whose mutual inductive has the
       user half USER gets the canonical half CANONICAL. USER and
       CANONICAL are full names, as rocqchk prints them (NP.Lib.N.B), of
       inductives that a constant of the library names, in its modules
       too (struc_constants), which gives their kernel names;
     forge.ml client CLIENT.vo LIB.vo LIB_DIRPATH OUT.vo
       writes OUT.vo, CLIENT.vo with the library segment's checksum of
       LIB.vo recorded as the dependency LIB_DIRPATH's (client in
       misc/rocqchk_forge_lib.ml).

   recarg and rules print one line

     forging WHAT: KIND name N of M labelled LABEL: BEFORE -> AFTER

   and register one line

     forging register: the Register_ind of USER: BEFORE -> AFTER

   with BEFORE and AFTER as above; each writes OUT only when it found the
   name. *)

#use "./misc/rocqchk_forge_lib.ml";;
(* forge_nth ~src ~dst DECL WHERE KIND LABEL N editor extra: write [dst],
   [src] with each term of WHERE rewritten by its own [editor kind] (an
   editor of the Nth leaf of KIND labelled LABEL: nth_leaf_editor), and
   print each change, the name and [extra kind site]. [dst] is written only
   when every term holds the leaf. *)
let forge_nth ~src ~dst decl_s where kind_s label nth editor extra =
  let decl = decl_of_string decl_s and kind = leaf_of_string kind_s in
  let results = ref [] in
  let mk what =
    let edit, result = editor kind in
    results := (what, result) :: !results;
    edit
  in
  let describe site = show_name (leaf_name kind site) ^ extra kind site in
  with_unchecked dst (fun unchecked ->
    edit_decl ~src ~dst:unchecked decl where mk;
    let changes = List.rev_map (fun (what, result) -> (what, result ())) !results in
    List.iter
      (fun (what, (before, after, n)) ->
        say "forging %s %s (%s): %s leaf %d of %d labelled %s: %s -> %s" decl_s where what kind_s
          nth n label (describe before) (describe after))
      changes)

let no_extra _ _ = ""

let names_of_kind = function
  | Const_leaf | Proj_name -> cb_constants
  | Ind_leaf | Construct_leaf | Proj_ind | Case_ind -> cb_inductives

(* The (user, canonical) halves that USER and CANONICAL give the name [n]
   of a leaf of [kind], as forge.ml leaf takes them: = keeps [n]'s own
   half; a full name (with a dot) names the kernel name with that printed
   name among the names of [kind] that a constant of [struc] (lazy) names;
   a bare label names the kernel name with that label in the module path
   of [n]'s user half. *)
let renamed struc user canonical kind n =
  let u, c = halves "the leaf's name" n in
  let named lbl =
    if String.contains lbl '.' then
      let all = struc_constants ~names:(names_of_kind kind) [] (Lazy.force struc) in
      match List.find_opt (fun x -> String.equal (rocq_kn_to_string (cst_user x)) lbl) all with
      | Some x -> cst_user x
      | None -> fail "no declaration %s is mentioned there" lbl
    else
      find_kn ~names:(names_of_kind kind) (Lazy.force struc) ~label:lbl
        ~in_mp:(fun m -> mp_compare m (kn_mp u) = 0)
  in
  match user, canonical with
  | "=", "=" -> (u, c)
  | "=", lbl -> (u, named lbl)
  | lbl, "=" -> (named lbl, c)
  | lu, lc when String.equal lu lc -> let kn = named lu in (kn, kn)
  | lu, lc -> (named lu, named lc)
let leaf ~src ~dst decl_s where kind_s label nth user canonical donor =
  let steps, _ = decl_of_string decl_s in
  let struc = lazy (struc_at steps (root_struc (library_value donor))) in
  forge_nth ~src ~dst decl_s where kind_s label nth
    (fun kind -> nth_leaf_namer kind label nth (renamed struc user canonical kind))
    no_extra

let int_path kind fld =
  match kind, fld with
  | (Ind_leaf | Case_ind), "index" -> [ 0; 1 ]
  | Construct_leaf, "constructor" -> [ 0; 1 ]
  | (Construct_leaf | Proj_ind | Proj_name), "index" -> [ 0; 0; 1 ]
  | (Proj_ind | Proj_name), "npars" -> [ 0; 1 ]
  | (Proj_ind | Proj_name), "arg" -> [ 0; 2 ]
  | _ -> fail "a %s leaf has no integer field %s" (leaf_to_string kind) fld

let int_field ~src ~dst decl_s where kind_s label nth fld value =
  let editor kind = nth_leaf_editor kind label nth (upd_path (int_path kind fld) (fun _ -> Obj.repr value)) in
  let extra kind site = Printf.sprintf " %s=%d" fld (to_int (get_path (int_path kind fld) site)) in
  forge_nth ~src ~dst decl_s where kind_s label nth editor extra

let hash ~src ~dst decl_s where kind_s label nth part delta =
  let parts n =
    let u, c = halves "the leaf's name" n in
    match part with
    | "user" -> (with_hash (kn_hash u + delta) u, c)
    | "canonical" -> (u, with_hash (kn_hash c + delta) c)
    | p -> fail "PART is user or canonical, not %s" p
  in
  let extra kind site =
    let u, c = halves "the leaf's name" (leaf_name kind site) in
    Printf.sprintf " hashes=%d,%d" (kn_hash u) (kn_hash c)
  in
  forge_nth ~src ~dst decl_s where kind_s label nth (fun kind -> nth_leaf_namer kind label nth parts) extra

let count src decl_s where kind_s label =
  let kind = leaf_of_string kind_s in
  let n =
    List.fold_left
      (fun n (_, t) -> n + List.length (leaves kind label t))
      0
      (decl_terms src (decl_of_string decl_s) where)
  in
  say "leaves: %d" n

(* {1 Row A6: names that other stored parts hold} *)

(* forge_site ~src ~dst what (steps, name) KIND LABEL N USER CANONICAL
   walk: write [dst], [src] whose library segment [walk visit] rewrites,
   where [visit] renames the Nth name of KIND labelled LABEL as leaf does,
   with names from the structure that [steps] reach; print the change.
   Nothing is written when [walk] met no such name. *)
let forge_site ~src ~dst what (steps, _) kind_s label nth user canonical walk =
  let kind = leaf_of_string kind_s in
  let struc = lazy (struc_at steps (root_struc (library_value src))) in
  let visit, result =
    nth_site_editor ~noun:"names" kind label nth
      (upd_path (leaf_path kind) (fun n ->
           let u, c = renamed struc user canonical kind n in
           name_of u c))
  in
  rewrite_vo ~src ~dst [ ("library", fun disk -> let disk = walk visit disk in ignore (result ()); disk) ];
  let before, after, n = result () in
  say "forging %s: %s name %d of %d labelled %s: %s -> %s" what kind_s nth n label
    (show_name (leaf_name kind before)) (show_name (leaf_name kind after))

(* Copy-on-write map of [f kind site] over the labels of a
   recursive-argument tree (mind_recargs, a wf_paths: Param (tag 0) [int;
   int] | Node (tag 1) [recarg; array of arrays of wf_paths] | Rec (tag 2)
   [int; array of wf_paths]; a recarg is Norec (the integer 0) | Mrec (tag
   0) [recarg_type]; a recarg_type is Mrec (tag 0) [inductive] |
   NestedPrimitive (tag 1) [constant]), depth first: the site of a RecArgInd
   label is its recarg_type block, Mrec (tag 0) [inductive], with an Ind
   leaf's layout; that of a RecArgPrim label, NestedPrimitive (tag 1)
   [constant], with a Const leaf's. *)
let rec map_recarg_sites f wfp =
  match tag wfp with
  | 0 -> wfp
  | 1 ->
    let recarg ra =
      if Obj.is_int ra then ra
      else upd 0 (fun rt -> f (if tag rt = 0 then Ind_leaf else Const_leaf) rt) ra
    in
    wfp |> upd 0 recarg |> upd 1 (map_array (map_array (map_recarg_sites f)))
  | 2 -> upd 1 (map_array (map_recarg_sites f)) wfp
  | t -> fail "wf_paths tag %d" t

let recarg ~src ~dst decl_s kind label nth user canonical =
  let (steps, name) as decl = decl_of_string decl_s in
  forge_site ~src ~dst (decl_s ^ " recargs") decl kind label nth user canonical (fun visit ->
      in_struc steps (ind_edit name (upd 0 (map_array (upd 13 (map_recarg_sites visit))))))

(* Copy-on-write map of [f kind site] over the names of the patterns of a
   rewrite rule's left-hand side (kernel/declarations.mli,
   checker/values.ml). A head_pattern is PHRel (tag 0) | PHSort (1) |
   PHSymbol (2) [constant; mask] | PHInd (3) [inductive; mask] | PHConstr
   (4) [constructor; mask] | PHInt (5) | PHFloat (6) | PHString (7) |
   PHLambda (8) [array of pattern_argument; head_elimination] | PHProd (9)
   [array of pattern_argument; pattern_argument]; a pattern_elimination is
   PEApp (0) [array of pattern_argument] | PECase (1) [inductive;
   pattern_argument; array of pattern_argument] | PEProj (2)
   [projection_repr]; a pattern_argument is EHoleIgnored (the integer 0) |
   EHole (tag 0) [int] | ERigid (tag 1) [head_elimination]; a
   head_elimination is (head_pattern, list of pattern_elimination). The
   sites have a leaf's layout: PHSymbol a Const leaf's, PHInd an Ind
   leaf's, PHConstr a Construct leaf's, PECase a Case leaf's, PEProj a
   Proj leaf's (Proj_ind, then Proj_name). The order: a head, then its
   eliminations; a PECase's inductive, then its return clause and its
   branches. *)
let rec map_patarg f a = if Obj.is_int a || tag a = 0 then a else upd 0 (map_head_elim f) a

and map_head_elim f he = he |> upd 0 (map_hpattern f) |> upd 1 (map_list (map_elim f))

and map_hpattern f h =
  match tag h with
  | 2 -> f Const_leaf h
  | 3 -> f Ind_leaf h
  | 4 -> f Construct_leaf h
  | 8 -> h |> upd 0 (map_array (map_patarg f)) |> upd 1 (map_head_elim f)
  | 9 -> h |> upd 0 (map_array (map_patarg f)) |> upd 1 (map_patarg f)
  | _ -> h

and map_elim f e =
  match tag e with
  | 0 -> upd 0 (map_array (map_patarg f)) e
  | 1 -> f Case_ind e |> upd 1 (map_patarg f) |> upd 2 (map_array (map_patarg f))
  | 2 -> f Proj_name (f Proj_ind e)
  | t -> fail "pattern_elimination tag %d" t

(* A rewrite_rules_body's field 0 is the list of (symbol, rewrite_rule)
   pairs; a rewrite_rule is [nvars; (instance mask, list of
   pattern_elimination); right-hand side]. The site of a symbol is its pair,
   with a Const leaf's layout. *)
let rules ~src ~dst decl_s part kind label nth user canonical =
  let (steps, name) as decl = decl_of_string decl_s in
  let rule visit pair =
    match part with
    | "symbol" -> visit Const_leaf pair
    | "lhs" -> upd 1 (upd 1 (upd 1 (map_list (map_elim visit)))) pair
    | "rhs" -> upd 1 (upd 2 (map_leaves visit)) pair
    | p -> fail "PART is symbol, lhs or rhs, not %s" p
  in
  forge_site ~src ~dst (decl_s ^ " rules " ^ part) decl kind label nth user canonical (fun visit ->
      in_struc steps (fun s -> rules_update s name (upd 0 (map_list (rule visit)))))

let register ~src ~dst user canonical =
  let edit disk =
    let inds = struc_constants ~names:cb_inductives [] (root_struc disk) in
    let can =
      match List.find_opt (fun m -> String.equal (rocq_kn_to_string (cst_user m)) canonical) inds with
      | Some m -> cst_user m
      | None -> fail "no constant of the library names an inductive %s" canonical
    in
    let changes = ref [] in
    let action a =
      if Obj.is_int a || tag a <> 0 then a
      else
        upd 1
          (upd 0 (fun m ->
               let u, _ = halves "a Register_ind action's mutual inductive" m in
               if String.equal (rocq_kn_to_string u) user then begin
                 let m' = name_of u can in
                 changes := (m, m') :: !changes;
                 m'
               end
               else m))
          a
    in
    let disk = with_retro (map_list action (retro_of disk)) disk in
    match !changes with
    | [ (m, m') ] ->
      say "forging register: the Register_ind of %s: %s -> %s" user (show_name m) (show_name m');
      disk
    | l -> fail "%d stored Register_ind actions have the user half %s, not one" (List.length l) user
  in
  rewrite_vo ~src ~dst [ ("library", edit) ]

(* Pad packet 0's PrimRecord projections array of inductive [ind_name] in
   [struc] with [extra_label], leaving relevances and tys unchanged; set
   [orig_len] to the original length and [new_len] to the padded length, and
   return the padded structure. *)
let pad_record_projections ind_name extra_label ~orig_len ~new_len struc =
  packet0_edit ind_name
    (prim_record_update ind_name
       (upd 1
          (fun a ->
            let n = size a in
            orig_len := n; new_len := n + 1;
            block 0 (Array.init (n + 1) (fun i -> if i < n then field a i else Obj.repr extra_label)))))
    struc

(* Forge A7-proj-array: lengthen [ind_name]'s PrimRecord projections array
   by [extra_label] and set the Nth projname leaf labelled [label] in
   [decl_s]'s [where] to arg [value]. *)
let proj_array ~src ~dst ind_name decl_s where label nth extra_label value =
  let decl = decl_of_string decl_s and kind = Proj_name in
  let results = ref [] and orig_len = ref 0 and new_len = ref 0 in
  let editor () =
    nth_leaf_editor kind label nth (upd_path (int_path kind "arg") (fun _ -> Obj.repr value))
  in
  let mk what =
    let edit, result = editor () in
    results := (what, result) :: !results;
    edit
  in
  let pad = in_struc [] (pad_record_projections ind_name extra_label ~orig_len ~new_len) in
  let term_edits = decl_edits src decl where mk in
  let edits =
    match List.assoc_opt "library" term_edits with
    | Some lib_edit ->
      List.map (fun (seg, f) -> if String.equal seg "library" then (seg, fun d -> lib_edit (pad d)) else (seg, f))
        term_edits
    | None -> ("library", pad) :: term_edits
  in
  let describe len site =
    Printf.sprintf "%s arg=%d projections=%d" (show_name (leaf_name kind site))
      (to_int (get_path (int_path kind "arg") site)) len
  in
  with_unchecked dst (fun unchecked ->
    rewrite_vo ~src ~dst:unchecked edits;
    let changes = List.rev_map (fun (what, result) -> (what, result ())) !results in
    List.iter
      (fun (what, (before, after, n)) ->
        say "forging %s+%s %s (%s): projname leaf %d of %d labelled %s: %s -> %s" ind_name decl_s where
          what nth n label (describe !orig_len before) (describe !new_len after))
      changes)

(* Forge A7-proj-relabel: replace the [nth] (from 1) label of packet 0's
   PrimRecord projections array of inductive [ind_name] in [src] with
   [new_label], keeping the array's length, relevances and tys. The rebuilt
   record recomputes the honest labels (to_entry carries only the record's
   id), so check_same_record refuses the file. Print the label before and
   after. *)
let relabel_proj ~src ~dst ind_name nth new_label =
  let before = ref "" and len = ref 0 in
  let relabel a =
    len := size a;
    if nth < 1 || nth > !len then
      fail "%s's projections array has %d labels, no number %d" ind_name !len nth;
    before := to_str (field a (nth - 1));
    set (nth - 1) (Obj.repr new_label) a
  in
  rewrite_vo ~src ~dst
    [ ("library", in_struc [] (packet0_edit ind_name (prim_record_update ind_name (upd 1 relabel)))) ];
  say "forging %s projection %d of %d: %S -> %S" ind_name nth !len !before new_label

(* Forge A6-block-boom: in [src] (a6block/Lib.vo), give T's mind_nf_lc.(0)
   leaf g the user half NP.Lib.A.g (keeping canonical half NP.Lib.g), and
   rewrite boom's declared type and match return clause from True to False
   so that boom : False := match K I return False with K h => h end. *)
let boom ~src ~dst =
  let struc = lazy (root_struc (library_value src)) in
  let nf_edit, nf_res =
    nth_leaf_namer Const_leaf "g" 1 (renamed struc "NP.Lib.A.g" "=" Const_leaf)
  in
  let ty_edit, ty_res =
    nth_leaf_namer Ind_leaf "True" 1 (renamed struc "False" "False" Ind_leaf)
  in
  let bd_edit, bd_res =
    nth_leaf_namer Ind_leaf "True" 1 (renamed struc "False" "False" Ind_leaf)
  in
  let edit =
    in_struc []
      (fun s ->
         let s =
           packet0_edit "T"
             (upd 10 (upd 0 (fun c -> c |> upd 0 (map_rel_context nf_edit) |> upd 1 nf_edit)))
             s
         in
         constant_update s "boom" (fun cb ->
             ignore (def_body "boom" cb);
             cb |> upd 3 ty_edit |> upd 2 (upd 0 bd_edit)))
  in
  with_unchecked dst (fun unchecked ->
    rewrite_vo ~src ~dst:unchecked [ ("library", edit) ];
    let nf_b, nf_a, nf_n = nf_res () in
    let ty_b, ty_a, _ = ty_res () in
    let bd_b, bd_a, _ = bd_res () in
    say "forging T nf_lc1 (mind_nf_lc): const leaf 1 of %d labelled g: %s -> %s" nf_n
      (show_name (leaf_name Const_leaf nf_b)) (show_name (leaf_name Const_leaf nf_a));
    say "rewrote boom type: %s -> %s"
      (show_name (leaf_name Ind_leaf ty_b)) (show_name (leaf_name Ind_leaf ty_a));
    say "rewrote boom body: %s -> %s"
      (show_name (leaf_name Ind_leaf bd_b)) (show_name (leaf_name Ind_leaf bd_a)))

(* Forge A5-proj-other-record-{before,after} (p6): in [src] (a5proj/Lib.vo),
   give the [nth]-th Proj_ind leaf labelled R in [decl]'s body the user half
   R2 (keeping canonical half R), and rewrite [decl]'s declared type and the
   [nth]-th True argument in [decl]'s body to False so [decl] : False. *)
let proj_other_record ~src ~dst decl nth =
  let struc = lazy (root_struc (library_value src)) in
  let proj_edit, proj_res =
    nth_leaf_namer Proj_ind "R" nth (renamed struc "R2" "=" Proj_ind)
  in
  let ty_edit, ty_res =
    nth_leaf_namer Ind_leaf "True" 1 (renamed struc "False" "False" Ind_leaf)
  in
  let arg_edit, arg_res =
    nth_leaf_namer Ind_leaf "True" nth (renamed struc "False" "False" Ind_leaf)
  in
  let edit =
    in_struc []
      (fun s ->
         constant_update s decl (fun cb ->
             ignore (def_body decl cb);
             cb |> upd 3 ty_edit |> upd 2 (upd 0 (fun t -> t |> arg_edit |> proj_edit))))
  in
  with_unchecked dst (fun unchecked ->
    rewrite_vo ~src ~dst:unchecked [ ("library", edit) ];
    let pb, pa, pn = proj_res () in
    let tb, ta, _ = ty_res () in
    let ab, aa, _ = arg_res () in
    say "forging %s body (body): projind leaf %d of %d labelled R: %s -> %s" decl nth pn
      (show_name (leaf_name Proj_ind pb)) (show_name (leaf_name Proj_ind pa));
    say "rewrote %s type: %s -> %s" decl
      (show_name (leaf_name Ind_leaf tb)) (show_name (leaf_name Ind_leaf ta));
    say "rewrote %s body arg %d: %s -> %s" decl nth
      (show_name (leaf_name Ind_leaf ab)) (show_name (leaf_name Ind_leaf aa)))

let () =
  match List.tl (Array.to_list Sys.argv) with
  | [ "leaf"; src; dst; decl; where; kind; label; nth; user; canonical ] ->
    leaf ~src ~dst decl where kind label (int_of_string nth) user canonical src
  | [ "leaf"; src; dst; decl; where; kind; label; nth; user; canonical; donor ] ->
    leaf ~src ~dst decl where kind label (int_of_string nth) user canonical donor
  | [ "int"; src; dst; decl; where; kind; label; nth; fld; value ] ->
    int_field ~src ~dst decl where kind label (int_of_string nth) fld (int_of_string value)
  | [ "hash"; src; dst; decl; where; kind; label; nth; part; delta ] ->
    hash ~src ~dst decl where kind label (int_of_string nth) part (int_of_string delta)
  | [ "count"; src; decl; where; kind; label ] -> count src decl where kind label
  | [ "recarg"; src; dst; decl; kind; label; nth; user; canonical ] ->
    recarg ~src ~dst decl kind label (int_of_string nth) user canonical
  | [ "rules"; src; dst; decl; part; kind; label; nth; user; canonical ] ->
    rules ~src ~dst decl part kind label (int_of_string nth) user canonical
  | [ "register"; src; dst; user; canonical ] -> register ~src ~dst user canonical
  | [ "proj_array"; src; dst; ind; decl; where; label; nth; extra_label; value ] ->
    proj_array ~src ~dst ind decl where label (int_of_string nth) extra_label (int_of_string value)
  | [ "relabel_proj"; src; dst; ind; nth; new_label ] ->
    relabel_proj ~src ~dst ind (int_of_string nth) new_label
  | [ "boom"; src; dst ] -> boom ~src ~dst
  | [ "proj_other_record"; src; dst; decl; nth ] ->
    proj_other_record ~src ~dst decl (int_of_string nth)
  | [ "client"; src; lib; lib_dp; dst ] -> client ~src ~lib ~lib_dp ~dst
  | _ ->
    prerr_endline
      "usage: ocaml forge.ml leaf SRC OUT DECL WHERE KIND LABEL N USER CANONICAL [DONOR]\n\
      \       | int SRC OUT DECL WHERE KIND LABEL N index|constructor|npars|arg VALUE\n\
      \       | hash SRC OUT DECL WHERE KIND LABEL N user|canonical DELTA\n\
      \       | count SRC DECL WHERE KIND LABEL\n\
      \       | recarg SRC OUT DECL ind|const LABEL N USER CANONICAL\n\
      \       | rules SRC OUT DECL symbol|lhs|rhs KIND LABEL N USER CANONICAL\n\
      \       | register SRC OUT USER CANONICAL\n\
      \       | proj_array SRC OUT IND DECL WHERE LABEL N EXTRA_LABEL ARG\n\
      \       | relabel_proj SRC OUT IND N NEW_LABEL\n\
      \       | boom SRC OUT\n\
      \       | proj_other_record SRC OUT DECL N\n\
      \       | client CLIENT.vo LIB.vo LIB_DIRPATH OUT.vo";
    exit 2
