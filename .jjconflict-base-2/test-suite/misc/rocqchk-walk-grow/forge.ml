(* Give Grow.vo one of the shapes coqc refuses to write. Grow.v says which
   modules each shape changes:
     grow-pair      Gg's body: Grow := Fg A
     missing-chain  each Pk: G := Missing; for k > 0, Pk := P(k-1).F
   The file is rewritten in place. The helpers, and the value layouts they
   rely on, are those of misc/rocqchk_forge_lib.ml. Each block is checked
   to have the expected shape before it is used.

   Command:
     forge.ml SHAPE GROW.vo *)

#use "./misc/rocqchk_forge_lib.ml";;

let forge shape disk =
  let root = root_struc disk in
  (* The library's path, the root of A's, which RGrow's expression names. *)
  let _, a = apply "RGrow's expression" (no_functor "RGrow's expression" (expression "RGrow" (module_of root "RGrow"))) in
  expect ~size:2 "A's path (MPdot)" 2 a;
  let file = field a 0 in
  expect ~size:1 "the library's path (MPfile)" 0 file;
  let root =
    match shape with
    | "grow-pair" ->
      let body = functor_body "Gg" (module_of root "Gg") in
      ignore (ident "Gg's Grow" (no_functor "Gg's Grow" (expression "Grow" (module_of body "Grow"))));
      let body = set_expression body "Grow" (me_no_functor (me_apply (me_ident (dot file "Fg")) a)) in
      set_functor_body root "Gg" body
    | "missing-chain" ->
      let root = ref root in
      for k = 0 to 30 do
        let name = Printf.sprintf "P%d" k in
        expect_fullstruct name (module_of !root name);
        let s = alias (sig_struc !root name) "G" (dot file "Missing") in
        root := set_sig_struc !root name s;
        if k > 0 then
          root := set_expression !root name
              (me_no_functor (me_ident (dot (dot file (Printf.sprintf "P%d" (k - 1))) "F")))
      done;
      !root
    | _ -> fail "unknown shape %s" shape
  in
  say "forge: %s" shape;
  set_root_struc disk root;
  disk

let () =
  match List.tl (Array.to_list Sys.argv) with
  | [ shape; file ] -> rewrite_vo ~src:file ~dst:file [ "library", forge shape ]
  | _ ->
    prerr_endline "usage: forge.ml SHAPE GROW.vo";
    exit 2
