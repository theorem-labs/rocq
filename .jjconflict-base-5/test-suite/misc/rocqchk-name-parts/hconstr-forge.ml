(* Copy of BET-1602's forger hconstr-forge.ml, from
   gs://theorem-build-io/results/BET-1602/base-finding-hconstr/bet1602-hchead-c49vr/hconstr-forge.ml
   (the same bytes as bet1602-hcbase-mmjj8/hconstr-forge.ml), sha256
   526bc8b7562988debb34363b286e884da22b4408af3ca9ec15b958e04cf9408d, the
   sha256 that BET-1602's README gives it. Every line after the next one
   is that file, byte for byte; misc/rocqchk_name_parts.sh checks the
   sha256 and runs its command user. *)
(* end of the copy's header *)
#use "./misc/rocqchk_forge_lib.ml";;

(* user GOOD NAME N FROM TO OUT: GOOD where, in its stored proof of NAME, the
   Nth constant labelled FROM (N from 1, in a depth-first, left-to-right walk
   of the proof) gets the user name of the constant labelled TO that the
   proof names; its canonical name stays FROM's. Also prints the labels of
   the proof's constants in that walk. *)

let cb_of file name = constant_of (root_struc (library_value file)) name

let opaque_index what cb =
  let body = field cb 2 in
  expect ~size:1 (what ^ "'s body (OpaqueDef)") 2 body;
  let o = field body 0 in
  expect ~size:4 (what ^ "'s opaque handle") 0 o;
  to_int (field o 3)

let entry_term what tbl i =
  if i < 0 || i >= size tbl then fail "%s: no entry %d in a table of %d" what i (size tbl);
  let e = field tbl i in
  if Obj.is_int e then fail "%s: entry %d of the table is empty" what i;
  field (field (field e 0) 0) 0

let user good name nth from to_ out =
  let i = opaque_index name (cb_of good name) in
  rewrite_vo ~src:good ~dst:out
    [ ("opaques", fun tbl ->
          let t = entry_term name tbl i in
          let label p = kn_label (cst_user (field p 0)) in
          let target = ref None and walk = ref [] in
          ignore (map_constr (fun p ->
              walk := label p :: !walk;
              if Option.is_none !target && String.equal (label p) to_ then
                target := Some (cst_user (field p 0));
              None) t);
          say "the constants of the proof of %s, in the walk: %s" name
            (String.concat " " (List.rev !walk));
          let to_kn = match !target with
            | Some kn -> kn
            | None -> fail "the proof of %s names no %s" name to_
          in
          let seen = ref 0 in
          let t' = map_constr (fun p ->
              if String.equal (label p) from then begin
                incr seen;
                if !seen = nth then
                  Some (block 0 [| dual to_kn (cst_user (field p 0)); field p 1 |])
                else None
              end
              else None) t
          in
          if nth < 1 || !seen < nth then
            fail "the proof of %s names %s %d times, and has no %s number %d" name from !seen from nth;
          say "forging: in the proof of %s (entry %d), %s number %d of %d has the user name %s"
            name i from nth !seen (kn_to_string to_kn);
          let tbl' = Obj.dup tbl in
          Obj.set_field tbl' i (upd 0 (upd 0 (set 0 t')) (field tbl i));
          tbl') ]

let () =
  match List.tl (Array.to_list Sys.argv) with
  | [ "user"; good; name; nth; from; to_; out ] -> user good name (int_of_string nth) from to_ out
  | _ -> prerr_endline "usage: ocaml forge.ml user GOOD.vo NAME N FROM TO OUT.vo"; exit 2
