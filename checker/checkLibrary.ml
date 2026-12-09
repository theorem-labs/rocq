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
open Util
open Names

let chk_pp = Feedback.msg_notice

let pr_dirpath dp = str (DirPath.to_string dp)
(* A name that a .vo file gives, in an error message: as it is up to
   [CheckNames.text_bound] bytes, else escaped and cut ([System.bounded_text]).
   The progress notices print each name whole, with [pr_dirpath]. *)
let pr_vo_name s = str (System.bounded_text ~escape:false CheckNames.text_bound s)
let pr_vo_dirpath dp = pr_vo_name (DirPath.to_string dp)
let default_root_prefix = DirPath.empty
let split_dirpath d =
  let l = DirPath.repr d in (DirPath.make (List.tl l), List.hd l)
let extend_dirpath p id = DirPath.make (id :: DirPath.repr p)

type section_path = {
  dirpath : string list ;
  basename : string }

type object_file =
| PhysicalFile of CUnix.physical_path
| LogicalFile of section_path

let dir_of_path p =
  DirPath.make (List.map Id.of_string p.dirpath)
let path_of_dirpath dir =
  match DirPath.repr dir with
      [] -> failwith "path_of_dirpath"
    | l::dir ->
        {dirpath=List.map Id.to_string dir;basename=Id.to_string l}
let string_of_dirlist dp = String.concat "." (List.rev dp)
let string_of_path sp = string_of_dirlist (sp.basename :: sp.dirpath)

(************************************************************************)

(*s Modules loaded in memory contain the following informations. They are
    kept in the global table [libraries_table]. *)

type compilation_unit_name = DirPath.t

(* The boolean beside each proof records that coqc did not type it. The
   checker types every proof regardless, so it never reads the boolean. *)
type seg_proofs = (Opaqueproof.opaque_proofterm * bool) option array
let opaques_seg : seg_proofs ObjFile.id = ObjFile.make_id "opaques"

type library_t = {
  library_name : compilation_unit_name;
  library_filename : CUnix.physical_path;
  library_compiled : Safe_typing.compiled_library;
  library_deps : (compilation_unit_name * Safe_typing.vodigest) array;
  library_digest : Safe_typing.vodigest;
}

module LibraryOrdered =
  struct
    type t = DirPath.t
    let compare d1 d2 =
      compare
        (List.rev (DirPath.repr d1)) (List.rev (DirPath.repr d2))
  end

module LibrarySet = Set.Make(LibraryOrdered)
module LibraryMap = Map.Make(LibraryOrdered)

(* This is a map from names to loaded libraries *)
let libraries_table = ref LibraryMap.empty

(* various requests to the tables *)

(* While the libraries are read, the libraries loaded before the run began,
   as stock sees them: when the walk runs while the libraries are still
   being read, the libraries it has loaded must not change how the others
   are found. *)
let intern_context = ref None

let find_library dir =
  LibraryMap.find dir (match !intern_context with Some t -> t | None -> !libraries_table)

let library_full_filename dir = (find_library dir).library_filename

  (* If a library is loaded several time, then the first occurrence must
     be performed first, thus the libraries_loaded_list ... *)

let register_loaded_library m =
  libraries_table := LibraryMap.add m.library_name m !libraries_table

(* Where a library's table of opaque proofs is, and what the main process
   read of it.

   Where a worker can read that table, it is not decoded when the library
   is interned: the main process scans it from the segment's position
   once, sequentially, in a fixed buffer, with the grammar of the decoder
   that will read it, building nothing ([MarshalScan.scan_channel]), and
   keeps the length of the range that scan read and the binding digest of
   exactly those bytes, both computed by that one pass. Whichever process
   first needs the table reads that range once, from the file as it is
   then, into one snapshot, compares its length and binding digest with
   these, and decodes that snapshot ([read_opaque_table]). So the opaque
   proofs, 846 MB of the whole r160 tree against 252 MB of library
   content, stay out of the main process's heap, and no fork copies them,
   except a table that the main process reads itself: under -o, for a
   sealed module's constant it cooks to list what the proof uses
   ([Mod_checking.collect_module_opaques]), or for a batch it checks
   because it could not fork ([CheckWorkers.spawn]). Where no worker can
   ([-j 1]), the table is parsed when the library is interned, where
   stock parses it, and no range is recorded: see [intern_opaques].

   The range is what the scan read: where the library is validated, the
   value and the 16 bytes of the digest stored after it, which is what
   stock's parse and its [Digest.input] read; where it is not, the marshal
   header and the data bytes it declares, which is what
   [Marshal.from_channel] reads. The length that the table of segments
   declares is never read: stock seeks to [pos] and parses one value, so a
   wrong [len] decides nothing here either. *)
