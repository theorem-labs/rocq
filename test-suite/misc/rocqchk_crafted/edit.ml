#use "./misc/rocqchk_forge_lib.ml";;

(* Value edits of a .vo file's segments, through test-suite/misc/rocqchk_forge_lib.ml (the standard library
   only, copy-on-write Obj edits; checker/values.ml gives the layouts). Run with the switch's ocaml:

     ocaml edit.ml handle SRC DST LABEL index N      the opaque handle of the top-level constant LABEL: index := N
                                                     (max or min: this runtime's max_int or min_int)
     ocaml edit.ml handle SRC DST LABEL dp DIRPATH   ... its library := DIRPATH (dotted, outermost first)
     ocaml edit.ml handle SRC DST LABEL dpraw N      ... its library := a string of N NUL bytes (tag 252, not a
                                                     list at all; its words read as NULL pointers in List.rev)
     ocaml edit.ml mhandle SRC DST M LABEL dp DP     the same (index N, dp DP or dpraw N) for the constant LABEL of
                                                     the top-level module M's implementation (a module sealed by a
                                                     signature keeps one)
     ocaml edit.ml equiv SRC DST LABEL DIRPATH MENTIONS
                                                     the root module's delta resolver += <the library>.LABEL -> Equiv
                                                     DIRPATH.LABEL, both names read from the library's terms, and
                                                     each mention of <the library>.LABEL there names that pair;
                                                     refused, with nothing written, unless the top-level constants
                                                     whose type or definition it renames are exactly MENTIONS (labels,
                                                     comma-separated)
     ocaml edit.ml cterm SRC LABEL                   print each constant LABEL's declaration names (Same or Dual)
     ocaml edit.ml handles SRC                       print every top-level opaque handle (label, library, index)
     ocaml edit.ml table SRC DST cut K               the table of opaque proofs := its first K entries
     ocaml edit.ml table SRC DST none I              entry I := None
     ocaml edit.ml deps SRC DST add DIRPATH VO       the summary's md_deps += (DIRPATH, Dvo_or_vi <VO's library MD5>)
     ocaml edit.ml deps SRC DST name DIRPATH         md_deps += (DIRPATH, Dvo_or_vi <16 zero bytes>); DIRPATH may
                                                     be "" (the empty path) or hold a SPEC component (below)
     ocaml edit.ml ocaml SRC DST SPEC                the summary's md_ocaml := the string SPEC
     ocaml edit.ml ocaml SRC DST imm                 md_ocaml := the immediate 0
     ocaml edit.ml ocaml SRC DST block               md_ocaml := a block of tag 0 and size 2 (not a string)
     ocaml edit.ml sumimm SRC DST                    the summary := the immediate 0
     ocaml edit.ml sumtag SRC DST T                  the summary block's tag := T
     ocaml edit.ml sumsize SRC DST N                 the summary block := its first N fields (0 for the missing)
     ocaml edit.ml label SRC DST OLD SPEC            the top-level structure item OLD's label := SPEC
     ocaml edit.ml compname SRC DST DIRPATH          the compiled library's name := DIRPATH
     ocaml edit.ml mdname SRC DST DIRPATH            the summary's md_name := DIRPATH

   A SPEC is lit:TEXT, ascii:N (N bytes 'a'), ctl:N (N bytes cycling through terminal escape sequences and control
   bytes), bad8:N (N bytes 0xFF 0xFE ..., invalid UTF-8). A DIRPATH component written {SPEC} is that string.
   Every edit reads the written file back and prints one line that begins `verified`. A handle's library prints
   outermost first, a non-list value as <imm N> or <block tag T size S>, and a non-string component as <int N> or
   <block tag T>. *)

let spec s =
  let n_of p = int_of_string (String.sub s (String.length p) (String.length s - String.length p)) in
  let starts p = String.length s >= String.length p && String.sub s 0 (String.length p) = p in
  if starts "lit:" then String.sub s 4 (String.length s - 4)
  else if starts "ascii:" then String.make (n_of "ascii:") 'a'
  else if starts "ctl:" then
    let pat = "\027[31m\007\000\001\r\t\127\027]0;x\007\027[2J" in
    String.init (n_of "ctl:") (fun i -> pat.[i mod String.length pat])
  else if starts "bad8:" then String.init (n_of "bad8:") (fun i -> Char.chr (0xFF - (i mod 2)))
  else fail "unknown spec %s" s

