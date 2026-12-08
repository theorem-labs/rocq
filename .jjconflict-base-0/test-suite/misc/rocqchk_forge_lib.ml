(* What the forge.ml files of misc/rocqchk_sigalias.sh,
   misc/rocqchk_nested_resolver.sh, misc/rocqchk_alias_label.sh,
   misc/rocqchk_inline_hint.sh, misc/rocqchk_primitive_type.sh,
   misc/rocqchk_alias_rewrite_rule.sh, misc/rocqchk_register_type.sh,
   misc/rocqchk_functor_loop_summary.sh,
   misc/rocqchk_walk_stop_summary.sh, misc/rocqchk_repeated_label.sh,
   misc/rocqchk_section_lets.sh, misc/rocqchk_register_ind_canonical.sh,
   misc/rocqchk_register_ind_label.sh, misc/rocqchk_name_parts.sh,
   misc/rocqchk_report_names.sh and misc/rocqchk_resolver_entries.sh (its
   forge.ml and count.ml) share:
   reading and writing the segments of a .vo file, copy-on-write edits of
   its values, the names that its terms hold, the declarations of its
   modules, module types and functors, the delta resolver's maps, and the
   command client. Each of them starts with

     #use "./misc/rocqchk_forge_lib.ml";;

   The misc scripts run ocaml from test-suite/. The ./ is needed: ocaml
   searches a #use path that does not start with ./ or / in the script's
   own directory and the standard library's, not in the current directory.

   Like misc/rocqchk-delta-alias/forge.ml, this uses only the OCaml
   standard library: a forger is an untrusted file producer, not another
   path through the kernel API. The value layouts it relies on are
   checker/values.ml's:

   - library segment: (compiled_library, _, _); compiled_library fields
     0 name, 1 root module_body, 4 dependencies (dirpath, vodigest) array,
     6 the retroknowledge actions, newest first;
   - summary segment: field 1, the same dependencies;
   - opaques segment: an array of None | Some ((term, universes), _);
   - module_body: 0 implementation wrapper (tag 0) [implementation], an
     implementation being Abstract (0) | FullStruct (1) | Algebraic (tag 0)
     | Struct (tag 1) [resolver; structure]; 1 signature, 2 algebraic type,
     3 delta resolver; module_type_body: 1 signature, 3 delta resolver;
   - signature: NoFunctor (tag 0) [structure] | MoreFunctor (tag 1)
     [mbid; module_type_body; signature]; structure: list of (label, field);
     field tags 0 constant, 1 inductive, 2 rules, 3 module, 4 module type;
   - constant_body: 9 fields, 2 body (Undef 0 | Def 1 [term] | OpaqueDef 2
     [opaque] | ...), 3 type;
   - term: Const is tag 10 [(constant, instance)], Ind tag 11
     [((mutual inductive, index), instance)], Construct tag 12
     [(((mutual inductive, index), constructor), instance)], Case tag 13
     [case_info (field 0: the inductive); ...], Proj tag 16
     [(projection_repr, unfolded); relevance; term], a projection_repr being
     (inductive, number of parameters, field, constant); constant and mutual
     inductive: Same (tag 0) [kn] | Dual (tag 1) [user kn; canonical kn];
     kn: [modpath; label; hash]; modpath: MPfile (tag 0) [dirpath] |
     MPbound (tag 1) [(number, identifier, dirpath)] | MPdot (tag 2)
     [modpath; label];
   - delta resolver: [root; module map; kernel-name map], the last an Int.Map
     from a name's stored hash to a KerName.Map of delta hints, Equiv being
     tag 1 [kn]; maps are the standard library's AVL nodes [l; key; data; r;
     height].

   The other layouts each helper relies on are in its comment. *)

let fail fmt = Printf.ksprintf failwith fmt
let say fmt = Printf.ksprintf (fun s -> print_string s; print_newline ()) fmt

(* {1 Segments, as misc/rocqchk-delta-alias/forge.ml} *)

type segment = {
  name : string;
  pos : int64;
  len : int64;
  hash : string;
}

let input_int64 ch =
  let rec go i accu =
    if i = 0 then accu
    else
      go (i - 1)
        (Int64.logor (Int64.shift_left accu 8)
           (Int64.of_int (input_byte ch)))
  in
  go 8 0L

let output_int64 ch n =
  for shift = 7 downto 0 do
    output_byte ch
      (Int64.to_int (Int64.logand 255L (Int64.shift_right_logical n (8 * shift))))
  done

let read_segments ch =
  seek_in ch 8;
  let summary_pos = input_int64 ch in
  LargeFile.seek_in ch summary_pos;
  let n = input_binary_int ch in
  Array.init n (fun _ ->
      let name = really_input_string ch (input_binary_int ch) in
      let pos = input_int64 ch in
      let len = input_int64 ch in
      let hash = really_input_string ch 16 in
      { name; pos; len; hash })

let read_vo file =
  let input = open_in_bin file in
  let header = really_input_string input 8 in
  let segments = read_segments input in
  let contents =
    Array.map
      (fun segment ->
        LargeFile.seek_in input segment.pos;
        segment.name, really_input_string input (Int64.to_int segment.len))
      segments
  in
  close_in input;
  header, segments, contents

let write_vo file header contents =
  let temporary = file ^ ".forged" in
  let output = open_out_bin temporary in
  output_string output header;
  output_int64 output 0L;
  let rewritten =
    Array.map
      (fun (name, data) ->
        let pos = LargeFile.pos_out output in
        output_string output data;
        let hash = Digest.string data in
        output_string output hash;
        { name; pos; len = Int64.of_int (String.length data); hash })
      contents
  in
  let summary_pos = LargeFile.pos_out output in
  output_binary_int output (Array.length rewritten);
  Array.iter
    (fun segment ->
      output_binary_int output (String.length segment.name);
      output_string output segment.name;
      output_int64 output segment.pos;
      output_int64 output segment.len;
      output_string output segment.hash)
    rewritten;
  LargeFile.seek_out output 8L;
  output_int64 output summary_pos;
  close_out output;
  Sys.rename temporary file;
  rewritten

(* The data of the segment [name] of [file]. *)
let segment file name =
  let _, _, contents = read_vo file in
  match Array.find_opt (fun (n, _) -> String.equal n name) contents with
  | Some (_, data) -> data
  | None -> fail "%s has no %s segment" file name

(* The value that the segment [name] of [file] holds. *)
let segment_value file name = Obj.repr (Marshal.from_string (segment file name) 0)

(* The value of the library segment of [file]. *)
let library_value file = segment_value file "library"

(* Rewrite the segments named in [edits] with their functions, keep the
   others byte for byte, and write [dst] with fresh segment checksums. *)
