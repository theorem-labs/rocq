(* The counter of the honest libraries of misc/rocqchk_resolver_entries.sh:
   read the delta resolvers that .vo files store and place each entry by the
   rows of the resolver walk, from the stored values only: no resolver is
   recomputed, and a name is compared with nothing but the stored structures
   and resolvers.

     ocaml misc/rocqchk-resolver-entries/count.ml [-entries] FILE.vo...

   run from test-suite/, as misc/rocqchk_resolver_entries.sh runs it. It
   reads each file's library segment (misc/rocqchk_forge_lib.ml) and walks
   every resolver the walk visits: the mod_delta
   of the library's root module (kind root), of each module (nested, or
   functor when its signature is a MoreFunctor), of each module type
   (modtype) and of each functor parameter's type (param, owner MPbound),
   and the resolver of each Struct implementation (impl, owner the module,
   whose fields are the implementation's structure), in modules,
   implementations, module types and functor bodies alike. An opaque
   proof's substitutions are not read.

   An owner's fields are its structure; a functor's or a functor type's,
   the structure under its parameters. A name below the owner is placed by
   walking its labels from the owner's path through module fields whose
   signature is no functor; a functor or a module type on the way is the
   end of the walk ("under a functor", "under a module type"), a label with
   no module field "undeclared". The rows:

     W1   an Inline hint (W1-term when it carries a term), judged by where
          its key sits relative to the owner;
     W2   a kn Equiv keyed at a constant or inductive field of the owner
          (an inductive field's label is its first packet's name);
     W3   the same at a field of a module nested in the owner through
          non-functor modules;
     W4   a kn Equiv whose key is in a nested functor's or module type's
          structure, or under one (W4:functor, W4:modtype);
     W5   a kn Equiv whose key has a stored hash that is not the one
          KerName.make gives its name (W5:hash), is not under the owner
          (W5:outside), names a constructor or a later packet of an
          inductive field (W5:constructor, W5:packet), or no field
          (W5:label);
     W6   a kn Equiv keyed at a rewrite-rules field;
     W7   a module-path entry K -> K at the owner or at a declared module,
          functor or module type path;
     W8   a module-path entry K -> V, K <> V, at the owner or at a nested
          non-functor module;
     W9   the same at a nested functor's or module type's own path;
     W10  a module-path entry at an undeclared path, under a functor or a
          module type, at a strict prefix of the owner or outside it
          (W10:undeclared, W10:under-functor, W10:under-modtype,
          W10:prefix, W10:outside);
     W11  a resolver with no entry (W11-empty), or whose root is not its
          owner's path (W11-root).

   The classes: B1, W2 entries whose target is not their key; B6, W3
   entries whose target is not the one the resolver of the module that
   declares the key gives it (Mod_subst.kn_of_delta, read from the stored
   maps); B9, W8 entries; B12, W2 and W3 entries of the stored resolver of
   a module whose implementation is Algebraic; B7, W4 entries; B8, W5
   entries but W5:hash and every W5:outside key (all refused); B8m, W9
   entries and W10 entries but W10:prefix and every W10:outside key (all
   refused outside the owner or as a prefix).

   The walk's own judgement of rows B7, B8 and B8m: an entry of B7 or B8 is
   accepted (ok) when
   its target has the key's label and is declared, and refused when the
   label differs (refused:label) or nothing declares the target
   (refused:undeclared); an entry of B8m is accepted when its target is
   declared, whatever its last label, and refused:undeclared otherwise; an
   entry of B9 the same, but refused:module-target when nothing declares
   its target (it renames the names in the functors and module types of
   the module at its key too, which no alias check reads); a target that
   count.ml cannot place is "unknown". A kernel name is
   declared when a structure of a library read has an object field of its
   label at its path (a module's, a module type's, a functor's body, or for
   a bound path its functor parameter's type), and cannot be placed in a
   library that count.ml does not read. A module path is declared when a
   module, functor or module type field is at that path, or it is a bound
   path of a functor read, and cannot be placed in a library that count.ml
   does not read; a library's root, when it is the root of the library
   walked or of a library of its environment, the libraries that rocqchk
   loads before it: the dependencies that the compiled library records
   (its field 4), those of each of them that count.ml reads, and so on. A
   root outside the environment cannot be placed when count.ml does not
   read every library of the environment. A W6 entry is accepted when its
   target has the key's label and is a rewrite-rules field (refused:rules
   when it is declared as another field).
   W5:hash (refused:hash); a W5:outside or W10:outside key
   (refused:outside-owner), a key outside its owner being refused whatever
   its target; W10:prefix (refused:prefix) and W11-root (refused:root) are
   refused. An Inline hint (W1) is accepted below the owner, where the walk
   changes no name, refused:outside-owner outside it, and refused:prefix
   above it. The walk does not judge W2 and W3 (the alias checks read them)
   or W7 (it changes no name).

   Output: for each entry the walk refuses, a line
     refused <row> <verdict> library "<lib>" owner "<owner>" kn "<key>" -> "<target>"
   (mp and module paths for a module-path entry; root "<root>" for
   W11-root), and the same line starting "unknown" for each entry whose
   verdict is unknown; then one line "count <name> <n>" for each class,
   for the entries refused and unknown, for each row, for the resolvers of
   each kind ("count kind-<kind> <n>"), and for resolvers, entries and
   libraries. With -entries, also one line per entry, before the counts:
     entry "<lib>" <row> <classes or -> <verdict or -> <kind> "<owner>" kn "<key>" -> "<target>"
   (inline or inline-term for an Inline hint, mp and module paths for a
   module-path entry), and for each resolver with no entry
     resolver "<lib>" W11-empty <kind> "<owner>"
   Names print as rocqchk prints them, quoted as CheckNames.quote quotes
   them. count.ml reads every file twice: first to index what each library
   declares, then to count. A file that cannot be read stops the count
   with its name and the reason, and exit code 1; no file at all is a
   usage error (exit 2). *)

