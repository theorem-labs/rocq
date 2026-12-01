(* The forger of misc/rocqchk_resolver_entries.sh: write a copy of a
   library compiled by rocq compile with one delta resolver entry added or
   changed, a resolver's root changed, a module alias's target or a functor
   application's argument changed, one name leaf of a term given other
   parts, or terms of a declaration made Omega. The helpers, and the value
   layouts they rely on, are those of misc/rocqchk_forge_lib.ml. This file
   adds checker/values.ml's layout of an Algebraic implementation, tag 0
   [module_expr], with MENoFunctor (tag 0) [module_alg_expr], MEident (tag
   0) [module path] and MEapply (tag 1) [module_alg_expr; module path], and
   that of the terms it builds: Rel (tag 0) [index], Lambda (tag 7)
   [binder annotation; type; body] and App (tag 9) [head; array of
   arguments], a binder annotation being [name; relevance], Name (tag 0)
   [identifier] and Relevant the integer 0.

   Commands (each writes OUT.vo; IN.vo is left as it is):
     forge.ml add-kn IN.vo OUT.vo RESOLVER KEY TARGET [HASH-OFFSET]
         a kn Equiv entry KEY -> TARGET that RESOLVER does not hold; with
         HASH-OFFSET, KEY's stored hash is its name's plus that number;
     forge.ml set-kn IN.vo OUT.vo RESOLVER KEY TARGET
         the target of RESOLVER's kn Equiv entry KEY becomes TARGET;
     forge.ml add-mp IN.vo OUT.vo RESOLVER KEY TARGET
     forge.ml set-mp IN.vo OUT.vo RESOLVER KEY TARGET
         the same for a module-path entry;
     forge.ml add-inline IN.vo OUT.vo RESOLVER KEY
         an Inline (0, None) hint keyed at KEY that RESOLVER does not hold;
         it renames nothing but is a key of the resolver like any other;
     forge.ml root IN.vo OUT.vo RESOLVER ROOT
         RESOLVER's root becomes ROOT;
     forge.ml alias IN.vo OUT.vo MODULE TARGET
         the module MODULE, an alias (an Algebraic implementation
         MENoFunctor (MEident _)), becomes an alias of TARGET;
     forge.ml apply IN.vo OUT.vo MODULE ARGUMENT
         the module MODULE, a functor application (MENoFunctor (MEapply
         (_, _))), applies its functor to ARGUMENT;
     forge.ml leaf IN.vo OUT.vo DECL WHERE KIND LABEL N USER CANONICAL
         the Nth (from 1) leaf of KIND (leaf_of_string) whose user part is
         labelled LABEL, in the terms of WHERE (type, body, opaque, lc<k>)
         of the declaration DECL (decl_of_string; decl_edits), gets the
         name Dual (USER, CANONICAL), two kernel names;
     forge.ml omega IN.vo OUT.vo DECL WHERE
         each term T of WHERE (decl_edits: params, lc<k>, ...) of the
         declaration DECL becomes (fun x : T => x x) (fun x : T => x x),
         Omega: a term that is not typed, and whose reduction does not end.
         WHERE must hold a term.
     forge.ml setpos IN.vo OUT.vo DECL
         the inductive DECL (decl_of_string) gets the stored typing flag
         check_positive set to true, so rocqchk runs positivity on its
         stored block.
     forge.ml recarg IN.vo OUT.vo DECL USER CANONICAL
         each self-reference to the inductive USER in the stored
         recursive-argument tree of the inductive DECL (decl_of_string) gets
         the canonical part CANONICAL, so the tree names USER with that
         canonical part.

   RESOLVER is root (the library root module's), mod:PATH (the module,
   functor or module type at PATH, a dotted path from the library's root
   through the signatures of modules, or steps and a field name joined by
   / as decl_of_string reads them, such as S:M/T for the module type T of
   the Struct implementation of M: its own resolver), impl:PATH (the
   Struct implementation's resolver of the module at PATH) or param:PATH
   (the resolver of the type of the first parameter of the functor at
   PATH). A module path (a dotted PATH, ROOT, an mp KEY or TARGET) is .
   for the library's root, a dotted path from it,
   ^FUNCTOR (the bound module of the first parameter of the functor at
   that path) followed by :PATH, or /DIR, the root of the library DIR (a
   dotted dirpath, such as /Corelib.Init.Peano). A kernel name (a kn KEY
   or TARGET) is a module path, a dot and a label, or ^FUNCTOR:LABEL...; it
   is built with the hash KerName.make gives it (kn_make). Each command
   prints a line "forging: ..." with the names as rocqchk prints them. *)

#use "./misc/rocqchk_forge_lib.ml";;

(* The steps and the field name of a dotted path below the root
   structure. *)
let path_steps path =
  match List.rev (String.split_on_char '.' path) with
  | name :: rsteps when name <> "" -> (List.rev_map (fun l -> Module l) rsteps, name)
  | _ -> fail "no path in %S" path

(* The module path that [s] names in the library [disk]. A dirpath is the
   list of its identifiers, the last one first. *)
let mp_of disk s =
  let compiled = field disk 0 in
  let lib = block 0 [| field compiled 0 |] in
  let below base path =
    if path = "" then base
    else List.fold_left mp_dot base (String.split_on_char '.' path)
  in
  if s = "." then lib
  else if String.length s > 1 && s.[0] = '/' then
    block 0 [| Obj.repr (List.rev (String.split_on_char '.' (String.sub s 1 (String.length s - 1)))) |]
  else if String.length s > 0 && s.[0] = '^' then begin
    let functor_path, rest =
      match String.index_opt s ':' with
      | Some i -> (String.sub s 1 (i - 1), String.sub s (i + 1) (String.length s - i - 1))
      | None -> (String.sub s 1 (String.length s - 1), "")
    in
    let steps, name = path_steps functor_path in
    let sign = field (module_of (struc_at steps (root_struc disk)) name) 1 in
    expect ~size:3 (functor_path ^ "'s signature (MoreFunctor)") 1 sign;
    below (block 1 [| field sign 0 |]) rest
  end
  else below lib s

(* The kernel name that [s] names: its module path and its label. *)
let kn_of disk s =
  match String.rindex_opt s '.', String.rindex_opt s ':' with
  | Some i, Some j when j > i ->
    kn_make (mp_of disk (String.sub s 0 j)) (String.sub s (j + 1) (String.length s - j - 1))
  | Some i, _ -> kn_make (mp_of disk (String.sub s 0 i)) (String.sub s (i + 1) (String.length s - i - 1))
  | None, Some j ->
    kn_make (mp_of disk (String.sub s 0 j)) (String.sub s (j + 1) (String.length s - j - 1))
  | None, None -> kn_make (mp_of disk ".") s

(* [disk] with the resolver that [addr] names replaced by [f] of it. *)
let edit_resolver addr f disk =
  let at path g =
    let steps, name =
      if String.contains path '/' then decl_of_string path else path_steps path
    in
    in_struc steps (fun s -> g s name) disk
  in
  match String.index_opt addr ':' with
  | None when addr = "root" -> set_root_resolver disk f; disk
  | Some i ->
    let path = String.sub addr (i + 1) (String.length addr - i - 1) in
    (match String.sub addr 0 i with
     | "mod" -> at path (fun s name -> resolver_update s name f)
     | "impl" -> at path (fun s name -> resolver_update ~impl:true s name f)
     | "param" -> at path (fun s name -> param_resolver_update s name f)
     | k -> fail "no resolver kind %s: root, mod:, impl: or param:" k)
  | None -> fail "no resolver %s: root, mod:PATH, impl:PATH or param:PATH" addr

let kn_entry ~must_exist ?(offset = 0) addr key target disk =
  let key = kn_of disk key and target = kn_of disk target in
  let key = if offset = 0 then key else with_hash (kn_hash key + offset) key in
  edit_resolver addr
    (fun reso ->
      let was = hmap_find key (field reso 2) in
      (match was, must_exist with
       | Some h, true when tag h = 1 ->
         say "forging: the resolver %s gets kn %s -> %s (was %s)" addr (kn_s key) (kn_s target)
           (kn_s (field h 0))
       | None, false ->
         say "forging: the resolver %s gets kn %s -> %s%s" addr (kn_s key) (kn_s target)
           (if offset = 0 then ""
            else
              Printf.sprintf ", the key's stored hash %d where its name's is %d" (kn_hash key)
                (kn_refhash (kn_mp key) (kn_label key)))
       | Some _, true -> fail "%s's entry %s is no Equiv" addr (kn_s key)
       | None, true -> fail "%s has no entry %s" addr (kn_s key)
       | Some _, false -> fail "%s already has an entry %s" addr (kn_s key));
      add_equiv reso key target)
    disk

let inline_entry addr key disk =
  let key = kn_of disk key in
  edit_resolver addr
    (fun reso ->
      (match hmap_find key (field reso 2) with
       | Some _ -> fail "%s already has an entry %s" addr (kn_s key)
       | None -> say "forging: the resolver %s gets the Inline hint %s" addr (kn_s key));
      add_inline reso key)
    disk

let mp_entry ~must_exist addr key target disk =
  let key = mp_of disk key and target = mp_of disk target in
  edit_resolver addr
    (fun reso ->
      let was = map_find mp_compare key (field reso 1) in
      (match was, must_exist with
       | Some v, true ->
         say "forging: the resolver %s gets mp %s -> %s (was %s)" addr (mp_s key) (mp_s target) (mp_s v)
       | None, false -> say "forging: the resolver %s gets mp %s -> %s" addr (mp_s key) (mp_s target)
       | None, true -> fail "%s has no entry %s" addr (mp_s key)
       | Some _, false -> fail "%s already has an entry %s" addr (mp_s key));
      add_mp_equiv reso key target)
    disk

let set_root addr root disk =
  let root = mp_of disk root in
  edit_resolver addr
    (fun reso ->
      say "forging: the resolver %s gets the root %s (was %s)" addr (mp_s root) (mp_s (field reso 0));
      set 0 root reso)
    disk

(* [disk] with the algebraic expression (module_alg_expr) of the module at
   [path], an Algebraic implementation MENoFunctor _, replaced by [f] of
   it. *)
let edit_alg path f disk =
  let steps, name = path_steps path in
  let edit mb =
    upd 0
      (upd 0 (fun impl ->
           expect ~size:1 (path ^ "'s implementation (Algebraic)") 0 impl;
           upd 0 (fun me ->
               expect ~size:1 (path ^ "'s module expression (MENoFunctor)") 0 me;
               upd 0 f me)
             impl))
      mb
  in
  in_struc steps
    (fun s ->
       struc_update s name (fun sfb ->
           expect ~size:1 ("field " ^ name ^ " (a module)") 3 sfb;
           upd 0 edit sfb))
    disk

let alias path target disk =
  let target = mp_of disk target in
  edit_alg path
    (fun mae ->
      expect ~size:1 (path ^ "'s algebraic expression (MEident)") 0 mae;
      say "forging: the module %s is an alias of %s (was %s)" (mp_s (mp_of disk path)) (mp_s target)
        (mp_s (field mae 0));
      set 0 target mae)
    disk

(* MEapply is tag 1 [functor expression; argument module path]. *)
let apply path arg disk =
  let arg = mp_of disk arg in
  edit_alg path
    (fun mae ->
      expect ~size:2 (path ^ "'s algebraic expression (MEapply)") 1 mae;
      say "forging: the module %s applies its functor to %s (was %s)" (mp_s (mp_of disk path)) (mp_s arg)
        (mp_s (field mae 1));
      set 1 arg mae)
    disk

(* The leaf of a term that decl_edits reaches gets the name (Dual) of user
   part [user] and canonical part [canonical]. *)
let leaf ~src ~dst decl where kind label n user canonical =
  let disk = library_value src in
  let user = kn_of disk user and canonical = kn_of disk canonical in
  let kind = leaf_of_string kind in
  let edit, result = nth_leaf_namer kind label n (fun _ -> (user, canonical)) in
  with_unchecked dst (fun unchecked ->
    edit_decl ~src ~dst:unchecked (decl_of_string decl) where (fun _ t -> edit t);
    let s, s', seen = result () in
    let show site = show_name (leaf_name kind site) in
    say "forging: %s %s: %s leaf %d of %d labelled %s: %s -> %s" decl where (leaf_to_string kind) n seen
      label (show s) (show s'))

(* Omega over [t]: (fun x : t => x x) (fun x : t => x x). *)
let omega t =
  let x = block 0 [| block 0 [| Obj.repr "x" |]; Obj.repr 0 |] in
  let rel1 = block 0 [| Obj.repr 1 |] in
  let delta = block 7 [| x; t; block 9 [| rel1; block 0 [| rel1 |] |] |] in
  block 9 [| delta; block 0 [| delta |] |]

let omega_decl ~src ~dst decl where =
  let d = decl_of_string decl in
  let terms = decl_terms src d where in
  if terms = [] then fail "%s %s holds no term" decl where;
  List.iter
    (fun (what, _) ->
      say "forging: %s %s: %s, a term T, becomes (fun x : T => x x) (fun x : T => x x)" decl where what)
    terms;
  edit_decl ~src ~dst d where (fun _ t -> omega t)

(* Set the stored [check_positive] flag of the inductive [decl] to true.
   [mind_typing_flags] is field 12 of the mutual_inductive_body
   (checker/values.ml v_ind_pack), and [check_positive] is field 1 of the
   typing_flags (kernel/declarations.mli, v_typing_flags: 0 check_guarded,
   1 check_positive). A library compiled with positivity checking off stores
   [false]; with it set to [true], rocqchk runs positivity on the stored
   block. *)
let set_positive ~src ~dst decl =
  let steps, name = decl_of_string decl in
  rewrite_vo ~src ~dst
    [ ("library", in_struc steps (ind_edit name (upd 12 (upd 1 (fun _ -> Obj.repr true))))) ];
  say "forging: %s: mind_typing_flags check_positive set to true" decl

(* Relabel the stored recursive-argument tree of the inductive [decl] (its
   first packet's [mind_recargs], field 13 of the one_inductive_body): each
   self-reference to the inductive [user] (a [Mrec (RecArgInd)] whose mutual
   inductive has the user name [user]) gets the canonical part [canonical],
   so that the block's stored tree names [user] with the canonical part
   [canonical]. A library compiled by rocq compile stores the user part for
   both; with the canonical part set to the alias's,
   [CheckInductive.check_recarg_labels] accepts the tree, and only the
   inductive alias comparison refuses the block. The value layouts
   (checker/values.ml): wf_paths tag 0 Rtree.Param [int; int], tag 1
   Rtree.Node [recarg; wfp array array], tag 2 Rtree.Rec [int; wfp array];
   recarg Norec the integer 0, Mrec tag 0 [recarg_type]; recarg_type
   RecArgInd tag 0 [inductive], RecArgPrim tag 1 [constant]; an inductive
   being [mutual inductive; index]. *)
let relabel_recarg decl user canonical disk =
  let steps, name = decl_of_string decl in
  let user = kn_of disk user and canonical = kn_of disk canonical in
  let relabel_name m =
    let u, _ = halves "a recursive-argument label" m in
    if kn_equal u user then name_of user canonical else m
  in
  let relabel_type rt =
    if is_block rt && tag rt = 0 then upd 0 (upd 0 relabel_name) rt else rt
  in
  let relabel_arg r = if is_block r && tag r = 0 then upd 0 relabel_type r else r in
  let rec relabel_wfp wfp =
    if not (is_block wfp) then wfp
    else match tag wfp with
      | 0 -> wfp
      | 1 -> upd 1 (map_array (map_array relabel_wfp)) (upd 0 relabel_arg wfp)
      | 2 -> upd 1 (map_array relabel_wfp) wfp
      | t -> fail "wf_paths tag %d" t
  in
  let disk = in_struc steps (packet0_edit name (upd 13 relabel_wfp)) disk in
  say "forging: %s: recursive-argument labels of %s relabelled to canonical %s"
    decl (rocq_kn_to_string user) (rocq_kn_to_string canonical);
  disk

let () =
  let forge src dst edit = rewrite_vo ~src ~dst [ ("library", edit) ] in
  match List.tl (Array.to_list Sys.argv) with
  | [ "add-kn"; src; dst; addr; key; target ] -> forge src dst (kn_entry ~must_exist:false addr key target)
  | [ "add-kn"; src; dst; addr; key; target; offset ] ->
    forge src dst (kn_entry ~must_exist:false ~offset:(int_of_string offset) addr key target)
  | [ "set-kn"; src; dst; addr; key; target ] -> forge src dst (kn_entry ~must_exist:true addr key target)
  | [ "add-mp"; src; dst; addr; key; target ] -> forge src dst (mp_entry ~must_exist:false addr key target)
  | [ "set-mp"; src; dst; addr; key; target ] -> forge src dst (mp_entry ~must_exist:true addr key target)
  | [ "add-inline"; src; dst; addr; key ] -> forge src dst (inline_entry addr key)
  | [ "root"; src; dst; addr; root ] -> forge src dst (set_root addr root)
  | [ "alias"; src; dst; path; target ] -> forge src dst (alias path target)
  | [ "apply"; src; dst; path; arg ] -> forge src dst (apply path arg)
  | [ "leaf"; src; dst; decl; where; kind; label; n; user; canonical ] ->
    leaf ~src ~dst decl where kind label (int_of_string n) user canonical
  | [ "omega"; src; dst; decl; where ] -> omega_decl ~src ~dst decl where
  | [ "setpos"; src; dst; decl ] -> set_positive ~src ~dst decl
  | [ "recarg"; src; dst; decl; user; canonical ] ->
    forge src dst (relabel_recarg decl user canonical)
  | _ ->
    prerr_endline
      "usage: forge.ml add-kn|set-kn|add-mp|set-mp IN.vo OUT.vo RESOLVER KEY TARGET [HASH-OFFSET]\n\
      \       | root IN.vo OUT.vo RESOLVER ROOT | alias IN.vo OUT.vo MODULE TARGET\n\
      \       | apply IN.vo OUT.vo MODULE ARGUMENT\n\
      \       | leaf IN.vo OUT.vo DECL WHERE KIND LABEL N USER CANONICAL\n\
      \       | omega IN.vo OUT.vo DECL WHERE | setpos IN.vo OUT.vo DECL\n\
      \       | add-inline IN.vo OUT.vo RESOLVER KEY\n\
      \       | recarg IN.vo OUT.vo DECL USER CANONICAL";
    exit 2