type opaque_source = {
  src_ctx : MarshalScan.context;  (* the table's scan context at intern: its file, library and route *)
  src_mode : string;      (* the library's intern mode, for the [scan] line *)
  src_pos : int64;        (* of the segment in the file *)
  src_len : int;          (* the number of bytes the scan at intern read, from [src_pos] *)
  src_hash : Digest.t;    (* of the data, from the file's table of segments *)
  src_digest : Digest.t;  (* the binding digest of those bytes, from that same scan *)
}

(* What the main process did with the table when it interned the library:
   scanned its bytes, for the process that will read it, or -- where no
   other process can read it, and where the segment does not start in the
   file -- parsed it itself, then and there, as stock does. *)
type opaque_read =
| Hashed of opaque_source
| Parsed of seg_proofs

let opaque_sources : opaque_source LibraryMap.t ref = ref LibraryMap.empty

(* The tables this process has read. A worker reads the tables of the
   libraries its batch needs, and keeps them until it exits. *)
let opaque_cache : seg_proofs LibraryMap.t ref = ref LibraryMap.empty

(* The scan's context of the segment [segment] of the library [dir], read
   from [file] on [route]: what a loader refusal of that segment names
   ([MarshalScan.refuse]). The library is its name through
   [CheckNames.text], rendered once for all of the library's segments; a
   refusal's reason holds each piece it takes from a [.vo] file through
   [CheckNames.text] once too, and [MarshalScan.refuse] escapes and cuts
   nothing again. *)
let library_context ~route ~file dir =
  let library = CheckNames.text (DirPath.to_string dir) in
  fun segment ->
    { MarshalScan.file; library; segment; route; site = MarshalScan.Decode; cycles = true }

(* The file each library this process interned was read from, for the
   refusal of a handle into its table of opaque proofs: it holds the
   library's loader context (file and route) of its [opaques] segment. *)
let library_files : MarshalScan.context LibraryMap.t ref = ref LibraryMap.empty

(* The bytes the scan read when the library was interned are no longer
   there, or differ: the file changed during the run, which stock, reading
   it once, cannot see. Raises a loader refusal named for the table's
   library and its segment, [opaques]. *)
let error_changed ctx =
  MarshalScan.refuse ctx "its opaque proofs changed while it was being checked"

(* How many bytes a read of [ch] took from [pos], for the counters. *)
let bytes_from ch pos =
  let n = Int64.sub (LargeFile.pos_in ch) pos in
  if Int64.compare n (Int64.of_int max_int) > 0 then max_int else Int64.to_int n

(* The -d checker-scan output: [intern], [scan], [opaques ...] here and
   [challenge load ...] in [Check_compare.load_challenge]. *)
let scan_debug, _ = CDebug.create_full ~name:"checker-scan" ()

let scan_debugging () = CDebug.get_flag scan_debug

(* Raw, through the output functions of [Format.err_formatter], so that
   whoever holds that output holds these lines too; the formatter's own
   state is left alone. *)
let trace_checker_scan line =
  if scan_debugging () then begin
    let out, flush = Format.pp_get_formatter_output_functions Format.err_formatter () in
    let s = line ^ "\n" in
    out s 0 (String.length s);
    flush ()
  end

let process_name () = if CheckWorkers.is_worker () then "worker" else "main"

let validated_name route = match MarshalScan.grammar_of_route route with
| MarshalScan.Analyze -> "yes"
| MarshalScan.Marshal -> "no"

(* Where a scan runs: in [intern_from_file] or [intern_opaques], or in
   [read_opaque_table]. *)
type scan_point =
| At_intern
| At_read

(* The [scan] line of an admitted segment, for a library interned in
   [mode]. *)
let print_scan ~mode ~at (ctx : MarshalScan.context) (c : MarshalScan.counts) =
  if scan_debugging () then
    let route = ctx.MarshalScan.route in
    trace_checker_scan (Printf.sprintf
             "scan %s %s %s mode=%s validated=%s grammar=%s by=%s at=%s bytes=%d objects=%d edges=%d lookups=%d"
             ctx.MarshalScan.library ctx.MarshalScan.file ctx.MarshalScan.segment mode
             (validated_name route)
             (match MarshalScan.grammar_of_route route with
              | MarshalScan.Analyze -> "analyze"
              | MarshalScan.Marshal -> "marshal")
             (process_name ())
             (match at with At_intern -> "intern" | At_read -> "read")
             c.MarshalScan.bytes c.MarshalScan.objects c.MarshalScan.edges c.MarshalScan.lookups)

(* Stock's refusal of a library it validates, word for word: graders read
   its text. *)
let error_corrupted_validated f =
  CErrors.user_err (str "Corrupted file " ++ quote (str f))

(* Stock's words for a failure of a validated read: every failure of the
   parse and of the digest stored after the value is [Corrupted file
   "<f>"], but the scan's refusal [MarshalScan.Load_refused], which names
   the library and the segment. *)
let corrupted_unless_refused f read =
  try read ()
  with exn when CErrors.noncritical exn && not (MarshalScan.is_load_refusal exn) ->
    error_corrupted_validated f

(* A segment that starts at or past the end of the file, in stock's words
   for the end of the file on the grammar that reads it. *)
let error_segment_eof grammar f = match grammar with
  | MarshalScan.Analyze -> error_corrupted_validated f
  | MarshalScan.Marshal -> System.error_corrupted f "premature end of file"

(* The validated decode: [parse ()] reads the value with [Analyze], which
   scans each item before it builds anything from it, and returns it with
   the 16 bytes stored after it, which must be [hash]; then
   [Validate.validate] against [value], whose failure is refused in [ctx];
   then the value itself. *)
let validated_decode (type a) (ctx : MarshalScan.context) ~value ~hash parse : a =
  let v =
    corrupted_unless_refused ctx.MarshalScan.file (fun () ->
        let v, digest = parse () in
        let () = if not (String.equal digest hash) then raise_notrace Exit in
        v)
  in
  (* [Validate] prints the context and the value first, then fails. *)
  let () =
    try Validate.validate value v
    with Failure msg -> MarshalScan.refuse ctx (CheckNames.text msg)
  in
  Obj.obj (Analyze.instantiate v)

(* The decode without validation of the snapshot, one marshalled value,
   header first, at the start of [snapshot], once its [Marshal] scan has
   admitted it with [counts]: [Marshal.from_bytes] of exactly the bytes
   that scan admitted, whose failures are reported as [System.marshal_in]
   reports them. *)
let unvalidated_decode (type a) ~mode ~at ctx snapshot counts : a =
  let () = print_scan ~mode ~at ctx counts in
  try Marshal.from_bytes snapshot 0
  with Failure s -> System.error_corrupted ctx.MarshalScan.file s

(* What is read for the segment [segment] of the table of segments, from
   the channel, for a library interned in [mode], and scanned by
   [MarshalScan]; [ctx] gives the scan's context of a segment (the
   file, the library, the segment and the route) from its name. On a route
   the library is validated on ([MarshalScan.grammar_of_route]), the
   [Analyze] parse of the value at the segment's position, which scans
   each item as it reads it, and a comparison of the digest stored after
   it with the segment's hash ([validated_decode]). On the others, the
   marshal header there and its data read once into a snapshot
   ([MarshalScan.read_snapshot], whose
   framing failures keep stock's texts), then the scan and the
   demarshalling of that same snapshot ([unvalidated_decode]); no digest
   is read after it, as stock reads none.
   The segment's position is checked first, before any seek or read: a
   negative one, which no seek can reach, is refused in [ctx], and one at
   or past the end of the file gets stock's words for the end of the file
   ([error_segment_eof]): near [Int64.max_int], a channel-buffer read can
   overflow the file offset even at EOF. An operating-system error of the
   read of a library read without validation is reported as a corrupted
   file, as it is for one read with validation, not as an anomaly. *)
let marshal_in_at (type a) ~ctx ~mode ~value ~(segment : a ObjFile.segment) ch : a =
  let ctx : MarshalScan.context = ctx segment.ObjFile.name in
  let pos = segment.ObjFile.pos and hash = segment.ObjFile.hash in
  NewProfile.profile "marshal_in_segment" (fun () ->
  let grammar = MarshalScan.grammar_of_route ctx.MarshalScan.route in
  let () =
    if Int64.compare pos 0L < 0 then
      MarshalScan.refuse ctx (Printf.sprintf "its position %Ld is before the start of the file" pos)
  in
  let size = LargeFile.in_channel_length ch in
  let () = if Int64.compare pos size >= 0 then error_segment_eof grammar ctx.MarshalScan.file in
  match grammar with
  | MarshalScan.Analyze ->
    let () = LargeFile.seek_in ch pos in
    validated_decode ctx ~value ~hash (fun () ->
        let v, counts = Analyze.parse_channel_with_counts ctx ch in
        let () = print_scan ~mode ~at:At_intern ctx counts in
        v, Digest.input ch)
  | MarshalScan.Marshal ->
    begin
      try
        MarshalScan.read_snapshot ctx ch ~pos ~size (fun snapshot ~len ->
            unvalidated_decode ~mode ~at:At_intern ctx snapshot (MarshalScan.scan_snapshot ctx snapshot ~len))
      with Sys_error s -> System.error_corrupted ctx.MarshalScan.file s
    end)
    ()

(* Under -d checker-scan only, writes the [opaques] trace line
   [opaques <library> <file>: <what> by pid <p> <main|worker>], followed
   by [, range <pos>+<n>] and [tail] when given. *)
let trace_opaques ?range ?(tail = "") (ctx : MarshalScan.context) what =
  if scan_debugging () then
    trace_checker_scan
      (Printf.sprintf "opaques %s %s: %s by pid %d %s%s%s"
         ctx.MarshalScan.library ctx.MarshalScan.file what (Unix.getpid ()) (process_name ())
         (match range with
          | None -> ""
          | Some (pos, len) -> Printf.sprintf ", range %Ld+%d" pos len)
         tail)

(* Test only. ROCQCHK_OPAQUE_AT=<points>:lib:dir stops the process that
   reads the table of the library [lib] at each listed point of
   [read_opaque_table]: [before] it reads the file, [captured] once it
   holds its snapshot of the table and has compared its digest, [decoded]
   once it has decoded that snapshot. ROCQCHK_INTERN_AT=before:lib:dir
   stops the main process before it reads the library [lib] itself, and
   ROCQCHK_CHECK_AT=before:lib:dir stops the main process before it starts
   to check [lib], so that a test can open a race window on purpose, or
   see that a point was reached, with no timing. <points> is one point or
   a comma-separated list of them. At a listed point the process creates
   [dir/<point>-<pid>] and waits until [dir/go] or [dir/go-<point>-<pid>]
   exists, for at most a minute: [go] lets every process go on, and
   [go-<point>-<pid>] that one process from that one point. *)
let test_at var point dp =
  match Sys.getenv_opt var with
  | None | Some "" -> ()
  | Some v ->
    match String.split_on_char ':' v with
    | [points; lib; dir]
      when List.exists (String.equal point) (String.split_on_char ',' points)
        && String.equal lib (DirPath.to_string dp) ->
      let here = Printf.sprintf "%s-%d" point (Unix.getpid ()) in
      (try close_out (open_out (Filename.concat dir here)) with Sys_error _ -> ());
      let go = Filename.concat dir "go" and go_here = Filename.concat dir ("go-" ^ here) in
      let deadline = Unix.gettimeofday () +. 60. in
      while not (Sys.file_exists go || Sys.file_exists go_here)
            && Unix.gettimeofday () < deadline do
        (try Unix.sleepf 0.01 with Unix.Unix_error _ -> ())
      done
    | _ -> ()

let opaque_test_at point dp = test_at "ROCQCHK_OPAQUE_AT" point dp

(* The table decoded from [snapshot], the [len] bytes of its range, as
   [marshal_in_at] decodes it at intern on the same route. Validated, the
   value starts the snapshot and the 16 bytes stored after it end it: the
   snapshot's bytes are the ones whose binding digest the scan at intern
   computed while it read that value and then those 16 bytes, and
   [Analyze] reads the same value from the same bytes. Not validated, the
   value is the whole range, and a scan that finds a shorter one there is
   refused as a changed table: the same bytes scan to the same length, so
   these are other bytes with the range's binding digest (an MD5
   collision). *)
let decode_snapshot (type a) ~mode (ctx : MarshalScan.context) ~value ~hash snapshot ~len : a =
  match MarshalScan.grammar_of_route ctx.MarshalScan.route with
  | MarshalScan.Analyze ->
    validated_decode ctx ~value ~hash (fun () ->
        let v, counts = Analyze.parse_bytes_with_counts ctx snapshot ~len in
        let () = print_scan ~mode ~at:At_read ctx counts in
        v, Bytes.sub_string snapshot (len - 16) 16)
  | MarshalScan.Marshal ->
    let counts = MarshalScan.scan_snapshot ctx snapshot ~len in
    let () = if not (Int.equal counts.MarshalScan.bytes len) then error_changed ctx in
    unvalidated_decode ~mode ~at:At_read ctx snapshot counts

(* Reads one library's table from the range the scan at intern read (see
   [opaque_source]), with one read of the file. At the [before] point it
   opens the file as it is now and reads those [src_len] bytes from
   [src_pos] once, into one snapshot that nothing writes after that, and
   closes the file. A file that can no longer be opened, positioned or
   read there (a [Sys_error], such as a path that is now a directory),
   that holds fewer bytes there, or whose bytes have another binding
   digest than the scan computed, or, not validated, whose value there
   takes fewer bytes than the range ([decode_snapshot]), changed since the
   library was interned, and is refused as a changed table (lazyopaque
   (j)). The digest is what binds the bytes to the ones the main process
   scanned: another table that is well formed and acyclic passes every
   scan, and fails the digest compare. Everything after the compare
   decodes the snapshot and nothing else, so a change to the file after
   the compare cannot reach the decode: where the library is validated,
   [Analyze] over the snapshot, which scans it again, the 16 bytes after
   the value against the table of segments' hash, [Validate.validate] and
   [Analyze.instantiate]; where it is not, the [Marshal] scan of the
   snapshot and [Marshal.from_bytes] ([decode_snapshot]).

   [Marshal.from_bytes] on the scanned snapshot builds what
   [Marshal.from_channel] would build from the same bytes in the file: on
   every stream the scan admits, the two run the same allocation and the
   same decoder of the runtime over those bytes (OCaml 4.14,
   runtime/intern.c). They differ where that decoder reads past the data
   length the header declares, as on the damaged table of lazyopaque (u):
   [Marshal.from_channel] then reads past its own [data_len]-byte block,
   which ends in a marshal error or a crash, varying from run to run. The
   scan refuses such bytes before either decoder runs. Reading
   the range once into one snapshot rather than once to hash and once to
   parse leaves no TOCTOU gap between checking the digest and decoding.
   The snapshot is the scanned range, never the length the table of
   segments declares, so a declared length over a 2 GiB tail costs nothing
   (lazyopaque (v)); it is the only copy of those bytes, in the process's
   snapshot buffer, which [MarshalScan.with_snapshot_buffer] lends this
   reader until the table is decoded. *)
let read_opaque_table dp src =
  let ctx = src.src_ctx in
  let () = opaque_test_at "before" dp in
  MarshalScan.with_snapshot_buffer src.src_len (fun snapshot ->
      let () =
        try
          let ch = open_in_bin ctx.MarshalScan.file in
          Fun.protect ~finally:(fun () -> close_in_noerr ch) (fun () ->
              LargeFile.seek_in ch src.src_pos; really_input ch snapshot 0 src.src_len)
        with End_of_file | Sys_error _ -> error_changed ctx
      in
      let () =
        if not (String.equal (MarshalScan.binding_digest snapshot ~pos:0 ~len:src.src_len) src.src_digest)
        then error_changed ctx
      in
      let () = opaque_test_at "captured" dp in
      let t : seg_proofs =
        decode_snapshot ~mode:src.src_mode ctx ~value:Values.v_opaquetable ~hash:src.src_hash
          snapshot ~len:src.src_len in
      let () = CheckWorkers.note_table_read ~bytes:src.src_len in
      let () = opaque_test_at "decoded" dp in
      let () = trace_opaques ~range:(src.src_pos, src.src_len) ~tail:", digest ok" ctx "read" in
      t)

(* A handle that names a library with no table (path W2) is refused in the
   name of the library through which the checker reached its constant: the
   root of the constant's user name, whose file holds the declaration, on
   every route. A forged delta resolver moves the canonical name, never the
   user name; the reason names the canonical one when the two differ. *)
let refusal_library kn = ModPath.dp (Constant.modpath kn)

(* An opaque proof's index as a reason prints it. On an unvalidated route
   the index of a handle is whatever the file holds, and
   [Opaqueproof.repr_handle] is the identity, so a crafted index can be a
   block: [%d] would print its address, halved. *)
let index_text i =
  if Obj.is_int (Obj.repr i) then string_of_int i else "(not an integer)"

(* Whether [dp] is a list of strings, as a library name is. On an
   unvalidated route the library a handle names is whatever the file holds,
   and [Opaqueproof.repr] does not look at it: a non-list block (a string,
   a short block, a custom block) makes [LibraryOrdered.compare]'s
   [List.rev] read raw or out-of-bounds words as list pointers (a segfault),
   a cyclic list makes it loop, and an integer element makes
   [DirPath.to_string] segfault while a non-string block has its words
   copied into the refusal. The walk checks a cell before it reads the next
   one, and [slow] moves one cell for each two of [fast], so a cyclic list
   ends the walk where they meet, and no honest name is cut at a length. *)
let is_dirpath dp =
  let is_cell r =
    Obj.is_block r && Obj.tag r = 0 && Obj.size r = 2
    && Obj.is_block (Obj.field r 0) && Obj.tag (Obj.field r 0) = Obj.string_tag
  in
  let is_nil r = Obj.is_int r && Int.equal (Obj.obj r) 0 in
  let rec walk slow fast =
    if Obj.is_int fast then is_nil fast
    else if not (is_cell fast) then false
    else
      let next = Obj.field fast 1 in
      if Obj.is_int next then is_nil next
      else if not (is_cell next) then false
      else
        let slow = Obj.field slow 1 and fast = Obj.field next 1 in
        slow != fast && walk slow fast
  in
  let r = Obj.repr dp in
  walk r r

(* A library name as a reason prints it, [(not a library name)] when it is
   not one ([is_dirpath]). *)
let dirpath_text dp =
  if is_dirpath dp then CheckNames.text (DirPath.to_string dp) else "(not a library name)"

let missing_table_reason ~constant ~table ~index =
  let user = Constant.user constant and canonical = Constant.canonical constant in
  let suffix =
    if KerName.equal user canonical then ""
    else " (canonical " ^ CheckNames.text (KerName.to_string canonical) ^ ")"
  in
  Printf.sprintf
    "the opaque proof of %s%s names index %s of the table of library %s, which no loaded library holds"
    (CheckNames.text (Constant.to_string constant)) suffix (index_text index) (dirpath_text table)

let outside_table_reason ~index ~length =
  "opaque proof index " ^ index_text index ^ " is outside the table of length " ^ string_of_int length

let refusal_file_from ~recorded ~locate dp =
  match recorded dp with
  | Some f -> f
  | None ->
    match locate dp with
    | Some f -> f
    | None -> "no file of library " ^ CheckNames.text (DirPath.to_string dp) ^ " is loaded"

(* The table of [dp], read on first use and kept for this process, or [None]
   when no library this process interned is [dp]. A [dp] that is not a
   library name ([is_dirpath]) is none, and is never compared. *)
let find_opaque_table_opt dp =
  if not (is_dirpath dp) then None
  else match LibraryMap.find_opt dp !opaque_cache with
  | Some _ as t -> t
  | None ->
    match LibraryMap.find_opt dp !opaque_sources with
    | None -> None
    | Some src ->
      let t = read_opaque_table dp src in
      opaque_cache := LibraryMap.add dp t !opaque_cache;
      Some t

(* The table of [dp], a library this process interned. *)
let opaque_table dp =
  match find_opaque_table_opt dp with
  | Some t -> t
  | None -> assert false

(* A test-only cross-check, off by default: with ROCQCHK_COOK_CROSS_CHECK
   set to a non-empty value, every opaque body is also cooked by the stock
   [Discharge.cook_opaque_proofterm] (no memo: it keeps unchanged subterms
   shared but rebuilds every changed one at each occurrence), and an anomaly
   is raised unless the two terms are [Constr.equal]. The test suite sets it
   (test-suite/Makefile), so that every coqchk run there checks that
   [Cooking.expand_constr_shared] still agrees with [Cooking.expand_constr].
   The same variable also runs [CheckDischarged]'s put-back check on each
   body that the discharged check rewrites. *)
let cook_cross_check_on =
  match Sys.getenv_opt "ROCQCHK_COOK_CROSS_CHECK" with
  | None | Some "" -> false
  | Some _ -> true

let cook_cross_check ci stored cooked =
  if cook_cross_check_on then
    let (tree, _) = Discharge.cook_opaque_proofterm ci stored in
    if not (Constr.equal cooked tree) then
      CErrors.anomaly
        Pp.(str "cook cross-check: the shared cook differs from the stock cook.")

(* The tables of opaque proofs the main process scanned and did not parse,
   newest first, each recorded at the point of the walk where stock parses
   it: in [intern_from_file], after the library's other segments and
   before the checks of its OCaml version and its name. *)
let hashed_tables : (DirPath.t * opaque_source) list ref = ref []

(* Stock parses every table when it interns the library, so where several
   things are wrong, a table that does not parse is what it reports, if
   stock reached that table first: in the order of [hashed_tables], a
   failure in the walk comes after every table, and one of [intern_from_file]
   after the tables that its library and those before it recorded. So when
   coqchk fails with workers, the main process first parses, in that
   order, each recorded table that no process has already read without
   error, and the first that fails is the error, with stock's words.
   Without workers every table is parsed where stock parses it, and
   nothing is recorded. *)
let raise_first_table_error () =
  List.iter (fun (dp, src) ->
      if not (LibraryMap.mem dp !opaque_cache || CheckWorkers.table_checked dp)
      then ignore (read_opaque_table dp src))
    (List.rev !hashed_tables)

let check_one_lib ~output_context admit senv (dir,m) =
  test_at "ROCQCHK_CHECK_AT" "before" dir;
  let md = m.library_compiled in
  let dig = m.library_digest in
  (* Stock parses the table of opaque proofs of every library it interns,
     so a malformed table fails coqchk even when no check reads it. With
     workers, the worker of [CheckWorkers.validate_tables] reads every
     [Hashed] table before the walk, and this only opens the library's group;
     otherwise one deferred task reads the table the same way, queued just
     before the library's own checks, or alone when it has none. *)
  let () = CheckWorkers.defer_table dir (fun () -> ignore (opaque_table dir)) in
  (* Look up if the library is to be admitted correct. We could
     also check if it carries a validation certificate (yet to
     be implemented). *)
  let senv =
    if LibrarySet.mem dir admit then
      (Flags.if_verbose Feedback.msg_notice
         (str "Admitting library: " ++ pr_dirpath dir);
       Check_stat.record_admitted (DirPath.to_string dir);
       let imported = Safe_checking.unsafe_import (fst senv) md dig in
       let opac =
         if not output_context then snd senv
         else
           let env = Safe_typing.env_of_safe_env
             (Safe_typing.check_flags_for_library md (fst senv)) in
           Mod_checking.collect_module_opaques env (snd senv)
             (ModPath.MPfile dir) (Safe_typing.module_of_library md)
       in
       imported, opac)
    else
      (Flags.if_verbose Feedback.msg_notice
         (str "Checking library: " ++ pr_dirpath dir);
       Safe_checking.import (fst senv) (snd senv) md dig)
  in
    register_loaded_library m; senv

(*************************************************************************)
(*s Load path. Mapping from physical to logical paths etc.*)

type logical_path = DirPath.t

let load_paths = ref ([],[] : CUnix.physical_path list * logical_path list)


let find_logical_path phys_dir =
  let phys_dir = CUnix.canonical_path_name phys_dir in
  let physical, logical = !load_paths in
  match List.filter2 (fun p d -> p = phys_dir) physical logical with
  | _,[dir] -> dir
  | _,[] -> default_root_prefix
  | _,l -> CErrors.anomaly (Pp.str ("Two logical paths are associated to "^phys_dir^"."))

let remove_load_path dir =
  let physical, logical = !load_paths in
  load_paths := List.filter2 (fun p d -> p <> dir) physical logical

let add_load_path (phys_path,rocq_path) =
  if CDebug.(get_flag misc) then
    Feedback.msg_notice (str "path: " ++ pr_dirpath rocq_path ++ str " ->" ++ spc() ++
           str phys_path);
  let phys_path = CUnix.canonical_path_name phys_path in
  let physical, logical = !load_paths in
    match List.filter2 (fun p d -> p = phys_path) physical logical with
      | _,[dir] ->
          if rocq_path <> dir
            (* If this is not the default -I . to coqtop *)
            && not
            (phys_path = CUnix.canonical_path_name Filename.current_dir_name
                && rocq_path = default_root_prefix)
          then
            begin
              (* Assume the user is concerned by library naming *)
              if dir <> default_root_prefix then
                Feedback.msg_warning
                  (str phys_path ++ strbrk " was previously bound to " ++
                   pr_dirpath dir ++ strbrk "; it is remapped to " ++
                   pr_dirpath rocq_path);
              remove_load_path phys_path;
              load_paths := (phys_path::fst !load_paths, rocq_path::snd !load_paths)
            end
      | _,[] ->
          load_paths := (phys_path :: fst !load_paths, rocq_path :: snd !load_paths)
      | _ -> CErrors.anomaly (Pp.str ("Two logical paths are associated to "^phys_path^"."))

let load_paths_of_dir_path dir =
  let physical, logical = !load_paths in
  fst (List.filter2 (fun p d -> d = dir) physical logical)

(************************************************************************)
(*s Locate absolute or partially qualified library names in the path *)

exception LibUnmappedDir
exception LibNotFound

let locate_absolute_library dir =
  (* Search in loadpath *)
  let pref, base = split_dirpath dir in
  let loadpath = load_paths_of_dir_path pref in
  if loadpath = [] then raise LibUnmappedDir;
  try
    let name = Id.to_string base^".vo" in
    let _, file = System.where_in_path ~warn:false loadpath name in
    (dir, file)
  with Not_found ->
  (* Last chance, removed from the file system but still in memory *)
  try
    (dir, library_full_filename dir)
  with Not_found ->
    raise LibNotFound

let locate_qualified_library qid =
  try
    (* we assume qid is an absolute dirpath *)
    let loadpath = load_paths_of_dir_path (dir_of_path qid) in
    if loadpath = [] then raise LibUnmappedDir;
    let name =  qid.basename^".vo" in
    let path, file = System.where_in_path loadpath name in
    let dir =
      extend_dirpath (find_logical_path path) (Id.of_string qid.basename) in
    (* Look if loaded *)
    try
      (dir, library_full_filename dir)
    with Not_found ->
      (dir, file)
  with Not_found -> raise LibNotFound

let error_unmapped_dir qid =
  let prefix = qid.dirpath in
  CErrors.user_err
    (str "Cannot load " ++ pr_vo_name (string_of_path qid) ++ str ":" ++ spc () ++
     str "no physical path bound to" ++ spc () ++ pr_vo_name (string_of_dirlist prefix)
     ++ str "." ++ fnl ())

let error_lib_not_found qid =
  CErrors.user_err
    (str "Cannot find library " ++ pr_vo_name (string_of_path qid) ++ str " in loadpath.")

let try_locate_absolute_library dir =
  try
    locate_absolute_library dir
  with
    | LibUnmappedDir -> error_unmapped_dir (path_of_dirpath dir)
    | LibNotFound -> error_lib_not_found (path_of_dirpath dir)

let library_file dir = snd (try_locate_absolute_library dir)

(* The file a refusal of the opaque proofs of [dp] names, looked up only when
   the refusal is built: the file this process read [dp] from, else the one
   the load path gives it. *)
let refusal_file dp =
  let recorded dp =
    Option.map (fun ctx -> ctx.MarshalScan.file) (LibraryMap.find_opt dp !library_files)
  in
  let locate dp = try Some (library_file dp) with e when CErrors.noncritical e -> None in
  refusal_file_from ~recorded ~locate dp

(* The context of the refusal of a handle into the table of [dp]: the
   context of [dp]'s [opaques] segment as this process read [dp]
   ([library_files]); for a library this process did not read, which no
   scan reads, one in the file [refusal_file] names, on the route of a
   library read without a check. *)
let handle_context dp =
  match LibraryMap.find_opt dp !library_files with
  | Some ctx -> ctx
  | None -> library_context ~route:MarshalScan.Dep ~file:(refusal_file dp) dp opaques_seg.ObjFile.id

(* The entry of the handle [i] of the opaque constant [kn] in the table of
   [dp]. Every library this process interned has a table: a handle that
   names any other library, or no library name at all, is refused (path
   W2), and so is an index that is not an integer or is outside the table
   (path W1). *)
let access_opaque_table kn dp i =
  let i = Opaqueproof.repr_handle i in
  let t = match find_opaque_table_opt dp with
    | Some t -> t
    | None ->
      MarshalScan.refuse (handle_context (refusal_library kn))
        (missing_table_reason ~constant:kn ~table:dp ~index:i)
  in
  let n = Array.length t in
  let () =
    if not (Obj.is_int (Obj.repr i)) || i < 0 || i >= n then
      MarshalScan.refuse (handle_context dp) (outside_table_reason ~index:i ~length:n)
  in
  t.(i)

let indirect_accessor kn o =
  let (sub, ci, dp, i) = Opaqueproof.repr o in
  let c = access_opaque_table kn dp i in
  let c = match c with
  | None ->  CErrors.user_err Pp.(str "Cannot access opaque delayed proof.")
  | Some (c, _unchecked) -> c
  in
  let (cooked, prv) = Discharge.cook_opaque_proofterm_shared ci c in
  let () = cook_cross_check ci c cooked in
  let c = Mod_subst.subst_mps_list sub cooked in
  (c, prv)

let () = Mod_checking.set_indirect_accessor indirect_accessor

let try_locate_qualified_library lib = match lib with
| PhysicalFile f ->
  let () =
    if not (Sys.file_exists f) then
      CErrors.user_err Pp.(str f ++ str ": file not found.")
  in
  let dir = Filename.dirname f in
  let base = Filename.chop_extension (Filename.basename f) in
  let dir = extend_dirpath (find_logical_path dir) (Id.of_string base) in
  (dir, f)
| LogicalFile qid ->
  try
    locate_qualified_library qid
  with
    | LibUnmappedDir -> error_unmapped_dir qid
    | LibNotFound -> error_lib_not_found qid

let lib_to_string = function
  | PhysicalFile f -> f
  | LogicalFile qid -> string_of_path qid

let try_locate_qualified_library lib : _ * _ =
  NewProfile.profile "try_locate_qualified_library"
    ~args:(fun () -> [("name", `String (lib_to_string lib))])
    (fun () -> try_locate_qualified_library lib)
    ()

(************************************************************************)
(*s Low-level interning of libraries from files *)

let raw_intern_library f =
  ObjFile.open_in ~file:f

(************************************************************************)
(* Internalise libraries *)

type library_info

type summary_disk = {
  md_name : compilation_unit_name;
  md_deps : (compilation_unit_name * Safe_typing.vodigest) array;
  md_ocaml : string;
  md_info : library_info;
  md_safe_deps : DirPath.Set.t;
}

let summary_seg : summary_disk ObjFile.id = ObjFile.make_id "summary"

(* Before its [md_ocaml], field 3 of 5, is read as a string, a summary must
   be a record of 5 fields whose third is a string. The check runs on every
   route, validated or not. A summary read unvalidated ([Dep] mode) is
   whatever the file holds, and a validated one can reach the check too:
   [Values.v_libsum] is a tuple, and [Validate] checks that a tuple is a
   block of its size with a scan tag, not that its tag is 0
   ([Validate.val_block], [Validate.val_tuple]). [ctx] gives the context of
   a segment of the library from its name. *)
let check_summary_shape ~ctx sd =
  let r = Obj.repr sd in
  if not (Obj.is_block r && Obj.tag r = 0 && Obj.size r = 5
          && Obj.is_block (Obj.field r 2) && Obj.tag (Obj.field r 2) = Obj.string_tag)
  then
    MarshalScan.refuse (ctx summary_seg.ObjFile.id)
      "the summary is not a record of 5 fields whose third is a string"

type library_objects

type library_disk = {
  md_compiled : Safe_typing.compiled_library;
  md_syntax_objects : library_objects;
  md_objects : library_objects;
}

let library_seg : library_disk ObjFile.id = ObjFile.make_id "library"

let mk_library sd md f digest = {
  library_name = sd.md_name;
  library_filename = f;
  library_compiled = md.md_compiled;
  library_deps = sd.md_deps;
  library_digest = digest;
}

let name_clash_message dir mdir f =
  str ("The file " ^ f ^ " contains library") ++ spc () ++
  pr_vo_dirpath mdir ++ spc () ++ str "and not library" ++ spc() ++
  pr_vo_dirpath dir

type intern_mode = Rec | Root | Dep (* Rec = standard, Root = -norec, Dep = dependency of norec *)

let intern_mode_name = function Rec -> "Rec" | Root -> "Root" | Dep -> "Dep"

(* The route of the library [dir] read in [intern_mode]: a
   library of the challenge of [rocqchk -compare] ([challenge]) is read
   without validation in every mode, as [intern_challenge] has stock read
   it; any other is validated as stock validates it: in [Rec] or [Root]
   mode, or as a dependency in [validated] ([MarshalScan.grammar_of_route]
   gives the grammar of each route). *)
let load_route ~challenge ~intern_mode ~validated dir =
  if challenge then MarshalScan.Challenge
  else match intern_mode with
    | Rec | Root -> MarshalScan.Rec
    | Dep -> if LibrarySet.mem dir validated then MarshalScan.Dep_validated else MarshalScan.Dep

(* Dependency graph *)
let depgraph = ref LibraryMap.empty

(* What the main process does with the table of opaque proofs of a
   library it interns.

   [Hashed]: the scan of the table from [pos], read once, sequentially, in
   a fixed buffer, with the grammar of
   the decoder that will read it: [Analyze] where the library is
   validated, [Marshal] where it is not. It builds nothing and decodes
   nothing, so it counts no table read ([CheckWorkers.note_table_read]
   counts decodes), and it refuses here, where stock parses the table,
   what that decoder's own scan refuses: a cycle, an invalid reference, a
   header or an item that no library holds ([MarshalScan.Load_refused]),
   and a framing failure in stock's words. The range it read and that
   range's binding digest come from the same pass (see [opaque_source]);
   the [len] the table of segments declares is not read. The digest stored
   after a validated value is read and not compared: the reader compares
   it, as stock's parse does.

   [Parsed]: no range is recorded when no other process will read the
   table ([-j 1], and [-j N] where workers are unavailable), nor when the
   segment does not start inside the file, nor when the scan's read fails
   with an operating-system error ([Sys_error]: near [Int64.max_int], a
   read can overflow the file offset), where the table is parsed on this
   same channel, seeking to its position again. In each case this process
   is the only reader, and it reads the table here, with [marshal_in_at],
   where stock reads it: the run then rejects what [-j 1] rejects, where it
   rejects it, in stock's words, but for what [marshal_in_at] and its scan
   refuse first, in their own. *)
let intern_opaques ~ctx ~mode ~(segment : seg_proofs ObjFile.segment) ch =
  NewProfile.profile "intern_opaques" (fun () ->
  let pos = segment.ObjFile.pos in
  let size = LargeFile.in_channel_length ch in
  let seg_ctx = ctx segment.ObjFile.name in
  let hashed =
    if not (CheckWorkers.parallel ())
       || Int64.compare pos 0L < 0 || Int64.compare pos size >= 0 then None
    else begin
      let () = trace_opaques seg_ctx "scanning at intern" in
      let scan_ctx = { seg_ctx with MarshalScan.site = MarshalScan.Intern_scan } in
      let grammar = MarshalScan.grammar_of_route seg_ctx.MarshalScan.route in
      let scan () =
        match MarshalScan.scan_channel scan_ctx grammar ch ~pos ~size with
        | scanned -> Some scanned
        | exception Sys_error _ -> None
      in
      let scanned = match grammar with
        | MarshalScan.Analyze -> corrupted_unless_refused seg_ctx.MarshalScan.file scan
        | MarshalScan.Marshal -> scan ()
      in
      match scanned with
      | None -> None
      | Some (counts, len, digest) ->
        let () = print_scan ~mode ~at:At_intern scan_ctx counts in
        let () = trace_opaques ~range:(pos, len) seg_ctx "scanned at intern" in
        Some (Hashed { src_ctx = seg_ctx; src_mode = mode; src_pos = pos; src_len = len;
                       src_hash = segment.ObjFile.hash; src_digest = digest })
    end
  in
  match hashed with
  | Some h -> h
  | None ->
    let t = marshal_in_at ~ctx ~mode ~value:Values.v_opaquetable ~segment ch in
    let () = CheckWorkers.note_table_read ~bytes:(bytes_from ch pos) in
    let () = trace_opaques seg_ctx "parsed at intern" in
    Parsed t)
    ()

(* Place 1 of the name check (checkNames.mli): every name of the library that
   the checker can print, in every intern mode, since [Dep] mode does not
   validate the file, and before any of them is printed: a library is checked
   only once it is read whole, its names included, and what the walk prints
   while libraries are still being read is held until they all are (see
   [recheck_library_in_order]). The compiled library's name is the one the
   kernel imports it under, which coqc writes as the file's name. A mutual
   inductive block has one label, but a type name for each of its types.
   [ctx] gives the context of a segment of the library from its name. *)
let check_names ~dir ~file ~ctx sd md =
  let refuse what name why =
    CErrors.user_err
      (str "Library " ++ pr_vo_dirpath dir ++
       str (" (file " ^ file ^ ") has the " ^ what ^ " " ^ CheckNames.quote name ^
            ", which is not " ^ why ^ "."))
  in
  let check_id what id =
    if not (CheckNames.valid_id id) then refuse what (Id.to_string id) "an identifier"
  in
  let check_dirpath what dp =
    if not (CheckNames.valid_dirpath dp) then
      refuse what (DirPath.to_string dp) "made of identifiers"
  in
  let compiled = md.md_compiled in
  let comp_name = Safe_typing.dirpath_of_library compiled in
  if not (DirPath.equal comp_name dir) then
    CErrors.user_err
      (str ("The file " ^ file ^ " contains compiled library " ^
            CheckNames.quote (DirPath.to_string comp_name) ^ " and not library ") ++
       pr_vo_dirpath dir ++ str ".");
  check_dirpath "library name" sd.md_name;
  (* The empty path names no library: it is refused before anything looks
     it up, in the segment that holds it. *)
  let check_deps segment deps =
    Array.iter (fun (dp, _) ->
        let () =
          if DirPath.is_empty dp then
            MarshalScan.refuse (ctx segment) "a dependency is named by the empty path"
        in
        check_dirpath "dependency" dp)
      deps
  in
  check_deps summary_seg.ObjFile.id sd.md_deps;
  check_deps library_seg.ObjFile.id (Safe_typing.deps_of_library compiled);
  let open Declarations in
  let open Mod_declarations in
  let check_mind mib =
    Array.iter (fun mip ->
        check_id "inductive type name" mip.mind_typename;
        Array.iter (check_id "constructor name") mip.mind_consnames)
      mib.mind_packets
  in
  let rec check_signature = function
    | MoreFunctor (mbid, mtb, sign) ->
      if not (CheckNames.valid_mbid mbid) then
        refuse "functor parameter" (MBId.to_string mbid) "made of identifiers";
      check_signature (mod_type mtb);
      check_signature sign
    | NoFunctor struc -> check_structure struc
  and check_structure struc =
    List.iter (fun (label, field) ->
        check_id "label" label;
        match field with
        | SFBconst _ | SFBrules _ -> ()
        | SFBmind mib -> check_mind mib
        | SFBmodule mb -> check_module mb
        | SFBmodtype mtb -> check_signature (mod_type mtb))
      struc
  and check_module mb =
    check_signature (mod_type mb);
    (* A module sealed by a signature has an implementation of its own, whose
       objects the checker announces too (mod_checking.ml). *)
    match mod_expr mb with
    | Struct (_, struc) -> check_structure struc
    | Algebraic _ | Abstract | FullStruct -> ()
  in
  check_module (Safe_typing.module_of_library compiled)

(* [validated] is the set of libraries which must be validated when read even
   if they are interned as a dependency, namely those named on the command
   line and not admitted; [challenge] says that the library is read for the
   challenge of [rocqchk -compare] ([load_route]). *)
(* The [vmlibrary] segment is deliberately not read: the checker compiles the VM
   bytecode itself from the declarations it checks (see [Safe_checking]), so the
   serialized bytecode is neither trusted nor needed. *)
let intern_from_file ~challenge ~intern_mode ~validated (dir, f) =
  let route = load_route ~challenge ~intern_mode ~validated dir in
  let mode = intern_mode_name intern_mode in
  let () =
    if scan_debugging () then
      trace_checker_scan (Printf.sprintf "intern %s %s mode=%s validated=%s" (DirPath.to_string dir) f
                            mode (validated_name route))
  in
  test_at "ROCQCHK_INTERN_AT" "before" dir;
  (* The scan's context of each segment, by its name. *)
  let ctx = library_context ~route ~file:f dir in
  Flags.if_verbose chk_pp (str"[intern "++str f++str" ...");
  let (sd,md,src,digest) =
    try
      (* First pass to read the metadata of the file *)
      let ch = System.with_magic_number_check raw_intern_library f in
      let seg_sd = ObjFile.get_segment ch ~segment:summary_seg in
      let seg_md = ObjFile.get_segment ch ~segment:library_seg in
      let seg_opaque = ObjFile.get_segment ch ~segment:opaques_seg in
      let () = ObjFile.close_in ch in
      (* Actually read the data *)
      let ch = open_in_bin f in

      let sd = marshal_in_at ~ctx ~mode ~value:Values.v_libsum ~segment:seg_sd ch in
      let md = marshal_in_at ~ctx ~mode ~value:Values.v_lib ~segment:seg_md ch in
      (* The opaque proofs are not decoded here when another process will
         read them: their bytes are scanned, and the table is read, by
         whichever process first needs it, from the range the scan read.
         Nothing the main process checks looks into an opaque body
         ([Mod_checking], [Check_stat]); the worker of
         [CheckWorkers.validate_tables] keeps the rejections that only a
         decode makes (where the library is validated: the table's type
         and the digest stored after it) of a table nothing reads.
         Without workers there is nothing to gain by waiting, and at [-j 1]
         the table is read where stock reads it: see [intern_opaques]. *)
      let src = intern_opaques ~ctx ~mode ~segment:seg_opaque ch in
      let () = match src with
        | Hashed s -> hashed_tables := (dir, s) :: !hashed_tables
        | Parsed _ -> ()
      in
      (* Verification of the final checksum *)
      let () = close_in ch in
      let () = check_summary_shape ~ctx sd in
      let () = System.check_caml_version ~caml:sd.md_ocaml ~file:f in
      let () = check_names ~dir ~file:f ~ctx sd md in
      if dir <> sd.md_name then
        CErrors.user_err
          (name_clash_message dir sd.md_name f);
      Flags.if_verbose chk_pp (str" done]" ++ fnl ());
      let digest =
        Safe_typing.Dvo_or_vi seg_md.hash in
      sd,md,src,digest
    with e ->
      Flags.if_verbose chk_pp (str" failed!]" ++ fnl ());
      (* [ObjFile] names the file and the segment; the refusal adds the
         library the file was looked up by. *)
      begin match e with
      | ObjFile.Bad_vo { bad_segment; bad_reason; _ } -> MarshalScan.refuse (ctx bad_segment) bad_reason
      | _ -> raise e
      end in
  depgraph := LibraryMap.add sd.md_name sd.md_deps !depgraph;
  let () = match src with
    | Hashed src -> opaque_sources := LibraryMap.add sd.md_name src !opaque_sources
    | Parsed t -> opaque_cache := LibraryMap.add sd.md_name t !opaque_cache
  in
  library_files := LibraryMap.add sd.md_name (ctx opaques_seg.ObjFile.id) !library_files;
  mk_library sd md f digest

let intern_from_file ~challenge ~intern_mode ~validated dirf : library_t =
  NewProfile.profile "intern_from_file"
    ~args:(fun () -> [("name", `String (DirPath.to_string (fst dirf)))])
    (fun () -> intern_from_file ~challenge ~intern_mode ~validated dirf)
    ()

let cycle_reason chain =
  "its dependencies form a cycle: "
  ^ CheckNames.text (String.concat " -> " (List.map DirPath.to_string chain))

(* The cycle that a dependency on [dir] closes, [dir] being on [path], the
   walk from the root, newest first: the names from [dir] to the newest,
   then [dir] again. *)
let cycle_from dir path =
  let rec up chain = function
    | (d, _, _) :: path when not (DirPath.equal d dir) -> up (d :: chain) path
    | _ -> dir :: chain
  in
  up [dir] path

(* Read a compiled library and all dependencies, in reverse order.
   Do not include files that are already in the context. [listed] holds the
   names in [needed], so that a library is looked up there in constant
   time. [on_done] is called on each library as soon as its dependencies
   are all read, which is the order of the final list reversed: the order
   in which the libraries are checked. [path] is the walk from the root to
   the library that depends on [dir], newest first, each library with its
   file and its route, and [on_path] the set of their names: when [dir] is
   one of them, the newest one's summary declares a dependency that closes
   a cycle. *)
let rec intern_library ~challenge ~intern_mode ~validated ~on_done (path, on_path) (dir, f) ((_, listed) as acc) =
  let () = match path with
    | (parent, file, route) :: _ when LibrarySet.mem dir on_path ->
      MarshalScan.refuse (library_context ~route ~file parent summary_seg.ObjFile.id)
        (cycle_reason (cycle_from dir path))
    | _ -> ()
  in
  (* Look if in the current logical environment *)
  try let _ = find_library dir in acc
  with Not_found ->
  (* Look if already listed and consequently its dependencies too *)
  if LibrarySet.mem dir listed then acc
  else
    (* [dir] is an absolute name which matches [f] which must be in loadpath *)
    let m = intern_from_file ~challenge ~intern_mode ~validated (dir,f) in
    let route = load_route ~challenge ~intern_mode ~validated dir in
    let below = ((dir, f, route) :: path, LibrarySet.add dir on_path) in
    let deps =
      Array.map (fun (d,_) -> try_locate_absolute_library d) m.library_deps
    in
    let intern_mode = match intern_mode with Rec -> Rec | Root | Dep -> Dep in
    let needed, listed =
      Array.fold_right (intern_library ~challenge ~intern_mode ~validated ~on_done below) deps acc
    in
    on_done (dir, m);
    (dir, m) :: needed, LibrarySet.add dir listed

(* From a root: no library is above it. *)
let intern_library ~challenge ~intern_mode ~validated ~on_done =
  intern_library ~challenge ~intern_mode ~validated ~on_done ([], LibrarySet.empty)

(* Compute the reflexive transitive dependency closure *)
let rec fold_deps seen ff (dir,f) (s,acc) =
  if LibrarySet.mem dir seen then failwith "Recursive dependencies!";
  if LibrarySet.mem dir s then (s,acc)
  else
    let deps = match LibraryMap.find_opt dir !depgraph with
      | Some deps -> deps
      | None ->
        CErrors.anomaly Pp.(str "missing dep when computing closure (" ++ pr_vo_dirpath dir ++ str ")")
    in
    let deps = Array.map (fun (d,_) -> try_locate_absolute_library d) deps in
    let seen' = LibrarySet.add dir seen in
    let (s',acc') = Array.fold_right (fold_deps seen' ff) deps (s,acc) in
    (LibrarySet.add dir s', ff dir acc')

and fold_deps_list seen ff modl needed =
  List.fold_right (fold_deps seen ff) modl needed

let fold_deps_list ff modl acc =
  snd (fold_deps_list LibrarySet.empty ff modl (LibrarySet.empty,acc))

(* Whether every table of opaque proofs that the opaque bodies of [m]
   point into is known, so that whichever process checks them can read it.
   Each body names its table's library, which is normally [m] itself or one
   of its dependencies, but nothing requires it. A body that names no
   library name at all ([is_dirpath]) is not compared: like a name that no
   library has, it makes [m] wait for the end of the intern, and the access
   refuses it there (path W2). *)
let opaque_sources_ready m =
  let open Declarations in
  let exception Not_a_name in
  let rec in_struct acc s =
    List.fold_left (fun acc (_, field) -> match field with
        | SFBconst cb ->
          (match cb.const_body with
           | OpaqueDef o ->
             let (_, _, dp, _) = Opaqueproof.repr o in
             if is_dirpath dp then LibrarySet.add dp acc else raise Not_a_name
           | _ -> acc)
        | SFBmind _ | SFBrules _ -> acc
        | SFBmodule mb -> in_module acc mb
        | SFBmodtype mtb -> in_signature acc (Mod_declarations.mod_type mtb))
      acc s
  and in_signature acc = function
    | NoFunctor s -> in_struct acc s
    | MoreFunctor (_, mtb, f) ->
      in_signature (in_signature acc (Mod_declarations.mod_type mtb)) f
  and in_module acc mb =
    let acc = in_signature acc (Mod_declarations.mod_type mb) in
    match Mod_declarations.mod_expr mb with
    | Mod_declarations.Struct (_, s) -> in_struct acc s
    | Mod_declarations.(Abstract | Algebraic _ | FullStruct) -> acc
  in
  match in_module LibrarySet.empty (Safe_typing.module_of_library m.library_compiled) with
  | libs ->
    LibrarySet.for_all (fun dp ->
        LibraryMap.mem dp !opaque_sources || LibraryMap.mem dp !opaque_cache) libs
  | exception Not_a_name -> false

(* The libraries the last [recheck_library_in_order] imports without a kernel
   check, in the order it imports them: see [unchecked]. *)
let unchecked_libraries = ref []

let unchecked () = !unchecked_libraries

let recheck_library_in_order ~output_context senv ~norec ~admit ~check =
  let ml = List.map try_locate_qualified_library check in
  let nrl = List.map try_locate_qualified_library norec in
  let al =  List.map try_locate_qualified_library admit in
  (* A library named on the command line may also be a dependency of another
     one, in which case it may happen to be interned in [Dep] mode, which does
     not validate the marshalled data. Force its validation, unless it was
     admitted. *)
  let validated =
    let fold f l s = List.fold_right (fun (dir, _) s -> f dir s) l s in
    fold LibrarySet.remove al
      (fold LibrarySet.add nrl (fold LibrarySet.add ml LibrarySet.empty))
  in
  (* With workers, when every library to check is named with -norec, the
     walk does not wait for the intern to end: each library is checked as
     soon as its dependencies are all read, which is when the intern
     reaches its place in the walk's order, so the workers start at once
     instead of after the last library is read. Such a library is admitted
     exactly when it is not named with -norec, which is known then; with
     -check or -admit, which library is admitted depends on the closures of
     libraries not read yet, so the intern ends first, as in stock.

     What stock does is kept: it reads every library before it checks
     any, so it prints every line of the intern, then the ordered list,
     then the walk, and it fails on a library it cannot read before any
     check fails. Here, what the walk prints is held until the ordered
     list is printed; a check that fails stops the walk, but the intern
     goes on to the end, and if the intern fails, its error is raised
     and nothing the walk printed is shown. A library is checked only
     after [intern_from_file] has read it whole, its names included, so a
     library the intern refuses is never checked, and a refusal of a
     library read later still wins over every check. A library whose
     opaque proofs point into a table not read yet, which nothing but the
     end of the intern guarantees, is checked after it, with every library
     after it, in the same order. The tables are read by the worker of
     [validate_tables], forked when the intern ends; until then no
     per-library table task is queued ([CheckWorkers.expect_validator]),
     so the queue holds the same checks as in stock's order. *)
  (* Only when a worker's output can be kept in files: a worker without
     them prints at once, which would put its lines among the intern's. And
     not with -d checker-workers, whose lines the main process prints when
     it starts each worker, the validator before any library's check. *)
  let streaming =
    CheckWorkers.parallel () && CList.is_empty ml && CList.is_empty al
    && not (CheckWorkers.debugging ())
    && CheckWorkers.capture_available ()
  in
  let norec_set = List.fold_left (fun s (dir, _) -> LibrarySet.add dir s) LibrarySet.empty nrl in
  let walked = ref (senv, Cmap.empty) in
  let walk_error = ref None in
  (* The libraries left to check once the intern has ended, newest first:
     every library from the first one whose opaque proofs point into a
     table not read yet, which only the end of the intern makes certain to
     be there, as it is in stock. *)
  let pending = ref [] in
  let check_early ((dir, m) as lib) =
    if Option.has_some !walk_error then ()
    else if not (CList.is_empty !pending) then pending := lib :: !pending
    else begin
      let admitted = not (LibrarySet.mem dir norec_set) in
      (* Under -o, [check_one_lib] reads the sealed opaque bodies of an
         admitted library too ([Mod_checking.collect_module_opaques]). *)
      if (not admitted || output_context) && not (opaque_sources_ready m) then pending := [lib]
      else begin
        let admit = if admitted then LibrarySet.singleton dir else LibrarySet.empty in
        CheckWorkers.hold_on ();
        match check_one_lib ~output_context admit !walked lib with
        | senv -> CheckWorkers.hold_off (); walked := senv
        | exception e ->
          let e = Exninfo.capture e in
          CheckWorkers.hold_off ();
          match fst e with
          | Sys.Break -> CheckWorkers.release_held (); Exninfo.iraise e
          | _ -> walk_error := Some e
      end
    end
  in
  let on_done = if streaming then check_early else ignore in
  if streaming then begin
    CheckWorkers.start_holding ();
    CheckWorkers.expect_validator ()
  end;
  intern_context := Some !libraries_table;
  let needed, nochk =
    Fun.protect ~finally:(fun () -> intern_context := None) @@ fun () ->
    try
      let acc =
        List.fold_right (intern_library ~challenge:false ~intern_mode:Rec ~validated ~on_done)
          ml ([], LibrarySet.empty)
      in
      let acc =
        List.fold_right (intern_library ~challenge:false ~intern_mode:Root ~validated ~on_done)
          nrl acc
      in
      (* Intern the admit list too, in Dep mode so it is loaded but not validated
         ([validated] already excludes [al]). Without this an admitted library that
         is a dependency of no checked or norec library is never interned, so it is
         absent from [depgraph] and the [fold_deps_list ... al] below raises the
         anomaly "missing dep when computing closure". This matches -admit's
         documented "load module and dependencies without checking", and it is the
         shape a -statement-report run produces: the model library is admitted but
         referenced by constant name, not Require'd by the checked statement library.
         A run with -admit never streams, so no library is checked early here. *)
      let needed, _ =
        List.fold_right (intern_library ~challenge:false ~intern_mode:Dep ~validated ~on_done)
          al acc
      in
      let needed = List.rev needed in
      (* first compute the closure of norec, remove closure of check,
         add closure of admit, and finally remove norec and check *)
      let nochk = fold_deps_list LibrarySet.add nrl LibrarySet.empty in
      let nochk = fold_deps_list LibrarySet.remove ml nochk in
      let nochk = fold_deps_list LibrarySet.add al nochk in
      (* explicitly required modules cannot be skipped... *)
      let nochk =
        List.fold_right LibrarySet.remove (List.map fst (nrl@ml)) nochk in
      if streaming then
        List.iter (fun (dir, _) ->
            if LibrarySet.mem dir nochk = LibrarySet.mem dir norec_set then
              CErrors.anomaly
                (str "Library " ++ pr_vo_dirpath dir ++
                 str " was admitted differently while the intern ran."))
          needed;
      needed, nochk
    with e when streaming ->
      let e = Exninfo.capture e in
      CheckWorkers.drop_held ();
      CheckWorkers.drop_held_output ();
      Exninfo.iraise e
  in
  (* Every library is read by now, so [nochk] is final, whether the walk
     streamed, and has imported some of them already, or not: the libraries
     of [needed] in it are those this run imports without a check. *)
  unchecked_libraries :=
    List.filter_map (fun (dir, _) -> if LibrarySet.mem dir nochk then Some dir else None) needed;
  Flags.if_verbose Feedback.msg_notice (fnl()++hv 2 (str "Ordered list:" ++ fnl() ++
    prlist
    (fun (dir,_) -> pr_dirpath dir ++ fnl()) needed));
  (* Every library is interned by now, so every table stock would have
     parsed is recorded: read them all, in stock's order, so that a
     malformed one stops the run near where it stops stock. The reader keeps
     no table, so the worker holds at most one table beyond the heap it was
     forked with. *)
  let validate_tables () = CheckWorkers.validate_tables
      (List.rev_map (fun (dp, src) -> dp, (fun () -> ignore (read_opaque_table dp src)))
         !hashed_tables) in
  let senv =
    if streaming then begin
      CheckWorkers.release_held ();
      Option.iter Exninfo.iraise !walk_error;
      validate_tables ();
      List.fold_left (check_one_lib ~output_context nochk) !walked (List.rev !pending)
    end else begin
      validate_tables ();
      List.fold_left (check_one_lib ~output_context nochk) (senv, Cmap.empty) needed
    end
  in
  CheckWorkers.finish ();
  Flags.if_verbose Feedback.msg_notice (str"Modules were successfully checked");
  senv

let recheck_library ?(output_context=false) senv ~norec ~admit ~check =
  try recheck_library_in_order ~output_context senv ~norec ~admit ~check
  with e ->
    let e = Exninfo.capture e in
    CheckWorkers.abort ();
    CheckWorkers.validator_progress ();
    let () = match fst e with
      | Sys.Break -> ()
      | _ ->
        try raise_first_table_error ()
        with e' ->
          let e' = Exninfo.capture e' in
          CheckWorkers.drop_held_output ();
          Exninfo.iraise e'
    in
    CheckWorkers.print_held_output ();
    Exninfo.iraise e

(************************************************************************)
(*s The challenge side of [rocqchk -compare].

    The challenge libraries carry the same names as the answer's, so they
    cannot share this module's per-library tables: [libraries_table] would
    make [intern_library] skip an answer library because a challenge library
    of that name is already there, and the opaque tables, keyed by library
    name as well, would let a challenge proof body stand in for an answer
    one. So the challenge is loaded between [swap_tables] calls: the answer's
    tables are set aside, the challenge is loaded with tables of its own, and
    the answer's are put back. The challenge environment is a value and
    survives the swap; its opaque bodies are not read, because the comparison
    never looks into an opaque body. *)

type tables = {
  tb_libraries : library_t LibraryMap.t;
  tb_opaque_sources : opaque_source LibraryMap.t;
  tb_opaque_cache : seg_proofs LibraryMap.t;
  tb_depgraph : (compilation_unit_name * Safe_typing.vodigest) array LibraryMap.t;
  tb_library_files : MarshalScan.context LibraryMap.t;
  tb_hashed : (DirPath.t * opaque_source) list;
  tb_load_paths : CUnix.physical_path list * logical_path list;
}

(* Empty library tables, with the load path as it is when this is called.
   [Check_compare.load_challenge] installs them for the challenge load, binds
   the challenge directory in that load path, and decides which file each
   library the challenge side reads may come from. *)
let fresh_tables () = {
  tb_libraries = LibraryMap.empty;
  tb_opaque_sources = LibraryMap.empty;
  tb_opaque_cache = LibraryMap.empty;
  tb_depgraph = LibraryMap.empty;
  tb_library_files = LibraryMap.empty;
  tb_hashed = [];
  tb_load_paths = !load_paths;
}

let swap_tables t =
  let old = {
    tb_libraries = !libraries_table;
    tb_opaque_sources = !opaque_sources;
    tb_opaque_cache = !opaque_cache;
    tb_depgraph = !depgraph;
    tb_library_files = !library_files;
    tb_hashed = !hashed_tables;
    tb_load_paths = !load_paths;
  } in
  libraries_table := t.tb_libraries;
  opaque_sources := t.tb_opaque_sources;
  opaque_cache := t.tb_opaque_cache;
  depgraph := t.tb_depgraph;
  library_files := t.tb_library_files;
  hashed_tables := t.tb_hashed;
  load_paths := t.tb_load_paths;
  old

type challenge_library = library_t

(* The libraries the challenge files name, then the given shared libraries,
   each with its dependencies, in dependency order, with the dependency
   digests each of them records. Both lists are interned into the same
   tables, so a library both reach is read once. Nothing is imported yet:
   the caller checks those digests against the answer's, and the files the
   loader read, before any of it reaches an environment. Which libraries are
   shared, and which file each library may come from, is
   [Check_compare.load_challenge]'s to decide.

   The two results are the files' closure, which is what the comparison
   walks, and every library to import, the files' closure first. *)
let intern_challenge files shared =
  let intern =
    intern_library ~challenge:true ~intern_mode:Dep ~validated:LibrarySet.empty ~on_done:ignore
  in
  let locs = List.map (fun f -> try_locate_qualified_library (PhysicalFile f)) files in
  let (needed, _) as acc = List.fold_right intern locs ([], LibrarySet.empty) in
  let all, _ = List.fold_right intern (List.map try_locate_absolute_library shared) acc in
  List.rev needed, List.rev all

let challenge_deps needed =
  List.map (fun (dir, m) -> dir, m.library_deps) needed

(* Import the interned libraries without a check. Setup checked the challenge
   files, and [Check_compare.load_challenge] has checked, before this, which
   file each library was read from. *)
let import_challenge senv needed =
  List.fold_left
    (fun senv (_, m) ->
       Safe_checking.unsafe_import senv m.library_compiled m.library_digest)
    senv needed

let library_name lib = fst (try_locate_qualified_library lib)

let library_univs dir = snd (Safe_typing.univs_of_library (find_library dir).library_compiled)

(* The dependency digests every library interned so far records. *)
let interned_deps () = LibraryMap.bindings !depgraph

(* The file each loaded library was read from, as the loader recorded it. *)
let interned_files () =
  List.map (fun (dir, m) -> dir, m.library_filename) (LibraryMap.bindings !libraries_table)

let challenge_files needed = List.map (fun (dir, m) -> dir, m.library_filename) needed
