(* ocaml misc/write_interface/same_but_deps.ml A.vo B.vo

   Exits 0 when the two files hold the same segments, with the same values,
   but for the digests of the libraries they depend on (md_deps of the
   summary segment, comp_deps of the compiled library); else prints the
   segments that differ and exits 1. Those digests differ between two builds
   of Rocq whose plugins differ: a library that loads a plugin (Declare ML
   Module, as Corelib.Init.Ltac does) records the digest of the plugin's
   file, and each library that depends on it records its digest. Run from
   test-suite/, as the forge.ml files are. *)

#use "./misc/rocqchk_forge_lib.ml";;

(* An array of (dirpath, Dvo_or_vi digest). *)
let mask_digests deps =
  for i = 0 to size deps - 1 do
    Obj.set_field (field (field deps i) 1) 0 (Obj.repr "")
  done

let values file =
  let _, _, contents = read_vo file in
  Array.map
    (fun (name, data) ->
      let v = Obj.repr (Marshal.from_string data 0) in
      (match name with
       | "summary" -> mask_digests (field v 1)
       | "library" -> mask_digests (field (field v 0) 4)
       | _ -> ());
      (name, v))
    contents

let () =
  let a = values Sys.argv.(1) and b = values Sys.argv.(2) in
  if Array.map fst a <> Array.map fst b then begin
    say "the segment names differ";
    exit 1
  end;
  let differ =
    List.filter_map
      (fun ((name, va), (_, vb)) -> if compare va vb = 0 then None else Some name)
      (List.combine (Array.to_list a) (Array.to_list b))
  in
  if differ <> [] then begin
    say "%s" (String.concat " " differ);
    exit 1
  end