(* "T.X" -> the dirpath value (a list of ids, innermost first); "" -> the empty path; "T.{ascii:9}" -> T.aaaaaaaaa *)
let dp_of_string s =
  let comps =
    if s = "" then []
    else
      let rec split acc cur i =
        if i = String.length s then List.rev (Buffer.contents cur :: acc)
        else if s.[i] = '{' then
          let j = String.index_from s i '}' in
          Buffer.add_string cur (spec (String.sub s (i + 1) (j - i - 1)));
          split acc cur (j + 1)
        else if s.[i] = '.' then (let c = Buffer.contents cur in Buffer.clear cur; split (c :: acc) cur (i + 1))
        else (Buffer.add_char cur s.[i]; split acc cur (i + 1))
      in
      split [] (Buffer.create 16) 0
  in
  List.fold_left (fun l c -> block 0 [| Obj.repr c; l |]) (Obj.repr 0) comps

let dp_show dp =
  let comp c =
    if Obj.is_int c then Printf.sprintf "<int %d>" (to_int c)
    else if tag c = Obj.string_tag then to_str c
    else Printf.sprintf "<block tag %d>" (tag c)
  in
  if Obj.is_int dp then
    if to_int dp = 0 then "" else Printf.sprintf "<imm %d>" (to_int dp)
  else if tag dp <> 0 || Obj.size dp <> 2 then
    Printf.sprintf "<block tag %d size %d>" (tag dp) (Obj.size dp)
  else
    String.concat "." (List.rev_map comp (list_of dp))

let seg_value file name =
  let _, _, contents = read_vo file in
  match Array.find_opt (fun (n, _) -> String.equal n name) contents with
  | Some (_, d) -> Obj.repr (Marshal.from_string d 0)
  | None -> fail "%s has no %s segment" file name

let opaque_of_cb what cb =
  let body = field cb 2 in
  expect ~size:1 (what ^ "'s body (OpaqueDef)") 2 body;
  let o = field body 0 in
  expect ~size:4 (what ^ "'s opaque handle") 0 o;
  o

let handles file =
  let struc = root_struc (seg_value file "library") in
  List.filter_map (fun it ->
      let sfb = item_field it in
      if tag sfb = 0 && is_block (field (field sfb 0) 2) && tag (field (field sfb 0) 2) = 2 then
        let o = opaque_of_cb (item_label it) (field sfb 0) in
        Some (item_label it, dp_show (field o 2), to_int (field o 3))
      else None)
    (list_of struc)

let summary_field file i = field (seg_value file "summary") i

(* The bindings of a standard library Map (AVL nodes [l; key; data; r; height]), in key order. *)
let rec bindings m acc = if Obj.is_int m then acc else bindings (field m 0) ((field m 1, field m 2) :: bindings (field m 3) acc)

(* A delta hint (checker/values.ml v_delta_hint): Inline (tag 0) [level; term option] | Equiv (tag 1) [kn]. *)
let hint_to_string h =
  if Obj.is_int h then Printf.sprintf "the immediate %d" (to_int h)
  else match tag h with
    | 0 -> Printf.sprintf "Inline %d" (to_int (field h 0))
    | 1 -> "Equiv " ^ kn_to_string (field h 0)
    | t -> Printf.sprintf "a hint of tag %d" t

let short s = if String.length s <= 40 then String.escaped s else Printf.sprintf "%s... (%d bytes)" (String.escaped (String.sub s 0 40)) (String.length s)

let handle_edit cmd what v o = match what with
  | "index" -> set 3 (Obj.repr (match v with "max" -> max_int | "min" -> min_int | n -> int_of_string n)) o
  | "dp" -> set 2 (dp_of_string v) o
  | "dpraw" -> set 2 (Obj.repr (String.make (int_of_string v) '\000')) o
  | _ -> fail "%s: index, dp or dpraw" cmd

