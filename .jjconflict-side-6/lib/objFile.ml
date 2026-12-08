(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

open Pp
open System

let magic_number = 0x436F7121l (* "Coq!" *)

exception Bad_vo of { bad_file : string; bad_segment : string; bad_reason : string }

let () = CErrors.register_handler (function
  | Bad_vo { bad_file; bad_segment; bad_reason } ->
    Some (str (Printf.sprintf "Corrupted file \"%s\": segment %s: %s. Try to rebuild it."
                 bad_file bad_segment bad_reason))
  | _ -> None)

let missing_segment ~file id =
  raise (Bad_vo { bad_file = file; bad_segment = id;
                  bad_reason = "the table of segments has no " ^ id ^ " entry" })

let bad_table ~file reason =
  raise (Bad_vo { bad_file = file; bad_segment = "table of segments"; bad_reason = reason })

(* Every test is on the int32 itself, before [to_int] converts it: on a
   runtime whose int has 31 bits, [Int32.to_int] drops bit 31, so a negative
   length would read as a small positive one. *)
let check_name_length ~left ~max_len ~to_int nlen =
  if Int32.compare nlen 0l < 0 then `Negative
  else
    let n = Int64.of_int32 nlen in
    if Int64.compare n left > 0 then `Past_end
    else if Int64.compare n (Int64.of_int max_len) > 0 then `Too_long
    else `Name (to_int nlen)

let name_length_reason ~entry ~max_len nlen =
  if Int32.compare nlen 0l < 0 then
    Printf.sprintf "entry %d declares a name of %ld bytes" entry nlen
  else
    Printf.sprintf "entry %d declares a name of %ld bytes, more than this runtime's longest string (%d)"
      entry nlen max_len

let with_table_reader ~file f =
  try f ()
  with
  | End_of_file -> error_corrupted file "premature end of file"
  | Failure s | Sys_error s -> error_corrupted file s
  | Bad_magic_number _ | Bad_version_number _ | Bad_vo _ as e ->
    Exninfo.iraise (Exninfo.capture e)
  | e when CErrors.noncritical e ->
    bad_table ~file ("the table of segments does not read: " ^ Printexc.to_string e)

let open_trapping_failure name =
  try open_out_bin name
  with e when CErrors.noncritical e ->
    CErrors.user_err (str "Can't open " ++ str name ++ spc() ++ str "(" ++ CErrors.print e ++ str ").")

(*

int32: big-endian, 4 bytes
int64: big-endian, 8 bytes

-- string --
int32 | length of the next field
data  |

-- segment summary --
string | name
int64  | absolute position
int64  | length (without hash)
hash   | MD5 (16 bytes)

-- segment --
...  | binary data
hash | MD5 (16 bytes)

-- summary --
int32 | number of segment summaries
s1    |
...   | segment summaries
sn    |

-- vo --
int32   | magic number
int32   | Coq version
int64   | absolute position of the summary
...     | segments
summary |

*)

type 'a segment = {
  name : string;
  pos : int64;
  len : int64;
  hash : Digest.t;
}

type in_handle = {
  in_filename : string;
  in_channel : in_channel;
  in_segments : Obj.t segment CString.Map.t;
}

type out_handle = {
  out_filename : string;
  out_channel : out_channel;
  mutable out_segments : Obj.t segment CString.Map.t;
}

type 'a id = { id : string }

let make_id id = { id }

(* [size] is the length of the file and [entry] the index of the entry in the
   table, from 0. A name past the end of the file reads as the end of the file,
   before anything is allocated for it. *)
let input_segment_summary ~file ~size ~entry ch =
  let nlen = input_int32 ch in
  let left = Int64.sub size (LargeFile.pos_in ch) in
  let max_len = Sys.max_string_length in
  let n = match check_name_length ~left ~max_len ~to_int:Int32.to_int nlen with
    | `Name n -> n
    | `Past_end -> raise End_of_file
    | `Negative | `Too_long -> bad_table ~file (name_length_reason ~entry ~max_len nlen)
  in
  let name = really_input_string ch n in
  let pos = input_int64 ch in
  let len = input_int64 ch in
  let hash = Digest.input ch in
  { name; pos; len; hash }

let output_segment_summary ch seg =
  let nlen = Int32.of_int (String.length seg.name) in
  let () = output_int32 ch nlen in
  let () = output_string ch seg.name in
  let () = output_int64 ch seg.pos in
  let () = output_int64 ch seg.len in
  let () = Digest.output ch seg.hash in
  ()

