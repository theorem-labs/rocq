#use "./misc/rocqchk_forge_lib.ml";;

(* The value-level forgers of misc/rocqchk_cyclic.sh. Run from test-suite/,
   one command a run:

     ocaml misc/rocqchk_cyclic/forge.ml c4 LIB.vo CLIENT.vo LIB_DP OUT_LIB.vo OUT_CLIENT.vo
     ocaml misc/rocqchk_cyclic/forge.ml c2 LIB.vo CLIENT.vo LIB_DP OUT_LIB.vo OUT_CLIENT.vo
     ocaml misc/rocqchk_cyclic/forge.ml c5 LIB.vo OUT.vo
     ocaml misc/rocqchk_cyclic/forge.ml summary m5|m6|m7|m8 LIB.vo OUT.vo
     ocaml misc/rocqchk_cyclic/forge.ml place sum|lib|opq|opqx LIB.vo OUT.vo
     ocaml misc/rocqchk_cyclic/forge.ml taglimit LIB.vo

   c4    the implementation of the sealed module M, Struct (resolver,
         [(q, field)]), becomes Struct (resolver, fields), fields one cons
         cell (q, field) :: fields whose tail is the cell itself; then the
         client with the library's new library-segment digest recorded as
         LIB_DP's (summary and compiled library), so that no digest check
         masks the case.
   c2    R's implementation Algebraic (MENoFunctor (MEapply (MEident Id,
         Z))) becomes Algebraic (MENoFunctor e), e = MEapply (e, Z); R's
         signature, algebraic type and resolver are kept; the client as for
         c4.
   c5    the proof term of the one opaque proof becomes c1 =
         Cast (c2, DEFAULTcast, Sort Prop), c2 = Cast (c1, DEFAULTcast,
         Sort Prop): two distinct Cast nodes (constr tag 5; DEFAULTcast the
         constant constructor 2; Sort tag 4, Prop the constant 1). The
         library segment is not changed, so no client digest changes.
   summary, the summary segment (checker/values.ml's v_libsum: md_name,
         md_deps, md_ocaml, md_info, md_safe_deps):
         m5  md_info (field 3, the one field the schema reads as Any) := the
             list of the 1,000,000 ints 0 .. 999999: 1,000,000 nested blocks;
         m6  md_info := b, b = block 0 [| b |], a block that is its own field;
         m7  md_info := a, a = block 0 [| b |], b = block 0 [| a |];
         m8  md_name (field 0, a dirpath: a list) := b, b = block 0 [| b |]:
             no list, so Validate fails on it, and its error printer would
             print the cycle.
   place, the placeholder int PH = 0x5AFE5AFE5AFE (marshalled as CODE_INT64
         00 00 5A FE 5A FE 5A FE) where vobytes.py then writes a U1-U3 or U5 item:
         sum   md_info := block 0 [| PH |];
         lib   the library segment's second field (Any in v_lib) :=
               block 0 [| PH |];
         opq   the first opaque proof's term (the first Some entry of the
               opaques table, Some ((term, univs), b)) := PH;
         opqx  the opaques table with one more entry at its end,
               Some ((PH, univs0), b0), univs0 and b0 the first entry's: an
               index no constant names (the accepted controls' placement).
   taglimit prints Obj.last_non_constant_constructor_tag of this toplevel's
         runtime, once the summary of LIB.vo says that coqc ran on the same
         OCaml (md_ocaml = Sys.ocaml_version), so it is the limit of the
         rocqchk under test too.

   Every rewritten segment gets a fresh MD5 in the table and after its
   data (rocqchk_forge_lib.ml's rewrite_vo); every other segment is kept
   byte for byte. Each command reads its output back and prints a
   "verified ..." line last, or fails. *)

let arg i = if Array.length Sys.argv > i then Sys.argv.(i) else fail "missing argument %d" i

let segment_value file name =
  let _, _, contents = read_vo file in
  match Array.find_opt (fun (n, _) -> String.equal n name) contents with
  | Some (_, d) -> Obj.repr (Marshal.from_string d 0)
  | None -> fail "%s has no %s segment" file name

(* {1 c4, c2} *)

let struct_impl what mb =
  let impl = impl_of mb in
  if not (is_block impl) || tag impl <> 1 then
    fail "%s's implementation is %s, not Struct" what (impl_kind impl);
  impl

let c4 ~src ~client_src ~lib_dp ~dst ~client_dst =
  rewrite_vo ~src ~dst
    [ ("library", fun disk ->
          let struc =
            struc_update (root_struc disk) "M" (fun sfb ->
                expect ~size:1 "field M (a module)" 3 sfb;
                let mb = field sfb 0 in
                let impl = struct_impl "M" mb in
                let first =
                  match list_of (field impl 1) with
                  | [it] when String.equal (item_label it) "q" -> it
                  | items -> fail "M's implementation has %d fields, not the one field q" (List.length items)
                in
                let cell = Obj.new_block 0 2 in
                Obj.set_field cell 0 first;
                Obj.set_field cell 1 cell;
                let impl' = block 1 [| field impl 0; cell |] in
                block 3 [| set 0 (block 0 [| impl' |]) mb |])
          in
          set_root_struc disk struc;
          disk) ];
  client ~src:client_src ~lib:dst ~lib_dp ~dst:client_dst;
  let cell = field (struct_impl "M" (module_of (root_struc (library_value dst)) "M")) 1 in
  if Obj.is_int cell || not (field cell 1 == cell) then
    fail "read back: M's implementation field list is not one cell whose tail is the cell itself";
  say "verified c4: %s: M's Struct implementation field list is one cons cell (label %s) whose tail is the cell itself; %s records its digest"
    dst (item_label (field cell 0)) client_dst

(* The algebraic expression under R's Algebraic (MENoFunctor _). *)
let r_alg mb =
  let impl = impl_of mb in
  if not (is_block impl) || tag impl <> 0 then
    fail "R's implementation is %s, not Algebraic" (impl_kind impl);
  let me = field impl 0 in
  expect ~size:1 "R's module_expression (MENoFunctor)" 0 me;
  field me 0

let c2 ~src ~client_src ~lib_dp ~dst ~client_dst =
  rewrite_vo ~src ~dst
    [ ("library", fun disk ->
          let struc =
            struc_update (root_struc disk) "R" (fun sfb ->
                expect ~size:1 "field R (a module)" 3 sfb;
                let mb = field sfb 0 in
                let mae = r_alg mb in
                expect ~size:2 "R's algebraic expression (MEapply)" 1 mae;
                expect ~size:1 "the head of R's MEapply (MEident)" 0 (field mae 0);
                let e = Obj.new_block 1 2 in
                Obj.set_field e 0 e;
                Obj.set_field e 1 (field mae 1);
                block 3 [| set 0 (block 0 [| block 0 [| block 0 [| e |] |] |]) mb |])
          in
          set_root_struc disk struc;
          disk) ];
  client ~src:client_src ~lib:dst ~lib_dp ~dst:client_dst;
  let e = r_alg (module_of (root_struc (library_value dst)) "R") in
  if Obj.is_int e || tag e <> 1 || size e <> 2 || not (field e 0 == e) then
    fail "read back: R's MEapply is not its own head";
  say "verified c2: %s: R's implementation is Algebraic (MENoFunctor e), e = MEapply (e, %s); %s records its digest"
    dst (mp_to_string (field e 1)) client_dst

(* {1 c5} *)

(* The one entry of the opaque table that holds a proof. *)
let the_entry tbl =
  let found = ref [] in
  for i = size tbl - 1 downto 0 do
    if is_block (field tbl i) then found := i :: !found
  done;
  match !found with
  | [i] -> i
  | l -> fail "the opaque table has %d entries with a proof, not one" (List.length l)

(* Some ((c, univs), unchecked) *)
let proof_of tbl i = field (field (field (field tbl i) 0) 0) 0

let c5 ~src ~dst =
  let sort_prop () = block 4 [| Obj.repr 1 |] in
  rewrite_vo ~src ~dst
    [ ("opaques", fun tbl ->
          let i = the_entry tbl in
          let c1 = Obj.new_block 5 3 and c2 = Obj.new_block 5 3 in
          Obj.set_field c1 0 c2; Obj.set_field c1 1 (Obj.repr 2); Obj.set_field c1 2 (sort_prop ());
          Obj.set_field c2 0 c1; Obj.set_field c2 1 (Obj.repr 2); Obj.set_field c2 2 (sort_prop ());
          let tbl' = Obj.dup tbl in
          Obj.set_field tbl' i (upd 0 (upd 0 (set 0 c1)) (field tbl i));
          tbl') ];
  let tbl = segment_value dst "opaques" in
  let c1 = proof_of tbl (the_entry tbl) in
  let cast_ok c =
    is_block c && tag c = 5 && size c = 3 && Obj.is_int (field c 1) && to_int (field c 1) = 2
  in
  if not (cast_ok c1) || not (cast_ok (field c1 0)) || field c1 0 == c1
     || not (field (field c1 0) 0 == c1) then
    fail "read back: the proof is not two distinct Cast nodes pointing to each other";
  say "verified c5: %s: the opaque proof is c1 = Cast (c2, DEFAULTcast, Sort Prop), c2 = Cast (c1, DEFAULTcast, Sort Prop)" dst

(* {1 summary} *)

let summary variant ~src ~dst =
  rewrite_vo ~src ~dst
    [ ("summary", fun sd ->
          expect ~size:5 "the summary (v_libsum)" 0 sd;
          match variant with
          | "m5" -> set 3 (Obj.repr (List.init 1_000_000 (fun i -> i))) sd
          | "m6" ->
            let b = Obj.new_block 0 1 in
            Obj.set_field b 0 b;
            set 3 b sd
          | "m7" ->
            let a = Obj.new_block 0 1 and b = Obj.new_block 0 1 in
            Obj.set_field a 0 b;
            Obj.set_field b 0 a;
            set 3 a sd
          | "m8" ->
            let b = Obj.new_block 0 1 in
            Obj.set_field b 0 b;
            set 0 b sd
          | v -> fail "summary: m5, m6, m7 or m8, not %s" v) ];
  let sd = segment_value dst "summary" in
  let self_cycle b = is_block b && size b = 1 && field b 0 == b in
  match variant with
  | "m5" ->
    let rec depth o n = if Obj.is_int o then n else depth (field o 1) (n + 1) in
    let n = depth (field sd 3) 0 in
    if n <> 1_000_000 then fail "read back: md_info is a list of %d cells" n;
    say "verified m5: %s: md_info (summary field 3, Any) is a list of %d ints: %d nested blocks" dst n n
  | "m6" ->
    if not (self_cycle (field sd 3)) then fail "read back: md_info is not a block that is its own field";
    say "verified m6: %s: md_info (summary field 3, Any) is a block whose one field is the block itself" dst
  | "m7" ->
    let a = field sd 3 in
    let b = if is_block a && size a = 1 then field a 0 else a in
    if not (is_block b && size b = 1 && not (a == b) && field b 0 == a) then
      fail "read back: md_info is not a two-block cycle";
    say "verified m7: %s: md_info (summary field 3, Any) is a -> b -> a, two distinct blocks" dst
  | _ ->
    if not (self_cycle (field sd 0)) then fail "read back: md_name is not a block that is its own field";
    say "verified m8: %s: md_name (summary field 0, a dirpath) is a block whose one field is the block itself" dst

(* {1 place} *)

let ph = Obj.repr 0x5AFE5AFE5AFE
let is_ph o = Obj.is_int o && to_int o = 0x5AFE5AFE5AFE

let first_entry tbl =
  let rec go i =
    if i >= size tbl then fail "the opaque table has no proof"
    else if is_block (field tbl i) then i
    else go (i + 1)
  in
  go 0

let place where ~src ~dst =
  (match where with
   | "sum" ->
     rewrite_vo ~src ~dst
       [ ("summary", fun sd -> expect ~size:5 "the summary (v_libsum)" 0 sd; set 3 (block 0 [| ph |]) sd) ]
   | "lib" ->
     rewrite_vo ~src ~dst
       [ ("library", fun disk -> expect ~size:3 "the library (v_lib)" 0 disk; set 1 (block 0 [| ph |]) disk) ]
   | "opq" ->
     rewrite_vo ~src ~dst
       [ ("opaques", fun tbl ->
             let i = first_entry tbl in
             let t = Obj.dup tbl in
             Obj.set_field t i (upd 0 (upd 0 (set 0 ph)) (field tbl i));
             t) ]
   | "opqx" ->
     rewrite_vo ~src ~dst
       [ ("opaques", fun tbl ->
             let pair = field (field tbl (first_entry tbl)) 0 in   (* ((c, univs), b) *)
             let e = block 0 [| block 0 [| block 0 [| ph; field (field pair 0) 1 |]; field pair 1 |] |] in
             let n = size tbl in
             let t = Obj.new_block 0 (n + 1) in
             for i = 0 to n - 1 do Obj.set_field t i (field tbl i) done;
             Obj.set_field t n e;
             t) ]
   | w -> fail "place: sum, lib, opq or opqx, not %s" w);
  let ph_block b = is_block b && size b = 1 && is_ph (field b 0) in
  let ok =
    match where with
    | "sum" -> ph_block (field (segment_value dst "summary") 3)
    | "lib" -> ph_block (field (library_value dst) 1)
    | "opq" -> let t = segment_value dst "opaques" in is_ph (proof_of t (first_entry t))
    | _ -> let t = segment_value dst "opaques" in is_ph (proof_of t (size t - 1))
  in
  if not ok then fail "read back: the placeholder is not where it should be";
  say "verified place %s: %s holds the placeholder" where dst

(* {1 taglimit} *)

let taglimit file =
  let ocaml = to_str (field (segment_value file "summary") 2) in
  if not (String.equal ocaml Sys.ocaml_version) then
    fail "%s was compiled with OCaml %s, this toplevel is OCaml %s" file ocaml Sys.ocaml_version;
  print_int Obj.last_non_constant_constructor_tag;
  print_newline ()

let () =
  match arg 1 with
  | "c4" -> c4 ~src:(arg 2) ~client_src:(arg 3) ~lib_dp:(arg 4) ~dst:(arg 5) ~client_dst:(arg 6)
  | "c2" -> c2 ~src:(arg 2) ~client_src:(arg 3) ~lib_dp:(arg 4) ~dst:(arg 5) ~client_dst:(arg 6)
  | "c5" -> c5 ~src:(arg 2) ~dst:(arg 3)
  | "summary" -> summary (arg 2) ~src:(arg 3) ~dst:(arg 4)
  | "place" -> place (arg 2) ~src:(arg 3) ~dst:(arg 4)
  | "taglimit" -> taglimit (arg 2)
  | c -> fail "unknown command %s" c