let () =
  let a = Sys.argv in
  let n = Array.length a in
  if n < 3 then fail "usage: see the header of edit.ml";
  match a.(1) with
  | "cterm" when n = 4 ->
    (* every constant a top-level constant LABEL's declaration names, with its kernel pair: `Same <kn>` or
       `Dual <user> (canonical <canonical>)` (checker/values.ml v_constr's Const, tag 10; v_cst) *)
    let src = a.(2) and label = a.(3) in
    let struc = root_struc (seg_value src "library") in
    let it = try List.find (fun it -> item_label it = label) (list_of struc)
      with Not_found -> fail "%s has no top-level item %s" src label in
    let seen = Hashtbl.create 64 and found = ref [] in
    let is_kn o = is_block o && Obj.size o = 3 && is_block (field o 0) && is_block (field o 1)
                  && Obj.tag (field o 1) = Obj.string_tag in
    let rec walk depth o =
      if depth < 200 && is_block o && Obj.tag o < Obj.no_scan_tag && not (Hashtbl.mem seen (Obj.magic o : int)) then begin
        Hashtbl.add seen (Obj.magic o : int) ();
        (if tag o = 10 && Obj.size o = 1 && is_block (field o 0) && Obj.size (field o 0) = 2 then
           let c = field (field o 0) 0 in
           if is_block c && tag c = 0 && Obj.size c = 1 && is_kn (field c 0) then
             found := ("Same " ^ kn_to_string (field c 0)) :: !found
           else if is_block c && tag c = 1 && Obj.size c = 2 && is_kn (field c 0) && is_kn (field c 1) then
             found := (Printf.sprintf "Dual %s (canonical %s)" (kn_to_string (field c 0)) (kn_to_string (field c 1)))
                      :: !found);
        for i = 0 to Obj.size o - 1 do walk (depth + 1) (field o i) done
      end
    in
    walk 0 (item_field it);
    say "verified cterm: %s: %s names %s" src label (String.concat "; " (List.sort_uniq compare !found))
  | "handles" ->
    List.iter (fun (l, dp, i) -> say "handle %s library %s index %d" l dp i) (handles a.(2))
  | "handle" when n = 7 ->
    let src = a.(2) and dst = a.(3) and label = a.(4) and what = a.(5) and v = a.(6) in
    let edit = handle_edit "handle" what v in
    rewrite_vo ~src ~dst [ ("library", fun disk ->
        let struc = root_struc disk in
        let struc = struc_update struc label (fun sfb ->
            upd 0 (fun cb -> ignore (opaque_of_cb label cb); upd 2 (upd 0 edit) cb) sfb) in
        set_root_struc disk struc; disk) ];
    List.iter (fun (l, dp, i) -> if l = label then say "verified handle: %s: %s's opaque handle: library %s index %d" dst l dp i)
      (handles dst)
  | "equiv" when n = 7 ->
    (* the root module's delta resolver (module_body field 3; v_resolver's kernel-name map, an Int.Map from the
       name's stored hash to a KerName.Map) += LIB.LABEL -> Equiv DIRPATH.LABEL, LIB the compiled library's own name.
       An admitted library's constant LIB.LABEL then enters the environment as the pair (LIB.LABEL, DIRPATH.LABEL)
       (kernel/modops.ml add_structure: constant_of_delta_kn), and a client compiled against it names that pair.
       Both names are read from the library's terms, hash included, as misc/rocqchk-nested-resolver/forge.ml reads
       them: a definition of the library must name each. Each mention of LIB.LABEL in the types and definitions of
       the library's top-level constants is then named (user LIB.LABEL, canonical DIRPATH.LABEL), which is how a
       term must name it once the resolver says so, as misc/rocqchk-alias-label/forge.ml renames them:
       Typeops.check_constant refuses any other canonical name (IllFormedConstant), and rocqchk reaches it in an
       admitted library too, for a definition that is an alias, such as c5d's s := q
       (Mod_checking.check_bytecode_names).
       It fails closed, as misc/rocqchk-alias-label/forge.ml:45 and misc/rocqchk-sigalias/forge.ml:35 refuse a
       forgery that renames nothing: unless the top-level constants whose mentions it renames are exactly MENTIONS
       (c5d: s), it fails with an `equiv: refused, nothing written:` line before DST is written. The file written is
       read back: every mention of LIB.LABEL must name the pair, in exactly MENTIONS. *)
    let src = a.(2) and dst = a.(3) and label = a.(4) and target = a.(5) in
    let expected = List.sort_uniq compare (String.split_on_char ',' a.(6)) in
    let show l = "[" ^ String.concat ", " l ^ "]" in
    let refuse fmt = Printf.ksprintf (fun s -> fail "equiv: refused, nothing written: %s" s) fmt in
    if List.mem "" expected then refuse "MENTIONS %S holds an empty label" a.(6);
    let in_lib d mp = tag mp = 0 && String.equal (dp_to_string (field mp 0)) d in
    let renamed = ref [] in
    rewrite_vo ~src ~dst [ ("library", fun disk ->
        let compiled = field disk 0 in
        let lib = dp_to_string (field compiled 0) in
        let struc = root_struc disk in
        let user = try find_kn struc ~label ~in_mp:(in_lib lib) with Failure _ ->
          refuse "no top-level constant of %s names %s.%s: 0 mentions to rename, expected exactly %s" lib lib label
            (show expected) in
        let canonical = try find_kn struc ~label ~in_mp:(in_lib target) with Failure _ ->
          refuse "no top-level constant of %s names %s.%s, the canonical name" lib target label in
        let rename = retarget ~user ~canonical in
        let struc = map_list (fun it ->
            if tag (item_field it) <> 0 then it
            else begin
              let count = ref 0 in
              let it' = upd 1 (upd 0 (map_cb (counted count rename))) it in
              if !count > 0 then renamed := (item_label it, !count) :: !renamed;
              it'
            end) struc in
        let got = List.sort_uniq compare (List.map fst !renamed) in
        if got <> expected then
          refuse "the mentions of %s it would rename are in %s, expected exactly %s" (kn_to_string user) (show got)
            (show expected);
        Obj.set_field compiled 1 (upd 3 (fun reso -> add_equiv reso user canonical) (field compiled 1));
        set_root_struc disk struc;
        disk) ];
    let lib_v = seg_value dst "library" in
    let lib = dp_to_string (field (field lib_v 0) 0) in
    let root = field (field lib_v 0) 1 in
    let hints = List.concat_map (fun (_, bucket) -> bindings bucket []) (bindings (field (field root 3) 2) []) in
    let back = List.concat_map (fun it ->
        let sfb = item_field it in
        if tag sfb <> 0 then []
        else List.filter_map (fun c ->
            if String.equal (kn_label (cst_user c)) label then Some (item_label it, c) else None)
            (cb_constants (field sfb 0)))
        (list_of (root_struc lib_v)) in
    let own = List.filter (fun (_, c) -> String.equal (mp_to_string (kn_mp (cst_user c))) lib) back in
    List.iter (fun (l, c) ->
        let _, canonical = halves "a mention read back" c in
        if not (String.equal (mp_to_string (kn_mp canonical)) target) then
          fail "equiv: read back %s: %s names %s, not the pair" dst l (show_name c)) own;
    let back_set = List.sort_uniq compare (List.map fst own) in
    if back_set <> expected then
      fail "equiv: read back %s: the mentions of %s.%s are in %s, expected exactly %s" dst lib label (show back_set)
        (show expected);
    say "verified equiv: %s: the root module's delta resolver: %s; renamed the mentions of %s.%s in exactly %s (%s); \
         mentions of %s read back: %s; opaque handles: %s" dst
      (String.concat "; " (List.map (fun (kn, h) -> kn_to_string kn ^ " -> " ^ hint_to_string h) hints))
      lib label (show expected)
      (String.concat ", " (List.map (fun (l, k) -> Printf.sprintf "%s: %d" l k) (List.sort compare !renamed)))
      label (String.concat "; " (List.map (fun (l, c) -> l ^ " names " ^ show_name c) back))
      (String.concat ", " (List.map (fun (l, dp, i) -> Printf.sprintf "%s -> %s[%d]" l dp i) (handles dst)))
  | "mhandle" when n = 8 ->
    (* the opaque handle of constant LABEL in the implementation (Struct) of the top-level module MODL: SFBmodule
       (tag 3) -> module_body field 0 (when_mod_body) -> field 0 (module_impl Struct, tag 1) -> field 1 (its
       structure), as checker/values.ml's v_sfb, v_module and v_impl give them *)
    let src = a.(2) and dst = a.(3) and modl = a.(4) and label = a.(5) and what = a.(6) and v = a.(7) in
    let edit = handle_edit "mhandle" what v in
    let impl_struc what sfb =
      if Obj.is_int sfb || tag sfb <> 3 then fail "%s is not a module (SFBmodule)" what;
      let impl = field (field (field sfb 0) 0) 0 in
      if Obj.is_int impl || tag impl <> 1 then fail "%s's implementation is %s, not Struct" what (impl_kind impl);
      field impl 1
    in
    rewrite_vo ~src ~dst [ ("library", fun disk ->
        let struc = root_struc disk in
        let struc = struc_update struc modl (fun sfb ->
            ignore (impl_struc modl sfb);
            upd 0 (upd 0 (upd 0 (upd 1 (fun s -> struc_update s label (fun sfb2 ->
                upd 0 (fun cb -> ignore (opaque_of_cb label cb); upd 2 (upd 0 edit) cb) sfb2))))) sfb) in
        set_root_struc disk struc; disk) ];
    let s = impl_struc modl (item_field (List.find (fun it -> item_label it = modl) (list_of (root_struc (seg_value dst "library"))))) in
    let o = opaque_of_cb label (field (item_field (List.find (fun it -> item_label it = label) (list_of s))) 0) in
    say "verified mhandle: %s: %s.%s's opaque handle: library %s index %d" dst modl label (dp_show (field o 2)) (to_int (field o 3))
  | "table" when n = 6 ->
    let src = a.(2) and dst = a.(3) and k = int_of_string a.(5) in
    rewrite_vo ~src ~dst [ ("opaques", fun t ->
        match a.(4) with
        | "cut" ->
          if k = 0 then Obj.repr [||]
          else begin
            let b = Obj.new_block 0 k in
            for i = 0 to k - 1 do Obj.set_field b i (field t i) done;
            b
          end
        | "none" -> set k (Obj.repr 0) t
        | _ -> fail "table: cut or none") ];
    let t = seg_value dst "opaques" in
    let len = if Obj.is_int t then 0 else size t in
    say "verified table: %s: %d entries; handles: %s" dst len
      (String.concat ", " (List.map (fun (l, dp, i) -> Printf.sprintf "%s -> %s[%d]" l dp i) (handles dst)))
  | "deps" when n >= 6 ->
    let src = a.(2) and dst = a.(3) and dp = dp_of_string a.(5) in
    let h = match a.(4) with
      | "add" when n = 7 -> library_hash a.(6)
      | "name" -> String.make 16 '\000'
      | _ -> fail "deps: add DIRPATH VO, or name DIRPATH"
    in
    rewrite_vo ~src ~dst [ ("summary", fun sd ->
        let deps = field sd 1 in
        let k = if Obj.is_int deps then 0 else size deps in
        let a' = Obj.new_block 0 (k + 1) in
        for i = 0 to k - 1 do Obj.set_field a' i (field deps i) done;
        Obj.set_field a' k (block 0 [| dp; block 0 [| Obj.repr h |] |]);
        set 1 a' sd) ];
    let deps = summary_field dst 1 in
    say "verified deps: %s: md_deps [%s]" dst
      (String.concat "; " (List.init (size deps) (fun i -> short (dp_to_string (field (field deps i) 0)))))
  | "ocaml" when n = 5 ->
    let src = a.(2) and dst = a.(3) in
    let v = match a.(4) with
      | "imm" -> Obj.repr 0
      | "block" -> block 0 [| Obj.repr 4; Obj.repr 14 |]
      | sp -> Obj.repr (spec sp) in
    rewrite_vo ~src ~dst [ ("summary", fun sd -> set 2 v sd) ];
    let f = summary_field dst 2 in
    say "verified ocaml: %s: md_ocaml %s" dst
      (if Obj.is_int f then "the immediate " ^ string_of_int (to_int f)
       else if tag f <> Obj.string_tag then Printf.sprintf "a block of tag %d and size %d" (tag f) (size f)
       else short (to_str f))
  | "sumimm" when n = 4 ->
    let src = a.(2) and dst = a.(3) in
    rewrite_vo ~src ~dst [ ("summary", fun _ -> Obj.repr 0) ];
    let sd = seg_value dst "summary" in
    say "verified sumimm: %s: the summary is %s" dst (if Obj.is_int sd then "the immediate " ^ string_of_int (to_int sd) else "a block")
  | "sumtag" when n = 5 ->
    let src = a.(2) and dst = a.(3) and t = int_of_string a.(4) in
    rewrite_vo ~src ~dst [ ("summary", fun sd ->
        let b = Obj.new_block t (size sd) in
        for i = 0 to size sd - 1 do Obj.set_field b i (field sd i) done; b) ];
    let sd = seg_value dst "summary" in
    say "verified sumtag: %s: summary tag %d size %d" dst (tag sd) (size sd)
  | "sumsize" when n = 5 ->
    let src = a.(2) and dst = a.(3) and k = int_of_string a.(4) in
    rewrite_vo ~src ~dst [ ("summary", fun sd ->
        let b = Obj.new_block 0 k in
        for i = 0 to k - 1 do Obj.set_field b i (if i < size sd then field sd i else Obj.repr 0) done; b) ];
    let sd = seg_value dst "summary" in
    say "verified sumsize: %s: summary tag %d size %d" dst (tag sd) (size sd)
  | "label" when n = 6 ->
    let src = a.(2) and dst = a.(3) and old = a.(4) and nw = spec a.(5) in
    rewrite_vo ~src ~dst [ ("library", fun disk ->
        let struc = root_struc disk in
        let found = ref false in
        let struc = map_list (fun it ->
            if (not !found) && item_label it = old then (found := true; set 0 (Obj.repr nw) it) else it) struc in
        if not !found then fail "no item %s" old;
        set_root_struc disk struc; disk) ];
    let struc = root_struc (seg_value dst "library") in
    say "verified label: %s: items %s" dst (String.concat ", " (List.map (fun it -> short (item_label it)) (list_of struc)))
  | "compname" when n = 5 ->
    let src = a.(2) and dst = a.(3) and dp = dp_of_string a.(4) in
    rewrite_vo ~src ~dst [ ("library", fun disk -> Obj.set_field (field disk 0) 0 dp; disk) ];
    say "verified compname: %s: compiled library %s" dst (short (dp_to_string (field (field (seg_value dst "library") 0) 0)))
  | "mdname" when n = 5 ->
    let src = a.(2) and dst = a.(3) and dp = dp_of_string a.(4) in
    rewrite_vo ~src ~dst [ ("summary", fun sd -> set 0 dp sd) ];
    say "verified mdname: %s: md_name %s" dst (short (dp_to_string (summary_field dst 0)))
  | "redigest" when n = 5 ->
    (* CLIENT records LIB's new library MD5 as the dependency LIBDP's, in its summary and its compiled library *)
    let c = a.(2) and lib = a.(3) and lib_dp = a.(4) in
    client ~src:c ~lib ~lib_dp ~dst:c;
    say "verified redigest: %s records %s's library MD5 %s for %s" c lib (Digest.to_hex (library_hash lib)) lib_dp
  | "cdeps" when n = 6 && a.(4) = "name" ->
    (* the compiled library's dependencies (library segment, compiled field 4) += (DIRPATH, Dvo_or_vi <zeros>) *)
    let src = a.(2) and dst = a.(3) and dp = dp_of_string a.(5) in
    rewrite_vo ~src ~dst [ ("library", fun disk ->
        let compiled = field disk 0 in
        let deps = field compiled 4 in
        let k = if Obj.is_int deps then 0 else size deps in
        let a' = Obj.new_block 0 (k + 1) in
        for i = 0 to k - 1 do Obj.set_field a' i (field deps i) done;
        Obj.set_field a' k (block 0 [| dp; block 0 [| Obj.repr (String.make 16 '\000') |] |]);
        Obj.set_field compiled 4 a'; disk) ];
    let deps = field (field (seg_value dst "library") 0) 4 in
    say "verified cdeps: %s: compiled deps [%s]" dst
      (String.concat "; " (List.init (size deps) (fun i -> short (dp_to_string (field (field deps i) 0)))))
  | c -> fail "unknown command or arguments: %s" c
