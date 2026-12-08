#use "./misc/rocqchk_forge_lib.ml";;

(* Row r2: X's summary (checker/values.ml v_libsum: md_name, md_deps, md_ocaml,
   md_info, md_safe_deps) gets one more md_deps entry, (T.ClX, Dvo_or_vi h), h
   the MD5 of ClX's library segment, so that X and ClX require each other.
   Run from test-suite/:  ocaml recdep.ml X.vo ClX.vo OUT_X.vo *)
let () =
  let src = Sys.argv.(1) and client = Sys.argv.(2) and dst = Sys.argv.(3) in
  let _, _, cc = read_vo client in
  let lib = match Array.find_opt (fun (n, _) -> String.equal n "library") cc with
    | Some (_, d) -> d | None -> fail "no library segment" in
  let h = Digest.string lib in
  rewrite_vo ~src ~dst [ ("summary", fun sd ->
      let deps = field sd 1 in
      let n = if Obj.is_int deps then 0 else size deps in
      let dp = block 0 [| Obj.repr "ClX"; block 0 [| Obj.repr "T"; Obj.repr 0 |] |] in
      let e = block 0 [| dp; block 0 [| Obj.repr h |] |] in
      let a = Obj.new_block 0 (n + 1) in
      for i = 0 to n - 1 do Obj.set_field a i (field deps i) done;
      Obj.set_field a n e;
      set 1 a sd) ];
  say "verified recdep: %s's md_deps names T.ClX" dst