let rewrite_vo ~src ~dst edits =
  let header, _, contents = read_vo src in
  List.iter
    (fun (name, _) ->
      if not (Array.exists (fun (n, _) -> String.equal n name) contents) then
        fail "%s has no %s segment" src name)
    edits;
  let contents =
    Array.map
      (fun (name, data) ->
        match List.assoc_opt name edits with
        | None -> name, data
        | Some edit ->
          let value = edit (Obj.repr (Marshal.from_string data 0)) in
          name, Marshal.to_string (Obj.obj value) [])
      contents
  in
  let segments = write_vo dst header contents in
  Array.iter
    (fun s ->
      say "wrote %s: segment %s, %Ld bytes, checksum %s" dst s.name s.len
        (Digest.to_hex s.hash))
    segments

(* Run [f tmp] with [tmp] a scratch path beside [dst]: on success rename
   [tmp] to [dst], on failure remove [tmp] if it was written. A forger
   writes its output to [tmp] and reports before the rename, so a file that
   fails to forge leaves no [dst] a reader would take for a forgery. *)
let with_unchecked dst f =
  let tmp = dst ^ ".unchecked" in
  try
    f tmp;
    Sys.rename tmp dst
  with e ->
    if Sys.file_exists tmp then Sys.remove tmp;
    raise e

(* {1 Values} *)

let field = Obj.field
let tag = Obj.tag
let size = Obj.size
let is_block o = not (Obj.is_int o)
let to_str (o : Obj.t) : string = Obj.obj o
let to_int (o : Obj.t) : int = Obj.obj o
let empty = Obj.repr 0

let block t fields =
  let b = Obj.new_block t (Array.length fields) in
  Array.iteri (fun i v -> Obj.set_field b i v) fields;
  b

(* [o] must be a block with tag [t], and with [size] fields when [size] is
   given. *)
let expect ?size what t o =
  if Obj.is_int o || tag o <> t then
    fail "%s: expected a block with tag %d, found %s" what t
      (if Obj.is_int o then Printf.sprintf "the integer %d" (to_int o)
       else Printf.sprintf "tag %d" (tag o));
  match size with
  | Some s when Obj.size o <> s ->
    fail "%s: expected a block with %d fields, found %d" what s (Obj.size o)
  | _ -> ()

(* [o] with field [i] replaced by [f] of it; [o] is copied only when the field
   changes, so that a value shared with another part of the file is never
   modified in place. *)
let upd i f o =
  let x = field o i in
  let y = f x in
  if y == x then o
  else begin
    let o' = Obj.dup o in
    Obj.set_field o' i y;
    o'
  end

let set i v o = upd i (fun _ -> v) o

let map_array f a =
  let res = ref a in
  for i = 0 to size a - 1 do
    let x = field a i in
    let y = f x in
    if y != x then begin
      if !res == a then res := Obj.dup a;
      Obj.set_field !res i y
    end
  done;
  !res

let rec list_of o = if Obj.is_int o then [] else field o 0 :: list_of (field o 1)

let rec map_list f l =
  if Obj.is_int l then l
  else
    let hd = field l 0 and tl = field l 1 in
    let hd' = f hd and tl' = map_list f tl in
    if hd' == hd && tl' == tl then l else block 0 [| hd'; tl' |]

(* {1 Names} *)

let dp_to_string dp = String.concat "." (List.rev_map to_str (list_of dp))

let rec mp_to_string mp =
  match tag mp with
  | 0 -> dp_to_string (field mp 0)
  | 1 ->
    let mbid = field mp 0 in
    Printf.sprintf "<%s#%d>" (to_str (field mbid 1)) (to_int (field mbid 0))
  | 2 -> mp_to_string (field mp 0) ^ "." ^ to_str (field mp 1)
  | t -> fail "module path with tag %d" t

let kn_mp kn = field kn 0
let kn_label kn = to_str (field kn 1)
let kn_hash kn = to_int (field kn 2)
let kn_to_string kn = mp_to_string (kn_mp kn) ^ "." ^ kn_label kn

let kn_equal a b =
  a == b
  || (String.equal (kn_label a) (kn_label b) && compare (kn_mp a) (kn_mp b) = 0)

(* The user name of a constant or an inductive. *)
let cst_user c = field c 0

let dual user canonical = block 1 [| user; canonical |]

let mp_is_dot name mp = tag mp = 2 && String.equal (to_str (field mp 1)) name
let mp_is_bound mp = tag mp = 1

(* The (user, canonical) halves of a constant or a mutual inductive: a Same
   name gives its one name for both. *)
let halves what m =
  if Obj.is_int m then fail "%s: expected Same or Dual, found the integer %d" what (to_int m);
  match tag m, size m with
  | 0, 1 -> field m 0, field m 0
  | 1, 2 -> field m 0, field m 1
  | t, s -> fail "%s: expected Same (tag 0, 1 field) or Dual (tag 1, 2 fields), found tag %d with %d fields" what t s

(* The name with the user half [user] and the canonical half [canonical]:
   Same when they are one block, else Dual. *)
let name_of user canonical = if user == canonical then block 0 [| user |] else dual user canonical

(* A copy of the kernel name [kn] with the stored hash [h]. *)
let with_hash h kn = set 2 (Obj.repr h) kn

(* The module path MPdot (mp, label). *)
let mp_dot mp label = block 2 [| mp; Obj.repr label |]