#use "./misc/rocqchk_forge_lib.ml";;

let show_entries = ref false

let tally : (string, int) Hashtbl.t = Hashtbl.create 64
let bump k = Hashtbl.replace tally k (1 + Option.value ~default:0 (Hashtbl.find_opt tally k))
let count_of k = Option.value ~default:0 (Hashtbl.find_opt tally k)

let classes = [ "B1"; "B6"; "B9"; "B12"; "B7"; "B8"; "B8m" ]
let rows = [ "W1"; "W1-term"; "W2"; "W3"; "W4"; "W5"; "W6"; "W7"; "W8"; "W9"; "W10"; "W11-empty"; "W11-root" ]
let kinds = [ "root"; "nested"; "functor"; "modtype"; "param"; "impl" ]

(* The row without its detail: W5 for W5:hash. *)
let main_row r = match String.index_opt r ':' with Some i -> String.sub r 0 i | None -> r

let mp_equal a b = mp_compare a b = 0

(* The reason the walk refuses an entry, printed after "refused:". *)
type reason = Label | Undeclared | ModuleTarget | Rules | Hash | OutsideOwner | Prefix | Root

let string_of_reason = function
  | Label -> "label"
  | Undeclared -> "undeclared"
  | ModuleTarget -> "module-target"
  | Rules -> "rules"
  | Hash -> "hash"
  | OutsideOwner -> "outside-owner"
  | Prefix -> "prefix"
  | Root -> "root"

(* The walk's verdict on an entry it judges: accepted and declared ([Ok]), a
   row the walk does not judge ([Unjudged], printed "-"), a target count.ml
   cannot place ([Unknown]), or refused with a reason (printed
   "refused:<reason>"). *)
type verdict = Ok | Unjudged | Unknown | Refused of reason

let string_of_verdict = function
  | Ok -> "ok"
  | Unjudged -> "-"
  | Unknown -> "unknown"
  | Refused reason -> "refused:" ^ string_of_reason reason

(* {1 What the libraries read declare} *)