let rec input_segment_summaries ~file ~size ch entry n accu =
  if Int32.equal n 0l then accu
  else
    let s = input_segment_summary ~file ~size ~entry ch in
    let accu = CString.Map.add s.name s accu in
    input_segment_summaries ~file ~size ch (entry + 1) (Int32.pred n) accu

let find_segment h id =
  match CString.Map.find_opt id h.in_segments with
  | Some s -> s
  | None -> missing_segment ~file:h.in_filename id

let marshal_in_segment (type a) h ~segment : a * Digest.t =
  let { in_channel = ch } = h in
  let s = find_segment h segment.id in
  let () = LargeFile.seek_in ch s.pos in
  let (v : a) = marshal_in h.in_filename ch in
  let () = assert (Int64.equal (LargeFile.pos_in ch) (Int64.add s.pos s.len)) in
  let h = Digest.input ch in
  let () = assert (String.equal h s.hash) in
  (v, s.hash)

let marshal_out_segment h ~segment v =
  let { out_channel = ch } = h in
  let () = assert (not (CString.Map.mem segment.id h.out_segments)) in
  let pos = LargeFile.pos_out ch in
  let () = Marshal.to_channel ch v [] in
  let () = flush ch in
  let pos' = LargeFile.pos_out ch in
  let len = Int64.sub pos' pos in
  let hash =
    let in_ch = open_in_bin h.out_filename in
    let () = LargeFile.seek_in in_ch pos in
    let digest = Digest.channel in_ch (Int64.to_int len) in
    let () = close_in in_ch in
    digest
  in
  let () = Digest.output ch hash in
  let s = { name = segment.id; pos; len; hash } in
  let () = h.out_segments <- CString.Map.add segment.id s h.out_segments in
  ()

let marshal_out_binary h ~segment =
  let { out_channel = ch } = h in
  let () = assert (not (CString.Map.mem segment.id h.out_segments)) in
  let pos = LargeFile.pos_out ch in
  let finish () =
    let () = flush ch in
    let pos' = LargeFile.pos_out ch in
    let len = Int64.sub pos' pos in
    let hash =
      let in_ch = open_in_bin h.out_filename in
      let () = LargeFile.seek_in in_ch pos in
      let digest = Digest.channel in_ch (Int64.to_int len) in
      let () = close_in in_ch in
      digest
    in
    let () = Digest.output ch hash in
    let s = { name = segment.id; pos; len; hash } in
    h.out_segments <- CString.Map.add segment.id s h.out_segments
  in
  ch, finish

let open_in ~file =
  with_table_reader ~file (fun () ->
    let ch = open_in_bin file in
    let magic = input_int32 ch in
    let version = input_int32 ch in
    let () =
      if not (Int32.equal magic magic_number) then
        let e = { filename = file; actual = magic; expected = magic_number } in
        raise (Bad_magic_number e)
    in
    let () =
      let expected = Coq_config.vo_version in
      if not (Int32.equal version expected) then
        let e = { filename = file; actual = version; expected } in
        raise (Bad_version_number e)
    in
    let summary_pos = input_int64 ch in
    let () = LargeFile.seek_in ch summary_pos in
    let nsum = input_int32 ch in
    let size = LargeFile.in_channel_length ch in
    let seg = input_segment_summaries ~file ~size ch 0 nsum CString.Map.empty in
    { in_filename = file; in_channel = ch; in_segments = seg })

let close_in ch =
  close_in ch.in_channel

let get_segment (type a) ch ~(segment : a id) : a segment =
  (find_segment ch segment.id :> a segment)

let segments ch = ch.in_segments

let open_out ~file =
  let ch = open_trapping_failure file in
  let () = output_int32 ch magic_number in
  let () = output_int32 ch Coq_config.vo_version in
  let () = output_int64 ch 0L (* placeholder *) in
  { out_channel = ch; out_segments = CString.Map.empty; out_filename = file }

let close_out { out_channel = ch; out_segments = seg } =
  let () = flush ch in
  let pos = LargeFile.pos_out ch in
  (* Write the segment summary *)
  let () = output_int32 ch (Int32.of_int (CString.Map.cardinal seg)) in
  let iter _ s = output_segment_summary ch s in
  let () = CString.Map.iter iter seg in
  (* Overwrite the position place holder *)
  let () = LargeFile.seek_out ch 8L in
  let () = output_int64 ch pos in
  let () = flush ch in
  close_out ch