(* The hashes of kernel/names.ml, with Hashset.Combine's combine and
   combinesmall (clib/hashset.ml): Id.hash is CString.hash (clib/cString.ml,
   the characters' codes folded as accu * 19 + c, not the standard
   library's String.hash), Int.hash keeps the low 30 bits, DirPath.hash
   folds its identifiers in their stored order (innermost first),
   MBId.hash combines the number, the identifier and the dirpath,
   ModPath.hash tags MPfile 1, MPbound 2 and MPdot 3, and KerName.make
   stores the hash of its module path and label, truncated to 30 bits. *)
let hash_combine x y = (x * 65599) + y
let hash_combinesmall x y = (7 * x) + y

let id_hash s =
  let h = ref 0 in
  String.iter (fun c -> h := (!h * 19) + Char.code c) s;
  !h

let dp_hash dp =
  List.fold_left (fun accu id -> hash_combine (id_hash (to_str id)) accu) 0 (list_of dp)

let rec mp_hash mp =
  match tag mp with
  | 0 -> hash_combinesmall 1 (dp_hash (field mp 0))
  | 1 ->
    let mbid = field mp 0 in
    hash_combinesmall 2
      (hash_combine (to_int (field mbid 0) land 0x3FFFFFFF)
         (hash_combine (id_hash (to_str (field mbid 1))) (dp_hash (field mbid 2))))
  | 2 -> hash_combinesmall 3 (hash_combine (mp_hash (field mp 0)) (id_hash (to_str (field mp 1))))
  | t -> fail "module path with tag %d" t

(* The hash KerName.make stores for the name [mp].[label]. *)
let kn_refhash mp label = hash_combine (mp_hash mp) (id_hash label) land 0x3FFFFFFF

(* The kernel name [mp].[label], with the hash KerName.make gives it. *)
let kn_make mp label = block 0 [| mp; Obj.repr label; Obj.repr (kn_refhash mp label) |]

(* Names as rocqchk prints them (kernel/names.ml): DirPath.to_string, which
   prints the empty path as <>; ModPath.to_string, where a bound module path
   prints as MBId.to_string, its dirpath (uniq_ident field 2), a dot and its
   identifier (field 1); KerName.to_string. mp_to_string above prints a
   bound path otherwise, as <identifier#number>. *)
let rocq_dp_to_string dp = if Obj.is_int dp then "<>" else dp_to_string dp

let rec rocq_mp_to_string mp =
  match tag mp with
  | 0 -> rocq_dp_to_string (field mp 0)
  | 1 -> let mbid = field mp 0 in rocq_dp_to_string (field mbid 2) ^ "." ^ to_str (field mbid 1)
  | 2 -> rocq_mp_to_string (field mp 0) ^ "." ^ to_str (field mp 1)
  | t -> fail "module path with tag %d" t

let rocq_kn_to_string kn = rocq_mp_to_string (kn_mp kn) ^ "." ^ kn_label kn

(* CheckNames.quote: a name between double quotes, escaped by
   String.escaped. *)
let quote s = "\"" ^ String.escaped s ^ "\""

(* A kernel name and a module path as rocqchk prints and quotes them. *)
let kn_s kn = quote (rocq_kn_to_string kn)
let mp_s mp = quote (rocq_mp_to_string mp)

(* The user and canonical halves of a constant or mutual inductive name as
   rocqchk prints and quotes them. *)
let show_name n =
  let user, canonical = halves "the leaf's name" n in
  Printf.sprintf "user=%s canonical=%s" (kn_s user) (kn_s canonical)
(* ModPath.compare (kernel/names.ml): two dot paths by their labels first;
   a file path before a bound one, a bound one before a dot path. A dirpath
   is a list of identifiers, compared as DirPath.compare does
   (List.compare String.compare); a bound module identifier by its number,
   then its identifier, then its dirpath (MBId.compare). *)
let dp_compare a b = List.compare String.compare (List.map to_str (list_of a)) (List.map to_str (list_of b))

let rec mp_compare a b =
  if a == b then 0
  else
    match tag a, tag b with
    | 0, 0 -> dp_compare (field a 0) (field b 0)
    | 1, 1 ->
      let x = field a 0 and y = field b 0 in
      let c = compare (to_int (field x 0)) (to_int (field y 0)) in
      if c <> 0 then c
      else
        let c = String.compare (to_str (field x 1)) (to_str (field y 1)) in
        if c <> 0 then c else dp_compare (field x 2) (field y 2)
    | 2, 2 ->
      let c = String.compare (to_str (field a 1)) (to_str (field b 1)) in
      if c <> 0 then c else mp_compare (field a 0) (field b 0)
    | 0, _ -> -1
    | 1, 0 -> 1
    | 1, _ -> -1
    | _ -> 1

(* {1 Terms} *)

(* Copy-on-write map of [fc] over the Const nodes of a term, of [fi] over
   its Ind nodes, of [fk] over its Construct nodes, of [fp] over the
   projection of each Proj node and of [fci] over the case_info of each
   Case node. [fc] gets the (constant, instance) pair, [fi] the
   ((mutual inductive, index), instance) pair, [fk] the
   (((mutual inductive, index), constructor), instance) pair, [fp] the
   (projection_repr, unfolded) pair, the projection_repr being (inductive,
   number of parameters, field, constant), and [fci] the case_info, whose
   field 0 is the inductive; each returns its replacement, or None. Every
   function but [fc] leaves its nodes as they are by default. [fa] gets each
   App node before its subterms, and returns its replacement, whose
   subterms are then left as they are, or None (the default). The order is
   that of HConstr.of_constr (kernel/hConstr.ml): an App's head, then its
   arguments from left to right; a Case's case_info, then its parameters,
   return clause, inversion, scrutinee and branches; a Proj's projection,
   then its argument. *)
let rec map_constr ?(fi = fun _ -> None) ?(fk = fun _ -> None) ?(fp = fun _ -> None)
    ?(fci = fun _ -> None) ?(fa = fun _ -> None) fc c =
  if Obj.is_int c then c
  else
    let m = map_constr ~fi ~fk ~fp ~fci ~fa fc in
    let either f x = match f x with Some y -> y | None -> x in
    match tag c with
    | 5 -> c |> upd 0 m |> upd 2 m (* Cast *)
    | 6 | 7 -> c |> upd 1 m |> upd 2 m (* Prod, Lambda *)
    | 8 -> c |> upd 1 m |> upd 2 m |> upd 3 m (* LetIn *)
    | 9 -> (* App *)
      (match fa c with Some c' -> c' | None -> c |> upd 0 m |> upd 1 (map_array m))
    | 10 -> (* Const *)
      (match fc (field c 0) with Some p -> block 10 [| p |] | None -> c)
    | 11 -> (* Ind *)
      (match fi (field c 0) with Some p -> block 11 [| p |] | None -> c)
    | 12 -> (* Construct *)
      (match fk (field c 0) with Some p -> block 12 [| p |] | None -> c)
    | 13 -> (* Case: info, instance, params, return, invert, scrutinee, branches *)
      c
      |> upd 0 (either fci)
      |> upd 2 (map_array m)
      |> upd 3 (upd 0 (upd 1 m))
      |> upd 4 (fun iv -> if Obj.is_int iv then iv else upd 0 (map_array m) iv)
      |> upd 5 m
      |> upd 6 (map_array (upd 1 m))
    | 14 | 15 -> (* Fix, CoFix: (_, (names, types, bodies)) *)
      upd 0 (upd 1 (fun prec -> prec |> upd 1 (map_array m) |> upd 2 (map_array m))) c
    | 16 -> c |> upd 0 (either fp) |> upd 2 m (* Proj: projection, relevance, argument *)
    | 20 -> c |> upd 1 (map_array m) |> upd 2 m |> upd 3 m (* Array *)
    | _ -> c

(* The type and, for a definition, the body of a constant_body. *)
let map_cb ?fi fc cb =
  cb
  |> upd 3 (map_constr ?fi fc)
  |> upd 2 (fun body ->
         if is_block body && tag body = 1 then upd 0 (map_constr ?fi fc) body else body)

(* The constants, and the inductives, that the type and the body of a
   constant_body name, in the order map_cb meets them. *)
let cb_constants cb =
  let acc = ref [] in
  ignore (map_cb (fun p -> acc := field p 0 :: !acc; None) cb);
  List.rev !acc

let cb_inductives cb =
  let acc = ref [] in
  ignore (map_cb ~fi:(fun p -> acc := field (field p 0) 0 :: !acc; None) (fun _ -> None) cb);
  List.rev !acc

(* A rewrite of Const nodes that counts what it changes. *)
let counted count f p =
  match f p with
  | Some _ as r -> incr count; r
  | None -> None

(* Name the constant [user] as an alias of [canonical] where a term mentions
   it: (user) becomes (user, canonical). *)
let retarget ~user ~canonical p =
  let c = field p 0 in
  if kn_equal (cst_user c) user then Some (block 0 [| dual (cst_user c) canonical; field p 1 |])
  else None

(* {1 Name leaves} *)

(* The names a term holds, by the node that holds them: Const (a
   constant), Ind, Construct, a Proj's inductive and its name (a constant),
   and a Case's inductive (its case_info's ci_ind). *)
type leaf = Const_leaf | Ind_leaf | Construct_leaf | Proj_ind | Proj_name | Case_ind

let leaf_kinds =
  [ ("const", Const_leaf); ("ind", Ind_leaf); ("construct", Construct_leaf); ("projind", Proj_ind);
    ("projname", Proj_name); ("case", Case_ind) ]

let leaf_of_string s =
  match List.assoc_opt s leaf_kinds with
  | Some k -> k
  | None -> fail "no leaf kind %s (%s)" s (String.concat ", " (List.map fst leaf_kinds))

let leaf_to_string k = fst (List.find (fun (_, k') -> k' = k) leaf_kinds)

(* The fields that lead to the leaf's name (a constant or a mutual
   inductive) from the value that map_constr gives the function of its node
   (see map_constr). *)
let leaf_path = function
  | Const_leaf -> [ 0 ]
  | Ind_leaf | Case_ind -> [ 0; 0 ]
  | Construct_leaf | Proj_ind -> [ 0; 0; 0 ]
  | Proj_name -> [ 0; 3 ]

let rec get_path path o = match path with [] -> o | i :: rest -> get_path rest (field o i)

(* [o] with the value at [path] replaced by [f] of it, copy-on-write. *)
let rec upd_path path f o = match path with [] -> f o | i :: rest -> upd i (upd_path rest f) o

let leaf_name kind site = get_path (leaf_path kind) site

(* Copy-on-write map of [f kind site] over the leaves of a term, in
   map_constr's order: [site] is the value that map_constr gives the
   function of the leaf's node, and [f] returns its replacement, [site]
   itself to keep it. A Proj gives its inductive, then its name. *)
let map_leaves f t =
  let changed site site' = if site' == site then None else Some site' in
  map_constr
    ~fi:(fun s -> changed s (f Ind_leaf s))
    ~fk:(fun s -> changed s (f Construct_leaf s))
    ~fp:(fun s -> changed s (f Proj_name (f Proj_ind s)))
    ~fci:(fun s -> changed s (f Case_ind s))
    (fun s -> changed s (f Const_leaf s))
    t

let leaf_labelled kind label k site =
  k = kind && String.equal (kn_label (cst_user (leaf_name k site))) label

(* The sites of the leaves of [kind] in [t] whose name has a user half
   labelled [label], in map_constr's order. *)
let leaves kind label t =
  let acc = ref [] in
  ignore (map_leaves (fun k s -> if leaf_labelled kind label k s then acc := s :: !acc; s) t);
  List.rev !acc

(* An editor of the [nth] (from 1) site of [kind] whose name has a user half
   labelled [label], for any walk that calls [visit kind site] on each name
   it meets, a site having a leaf's layout (leaf_path): (visit, result),
   where [visit] replaces that site by [f] of it, and [result ()] gives the
   site before and after, and the number of such sites met, or fails if the
   walk met fewer than [nth]. [noun] names the sites in that failure. *)
let nth_site_editor ~noun kind label nth f =
  let seen = ref 0 and change = ref None in
  let visit k s =
    if leaf_labelled kind label k s then begin
      incr seen;
      if !seen = nth then begin
        let s' = f s in
        change := Some (s, s');
        s'
      end
      else s
    end
    else s
  in
  let result () =
    match !change with
    | Some (s, s') -> (s, s', !seen)
    | None -> fail "%d %s %s labelled %s, and no number %d" !seen (leaf_to_string kind) noun label nth
  in
  (visit, result)

(* An editor of the [nth] (from 1) leaf of [kind] whose name has a user half
   labelled [label], counted over every term that the editor rewrites, in
   the order it rewrites them: (edit, result), where [edit] rewrites a term,
   replacing that leaf's site by [f] of it, and [result ()] gives the site
   before and after, and the number of such leaves seen, or fails if
   [edit] met fewer than [nth]. *)
let nth_leaf_editor kind label nth f =
  let visit, result = nth_site_editor ~noun:"leaves" kind label nth f in
  ((fun t -> map_leaves visit t), result)

(* nth_leaf_editor for the editor that sets the [nth] leaf of [kind]
   labelled [label] to the name with the user part and the canonical part
   that [parts] gives for its name (Same or Dual, name_of). *)
let nth_leaf_namer kind label nth parts =
  nth_leaf_editor kind label nth
    (upd_path (leaf_path kind) (fun n -> let user, canonical = parts n in name_of user canonical))

(* {1 Structures and modules} *)

let item_label item = to_str (field item 0)
let item_field item = field item 1

(* The constant fields of a structure, each rewritten by [map_cb fc]. *)
let map_consts fc =
  map_list (upd 1 (fun sfb -> if tag sfb = 0 then upd 0 (map_cb fc) sfb else sfb))

let struc_find struc name =
  match List.find_opt (fun it -> String.equal (item_label it) name) (list_of struc) with
  | Some it -> item_field it
  | None -> fail "no field %s" name

let struc_update struc name f =
  let found = ref false in
  let struc =
    map_list
      (fun it ->
        if String.equal (item_label it) name then begin
          found := true;
          upd 1 f it
        end
        else it)
      struc
  in
  if not !found then fail "no field %s" name;
  struc

let nofunctor what sign =
  expect ~size:1 (what ^ "'s signature (NoFunctor)") 0 sign;
  field sign 0

let module_of struc name =
  let sfb = struc_find struc name in
  expect ~size:1 ("field " ^ name ^ " (a module)") 3 sfb;
  field sfb 0

(* The structure of the type of the module [name] of [struc], which is not
   a functor. *)
let sig_struc struc name = nofunctor ("module " ^ name) (field (module_of struc name) 1)

(* The constant_body of the field [sfb], the constant [name]. *)
let cb_of_field name sfb =
  expect ~size:1 ("field " ^ name ^ " (a constant)") 0 sfb;
  let cb = field sfb 0 in
  expect ~size:9 (name ^ "'s constant_body") 0 cb;
  cb

let constant_of struc name = cb_of_field name (struc_find struc name)

(* [struc] with the constant_body of its constant [name] replaced by [f] of
   it. *)
let constant_update struc name f =
  struc_update struc name (fun sfb -> set 0 (f (cb_of_field name sfb)) sfb)

let impl_of mb = field (field mb 0) 0

let impl_kind i =
  if Obj.is_int i then
    match to_int i with 0 -> "Abstract" | 1 -> "FullStruct" | n -> Printf.sprintf "implementation %d" n
  else
    match tag i with 0 -> "Algebraic" | 1 -> "Struct" | t -> Printf.sprintf "implementation tag %d" t

(* [name]'s module_body [mb], declared without a type: its implementation is
   FullStruct (the immediate 1). *)
let expect_fullstruct name mb =
  expect ~size:1 (name ^ "'s implementation wrapper") 0 (field mb 0);
  let i = impl_of mb in
  if is_block i || to_int i <> 1 then fail "%s's implementation is %s" name (impl_kind i)

(* The structure of the body of the functor [name], [mb], declared without a
   type: its implementation is FullStruct, and its type is MoreFunctor (tag
   1) [bound name; parameter type; NoFunctor (tag 0) [structure]], one
   parameter. *)
let functor_body name mb =
  expect_fullstruct name mb;
  let ty = field mb 1 in
  expect ~size:3 (name ^ "'s type (MoreFunctor)") 1 ty;
  nofunctor (name ^ "'s body") (field ty 2)

(* [struc] with the body of the functor [name] made [body]: the fields 0 of
   SFBmodule, 1 of module_body (its type, MoreFunctor), 2 of MoreFunctor
   and 0 of NoFunctor ([functor_body]). *)
let set_functor_body struc name body = struc_update struc name (upd 0 (upd 1 (upd 2 (set 0 body))))

(* [struc] with the structure of the type of the module [name] made [s]:
   the fields 0 of SFBmodule, 1 of module_body and 0 of NoFunctor
   ([sig_struc]). *)
let set_sig_struc struc name s = struc_update struc name (upd 0 (upd 1 (set 0 s)))

(* checker/values.ml's layouts of what an Algebraic implementation holds: a
   module path MPfile (tag 0) [dirpath] | MPbound (tag 1) [bound name] |
   MPdot (tag 2) [module path; label]; an expression MENoFunctor (tag 0)
   [algebraic expression] | MEMoreFunctor (tag 1) [expression]; an
   algebraic expression MEident (tag 0) [module path] | MEapply (tag 1)
   [algebraic expression; module path] | MEwith (tag 2) [algebraic
   expression; with_declaration]. *)

let dot mp label = block 2 [| mp; Obj.repr label |]

(* The expression of the module_body [mb]: field 0 is the implementation
   wrapper (tag 0) [implementation], here Algebraic (tag 0) [expression]. *)
let expression what mb =
  let wrapper = field mb 0 in
  expect ~size:1 (what ^ "'s implementation wrapper") 0 wrapper;
  let impl = field wrapper 0 in
  expect ~size:1 (what ^ "'s implementation (Algebraic)") 0 impl;
  field impl 0

(* The algebraic expression under MENoFunctor. *)
let no_functor what e =
  expect ~size:1 (what ^ " (MENoFunctor)") 0 e;
  field e 0

(* The path of an MEident. *)
let ident what a =
  expect ~size:1 (what ^ " (MEident)") 0 a;
  field a 0

(* The head and the argument of an MEapply. *)
let apply what a =
  expect ~size:2 (what ^ " (MEapply)") 1 a;
  field a 0, field a 1

let me_no_functor a = block 0 [| a |]
let me_ident mp = block 0 [| mp |]
let me_apply head mp = block 1 [| head; mp |]

(* [struc] with the module [name]'s expression replaced by [e]: the fields 0
   of SFBmodule, of module_body and of the wrapper. Only the blocks above
   the new expression are copied. *)
let set_expression struc name e = struc_update struc name (upd 0 (upd 0 (set 0 (block 0 [| e |]))))

(* [struc] with the alias [name] made an alias of [target]. *)
let alias struc name target =
  ignore (ident (name ^ "'s expression")
            (no_functor (name ^ "'s expression") (expression name (module_of struc name))));
  set_expression struc name (me_no_functor (me_ident target))

(* The first name, among the constants ([names] = cb_constants, the default)
   or the inductives ([names] = cb_inductives) that a constant of [struc]
   names, whose user name has label [label] and a module path satisfying
   [in_mp]. *)
let find_kn ?(names = cb_constants) struc ~label ~in_mp =
  let found = ref None in
  List.iter
    (fun it ->
      let sfb = item_field it in
      if Option.is_none !found && tag sfb = 0 then
        List.iter
          (fun c ->
            let u = cst_user c in
            if Option.is_none !found && String.equal (kn_label u) label && in_mp (kn_mp u)
            then found := Some u)
          (names (field sfb 0)))
    (list_of struc);
  match !found with
  | Some kn -> kn
  | None -> fail "no declaration labelled %s is mentioned there" label

let root_struc disk =
  let root = field (field disk 0) 1 in
  let i = impl_of root in
  if is_block i then fail "the library's root module has a %s implementation" (impl_kind i);
  nofunctor "the library" (field root 1)

let set_root_struc disk struc =
  let compiled = field disk 0 in
  Obj.set_field compiled 1 (upd 1 (set 0 struc) (field compiled 1))

(* The constants that the declarations of a structure name, in its
   modules, their implementations, module types and functors too; with
   [~names:cb_inductives], the mutual inductives that they name. A
   signature is NoFunctor (tag 0) [structure] | MoreFunctor (tag 1) [mbid;
   module type; signature]; a module, and a module type, has its signature
   in field 1. *)
let rec sign_constants ?(names = cb_constants) acc sign =
  match tag sign with
  | 0 -> struc_constants ~names acc (field sign 0)
  | 1 ->
    sign_constants ~names (sign_constants ~names acc (field (field sign 1) 1)) (field sign 2)
  | t -> fail "signature tag %d" t

and struc_constants ?(names = cb_constants) acc struc =
  List.fold_left
    (fun acc it ->
      let sfb = item_field it in
      match tag sfb with
      | 0 -> List.rev_append (names (field sfb 0)) acc
      | 3 ->
        let mb = field sfb 0 in
        let acc = sign_constants ~names acc (field mb 1) in
        let i = impl_of mb in
        if is_block i && tag i = 1 then struc_constants ~names acc (field i 1) else acc
      | 4 -> sign_constants ~names acc (field (field sfb 0) 1)
      | _ -> acc)
    acc (list_of struc)

(* The stored action list of the library. *)
let retro_of disk =
  let compiled = field disk 0 in
  if size compiled <> 7 then fail "compiled_library has %d fields, not 7" (size compiled);
  field compiled 6

(* [disk] with the action list [retro]; the compiled library is copied, not
   changed in place. *)
let with_retro retro disk = upd 0 (set 6 retro) disk

(* {1 Where a declaration is} *)

(* A step from a structure to the structure that its field [name] holds:
   Module, that of the module's signature, which is no functor; Modtype,
   that of a module type's signature; Functor_body, the structure under the
   parameters of a functor's signature; Functor_param, that of the type of a
   functor's first parameter; Impl, that of a module's Struct
   implementation (a module sealed by a module type: the structure that
   impl_of gives). Written M:name, T:name, F:name, P:name and S:name. *)
type step =
  | Module of string
  | Modtype of string
  | Functor_body of string
  | Functor_param of string
  | Impl of string

let step_of_string s =
  let bad () = fail "no step %s: M:, T:, F:, P: or S: and a field name" s in
  if String.length s < 3 || s.[1] <> ':' then bad ();
  let name = String.sub s 2 (String.length s - 2) in
  match s.[0] with
  | 'M' -> Module name
  | 'T' -> Modtype name
  | 'F' -> Functor_body name
  | 'P' -> Functor_param name
  | 'S' -> Impl name
  | _ -> bad ()

(* A declaration: the steps from the library's structure to the structure
   that holds it, and its field name. Written as the steps and the name,
   joined by /: T:MT/t is the field t of the module type MT; t alone, the
   field t of the library. *)
let decl_of_string s =
  match List.rev (String.split_on_char '/' s) with
  | name :: rsteps -> (List.rev_map step_of_string rsteps, name)
  | [] -> fail "no declaration in %S" s

(* [sign] with the structure under its parameters replaced by [f] of it. *)
let rec functor_body_update what f sign =
  match tag sign with
  | 0 -> upd 0 f sign
  | 1 -> upd 2 (functor_body_update what f) sign
  | t -> fail "%s: signature tag %d" what t

(* [struc] with the structure that [step] reaches replaced by [f] of it. *)
let step_update step f struc =
  let module_field name sfb = expect ~size:1 ("field " ^ name ^ " (a module)") 3 sfb in
  let more_functor name sign = expect ~size:3 (name ^ "'s signature (MoreFunctor)") 1 sign in
  let sign_struc what sign = ignore (nofunctor what sign); upd 0 f sign in
  match step with
  | Module name ->
    struc_update struc name (fun sfb ->
        module_field name sfb;
        upd 0 (upd 1 (sign_struc ("module " ^ name))) sfb)
  | Modtype name ->
    struc_update struc name (fun sfb ->
        expect ~size:1 ("field " ^ name ^ " (a module type)") 4 sfb;
        upd 0 (upd 1 (sign_struc ("module type " ^ name))) sfb)
  | Functor_body name ->
    struc_update struc name (fun sfb ->
        module_field name sfb;
        upd 0 (upd 1 (fun sign -> more_functor name sign; functor_body_update name f sign)) sfb)
  | Functor_param name ->
    struc_update struc name (fun sfb ->
        module_field name sfb;
        upd 0
          (upd 1 (fun sign ->
               more_functor name sign;
               upd 1 (upd 1 (sign_struc (name ^ "'s first parameter type"))) sign))
          sfb)
  | Impl name ->
    struc_update struc name (fun sfb ->
        module_field name sfb;
        upd 0
          (upd 0
             (upd 0 (fun impl ->
                  expect ~size:2 (name ^ "'s implementation (Struct)") 1 impl;
                  upd 1 f impl)))
          sfb)

let rec structure_update steps f struc =
  match steps with
  | [] -> f struc
  | step :: rest -> step_update step (structure_update rest f) struc

(* The structure that [steps] reach from [struc]. *)
let struc_at steps struc =
  let found = ref empty in
  ignore (structure_update steps (fun s -> found := s; s) struc);
  !found

(* The field [name] of [struc], a module or a module type, with its delta
   resolver (module_body and module_type_body field 3: a functor's is its
   module_body's) replaced by [f] of it; with [~impl:true], the resolver of
   the module's Struct implementation (field 0) instead. *)
let resolver_update ?(impl = false) struc name f =
  struc_update struc name (fun sfb ->
      match tag sfb, impl with
      | (3 | 4), false -> upd 0 (upd 3 f) sfb
      | 3, true ->
        upd 0
          (upd 0
             (upd 0 (fun i ->
                  expect ~size:2 (name ^ "'s implementation (Struct)") 1 i;
                  upd 0 f i)))
          sfb
      | t, _ -> fail "field %s (tag %d) has no such delta resolver" name t)

(* The field [name] of [struc], a functor, with the delta resolver of its
   first parameter's type (the module_type_body in field 1 of its
   MoreFunctor signature) replaced by [f] of it. *)
let param_resolver_update struc name f =
  struc_update struc name (fun sfb ->
      expect ~size:1 ("field " ^ name ^ " (a module)") 3 sfb;
      upd 0
        (upd 1 (fun sign ->
             expect ~size:3 (name ^ "'s signature (MoreFunctor)") 1 sign;
             upd 1 (upd 3 f) sign))
        sfb)

(* [disk] with the delta resolver of the library's root module replaced by
   [f] of it; the compiled library is changed in place, as set_root_struc
   does. *)
let set_root_resolver disk f =
  let compiled = field disk 0 in
  Obj.set_field compiled 1 (upd 3 f (field compiled 1))

(* {1 Terms and names of a declaration} *)

(* The index, in the library's table of opaque proofs, of the proof of the
   constant_body [cb], whose body is OpaqueDef (tag 2) [opaque], an opaque
   being [substitutions; cooking information; dirpath; index]. *)
let opaque_index what cb =
  let body = field cb 2 in
  expect ~size:1 (what ^ "'s body (OpaqueDef)") 2 body;
  let o = field body 0 in
  expect ~size:4 (what ^ "'s opaque handle") 0 o;
  to_int (field o 3)

(* The term of entry [i] of the table of opaque proofs (the opaques
   segment), an array whose entries are None or Some ((term, universes),
   _). *)
let entry_term what tbl i =
  if i < 0 || i >= size tbl then fail "%s: no entry %d in a table of %d" what i (size tbl);
  let e = field tbl i in
  if Obj.is_int e then fail "%s: entry %d of the table is empty" what i;
  field (field (field e 0) 0) 0

(* The body Def (tag 1) [term] of the constant_body [cb]. *)
let def_body what cb =
  let body = field cb 2 in
  expect ~size:1 (what ^ "'s body (Def)") 1 body;
  body

(* The mutual_inductive_body of the field [sfb], the inductive [name]; its
   field 0 is the array of its packets (one_inductive_body: 0 the type's
   name, 6 mind_user_lc, the constructors' types, 10 mind_nf_lc, the same
   as (rel_context, term) pairs, 13 mind_recargs). *)
let mind_of_field name sfb =
  expect ~size:1 ("field " ^ name ^ " (an inductive)") 1 sfb;
  field sfb 0

(* [ctx], a rel_context (innermost declaration first: LocalAssum (tag 0)
   [annot; type] | LocalDef (tag 1) [annot; value; type]), with the terms of
   its declarations rewritten by [f], outermost declaration first, a
   LocalDef's value before its type. *)
let map_rel_context f ctx =
  let decls = list_of ctx in
  let decls' =
    List.rev_map (fun d -> if tag d = 0 then upd 1 f d else d |> upd 1 f |> upd 2 f) (List.rev decls)
  in
  if List.for_all2 ( == ) decls decls' then ctx
  else List.fold_right (fun d l -> block 0 [| d; l |]) decls' empty

(* [struc] with the rewrite_rules_body of its field [name] (tag 2
   [rewrite_rules_body], whose field 0 is the list of (constant,
   rewrite_rule) pairs) replaced by [f] of it. *)
let rules_update struc name f =
  struc_update struc name (fun sfb ->
      expect ~size:1 ("field " ^ name ^ " (rewrite rules)") 2 sfb;
      upd 0 f sfb)

(* [disk] with the structure that [steps] reach (structure_update) rewritten
   by [f]. [steps] empty rewrites the root structure itself. *)
let in_struc steps f disk =
  set_root_struc disk (structure_update steps f (root_struc disk));
  disk

(* A [struc]-to-[struc] editor. [ind_edit name f struc] rewrites the
   mutual-inductive field [name] of [struc] (mind_of_field) by [f] of its
   mutual_inductive_body (field 0 of the sfb). *)
let ind_edit name f struc =
  struc_update struc name (fun sfb ->
      ignore (mind_of_field name sfb);
      upd 0 f sfb)

(* [packet0_edit name f]: [ind_edit] over packet 0 (field 0 of the array of
   packets, field 0 of the body) of [name]. *)
let packet0_edit name f = ind_edit name (upd 0 (upd 0 f))

(* A packet editor that rewrites the packet's mind_record (field 4) by [f]
   after checking it is a PrimRecord (tag 0, size 5: 0 the record's id, 1 the
   projection labels, 2 the relevances, 3 the tys). *)
let prim_record_update name f =
  upd 4 (fun r ->
      expect ~size:5 (name ^ "'s mind_record (PrimRecord)") 0 r;
      f r)

(* [decl_edits src decl where mk]: the segment edits (rewrite_vo) that
   rewrite terms of the declaration [decl] (decl_of_string) of the file
   [src]. [where] is type (the constant's declared type), body (its
   transparent body), opaque (its proof, in the table of opaque proofs),
   lc<k> (constructor k, from 1, of the inductive's first packet: both
   mind_user_lc and mind_nf_lc), user_lc<k> (mind_user_lc alone),
   nf_lc<k> (mind_nf_lc alone, context outermost first then conclusion),
   arity_ctxt (mind_arity_ctxt), user_arity (mind_user_arity), params
   (mind_params_ctxt) or record_tys<k> (field k, from 1, of PrimRecord
   tys). [mk what] gives the rewrite of each of these terms, [what]
   naming it. *)
let decl_edits src (steps, name) where mk =
  let library f = [ ("library", in_struc steps f) ] in
  let parse_index prefix w =
    let len = String.length prefix in
    if String.length w > len && String.equal (String.sub w 0 len) prefix then
      match int_of_string_opt (String.sub w len (String.length w - len)) with
      | Some k when k >= 1 -> Some k
      | _ -> fail "WHERE %s: %s and a number from 1" w prefix
    else None
  in
  let edit_nf_lc k f p =
    let n = size (field p 10) in
    if k > n then fail "%s has %d constructors, and no constructor %d" name n k;
    upd 10 (upd (k - 1) (fun c -> c |> upd 0 (map_rel_context f) |> upd 1 f)) p
  in
  let edit_user_lc k f p =
    let n = size (field p 6) in
    if k > n then fail "%s has %d constructors, and no constructor %d" name n k;
    upd 6 (upd (k - 1) f) p
  in
  match where with
  | "type" -> library (fun s -> constant_update s name (upd 3 (mk "type")))
  | "body" ->
    library (fun s ->
        constant_update s name (fun cb -> ignore (def_body name cb); upd 2 (upd 0 (mk "body")) cb))
  | "opaque" ->
    let i = opaque_index name (constant_of (struc_at steps (root_struc (library_value src))) name) in
    [ ("opaques", fun tbl ->
          let t = entry_term name tbl i in
          let tbl' = Obj.dup tbl in
          Obj.set_field tbl' i (upd 0 (upd 0 (set 0 (mk "opaque" t))) (field tbl i));
          tbl') ]
  | "arity_ctxt" -> library (packet0_edit name (upd 1 (map_rel_context (mk "mind_arity_ctxt"))))
  | "user_arity" -> library (packet0_edit name (upd 3 (mk "mind_user_arity")))
  | "params" -> library (ind_edit name (upd 6 (map_rel_context (mk "mind_params_ctxt"))))
  | w ->
    match parse_index "lc" w with
    | Some k ->
      library (packet0_edit name (fun p ->
          let user = mk "mind_user_lc" and nf = mk "mind_nf_lc" in
          p |> edit_user_lc k user |> edit_nf_lc k nf))
    | None ->
      match parse_index "user_lc" w with
      | Some k -> library (packet0_edit name (edit_user_lc k (mk "mind_user_lc")))
      | None ->
        match parse_index "nf_lc" w with
        | Some k -> library (packet0_edit name (edit_nf_lc k (mk "mind_nf_lc")))
        | None ->
          match parse_index "record_tys" w with
          | Some k ->
            library (packet0_edit name
              (prim_record_update name (fun r ->
                   let n = size (field r 3) in
                   if k > n then fail "%s has %d record fields, and no field %d" name n k;
                   upd 3 (upd (k - 1) (mk "record_tys")) r)))
          | None ->
            fail
              "WHERE is type, body, opaque, lc<k>, user_lc<k>, nf_lc<k>, arity_ctxt, user_arity, params or record_tys<k>, not %s"
              w
let edit_decl ~src ~dst decl where mk = rewrite_vo ~src ~dst (decl_edits src decl where mk)

(* The terms that [where] names in the declaration [decl] of [file], each
   with its name, in the order decl_edits meets them. *)
let decl_terms file decl where =
  let acc = ref [] in
  List.iter
    (fun (seg, edit) -> ignore (edit (segment_value file seg)))
    (decl_edits file decl where (fun what t -> acc := (what, t) :: !acc; t));
  List.rev !acc

(* {1 Delta resolvers} *)

let height m = if Obj.is_int m then 0 else to_int (field m 4)

let create l k d r =
  let hl = height l and hr = height r in
  block 0 [| l; k; d; r; Obj.repr (if hl >= hr then hl + 1 else hr + 1) |]

(* The standard library's Map.bal. *)
let bal l k d r =
  let hl = height l and hr = height r in
  if hl > hr + 2 then begin
    let ll = field l 0 and lv = field l 1 and ld = field l 2 and lr = field l 3 in
    if height ll >= height lr then create ll lv ld (create lr k d r)
    else
      create (create ll lv ld (field lr 0)) (field lr 1) (field lr 2)
        (create (field lr 3) k d r)
  end
  else if hr > hl + 2 then begin
    let rl = field r 0 and rv = field r 1 and rd = field r 2 and rr = field r 3 in
    if height rr >= height rl then create (create l k d rl) rv rd rr
    else
      create (create l k d (field rl 0)) (field rl 1) (field rl 2)
        (create (field rl 3) rv rd rr)
  end
  else create l k d r

let rec map_add cmp k d m =
  if Obj.is_int m then create empty k d empty
  else
    let c = cmp k (field m 1) in
    if c = 0 then create (field m 0) k d (field m 3)
    else if c < 0 then bal (map_add cmp k d (field m 0)) (field m 1) (field m 2) (field m 3)
    else bal (field m 0) (field m 1) (field m 2) (map_add cmp k d (field m 3))

let rec map_find cmp k m =
  if Obj.is_int m then None
  else
    let c = cmp k (field m 1) in
    if c = 0 then Some (field m 2)
    else map_find cmp k (field m (if c < 0 then 0 else 3))

let int_compare a b = compare (to_int a) (to_int b)

(* KerName.compare: the label, then the module path (mp_compare). *)
let kn_compare a b =
  if a == b then 0
  else
    let c = String.compare (kn_label a) (kn_label b) in
    if c <> 0 then c else mp_compare (kn_mp a) (kn_mp b)

(* HMap.add: bucket by the name's stored hash, then a KerName.Map. *)
let hmap_add kn hint hmap =
  let h = kn_hash kn in
  if h < 0 then fail "%s carries no hash" (kn_to_string kn);
  let bucket = match map_find int_compare (Obj.repr h) hmap with Some b -> b | None -> empty in
  map_add int_compare (Obj.repr h) (map_add kn_compare kn hint bucket) hmap

let add_equiv reso user canonical = upd 2 (hmap_add user (block 1 [| canonical |])) reso

(* The resolver [reso] with the Inline hint [key] -> Inline (0, None), which
   renames nothing: a delta hint of tag 0 [level; term option], the level 0
   and the option None (the immediate 0). *)
let add_inline reso key = upd 2 (hmap_add key (block 0 [| empty; empty |])) reso

(* The resolver [reso] with the module-path entry [mp] -> [target] (its
   field 1, a ModPath.Map). *)
let add_mp_equiv reso mp target = upd 1 (map_add mp_compare mp target) reso

(* [f key data] for each binding of the standard library's map [m], in
   increasing order. *)
let rec map_iter f m =
  if is_block m then begin
    map_iter f (field m 0);
    f (field m 1) (field m 2);
    map_iter f (field m 3)
  end

(* [f kn hint] for each binding of an HMap of kernel names (an Int.Map of
   KerName.Maps), bucket by bucket. *)
let hmap_iter f hmap = map_iter (fun _ bucket -> map_iter f bucket) hmap

(* HMap.find: the bucket of the name's stored hash, then the name. *)
let hmap_find kn hmap =
  match map_find int_compare (Obj.repr (kn_hash kn)) hmap with
  | Some bucket -> map_find kn_compare kn bucket
  | None -> None

(* Mod_subst.find_prefix: the image of [mp] under the module-path entries
   of [reso], through its longest prefix that has one; [mp] when none
   does. *)
let reso_find_prefix reso mp =
  let mm = field reso 1 in
  let rec sub mp =
    match map_find mp_compare mp mm with
    | Some v -> v
    | None -> if tag mp = 2 then mp_dot (sub (field mp 0)) (to_str (field mp 1)) else raise Not_found
  in
  try sub mp with Not_found -> mp

(* Mod_subst.kn_of_delta: the canonical name that [reso] gives [kn], its
   Equiv entry's target (an Equiv hint is tag 1 [kn], an Inline hint tag 0
   [level; term option]), else [kn] under find_prefix of its module
   path. *)
let reso_kn_of_delta reso kn =
  match hmap_find kn (field reso 2) with
  | Some hint when tag hint = 1 -> field hint 0
  | Some _ | None ->
    let mp = kn_mp kn in
    let mp' = reso_find_prefix reso mp in
    if mp' == mp then kn else kn_make mp' (kn_label kn)

(* {1 The command client} *)

let vodigest_to_string v =
  if tag v = 0 then Digest.to_hex (to_str (field v 0))
  else Printf.sprintf "vodigest tag %d" (tag v)

(* Record [digest] as the dependency [lib_dp]'s in [deps]. *)
let patch_deps ~what ~lib_dp ~digest deps =
  let n = ref 0 in
  for i = 0 to size deps - 1 do
    let d = field deps i in
    if String.equal (dp_to_string (field d 0)) lib_dp then begin
      say "forging: %s dependency %s: %s -> %s" what lib_dp (vodigest_to_string (field d 1))
        (Digest.to_hex digest);
      Obj.set_field deps i (block 0 [| field d 0; block 0 [| Obj.repr digest |] |]);
      incr n
    end
  done;
  if !n = 0 then fail "the %s records no dependency %s" what lib_dp

(* The checksum of the library segment of [file], read from the segment
   table. *)
let library_hash file =
  let input = open_in_bin file in
  let segments = read_segments input in
  close_in input;
  match Array.find_opt (fun s -> String.equal s.name "library") segments with
  | Some s -> s.hash
  | None -> fail "%s has no library segment" file

(* forge.ml client CLIENT.vo LIB.vo LIB_DIRPATH OUT.vo: write [dst], the
   client [src] compiled against another library, with the library
   segment's checksum of [lib] recorded as the dependency [lib_dp]'s, in the
   summary and in the compiled library (Safe_typing.import compares the
   latter with the library rocqchk loads). *)
let client ~src ~lib ~lib_dp ~dst =
  let digest = library_hash lib in
  rewrite_vo ~src ~dst
    [ ("summary", fun sd -> patch_deps ~what:"summary" ~lib_dp ~digest (field sd 1); sd);
      ("library", fun disk ->
          patch_deps ~what:"library" ~lib_dp ~digest (field (field disk 0) 4); disk) ]