(* A module path as a string that tells bound paths apart: a bound path by
   its MBId's dirpath, identifier and number. *)
let rec mp_key mp =
  match tag mp with
  | 0 -> "F:" ^ dp_to_string (field mp 0)
  | 1 ->
    let b = field mp 0 in
    Printf.sprintf "B:%s#%s#%d" (dp_to_string (field b 2)) (to_str (field b 1)) (to_int (field b 0))
  | 2 -> mp_key (field mp 0) ^ "." ^ to_str (field mp 1)
  | t -> fail "module path with tag %d" t

(* The library of a module path: the dirpath of its MPfile, or of its
   bound module's MBId. *)
let rec mp_library mp =
  match tag mp with
  | 0 -> dp_to_string (field mp 0)
  | 1 -> dp_to_string (field (field mp 0) 2)
  | _ -> mp_library (field mp 0)

let libraries_read : (string, unit) Hashtbl.t = Hashtbl.create 16

(* "<mp_key>/<label>" of each object field, to its tag (0 constant, 1
   inductive, 2 rewrite rules), and the mp_key of each module, functor,
   module type and bound path. *)
let objects : (string, int) Hashtbl.t = Hashtbl.create 4096
let modules : (string, unit) Hashtbl.t = Hashtbl.create 1024

let rec index_struc k struc =
  List.iter
    (fun it ->
      let l = item_label it and sfb = item_field it in
      match tag sfb with
      | 0 | 1 | 2 -> Hashtbl.replace objects (k ^ "/" ^ l) (tag sfb)
      | 3 ->
        let k' = k ^ "." ^ l and mb = field sfb 0 in
        Hashtbl.replace modules k' ();
        index_sign k' (field mb 1);
        let i = impl_of mb in
        if is_block i && tag i = 1 then index_struc k' (field i 1)
      | 4 ->
        let k' = k ^ "." ^ l in
        Hashtbl.replace modules k' ();
        index_sign k' (field (field sfb 0) 1)
      | _ -> ())
    (list_of struc)

and index_sign k sign =
  match tag sign with
  | 0 -> index_struc k (field sign 0)
  | 1 ->
    let b = mp_key (block 1 [| field sign 0 |]) in
    Hashtbl.replace modules b ();
    index_sign b (field (field sign 1) 1);
    index_sign k (field sign 2)
  | t -> fail "signature tag %d" t

let object_tag kn = Hashtbl.find_opt objects (mp_key (kn_mp kn) ^ "/" ^ kn_label kn)

(* The dependencies that the compiled library [compiled] records: its field
   4, an array of (dirpath, vodigest). *)
let dependencies_of compiled =
  let deps = field compiled 4 in
  List.init (size deps) (fun i -> dp_to_string (field (field deps i) 0))

(* The dependencies of each library read, by dirpath. *)
let dependencies : (string, string list) Hashtbl.t = Hashtbl.create 16

(* The library walked, its environment (the libraries that rocqchk loads
   before it: its dependencies, those of each of them that count.ml reads,
   and so on), and whether count.ml reads every library of it. *)
let walked = ref ""
let environment : (string, unit) Hashtbl.t = Hashtbl.create 16
let environment_read = ref true

let set_walked compiled =
  walked := dp_to_string (field compiled 0);
  Hashtbl.reset environment;
  environment_read := true;
  let rec visit dp =
    if not (Hashtbl.mem environment dp) then begin
      Hashtbl.replace environment dp ();
      match Hashtbl.find_opt dependencies dp with
      | Some deps -> List.iter visit deps
      | None -> environment_read := false
    end
  in
  List.iter visit (dependencies_of compiled)

(* The library [dp] is the walked one or in its environment: the libraries
   rocqchk loads before the walked one. count.ml reads every library of the
   environment unless [!environment_read] is false. *)
let in_environment dp = String.equal dp !walked || Hashtbl.mem environment dp

(* Whether something in the library [dp] is declared -- [present] says if the
   structure count.ml read holds it -- or None when count.ml cannot place it:
   a name is declared only by the walked library or a library count.ml read
   of its environment, not by any other library count.ml happened to read. *)
let declared_in dp present =
  if in_environment dp && Hashtbl.mem libraries_read dp then Some present
  else if !environment_read then Some false
  else None

(* The verdict on an entry whose target is declared ([Some true]), not
   declared ([Some false]) or unplaceable ([None]). *)
let verdict_of_declared = function
  | Some true -> Ok
  | Some false -> Refused Undeclared
  | None -> Unknown

(* Whether the module path [mp] is declared, or None when count.ml cannot
   place it. A library's root is declared when it is the walked library or
   one of its environment, with no need to read its structure. *)
let path_declared mp =
  if tag mp = 0 then
    let dp = dp_to_string (field mp 0) in
    if in_environment dp then Some true else declared_in dp false
  else declared_in (mp_library mp) (Hashtbl.mem modules (mp_key mp))

let kn_verdict key target =
  if not (String.equal (kn_label key) (kn_label target)) then Refused Label
  else verdict_of_declared (declared_in (mp_library (kn_mp target)) (Option.is_some (object_tag target)))

let rules_verdict key target =
  match kn_verdict key target with
  | Ok when object_tag target <> Some 2 -> Refused Rules
  | v -> v

(* A module-path target: declared whatever its last label. *)
let mp_verdict target = verdict_of_declared (path_declared target)

(* The same for a W8 entry, with its own refusal (CheckResolvers'
   ModuleTargetUndeclared). *)
let module_verdict target =
  match mp_verdict target with
  | Refused Undeclared -> Refused ModuleTarget
  | v -> v

(* {1 Placing a name below an owner} *)

(* The structure under a signature's parameters. *)
let rec sign_body sign =
  match tag sign with
  | 0 -> field sign 0
  | 1 -> sign_body (field sign 2)
  | t -> fail "signature tag %d" t

(* The field of [struc] labelled [l] among its objects (constants,
   inductives, rewrite rules: tags 0, 1, 2) or among its modules and module
   types (tags 3, 4): the two are distinct namespaces. *)
let find_in tags struc l =
  List.find_map
    (fun it ->
      let sfb = item_field it in
      if String.equal (item_label it) l && List.mem (tag sfb) tags then Some sfb else None)
    (list_of struc)

let find_object = find_in [ 0; 1; 2 ]
let find_module = find_in [ 3; 4 ]

(* The labels from [owner] down to [mp] when [mp] is [owner] or below it. *)
let labels_below owner mp =
  let rec go mp acc =
    if mp_equal mp owner then Some acc
    else if tag mp = 2 then go (field mp 0) (to_str (field mp 1) :: acc)
    else None
  in
  go mp []

type place =
  | Struc of int * Obj.t * Obj.t option
      (* the depth below the owner, the structure there, and the module_body
         that declares it (None at the owner) *)
  | Functor_path (* the path of a nested functor *)
  | Modtype_path (* the path of a nested module type *)
  | Under of string (* below a nested functor or module type *)
  | Undeclared

let place fields labels =
  let rec go depth struc own = function
    | [] -> Struc (depth, struc, own)
    | l :: rest ->
      match find_module struc l with
      | Some sfb when tag sfb = 3 ->
        let mb = field sfb 0 in
        let sign = field mb 1 in
        if tag sign = 0 then go (depth + 1) (field sign 0) (Some mb) rest
        else if rest = [] then Functor_path
        else Under "functor"
      | Some _ -> if rest = [] then Modtype_path else Under "modtype"
      | None -> Undeclared
  in
  go 0 fields None labels

(* Why a label that names no object field of [struc] is refused: a
   constructor or a later packet of one of its inductive fields, or
   nothing. *)
let missing_label struc l =
  let why = ref "W5:label" in
  List.iter
    (fun it ->
      let sfb = item_field it in
      if tag sfb = 1 then
        Array.iteri
          (fun i p ->
            if i > 0 && String.equal (to_str (field p 0)) l then why := "W5:packet";
            if Array.exists (fun c -> String.equal (to_str c) l) (Obj.obj (field p 5)) then
              why := "W5:constructor")
          (Obj.obj (field (field sfb 0) 0) : Obj.t array))
    (list_of struc);
  !why

(* The row of a kn entry [key], and the module_body that declares its
   field when that is a nested module (for B6). *)
let kn_row ~owner ~fields key =
  if kn_hash key <> kn_refhash (kn_mp key) (kn_label key) then ("W5:hash", None)
  else
    match labels_below owner (kn_mp key) with
    | None -> ("W5:outside", None)
    | Some labels ->
      match place fields labels with
      | Struc (depth, struc, own) ->
        let l = kn_label key in
        (match find_object struc l with
         | Some sfb when tag sfb = 2 -> ("W6", None)
         | Some _ -> ((if depth = 0 then "W2" else "W3"), own)
         | None -> (missing_label struc l, None))
      | Functor_path | Under "functor" -> ("W4:functor", None)
      | Modtype_path | Under _ -> ("W4:modtype", None)
      | Undeclared -> ("W5:label", None)

let mp_row ~owner ~fields k v =
  let identity = mp_equal k v in
  match labels_below owner k with
  | None -> if Option.is_some (labels_below k owner) then "W10:prefix" else "W10:outside"
  | Some labels ->
    match place fields labels with
    | Struc _ -> if identity then "W7" else "W8"
    | Functor_path | Modtype_path -> if identity then "W7" else "W9"
    | Under w -> "W10:under-" ^ w
    | Undeclared -> "W10:undeclared"

(* {1 The walk} *)

let lib = ref ""

(* The line of an entry the walk refuses ("refused") or cannot judge
   ("unknown"). *)
let report what row verdict owner entry =
  say "%s %s %s library %s owner %s %s" what row verdict (quote !lib) (mp_s owner) entry

let walk_resolver ~kind ~owner ~fields ~algebraic reso =
  bump "resolvers";
  bump ("kind-" ^ kind);
  let root = field reso 0 in
  let n = ref 0 in
  let entry row cls verdict what =
    incr n;
    bump "entries";
    bump (main_row row);
    List.iter bump cls;
    if !show_entries then
      say "entry %s %s %s %s %s %s %s" (quote !lib) row
        (if cls = [] then "-" else String.concat "," cls)
        (string_of_verdict verdict) kind (mp_s owner) what;
    (match verdict with
     | Refused _ ->
       bump "refused";
       report "refused" row (string_of_verdict verdict) owner what
     | Unknown ->
       bump "unknown";
       report "unknown" row (string_of_verdict verdict) owner what
     | Ok | Unjudged -> ())
  in
  map_iter
    (fun k v ->
      let row = mp_row ~owner ~fields k v in
      let cls, verdict =
        match row with
        | "W8" -> ([ "B9" ], module_verdict v)
        | "W7" -> ([], Unjudged)
        | "W10:prefix" -> ([], Refused Prefix)
        | "W10:outside" -> ([], Refused OutsideOwner)
        | _ -> ([ "B8m" ], mp_verdict v)
      in
      entry row cls verdict (Printf.sprintf "mp %s -> %s" (mp_s k) (mp_s v)))
    (field reso 1);
  hmap_iter
    (fun key hint ->
      if tag hint = 0 then begin
        let term = is_block (field hint 1) in
        if term then bump "W1-term";
        (* An Inline hint renames nothing: below the owner the walk leaves it
           alone, but outside or above it the walk refuses it as it does a
           module-path key there. *)
        let verdict = match labels_below owner (kn_mp key) with
          | Some _ -> Unjudged
          | None ->
            if Option.is_some (labels_below (kn_mp key) owner) then Refused Prefix
            else Refused OutsideOwner
        in
        entry "W1" [] verdict (Printf.sprintf "kn %s -> %s" (kn_s key) (if term then "inline-term" else "inline"))
      end
      else begin
        let target = field hint 0 in
        let row, own = kn_row ~owner ~fields key in
        let cls =
          (if row = "W2" && not (kn_equal key target) then [ "B1" ] else [])
          @ (match row, own with
             | "W3", Some mb when not (kn_equal target (reso_kn_of_delta (field mb 3) key)) -> [ "B6" ]
             | _ -> [])
          @ if algebraic && (row = "W2" || row = "W3") then [ "B12" ] else []
        in
        let cls, verdict =
          match main_row row, row with
          | ("W2" | "W3"), _ -> (cls, Unjudged)
          | "W6", _ -> (cls, rules_verdict key target)
          | "W4", _ -> ([ "B7" ], kn_verdict key target)
          | _, "W5:hash" -> ([], Refused Hash)
          | _, "W5:outside" -> ([], Refused OutsideOwner)
          | _ -> ([ "B8" ], kn_verdict key target)
        in
        entry row cls verdict (Printf.sprintf "kn %s -> %s" (kn_s key) (kn_s target))
      end)
    (field reso 2);
  if !n = 0 then begin
    bump "W11-empty";
    if !show_entries then say "resolver %s W11-empty %s %s" (quote !lib) kind (mp_s owner)
  end;
  if not (mp_equal root owner) then begin
    bump "W11-root";
    bump "refused";
    report "refused" "W11-root" (string_of_verdict (Refused Root)) owner (Printf.sprintf "root %s" (mp_s root))
  end

let rec visit_struc mp struc =
  List.iter
    (fun it ->
      let sfb = item_field it in
      let mp' = mp_dot mp (item_label it) in
      match tag sfb with
      | 3 -> visit_module ~root:false mp' (field sfb 0)
      | 4 -> visit_modtype ~kind:"modtype" mp' (field sfb 0)
      | _ -> ())
    (list_of struc)

(* The parameters' types and the structure of a signature. *)
and visit_sign mp sign =
  match tag sign with
  | 0 -> visit_struc mp (field sign 0)
  | 1 ->
    visit_modtype ~kind:"param" (block 1 [| field sign 0 |]) (field sign 1);
    visit_sign mp (field sign 2)
  | t -> fail "signature tag %d" t

(* A module_body: 0 the implementation, 1 the signature, 3 the resolver. *)
and visit_module ~root mp mb =
  let sign = field mb 1 in
  let impl = impl_of mb in
  let kind = if root then "root" else if tag sign = 1 then "functor" else "nested" in
  let algebraic = is_block impl && tag impl = 0 in
  walk_resolver ~kind ~owner:mp ~fields:(sign_body sign) ~algebraic (field mb 3);
  visit_sign mp sign;
  if is_block impl && tag impl = 1 then begin
    walk_resolver ~kind:"impl" ~owner:mp ~fields:(field impl 1) ~algebraic:false (field impl 0);
    visit_struc mp (field impl 1)
  end

(* A module_type_body: 1 the signature, 3 the resolver. *)
and visit_modtype ~kind mp mtb =
  let sign = field mtb 1 in
  walk_resolver ~kind ~owner:mp ~fields:(sign_body sign) ~algebraic:false (field mtb 3);
  visit_sign mp sign

(* The compiled library of [file] (the library segment's field 0). *)
let compiled_of file =
  try
    if not (Sys.file_exists file) then fail "no such file";
    field (library_value file) 0
  with e ->
    prerr_endline
      (Printf.sprintf "count.ml: cannot read %s: %s" file
         (match e with Failure s -> s | e -> Printexc.to_string e));
    exit 1

(* Pass 1: what the library of [file] declares, from its root module's
   signature. *)
let index_file file =
  let compiled = compiled_of file in
  let dp = field compiled 0 in
  Hashtbl.replace libraries_read (dp_to_string dp) ();
  Hashtbl.replace dependencies (dp_to_string dp) (dependencies_of compiled);
  index_sign (mp_key (block 0 [| dp |])) (field (field compiled 1) 1)

(* Pass 2: the walk. *)
let count_file file =
  let compiled = compiled_of file in
  let dp = field compiled 0 in
  lib := rocq_dp_to_string dp;
  set_walked compiled;
  bump "libraries";
  visit_module ~root:true (block 0 [| dp |]) (field compiled 1)

let () =
  let files =
    match List.tl (Array.to_list Sys.argv) with
    | "-entries" :: files -> show_entries := true; files
    | files -> files
  in
  if files = [] then begin
    prerr_endline "usage: ocaml misc/rocqchk-resolver-entries/count.ml [-entries] FILE.vo...";
    exit 2
  end;
  List.iter index_file files;
  List.iter count_file files;
  List.iter (fun k -> say "count %s %d" k (count_of k)) (classes @ [ "refused"; "unknown" ] @ rows);
  List.iter (fun k -> say "count kind-%s %d" k (count_of ("kind-" ^ k))) kinds;
  List.iter (fun k -> say "count %s %d" k (count_of k)) [ "resolvers"; "entries"; "libraries" ]
