(* Row DIFF-corpus of misc/rocqchk_cyclic.sh: every segment that the
   checker reads without validation (the Dep path) and that MarshalScan
   admits is decoded twice, by Marshal.from_bytes on the scanner's snapshot
   and by Marshal.from_channel on the file, and the two values and the
   scanner's counts must agree:

   - Marshal.to_string of the two values is the same string;
   - that string's header (extern's own accounting) holds the scanner's
     object count and 64-bit word count;
   - Obj.reachable_words of the value is the scanner's word count plus c
     times the number of distinct atom tags the stream holds, c being
     Obj.reachable_words of an atom (1 where the runtime counts the static
     atoms, 0 where it does not).

   A segment the scanner refuses is never decoded.

     diff.exe LIST

   LIST holds one ".vo" a line, "<label>\t<path>". For each of its summary,
   library and opaques segments the program prints one line:

     accepted\t<label>\t<segment>
     refused\t<label>\t<segment>\t<the refusal's text>
     mismatch\t<label>\t<segment>\t<what differs>

   It is compiled by run.py with ocamlfind against rocq-runtime.checklib,
   the build under test. *)

module S = Coq_checklib.MarshalScan

let segments_of file =
  let ch = open_in_bin file in
  Fun.protect ~finally:(fun () -> close_in_noerr ch) (fun () ->
      let i64 () = String.get_int64_be (really_input_string ch 8) 0 in
      seek_in ch 8;
      LargeFile.seek_in ch (i64 ());
      let n = input_binary_int ch in
      List.init n (fun _ ->
          let name = really_input_string ch (input_binary_int ch) in
          let pos = i64 () in
          let _len = i64 () in
          ignore (really_input_string ch 16);
          (name, pos)))

(* The distinct tags of the atoms (blocks of size 0) of a stream the
   scanner admitted: its items one after the other, which is every item,
   the stream being the pre-order of the value. *)
let atom_tags snap =
  let u p k =
    let r = ref 0 in
    for i = 0 to k - 1 do r := (!r lsl 8) lor Char.code (Bytes.get snap (p + i)) done;
    !r
  in
  let start, data_len =
    if Bytes.get_int32_be snap 0 = 0x8495A6BEl then (20, u 4 4) else (32, u 8 8)
  in
  let seen = Array.make 256 false in
  let p = ref start in
  let skip k = p := !p + k in
  let next k = let v = u !p k in skip k; v in
  let block hd = if hd lsr 10 = 0 then seen.(hd land 0xFF) <- true in
  while !p < start + data_len do
    let c = next 1 in
    if c >= 0x80 then (if (c lsr 4) land 7 = 0 then seen.(c land 0xF) <- true)
    else if c >= 0x40 then ()
    else if c >= 0x20 then skip (c land 0x1F)
    else match c with
      | 0x00 | 0x04 -> skip 1
      | 0x01 | 0x05 -> skip 2
      | 0x02 | 0x06 -> skip 4
      | 0x03 | 0x14 -> skip 8
      | 0x08 -> block (next 4)
      | 0x13 -> block (next 8)
      | 0x09 -> skip (next 1)
      | 0x0A -> skip (next 4)
      | 0x15 -> skip (next 8)
      | 0x0B | 0x0C -> skip 8
      | 0x0D | 0x0E -> skip (8 * next 1)
      | 0x07 | 0x0F -> skip (8 * next 4)
      | 0x16 | 0x17 -> skip (8 * next 8)
      | c -> failwith (Printf.sprintf "code 0x%02x in an admitted stream" c)
  done;
  Array.fold_left (fun n b -> if b then n + 1 else n) 0 seen

(* num_objects and size_64 of a marshal header. *)
let header_counts s =
  if String.get_int32_be s 0 = 0x8495A6BEl then
    (Int32.to_int (String.get_int32_be s 8) land 0xFFFFFFFF,
     Int32.to_int (String.get_int32_be s 16) land 0xFFFFFFFF)
  else (Int64.to_int (String.get_int64_be s 16), Int64.to_int (String.get_int64_be s 24))

let one_line s = String.map (function '\n' | '\t' -> ' ' | c -> c) s

let text_of = function
  | S.Load_refused r -> S.refusal_text r
  | e -> Pp.string_of_ppcmds (CErrors.print e)

let atom_words = Obj.reachable_words (Obj.repr [||])

(* Marshal.from_bytes and the atom tags are read from the snapshot while
   MarshalScan lends it; an exception of either, past the scan, is a
   mismatch, not a refusal. *)
let check label file (segment, pos) =
  let ctx = { S.file; library = label; segment; route = S.Dep; site = S.Decode; cycles = true } in
  let ch = open_in_bin file in
  let size = LargeFile.in_channel_length ch in
  match
    S.read_snapshot ctx ch ~pos ~size (fun snap ~len ->
        let counts = S.scan_snapshot ctx snap ~len in
        match (Marshal.from_bytes snap 0 : Obj.t), atom_tags snap with
        | v1, atoms -> Ok (v1, counts, atoms)
        | exception e -> Error ("the admitted snapshot's decode raised " ^ Printexc.to_string e))
  with
  | exception e ->
    close_in_noerr ch;
    Printf.printf "refused\t%s\t%s\t%s\n%!" label segment (one_line (text_of e))
  | Error what ->
    close_in_noerr ch;
    Printf.printf "mismatch\t%s\t%s\t%s\n%!" label segment (one_line what)
  | Ok (v1, counts, atoms) ->
    LargeFile.seek_in ch pos;
    let v2 : Obj.t = Marshal.from_channel ch in
    close_in_noerr ch;
    let s1 = Marshal.to_string v1 [] and s2 = Marshal.to_string v2 [] in
    let objects, words = header_counts s1 in
    let reachable = Obj.reachable_words v1 in
    let problems =
      List.filter_map (fun (bad, what) -> if bad then Some what else None)
        [ (not (String.equal s1 s2), "Marshal.from_bytes and Marshal.from_channel decode different values");
          (objects <> counts.S.objects,
           Printf.sprintf "the re-marshalled header holds %d objects, the scanner counted %d" objects counts.S.objects);
          (words <> counts.S.words,
           Printf.sprintf "the re-marshalled header holds %d words, the scanner counted %d" words counts.S.words);
          (reachable <> counts.S.words + atom_words * atoms,
           Printf.sprintf "Obj.reachable_words is %d, the scanner counted %d words and %d atom tags"
             reachable counts.S.words atoms) ]
    in
    match problems with
    | [] -> Printf.printf "accepted\t%s\t%s\n%!" label segment
    | l -> Printf.printf "mismatch\t%s\t%s\t%s\n%!" label segment (String.concat "; " l)

let () =
  let list = open_in Sys.argv.(1) in
  let rec go () =
    match input_line list with
    | exception End_of_file -> ()
    | line ->
      (match String.index_opt line '\t' with
       | None -> failwith ("bad list line: " ^ line)
       | Some i ->
         let label = String.sub line 0 i in
         let file = String.sub line (i + 1) (String.length line - i - 1) in
         let segs = segments_of file in
         List.iter (fun name ->
             match List.assoc_opt name segs with
             | Some pos -> check label file (name, pos)
             | None -> Printf.printf "refused\t%s\t%s\tno such segment\n%!" label name)
           [ "summary"; "library"; "opaques" ]);
      go ()
  in
  go ()
