(* ocaml misc/write_interface/segments.ml FILE

   For each segment of the .vo or .vos FILE, in the order of the file, a
   line "NAME MD5", MD5 being the digest of the segment's bytes; then a line
   "opaque-entries N FILLED": the number of entries of the opaque table and
   how many of them hold a proof. Run from test-suite/, as the forge.ml
   files are. *)

#use "./misc/rocqchk_forge_lib.ml";;

let () =
  let file = Sys.argv.(1) in
  let _, _, contents = read_vo file in
  Array.iter
    (fun (name, data) -> say "%s %s" name (Digest.to_hex (Digest.string data)))
    contents;
  match Array.find_opt (fun (n, _) -> String.equal n "opaques") contents with
  | None -> fail "%s has no opaques segment" file
  | Some (_, data) ->
    let table = Obj.repr (Marshal.from_string data 0) in
    let entries = size table in
    let filled = ref 0 in
    for i = 0 to entries - 1 do
      if is_block (field table i) then incr filled
    done;
    say "opaque-entries %d %d" entries !filled
