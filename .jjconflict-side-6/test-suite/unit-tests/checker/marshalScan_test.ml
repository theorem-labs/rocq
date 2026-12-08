(* Unit tests UT1-UT10 for MarshalScan, the checker's scan of the marshalled
   value of a .vo segment, for the forward blocks that Analyze.instantiate
   builds, and for Analyze's entry points with their stock signatures and
   its functor over a byte input.

   Every expectation comes from MarshalScan's documented contract or from
   OCaml itself (Marshal.to_string, Marshal.from_channel,
   Marshal.from_bytes, Obj.reachable_words), never from the scanner's
   internals, but for the exact texts of its refusal reasons (the t_*
   helpers below), which the loader prints, and UT7's checks of the texts
   of the scanner's own Invalid_argument for a broken window
   ("MarshalScan: Input.refill" and "MarshalScan: Input.window"). The
   streams are OCaml 4.14's 64-bit format (runtime/caml/intext.h,
   runtime/intern.c): a small
   header of 20 bytes (magic 0x8495A6BE, data_len, num_objects, size_32,
   size_64) or a big one of 32 bytes (magic 0x8495A6BF, 0, data_len,
   num_objects, size_64), every field big-endian, then the items. In a
   refusal's text, "an item at byte <b>" counts <b> from the header's first
   byte, so the first item of a small header is at byte 20.

   Each UT is one test; it runs all its checks and fails with the list of
   those that failed. UT8 runs in a child process of this binary (the
   argument [ut8_flag]), so that a crash fails UT8 alone. *)

open OUnit
open Utest
open Coq_checklib

module S = MarshalScan

let sprintf = Printf.sprintf

(* Checks *)

exception Check_failed of string

let failf fmt = Printf.ksprintf (fun m -> raise (Check_failed m)) fmt

let eq_int what expected got =
  if expected <> got then failf "%s: expected %d, got %d" what expected got

let eq_str what expected got =
  if not (String.equal expected got) then failf "%s: expected %S, got %S" what expected got

(* For long strings: the lengths and the first byte where they differ. *)
let same_bytes what expected got =
  if not (String.equal expected got) then begin
    let n = min (String.length expected) (String.length got) in
    let i = ref 0 in
    while !i < n && expected.[!i] = got.[!i] do incr i done;
    failf "%s: %d bytes expected, %d got, first difference at byte %d"
      what (String.length expected) (String.length got) !i
  end

type ut = { mutable ran : int; mutable failed : string list }

let check ut name f =
  ut.ran <- ut.ran + 1;
  match f () with
  | () -> ()
  | exception Check_failed m -> ut.failed <- (name ^ ": " ^ m) :: ut.failed
  | exception e -> ut.failed <- (name ^ ": unexpected exception " ^ Printexc.to_string e) :: ut.failed

let shown = 40

let ut_test name body =
  mk_test name (TestCase (fun () ->
      let ut = { ran = 0; failed = [] } in
      body ut;
      match List.rev ut.failed with
      | [] -> ()
      | l ->
        let n = List.length l in
        assert_failure (sprintf "%d of %d checks failed:\n%s%s" n ut.ran
                          (String.concat "\n" (List.filteri (fun i _ -> i < shown) l))
                          (if n > shown then sprintf "\n... and %d more" (n - shown) else ""))))

(* Bytes *)

let byte n = String.make 1 (Char.chr n)

(* [n] as [k] big-endian bytes, for 0 <= n < 2^62. *)
let be k n = String.init k (fun i -> Char.chr ((n lsr (8 * (k - 1 - i))) land 0xFF))

let double ~big f =
  let b = Bytes.create 8 in
  (if big then Bytes.set_int64_be else Bytes.set_int64_le) b 0 (Int64.bits_of_float f);
  Bytes.to_string b

(* Extern writes doubles and float arrays in the machine's own byte order
   only (runtime/extern.c, CODE_DOUBLE_NATIVE ...). *)
let le = not Sys.big_endian
let code_double_native = if le then 0x0C else 0x0B
let code_double_other = if le then 0x0B else 0x0C
let code_floats8_native = if le then 0x0E else 0x0D
let code_floats8_other = if le then 0x0D else 0x0E
let code_floats32_native = if le then 0x07 else 0x0F
let code_floats32_other = if le then 0x0F else 0x07

(* The float array codes, the bytes of their length, and whether they are big-endian. *)
let float_array_codes =
  [ 0x0D, 1, true; 0x0E, 1, false; 0x0F, 4, true; 0x07, 4, false; 0x16, 8, true; 0x17, 8, false ]

(* The double that Marshal.from_channel builds from a float array item of
   code [code] holding the 8 bytes of [f] in big-endian order if [big], else
   little-endian. OCaml 4.14.2's readfloats (runtime/intern.c:198-220)
   keeps the bytes only for the machine's own CODE_DOUBLE_ARRAY8 and
   CODE_DOUBLE_ARRAY32 codes and reverses each double of every other code:
   on a little-endian machine CODE_DOUBLE_ARRAY64_LITTLE (0x17) is reversed
   too, so its doubles come out byte-reversed. *)
let runtime_float code ~big f =
  let kept = code = code_floats8_native || code = code_floats32_native in
  if kept = (big = Sys.big_endian) then f
  else begin
    let b = Bytes.create 8 in
    Bytes.set_int64_le b 0 (Int64.bits_of_float f);
    Int64.float_of_bits (Bytes.get_int64_be b 0)
  end

(* [runtime_float] of each double of [floats]. *)
let runtime_floats code ~big floats = Array.map (runtime_float code ~big) floats

let small_magic = "\x84\x95\xA6\xBE"
let big_magic = "\x84\x95\xA6\xBF"

(* A header and [data]: data_len is the length of [data] unless given.
   size_32 (bytes 12-15 of the small header), which a 64-bit reader does
   not read, is [words] unless given. *)
let mk ?(big = false) ?data_len ~nobj ~words ?(size32 = words) data =
  let data_len = match data_len with Some d -> d | None -> String.length data in
  (if big then big_magic ^ be 4 0 ^ be 8 data_len ^ be 8 nobj ^ be 8 words
   else small_magic ^ be 4 data_len ^ be 4 nobj ^ be 4 size32 ^ be 4 words)
  ^ data

type header = { hlen : int; data_len : int; nobj : int; whsize : int }

let uint s p k =
  let r = ref 0 in
  for i = p to p + k - 1 do r := (!r lsl 8) lor Char.code s.[i] done;
  !r

let header s =
  let magic = if String.length s >= 4 then String.sub s 0 4 else "" in
  if String.equal magic small_magic && String.length s >= 20 then
    { hlen = 20; data_len = uint s 4 4; nobj = uint s 8 4; whsize = uint s 16 4 }
  else if String.equal magic big_magic && String.length s >= 32 then
    { hlen = 32; data_len = uint s 8 8; nobj = uint s 16 8; whsize = uint s 24 8 }
  else failf "no marshal header"

(* CODE_BLOCK32 of a tag and a size. *)
let blk32 tag size = "\x08" ^ be 4 ((size lsl 10) lor tag)

let fwd = blk32 250 1

(* [f code at] for each item of [s] from [pos] to [stop], [at] its code's
   byte: a run of whole items as extern writes them (no custom block, no
   code pointer), read without the scanner. A run cut inside an item ends
   there. *)
let iter_items s ~pos ~stop f =
  let p = ref pos in
  let u k = if !p + k > stop then (p := stop; 0) else (let v = uint s !p k in p := !p + k; v) in
  let skip k = p := !p + k in
  while !p < stop do
    let at = !p in
    let c = u 1 in
    f c at;
    if c >= 0x40 then ()
    else if c >= 0x20 then skip (c land 0x1F)
    else match c with
      | 0x00 | 0x04 -> skip 1
      | 0x01 | 0x05 -> skip 2
      | 0x02 | 0x06 | 0x08 -> skip 4
      | 0x03 | 0x13 | 0x14 | 0x0B | 0x0C -> skip 8
      | 0x09 -> let n = u 1 in skip n
      | 0x0A -> let n = u 4 in skip n
      | 0x15 -> let n = u 8 in skip n
      | 0x0D | 0x0E -> let n = u 1 in skip (8 * n)
      | 0x07 | 0x0F -> let n = u 4 in skip (8 * n)
      | 0x16 | 0x17 -> let n = u 8 in skip (8 * n)
      | c -> failf "code 0x%02x in a run of items extern writes" c
  done

(* A run of whole items with bits 8 and 9 of each CODE_BLOCK32 and
   CODE_BLOCK64 header cleared, every other byte as it is. Those bits are
   the header's colour: OCaml 4.14's extern writes them clear
   (Make_header (sz, tag, Caml_white), runtime/extern.c:529 of 4.14.2),
   OCaml 5's set (NOT_MARKABLE, extern.c:604 of 5.2.0), and intern reads
   the tag from bits 0-7 and the size from bit 10 up (Tag_hd, Wosize_hd:
   runtime/intern.c:450-454 of 4.14.2, 574-578 of 5.2.0). What the tests
   compare a real value's bytes through. *)
let colour_free s =
  let b = Bytes.of_string s in
  iter_items s ~pos:0 ~stop:(String.length s) (fun c at ->
      let k = match c with 0x08 -> at + 3 | 0x13 -> at + 7 | _ -> -1 in
      if k >= 0 && k < Bytes.length b then Bytes.set b k (Char.chr (Char.code (Bytes.get b k) land 0xFC)));
  Bytes.to_string b

(* Files *)

let with_temp_file contents f =
  let path = Filename.temp_file "marshalScan_test" ".bin" in
  Fun.protect ~finally:(fun () -> Sys.remove path) (fun () ->
      let oc = open_out_bin path in
      Fun.protect ~finally:(fun () -> close_out oc) (fun () -> output_string oc contents);
      f path)

let with_in path f =
  let ic = open_in_bin path in
  Fun.protect ~finally:(fun () -> close_in_noerr ic) (fun () -> f ic)

let read_file path = with_in path (fun ic -> really_input_string ic (in_channel_length ic))

(* What Marshal.from_channel builds from the value at [pos] of the file,
   and the number of bytes it read. *)
let from_channel_at path pos =
  with_in path (fun ic ->
      seek_in ic pos;
      let v : Obj.t = Marshal.from_channel ic in
      v, pos_in ic - pos)

(* The scanner *)

let context route site =
  { S.file = "t.vo"; library = "T.X"; segment = "opaques"; route; site; cycles = true }

(* The Marshal grammar is the Dep route's, the Analyze grammar the validated one's. *)
let ctx = function
  | S.Marshal -> context S.Dep S.Decode
  | S.Analyze -> context S.Rec S.Decode

let gname = function S.Marshal -> "Marshal" | S.Analyze -> "Analyze"

let both = [S.Marshal; S.Analyze]

(* Words Obj.reachable_words counts for an atom: 1 where static atoms are
   counted (a switch without naked pointers), else 0. *)
let atom_words = Obj.reachable_words (Obj.repr [||])

let accepted ?runtime g s ~pos =
  match S.scan_string ?runtime (ctx g) g s ~pos with
  | r -> r
  | exception S.Load_refused r -> failf "%s grammar refused it: %s" (gname g) r.S.r_reason
  | exception e -> failf "%s grammar raised %s" (gname g) (Printexc.to_string e)

(* The counts of an accepted value, whose bytes are the length the value
   takes. Edges are the tree edges, one to each object but the root, plus
   the shared items; lookups are the shared items. *)
let expect_counts g ~len ~objects ~words ~lookups (c : S.counts) =
  let what field = gname g ^ " grammar, " ^ field in
  eq_int (what "bytes") len c.S.bytes;
  eq_int (what "objects") objects c.S.objects;
  eq_int (what "words") words c.S.words;
  eq_int (what "lookups") lookups c.S.lookups;
  eq_int (what "edges") (max (objects - 1) 0 + lookups) c.S.edges

(* Text of a loader refusal (MarshalScan.refusal_text). *)
let corrupted ctx reason =
  sprintf "Corrupted file \"%s\": library %s, segment %s: %s. Try to rebuild it."
    ctx.S.file ctx.S.library ctx.S.segment reason

(* [f ()] raises the loader refusal [reason] for [ctx]'s file, library and
   segment; [what] names the reader in a failure's text. *)
let expect_refused what ctx reason f =
  match f () with
  | _ -> failf "%s accepted it, expected the refusal %S" what reason
  | exception (S.Load_refused r as e) ->
    let field name = what ^ ", the refusal's " ^ name in
    eq_str (field "reason") reason r.S.r_reason;
    eq_str (field "file") ctx.S.file r.S.r_file;
    eq_str (field "library") ctx.S.library r.S.r_library;
    eq_str (field "segment") ctx.S.segment r.S.r_segment;
    eq_str (field "text") (corrupted ctx reason) (S.refusal_text r);
    if not (S.is_load_refusal e) then failf "%s: is_load_refusal says no" (field "exception")
  | exception e -> failf "%s raised %s, expected the refusal %S" what (Printexc.to_string e) reason

let expect_refusal ?runtime g s ~pos reason =
  let ctx = ctx g in
  expect_refused (gname g ^ " grammar") ctx reason (fun () -> S.scan_string ?runtime ctx g s ~pos)

(* Stock's texts (System.error_corrupted): a UserError "<file>: <text>. Try to rebuild it." *)
let expect_stock ?runtime g s ~pos text =
  let text = sprintf "%s: %s. Try to rebuild it." (ctx g).S.file text in
  match S.scan_string ?runtime (ctx g) g s ~pos with
  | _ -> failf "%s grammar accepted it, expected %S" (gname g) text
  | exception CErrors.UserError msg -> eq_str (gname g ^ " grammar, stock text") text (Pp.string_of_ppcmds msg)
  | exception S.Load_refused r ->
    failf "%s grammar refused it (%S), expected stock's %S" (gname g) r.S.r_reason text
  | exception e -> failf "%s grammar raised %s, expected stock's %S" (gname g) (Printexc.to_string e) text

(* The validated path's stock framing errors: a non-critical exception
   other than Load_refused, which CheckLibrary.marshal_in_at turns into
   Corrupted file "<f>" (header checks 1-3 and 6). *)
let expect_noncritical ?runtime g s ~pos =
  match S.scan_string ?runtime (ctx g) g s ~pos with
  | _ -> failf "%s grammar accepted it, expected a non-critical exception" (gname g)
  | exception S.Load_refused r ->
    failf "%s grammar refused it (%S), expected stock's non-critical exception" (gname g) r.S.r_reason
  | exception e when CErrors.noncritical e -> ()
  | exception e -> failf "%s grammar raised the critical %s" (gname g) (Printexc.to_string e)

type expect =
| Accept of { len : int option; objects : int; words : int; lookups : int }
  (* [len]: the bytes the value takes from [pos]; all of them by default *)
| Refuse of string
| Stock of string
| Noncritical

let acc ?len ?(lookups = 0) objects words = Accept { len; objects; words; lookups }

(* [runtime]: the runtime whose rules the scan applies; the running one
   when [None]. *)
type row = { name : string; g : S.grammar; input : string; pos : int; expect : expect;
             runtime : S.runtime option }

let row ?(pos = 0) ?runtime name g input expect = { name; g; input; pos; expect; runtime }
let rows2 ?pos ?runtime name input em ea =
  [ row ?pos ?runtime name S.Marshal input em; row ?pos ?runtime name S.Analyze input ea ]
let rows ?pos ?runtime name input e = rows2 ?pos ?runtime name input e e

let run_expect r =
  let runtime = r.runtime in
  match r.expect with
  | Accept { len; objects; words; lookups } ->
    let len = match len with Some l -> l | None -> String.length r.input - r.pos in
    expect_counts r.g ~len ~objects ~words ~lookups (accepted ?runtime r.g r.input ~pos:r.pos)
  | Refuse reason -> expect_refusal ?runtime r.g r.input ~pos:r.pos reason
  | Stock text -> expect_stock ?runtime r.g r.input ~pos:r.pos text
  | Noncritical -> expect_noncritical ?runtime r.g r.input ~pos:r.pos

let run_rows ut ut_id l =
  List.iter (fun r -> check ut (sprintf "%s %s, %s grammar" ut_id r.name (gname r.g)) (fun () -> run_expect r)) l

(* Refusal reason texts for item and header checks *)

let t_fields b n r = sprintf "an item at byte %d declares %d fields, more than the %d bytes left can hold" b n r
let t_bytes b n r = sprintf "an item at byte %d declares %d bytes, more than the %d bytes left" b n r
let t_past d = sprintf "its marshal data runs past the %d bytes its header declares" d
(* [t]: the index named, in decimal *)
let t_ref_s t b count = sprintf "object %s named at byte %d is not one of the %d objects before it" t b count
let t_ref t b count = t_ref_s (string_of_int t) b count
let t_cycle b t = sprintf "its value holds a cycle: the item at byte %d refers back to object %d, which contains it" b t
let t_tag b t n = sprintf "an item at byte %d is a block with tag %d and size %d, which no library holds" b t n
let t_forward b =
  sprintf "an item at byte %d is a forward block whose field is not a double or a forward block, which no library holds" b
let t_floats0 b = sprintf "an item at byte %d is a float array of length 0, which no library holds" b
let t_codeptr b = sprintf "an item at byte %d is a code pointer, which no library holds" b
let t_infix b = sprintf "an item at byte %d is an infix pointer, which no library holds" b
let t_custom b id = sprintf "an item at byte %d is a custom block %s, which no library holds" b id
let t_code b c = sprintf "an item at byte %d has the marshal code 0x%02x, which a checked library cannot hold" b c
let t_datalen d r = sprintf "its marshal header declares %d data bytes, more than the %d bytes left in the file" d r
let t_nobj_data n d = sprintf "its marshal header declares %d objects, more than its %d data bytes can hold" n d
let t_nobj_after n r =
  sprintf "its marshal header declares %d objects, more than the %d bytes after the header can hold" n r
let t_objects n c = sprintf "its marshal header declares %d objects and its data holds %d" n c
let t_words n w = sprintf "its marshal header declares %d heap words and its data needs %d" n w
let t_ends d c = sprintf "its marshal header declares %d data bytes and its value ends after %d" d c

(* Values built at run time, so that no constant is shared by the compiler. *)
let opaque = Sys.opaque_identity

(* UT1: each marshal code that a library can hold. *)

type case = {
  cname : string;
  bytes : string;                 (* the header and the data *)
  codes : (int * string) list;    (* bytes the data holds at an offset (from its end if negative) *)
  analyze : bool;                 (* the Analyze grammar admits every item *)
  lookups : int;                  (* shared items *)
  atoms : int;                    (* distinct atom tags *)
  value : string;                 (* Marshal.to_string of the value the bytes decode to *)
}

(* A value's own marshalled bytes. *)
let real ?(analyze = true) ?(lookups = 0) ?(atoms = 0) cname codes v =
  let s = Marshal.to_string v [] in
  { cname; bytes = s; codes; analyze; lookups; atoms; value = s }

(* A hand-built encoding that extern never writes, and the value it decodes to. *)
let fixture ?(analyze = true) ?(lookups = 0) ?(big = false) cname ~nobj ~words data codes v =
  { cname; bytes = mk ~big ~nobj ~words data; codes; analyze; lookups; atoms = 0;
    value = Marshal.to_string v [] }

let ut1_cases () =
  let t () = String.make (opaque 1) 't' in
  let pair_of_shared () = let r = Array.make 1 (opaque 1) in (r, r) in
  [ real "small int" [0, "\x45"] (opaque 5);
    real "CODE_INT8" [0, "\x00\x64"] (opaque 100);
    real "CODE_INT8, negative" [0, "\x00\xFF"] (opaque (-1));
    real "CODE_INT16" [0, "\x01\x03\xE8"] (opaque 1000);
    real "CODE_INT32" [0, "\x02\x00\x01\x86\xA0"] (opaque 100_000);
    real "CODE_INT64" [0, "\x03" ^ be 8 (1 lsl 40)] (opaque (1 lsl 40));
    real "small block" [0, "\xA0\x41\x42"] (opaque 1, opaque 2);
    real ~atoms:1 "small block of size 0 (an atom)" [0, "\x80"] (opaque [||] : int array);
    real "CODE_BLOCK32, size 8" [0, blk32 0 8] (Array.make (opaque 8) 0);
    real "CODE_BLOCK32, tag 16" [0, blk32 16 1 ^ "\x47"]
      (let b = Obj.new_block (opaque 16) 1 in Obj.set_field b 0 (Obj.repr 7); b);
    fixture "CODE_BLOCK64" ~nobj:1 ~words:3 ("\x13" ^ be 8 (2 lsl 10) ^ "\x41\x42") [0, "\x13"] (1, 2);
    real "small string" [0, "\x23ttt"] (String.make (opaque 3) 't');
    real "small string of length 0" [0, "\x20"] (String.make (opaque 0) 't');
    real "CODE_STRING8" [0, "\x09\x28"] (String.make (opaque 40) 'b');
    real "CODE_STRING32" [0, "\x0A\x00\x00\x01\x2C"] (String.make (opaque 300) 'c');
    fixture ~analyze:false "CODE_STRING64" ~nobj:1 ~words:2 ("\x15" ^ be 8 3 ^ "abc") [0, "\x15"] "abc";
    real "double, in the machine's order" [0, byte code_double_native] (float_of_int (opaque 3) +. 0.5);
    fixture "double, in the other order" ~nobj:1 ~words:2 (byte code_double_other ^ double ~big:le 3.5)
      [0, byte code_double_other] 3.5;
    real ~analyze:false "float array of length 1" [0, byte code_floats8_native ^ "\x01"]
      (Array.make (opaque 1) 1.5);
    real ~analyze:false "float array of length 3" [0, byte code_floats8_native ^ "\x03"]
      (Array.init (opaque 3) (fun i -> float_of_int i +. 0.5));
    real ~analyze:false "float array of length 256" [0, byte code_floats32_native ^ be 4 256]
      (Array.make (opaque 256) 0.5);
    fixture ~analyze:false "CODE_DOUBLE_ARRAY8, the other order" ~nobj:1 ~words:3
      (byte code_floats8_other ^ "\x02" ^ double ~big:le 1.5 ^ double ~big:le (-2.25))
      [0, byte code_floats8_other] (runtime_floats code_floats8_other ~big:le [| 1.5; -2.25 |]);
    fixture ~analyze:false "CODE_DOUBLE_ARRAY32, the other order" ~nobj:1 ~words:3
      (byte code_floats32_other ^ be 4 2 ^ double ~big:le 1.5 ^ double ~big:le (-2.25))
      [0, byte code_floats32_other] (runtime_floats code_floats32_other ~big:le [| 1.5; -2.25 |]);
    fixture ~analyze:false "CODE_DOUBLE_ARRAY64_BIG" ~nobj:1 ~words:3
      ("\x16" ^ be 8 2 ^ double ~big:true 1.5 ^ double ~big:true (-2.25)) [0, "\x16"]
      (runtime_floats 0x16 ~big:true [| 1.5; -2.25 |]);
    fixture ~analyze:false "CODE_DOUBLE_ARRAY64_LITTLE" ~nobj:1 ~words:3
      ("\x17" ^ be 8 2 ^ double ~big:false 1.5 ^ double ~big:false (-2.25)) [0, "\x17"]
      (runtime_floats 0x17 ~big:false [| 1.5; -2.25 |]);
    real ~lookups:1 "CODE_SHARED8" [0, "\xA0\x90\x41\x04\x01"] (pair_of_shared ());
    (* (t, 300 strings, t): t is object 1 of 303, so its offset is 302 *)
    (let t = t () in
     real ~lookups:1 "CODE_SHARED16, 303 objects" [-3, "\x05\x01\x2E"] (t, Array.init (opaque 300) string_of_int, t));
    (* (t, 70,000 strings, t): offset 70,002 *)
    (let t = t () in
     real ~lookups:1 "CODE_SHARED32, 70,003 objects" [-5, "\x06\x00\x01\x11\x72"]
       (t, Array.init (opaque 70_000) string_of_int, t));
    fixture ~analyze:false ~lookups:1 "CODE_SHARED64" ~nobj:2 ~words:5 ("\xA0\x90\x41\x14" ^ be 8 1)
      [3, "\x14" ^ be 8 1] (pair_of_shared ());
    fixture ~big:true "big header" ~nobj:3 ~words:9 "\xA0\x41\xA0\x42\xA0\x43\x40" [0, "\xA0"] [1; 2; 3];
    real "forward block holding a double" [0, fwd; 5, byte code_double_native]
      (Lazy.from_val (float_of_int (opaque 3) +. 0.25));
    real "forward block holding a forward block" [0, fwd ^ fwd; 10, byte code_double_native]
      (Lazy.from_val (Lazy.from_val (float_of_int (opaque 3) +. 0.75)));
  ]

(* Bytes around the value in the file: the value is at [pos = 5], and the
   16 bytes after it stand for the validated path's digest. *)
let prefix = "PFX:\x00"
let trailer = "16 trailing byte"

let ut1 ut =
  List.iter (fun cs -> check ut ("UT1 " ^ cs.cname) (fun () ->
      let h = header cs.bytes in
      let len = String.length cs.bytes in
      eq_int "header and data_len" len (h.hlen + h.data_len);
      List.iter (fun (off, expected) ->
          let off = if off < 0 then h.data_len + off else off in
          eq_str (sprintf "data bytes at %d" off) (colour_free expected)
            (colour_free (String.sub cs.bytes (h.hlen + off) (String.length expected))))
        cs.codes;
      let file = prefix ^ cs.bytes ^ trailer and pos = String.length prefix in
      let v, read = with_temp_file file (fun path -> from_channel_at path pos) in
      eq_int "bytes Marshal.from_channel read" len read;
      let again = Marshal.to_string v [] in
      same_bytes "the value Marshal.from_channel built, marshalled again" cs.value again;
      let built = header again in
      eq_int "objects Marshal.from_channel built" h.nobj built.nobj;
      eq_int "words Marshal.from_channel built" h.whsize built.whsize;
      eq_int "Obj.reachable_words" (h.whsize + atom_words * cs.atoms) (Obj.reachable_words v);
      List.iter (fun g ->
          expect_counts g ~len ~objects:h.nobj ~words:h.whsize ~lookups:cs.lookups (accepted g file ~pos))
        (if cs.analyze then both else [S.Marshal])))
    (ut1_cases ())

(* UT2: each refused item code and disallowed tag, each length bound at its
   limit. The accepted streams also go to UT6. *)

type stream = { sname : string; data : string; objects : int; words : int; slookups : int; s_analyze : bool }

let stream ?(lookups = 0) ?(analyze = true) sname data objects words =
  { sname; data; objects; words; slookups = lookups; s_analyze = analyze }

let ut2_accepted () =
  let last = Obj.last_non_constant_constructor_tag in
  let d = double ~big:false 1.5 in
  [ stream "block whose size equals the bytes left" (blk32 0 10 ^ String.make 10 '\x41') 1 11;
    (* bits 8 and 9 of the header set, as OCaml 5's extern writes them: the same tag and size *)
    stream "CODE_BLOCK32 whose header has bits 8 and 9 set"
      ("\x08" ^ be 4 ((10 lsl 10) lor 0x300) ^ String.make 10 '\x41') 1 11;
    stream "CODE_BLOCK32 of tag 16 whose header has bits 8 and 9 set"
      ("\x08" ^ be 4 ((1 lsl 10) lor 0x300 lor 16) ^ "\x41") 1 2;
    stream "small block whose size equals the bytes left" ("\xF0" ^ String.make 7 '\x41') 1 8;
    stream "CODE_STRING8 whose length equals the bytes left" "\x09\x0A0123456789" 1 3;
    stream ~analyze:false "float array with 8n equal to the bytes left" ("\x0E\x02" ^ d ^ double ~big:false (-2.25)) 1 3;
    stream (sprintf "block of tag %d, Obj.last_non_constant_constructor_tag" last) (blk32 last 1 ^ "\x41") 1 2;
    stream "forward block holding a double" (fwd ^ "\x0C" ^ d) 2 4;
    stream "forward block holding a CODE_DOUBLE_BIG double" (fwd ^ "\x0B" ^ double ~big:true 1.5) 2 4;
    (* (d, forward d): the forward's field names object 1, the double *)
    stream ~lookups:1 "forward block holding a shared double" ("\xA0\x0C" ^ d ^ fwd ^ "\x04\x02") 3 7;
    stream "forward block holding a forward block holding a double" (fwd ^ fwd ^ "\x0C" ^ d) 3 6;
    (* (f, forward f), f a forward block holding a double: the field names object 1 *)
    stream ~lookups:1 "forward block holding a shared forward block" ("\xA0" ^ fwd ^ "\x0C" ^ d ^ fwd ^ "\x04\x03") 4 9 ]
  @ List.map (fun (code, k, big) ->
      stream ~analyze:false (sprintf "float array of length 1, code 0x%02x" code)
        (byte code ^ be k 1 ^ double ~big 1.5) 1 2)
    float_array_codes

let ut2_rows () =
  let last = Obj.last_non_constant_constructor_tag in
  let s = mk in
  (* Bytes in the file after a Marshal value's data, which data_len excludes. *)
  let after = String.make 8 '\x00' in
  List.concat_map (fun st ->
      let input = mk ~nobj:st.objects ~words:st.words st.data in
      let accept = acc ~lookups:st.slookups st.objects st.words in
      rows2 st.sname input accept
        (if st.s_analyze then accept else Refuse (t_code 20 (Char.code st.data.[0]))))
    (ut2_accepted ())
  @ List.concat [
    (* lengths one past the limit; the huge ones show that nothing is allocated from them *)
    rows "block of size + 1" (s ~nobj:1 ~words:12 (blk32 0 11 ^ String.make 10 '\x41')) (Refuse (t_fields 20 11 10));
    rows "small block of size + 1" (s ~nobj:1 ~words:8 ("\xF0" ^ String.make 6 '\x41')) (Refuse (t_fields 20 7 6));
    rows "CODE_BLOCK32 of size 2^22 - 1 with 4 bytes left"
      (s ~nobj:1 ~words:(1 lsl 22) (blk32 0 (1 lsl 22 - 1) ^ "\x41\x42\x43\x44")) (Refuse (t_fields 20 (1 lsl 22 - 1) 4));
    rows "CODE_BLOCK64 of size 2^40 with 4 bytes left"
      (s ~big:true ~nobj:1 ~words:(1 + 1 lsl 40) ("\x13" ^ be 8 ((1 lsl 40) lsl 10) ^ "\x41\x42\x43\x44"))
      (Refuse (t_fields 32 (1 lsl 40) 4));
    rows "CODE_STRING8 of length + 1" (s ~nobj:1 ~words:3 "\x09\x0B0123456789") (Refuse (t_bytes 20 11 10));
    rows "small string of length 5 with 2 bytes left" (s ~nobj:1 ~words:2 "\x25ab") (Refuse (t_bytes 20 5 2));
    rows "CODE_STRING32 of length 2^31 with 4 bytes left"
      (s ~nobj:1 ~words:(1 + (1 lsl 31 + 8) / 8) ("\x0A" ^ be 4 (1 lsl 31) ^ "abcd")) (Refuse (t_bytes 20 (1 lsl 31) 4));
    rows2 "CODE_STRING64 of length 10 with 3 bytes left" (s ~nobj:1 ~words:3 ("\x15" ^ be 8 10 ^ "abc"))
      (Refuse (t_bytes 20 10 3)) (Refuse (t_code 20 0x15));
    rows2 "float array of length n + 1"
      (s ~nobj:1 ~words:4 ("\x0E\x03" ^ double ~big:false 1.5 ^ double ~big:false 2.5))
      (Refuse (t_bytes 20 24 16)) (Refuse (t_code 20 0x0e));
  ]
  @ List.concat_map (fun (code, k, _) ->
      rows2 (sprintf "float array of length 0, code 0x%02x" code) (s ~nobj:1 ~words:1 (byte code ^ be k 0))
        (Refuse (t_floats0 20)) (Refuse (t_code 20 code)))
    float_array_codes
  (* an integer or a double past the data: on Marshal the bytes are in the
     file after data_len; on Analyze the stream ends *)
  @ List.concat_map (fun (name, code, k, objects, words) ->
      let data = byte code ^ String.make (k - 1) '\x00' in
      [ row name S.Marshal (s ~nobj:objects ~words data ^ after) (Refuse (t_past k));
        row name S.Analyze (s ~nobj:objects ~words data) Noncritical ])
    [ "CODE_INT8 past the data", 0x00, 1, 0, 0; "CODE_INT16 past the data", 0x01, 2, 0, 0;
      "CODE_INT32 past the data", 0x02, 4, 0, 0; "CODE_INT64 past the data", 0x03, 8, 0, 0;
      "CODE_DOUBLE_LITTLE past the data", 0x0C, 8, 1, 2 ]
  @ List.concat [
    (* invalid references: the shared item is at byte 21, after one block *)
    rows "CODE_SHARED8 of offset 0" (s ~nobj:1 ~words:2 "\x90\x04\x00") (Refuse (t_ref 1 21 1));
    rows "CODE_SHARED8 of an offset above the count" (s ~nobj:1 ~words:2 "\x90\x04\x05") (Refuse (t_ref (-4) 21 1));
    rows "CODE_SHARED16 of an offset above the count" (s ~nobj:1 ~words:2 "\x90\x05\x00\x02") (Refuse (t_ref (-1) 21 1));
    rows "CODE_SHARED32 of offset 2^31" (s ~nobj:1 ~words:2 ("\x90\x06" ^ be 4 (1 lsl 31)))
      (Refuse (t_ref (1 - 1 lsl 31) 21 1));
    rows2 "CODE_SHARED64 of an offset above the count" (s ~nobj:1 ~words:2 ("\x90\x14" ^ be 8 3))
      (Refuse (t_ref (-2) 21 1)) (Refuse (t_code 21 0x14));
    rows "shared item with no object before it, num_objects 0" (s ~nobj:0 ~words:0 "\x04\x01") (Refuse (t_ref (-1) 20 0));
    (* the largest CODE_SHARED32 offset, and CODE_SHARED64 offsets above
       max_int (2^62 - 1 on 64 bits): the index named is the count less the
       offset as read, unsigned *)
    rows "CODE_SHARED32 of offset 0xFFFFFFFF" (s ~nobj:1 ~words:2 ("\x90\x06" ^ be 4 0xFFFFFFFF))
      (Refuse (t_ref_s "-4294967294" 21 1));
  ]
  @ List.concat_map (fun (name, offset, named) ->
      rows2 ("CODE_SHARED64 of offset " ^ name) (s ~nobj:1 ~words:2 ("\x90\x14" ^ offset))
        (Refuse (t_ref_s named 21 1)) (Refuse (t_code 21 0x14)))
    [ "2^62", "\x40" ^ String.make 7 '\x00', "-4611686018427387903";
      "2^63", "\x80" ^ String.make 7 '\x00', "-9223372036854775807";
      "2^64 - 1", String.make 8 '\xFF', "-18446744073709551614" ]
  (* block tags above the limit; 250 of size 1 is a forward block whose field is an int *)
  @ List.concat_map (fun tag ->
      rows (sprintf "block of tag %d" tag) (s ~nobj:1 ~words:2 (blk32 tag 1 ^ "\x41"))
        (Refuse (if tag = 250 then t_forward 20 else t_tag 20 tag 1)))
    (List.init (255 - last) (fun i -> last + 1 + i))
  @ List.concat [
    rows (sprintf "CODE_BLOCK64 of tag %d" (last + 1))
      (s ~nobj:1 ~words:2 ("\x13" ^ be 8 ((1 lsl 10) lor (last + 1)) ^ "\x41")) (Refuse (t_tag 20 (last + 1) 1));
    rows "Object_tag block of size 2" (s ~nobj:2 ~words:5 (blk32 248 2 ^ "\x22ab\x41")) (Refuse (t_tag 20 248 2));
    rows (sprintf "atom of tag %d" (last + 1)) (s ~nobj:0 ~words:0 (blk32 (last + 1) 0)) (Refuse (t_tag 20 (last + 1) 0));
    rows "forward block holding an int" (s ~nobj:1 ~words:2 (fwd ^ "\x47")) (Refuse (t_forward 20));
    rows "forward block holding a string" (s ~nobj:2 ~words:4 (fwd ^ "\x22ab")) (Refuse (t_forward 20));
    rows "forward block holding a tag-0 block" (s ~nobj:2 ~words:4 (fwd ^ "\x90\x41")) (Refuse (t_forward 20));
    (* ("ab", forward "ab"): the forward block is at byte 24 *)
    rows "forward block holding a shared string" (s ~nobj:3 ~words:7 ("\xA0\x22ab" ^ fwd ^ "\x04\x02"))
      (Refuse (t_forward 24));
    (* the inner forward block, at byte 25, holds the int *)
    rows "forward block holding a forward block holding an int" (s ~nobj:2 ~words:4 (fwd ^ fwd ^ "\x47"))
      (Refuse (t_forward 25));
    rows "forward block of size 0" (s ~nobj:0 ~words:0 (blk32 250 0)) (Refuse (t_tag 20 250 0));
    rows "forward block of size 2" (s ~nobj:1 ~words:3 (blk32 250 2 ^ "\x41\x42")) (Refuse (t_tag 20 250 2));
    rows "code pointer" (s ~nobj:0 ~words:0 ("\x10" ^ be 4 0 ^ String.make 16 '\x00')) (Refuse (t_codeptr 20));
    rows "infix pointer" (s ~nobj:1 ~words:2 ("\x11" ^ be 4 16 ^ "\x90\x41")) (Refuse (t_infix 20));
  ]
  (* custom blocks, as vobytes.py's UITEMS U3 lays them out *)
  @ List.concat_map (fun (name, id, data, words) ->
      rows name (s ~nobj:1 ~words data) (Refuse (t_custom 20 id)))
    [ "CODE_CUSTOM_FIXED _i", "_i", "\x19_i\x00" ^ be 4 5, 3;
      "CODE_CUSTOM_FIXED _j", "_j", "\x19_j\x00" ^ be 8 5, 3;
      "CODE_CUSTOM _j", "_j", "\x12_j\x00" ^ be 8 5, 3;
      "CODE_CUSTOM_FIXED _n", "_n", "\x19_n\x00\x02" ^ be 8 5, 3;
      "CODE_CUSTOM_LEN _bigarr02", "_bigarr02",
      "\x18_bigarr02\x00" ^ be 4 20 ^ be 8 40 ^ be 4 1 ^ be 4 2 ^ "\xFF\xFF" ^ be 8 (1 lsl 40) ^ "\x01\x02\x03\x04", 7;
      "CODE_CUSTOM_LEN _zz", "_zz", "\x18_zz\x00" ^ be 4 8 ^ be 8 8 ^ String.make 8 '\x00', 3 ]
  @ [ (* the identifier's NUL is in the file after data_len (Marshal) or nowhere (Analyze) *)
    row "custom identifier with no NUL in the data" S.Marshal (s ~nobj:1 ~words:3 "\x19_j" ^ after) (Refuse (t_past 3));
    row "custom identifier with no NUL in the data" S.Analyze (s ~nobj:1 ~words:3 "\x19_j") Noncritical ]
  @ List.concat_map (fun code ->
      rows2 (sprintf "code 0x%02x" code) (s ~nobj:0 ~words:0 (byte code))
        (Stock "input_value: ill-formed message") (Refuse (t_code 20 code)))
    [0x1A; 0x1B; 0x1C; 0x1D; 0x1E; 0x1F]

let ut2 ut =
  run_rows ut "UT2" (ut2_rows ());
  check ut "UT2 is_load_refusal of another exception" (fun () ->
      if S.is_load_refusal (Failure "stub") then failf "is_load_refusal (Failure _) says yes")

(* UT3: header and framing checks 1-9, in order. LIST123 is [1; 2; 3]:
   three cons cells, 7 bytes, 3 objects, 9 words. *)

let list123 = "\xA0\x41\xA0\x42\xA0\x43\x40"

(* LIST123 behind a header whose fields are its own unless given. *)
let l123 ?big ?data_len ?(nobj = 3) ?(words = 9) ?size32 () = mk ?big ?data_len ~nobj ~words ?size32 list123

let ut3_rows () =
  let l = l123 in
  let ok = acc 3 9 in
  (* 8 data bytes holding 8 objects (a block of 7 empty strings), and 7 objects *)
  let eight = "\xF0" ^ String.make 7 '\x20' and seven = "\xF0" ^ String.make 6 '\x20' ^ "\x41" in
  let truncated = Stock "input_value: truncated object" and bad = Stock "input_value: bad object" in
  List.concat [
    rows2 "check 1: no byte" "" (Stock "premature end of file") Noncritical;
    rows2 ~pos:3 "check 1: no byte at pos" "abc" (Stock "premature end of file") Noncritical;
    rows2 "check 2: 19 bytes" (String.sub (l ()) 0 19) truncated Noncritical;
    rows2 "check 2: the magic number alone" small_magic truncated Noncritical;
    rows2 "check 2: big magic number and 31 bytes" (String.sub (l ~big:true ()) 0 31) truncated Noncritical;
    rows2 "check 2: big magic number and 20 bytes" (String.sub (l ~big:true ()) 0 20) truncated Noncritical;
    rows2 "checks 2 and 3: a bad magic number in 10 bytes" ("BAD!" ^ String.make 6 '\x00') truncated Noncritical;
    rows2 "check 3: bad magic number" ("BAD!" ^ String.sub (l ()) 4 23) bad Noncritical;
    rows2 "check 3: OCaml 5.1's compressed magic number" ("\x84\x95\xA6\xBD" ^ String.sub (l ()) 4 23) bad Noncritical;
    rows2 "checks 3 and 4: bad magic number, data_len past the file"
      ("BAD!" ^ be 4 0x7FFFFFFF ^ be 4 3 ^ be 4 9 ^ be 4 9 ^ list123) bad Noncritical;
    (* header check 4: data_len against the 7 or 8 bytes left in the file *)
    rows "check 4: data_len one below the bytes left" (l () ^ "\x00") (acc ~len:27 3 9);
    rows "check 4: data_len equal to the bytes left" (l ()) ok;
    rows2 "check 4: data_len one above the bytes left" (l ~data_len:8 ()) (Refuse (t_datalen 8 7)) ok;
    rows2 "check 4: data_len 2^31 - 1" (l ~data_len:0x7FFFFFFF ()) (Refuse (t_datalen 0x7FFFFFFF 7)) ok;
    rows2 "check 4: big header, data_len 2^40" (l ~big:true ~data_len:(1 lsl 40) ()) (Refuse (t_datalen (1 lsl 40) 7)) ok;
    rows2 "checks 4 and 5: data_len and num_objects too large" (l ~data_len:8 ~nobj:100 ())
      (Refuse (t_datalen 8 7)) (Refuse (t_nobj_after 100 7));
    (* header check 5: num_objects against data_len (Marshal) or the bytes after the header (Analyze) *)
    rows "check 5: num_objects one below data_len" (mk ~nobj:7 ~words:20 seven) (acc 7 20);
    rows "check 5: num_objects equal to data_len" (mk ~nobj:8 ~words:22 eight) (acc 8 22);
    rows2 "check 5: num_objects one above data_len" (mk ~nobj:9 ~words:22 eight)
      (Refuse (t_nobj_data 9 8)) (Refuse (t_nobj_after 9 8));
    rows2 "checks 5 and 7: num_objects above data_len, fewer objects in the data" (mk ~nobj:9 ~words:20 seven)
      (Refuse (t_nobj_data 9 8)) (Refuse (t_nobj_after 9 8));
    rows2 "check 5: num_objects above data_len, not above the bytes after the header" (mk ~nobj:9 ~words:22 eight ^ "\x00")
      (Refuse (t_nobj_data 9 8)) (Refuse (t_objects 9 8));
    (* header check 6: (1, 100000), 7 bytes, whose CODE_INT32 at byte 22 needs
       bytes 23-26. With data_len 5 the pair's two fields still fit the
       arity bound and the integer runs past data_len (Marshal; the rest of
       its bytes are in the file) or past the stream (Analyze). *)
    (let pair = "\xA0\x41\x02\x00\x01\x86\xA0" in
     let cut = mk ~data_len:5 ~nobj:1 ~words:3 pair in
     [ row "check 6: an item past data_len" S.Marshal cut (Refuse (t_past 5));
       row "check 6: data_len is not read" S.Analyze cut (acc 1 3);
       row "check 6: an item past the stream" S.Analyze (String.sub cut 0 25) Noncritical ]);
    (* header check 7 on both grammars *)
    rows "check 7: num_objects one below the objects" (l ~nobj:2 ()) (Refuse (t_objects 2 3));
    rows "check 7: num_objects equal to the objects" (l ()) ok;
    rows "check 7: num_objects one above the objects" (l ~nobj:4 ()) (Refuse (t_objects 4 3));
    rows "check 7: big header, num_objects one above the objects" (l ~big:true ~nobj:4 ()) (Refuse (t_objects 4 3));
    (* header check 8: the Analyze grammar does not read the word size *)
    rows2 "check 8: size_64 one below the words" (l ~words:8 ()) (Refuse (t_words 8 9)) ok;
    rows "check 8: size_64 equal to the words" (l ()) ok;
    rows2 "check 8: size_64 one above the words" (l ~words:10 ()) (Refuse (t_words 10 9)) ok;
    rows2 "checks 7 and 8 passed at one item" (l ~nobj:2 ~words:8 ()) (Refuse (t_objects 2 3)) (Refuse (t_objects 2 3));
    (* header check 9, Marshal only: the Analyze grammar ignores data_len *)
    rows2 "check 9: the value ends before data_len" (l ~data_len:8 () ^ "\x00") (Refuse (t_ends 8 7)) (acc ~len:27 3 9);
    rows "checks 7, 8 and 9 at the end of the value" (l ~data_len:8 ~nobj:4 ~words:10 () ^ "\x00") (Refuse (t_objects 4 3));
    rows2 "checks 8 and 9 at the end of the value" (l ~data_len:8 ~words:10 () ^ "\x00")
      (Refuse (t_words 10 9)) (acc ~len:27 3 9);
  ]

(* UT4: three-colour cycle detection. *)

let ut4_rows () =
  let s = mk in
  List.concat [
    rows "self-cycle" (s ~nobj:1 ~words:2 "\x90\x04\x01") (Refuse (t_cycle 21 0));
    rows "two-cycle" (s ~nobj:2 ~words:4 "\x90\x90\x04\x02") (Refuse (t_cycle 22 0));
    (* (A, 1), A = [B], B = [A]: B's field names object 1 *)
    rows "two-cycle below the root" (s ~nobj:3 ~words:7 "\xA0\x90\x90\x04\x02\x41") (Refuse (t_cycle 23 1));
    (* a block of 300 empty strings, then its last field names it: offset 301 *)
    rows "cycle through CODE_SHARED16"
      (s ~nobj:301 ~words:(302 + 600) (blk32 0 301 ^ String.make 300 '\x20' ^ "\x05" ^ be 2 301))
      (Refuse (t_cycle 325 0));
    rows "cycle through CODE_SHARED32"
      (s ~nobj:70_001 ~words:(70_002 + 140_000) (blk32 0 70_001 ^ String.make 70_000 '\x20' ^ "\x06" ^ be 4 70_001))
      (Refuse (t_cycle 70_025 0));
    rows2 "cycle through CODE_SHARED64" (s ~nobj:1 ~words:2 ("\x90\x14" ^ be 8 1))
      (Refuse (t_cycle 21 0)) (Refuse (t_code 21 0x14));
  ]

let ut4 ut =
  run_rows ut "UT4" (ut4_rows ());
  (* Accepted sharing, from the real writer. [data]: the data the value must have. *)
  List.iter (fun (name, v, data, lookups) ->
      let bytes = Marshal.to_string v [] in
      check ut ("UT4 " ^ name ^ ", the stream") (fun () ->
          let h = header bytes in
          same_bytes "data" (colour_free data) (colour_free (String.sub bytes h.hlen h.data_len)));
      List.iter (fun g -> check ut (sprintf "UT4 %s, %s grammar" name (gname g)) (fun () ->
          let h = header bytes in
          expect_counts g ~len:(String.length bytes) ~objects:h.nobj ~words:h.whsize ~lookups
            (accepted g bytes ~pos:0)))
        both)
    [ (* a block of 1,001 fields that all hold one string: 1,000 shared items *)
      "N = 1,000 items share one object", Obj.repr (Array.make (opaque 1001) (String.make 1 's')),
      blk32 0 1001 ^ "\x21s" ^ String.concat "" (List.init 1000 (fun _ -> "\x04\x01")), 1000;
      (* (a, a, c), a = (c, c): a's second field names c, finished while a
         is open; the root's second and third fields name a and c *)
      "sharing of finished children",
      (let c = Array.make 1 (opaque 7) in let a = (c, c) in Obj.repr (a, a, c)),
      "\xB0\xA0\x90\x47\x04\x01\x04\x02\x04\x01", 3 ]

(* UT5: a chain 1,000,000 deep, under the test's own stack. *)

let ut5 ut =
  let depth = 1_000_000 in
  let left = ref (Obj.repr 0) in
  for _ = 1 to depth do left := Obj.repr (!left, 0) done;
  let chains =
    [ (* (((0, 0), 0) ..., 0): each pair's first field is the next pair *)
      "pairs nested in their first field", Marshal.to_string !left [],
      String.make depth '\xA0' ^ String.make (depth + 1) '\x40';
      (* a list: each cons cell's last field is the next one *)
      "a list", Marshal.to_string (List.init depth (fun _ -> 0)) [],
      String.concat "" (List.init depth (fun _ -> "\xA0\x40")) ^ "\x40" ] in
  List.iter (fun (name, bytes, data) ->
      check ut ("UT5 " ^ name ^ ", the stream") (fun () ->
          let h = header bytes in
          same_bytes "data" data (String.sub bytes h.hlen h.data_len);
          eq_int "objects" depth h.nobj;
          eq_int "words" (3 * depth) h.whsize);
      List.iter (fun g -> check ut (sprintf "UT5 %s, %s grammar" name (gname g)) (fun () ->
          expect_counts g ~len:(String.length bytes) ~objects:depth ~words:(3 * depth) ~lookups:0
            (accepted g bytes ~pos:0)))
        both)
    chains

(* UT6: differential oracle on Dep snapshots, on every value that UT1 and
   UT2 accept on the Marshal grammar, and on values holding atoms. *)

type twice = { first : int array; second : int array }

let ut6 ut =
  let inputs =
    List.map (fun cs -> cs.cname, cs.bytes, cs.atoms, cs.lookups) (ut1_cases ())
    @ List.map (fun st -> st.sname, mk ~nobj:st.objects ~words:st.words st.data, 0, st.slookups) (ut2_accepted ())
    @ [ "[| [||]; \"a\" |]", Marshal.to_string [| Obj.repr [||]; Obj.repr (String.make (opaque 1) 'a') |] [], 1, 0;
        "a record holding [||] twice", Marshal.to_string { first = [||]; second = opaque [||] } [], 1, 0;
        "a pair of the atoms of tags 0 and 1", Marshal.to_string (Obj.repr [||], Obj.new_block (opaque 1) 0) [], 2, 0 ] in
  let ctx = ctx S.Marshal in
  List.iter (fun (name, bytes, atoms, lookups) -> check ut ("UT6 " ^ name) (fun () ->
      let h = header bytes in
      let file = prefix ^ bytes ^ trailer and pos = String.length prefix in
      with_temp_file file (fun path ->
          with_in path (fun ic ->
              S.read_snapshot ctx ic ~pos:(Int64.of_int pos) ~size:(Int64.of_int (String.length file))
                (fun snap ~len ->
                   same_bytes "the snapshot" bytes (Bytes.sub_string snap 0 len);
                   let c = S.scan_snapshot ctx snap ~len in
                   eq_int "bytes" (String.length bytes) c.S.bytes;
                   eq_int "objects" h.nobj c.S.objects;
                   eq_int "words" h.whsize c.S.words;
                   eq_int "lookups" lookups c.S.lookups;
                   eq_int "edges" (max (h.nobj - 1) 0 + lookups) c.S.edges;
                   let from_bytes : Obj.t = Marshal.from_bytes snap 0 in
                   let from_channel, _ = from_channel_at path pos in
                   let again = Marshal.to_string from_bytes [] in
                   same_bytes "Marshal.from_bytes against Marshal.from_channel"
                     (Marshal.to_string from_channel []) again;
                   let rh = header again in
                   eq_int "objects in the header of the value marshalled again" c.S.objects rh.nobj;
                   eq_int "words in the header of the value marshalled again" c.S.words rh.whsize;
                   eq_int "Obj.reachable_words" (c.S.words + atom_words * atoms)
                     (Obj.reachable_words from_bytes))))))
    inputs

(* UT7: the chunked binding digest, and the window invariant that the
   scan's reads in place rely on, which it checks on the window an input
   starts with and after each refill of the input. *)

let chunk = 65536

(* The definition: the MD5 of the MD5s of the consecutive chunks. *)
let chunk_digest b ~pos ~len =
  let buf = Buffer.create 64 in
  let off = ref 0 in
  while !off < len do
    let n = min chunk (len - !off) in
    Buffer.add_string buf (Digest.subbytes b (pos + !off) n);
    off := !off + n
  done;
  Digest.string (Buffer.contents buf)

let blob n = String.init n (fun i -> Char.chr ((i * 131 + i / 251) land 0xFF))

let hex = Digest.to_hex

(* How a refill breaks the window's rule, [0 <= lo < hi <= Bytes.length
   buf] (MarshalScan.Input). *)
type fault =
| Empty        (* returns with lo = hi *)
| Past_end     (* sets hi past Bytes.length buf *)
| Negative_lo  (* sets lo below 0 *)

(* An input that hands out [s] in the chunks [sizes], one at each refill,
   at the start of its buffer, and breaks the window's rule at refill
   [k] (counted from 1) when [fault] is [Some (k, f)]: [Empty] hands out
   nothing, the others hand out the chunk and then set [hi] or [lo]. Its
   first window is the one it is made with. *)
module Faulty_input =
struct
  type t = {
    win : S.window;
    s : string;
    mutable sizes : int list;
    mutable at : int;       (* the bytes of [s] handed out *)
    mutable refills : int;
    fault : (int * fault) option;
  }

  let window r = r.win

  let refill r =
    r.refills <- r.refills + 1;
    let w = r.win in
    let now f = match r.fault with Some (k, g) -> k = r.refills && g = f | None -> false in
    if now Empty then begin w.S.lo <- 0; w.S.hi <- 0 end
    else match r.sizes with
      | [] -> raise End_of_file
      | n :: rest ->
        r.sizes <- rest;
        Bytes.blit_string r.s r.at w.S.buf 0 n;
        r.at <- r.at + n;
        w.S.lo <- 0;
        w.S.hi <- n;
        if now Past_end then w.S.hi <- Bytes.length w.S.buf + 1;
        if now Negative_lo then w.S.lo <- -1
end

module Faulty_scan = S.Make (Faulty_input)

let ut7 ut =
  List.iter (fun len -> check ut (sprintf "UT7 binding_digest of %d bytes" len) (fun () ->
      let pos = 7 in
      let s = String.make pos 'p' ^ blob len ^ "tail" in
      let d = S.binding_digest (Bytes.of_string s) ~pos ~len in
      eq_str "a second read" (hex d) (hex (S.binding_digest (Bytes.of_string s) ~pos ~len));
      eq_str "the definition" (hex (chunk_digest (Bytes.of_string s) ~pos ~len)) (hex d);
      eq_str "the same bytes at position 0" (hex d) (hex (S.binding_digest (Bytes.of_string (blob len)) ~pos:0 ~len));
      if len = 0 then eq_str "no chunk" (hex (Digest.string "")) (hex d);
      List.iter (fun i ->
          let b = Bytes.of_string s in
          Bytes.set b (pos + i) (Char.chr (Char.code (Bytes.get b (pos + i)) lxor 1));
          if Digest.equal d (S.binding_digest b ~pos ~len) then failf "byte %d changed, same digest" i)
        (List.sort_uniq compare (List.filter (fun i -> 0 <= i && i < len) [0; len / 2; chunk - 1; chunk; len - 1]))))
    [0; 1; 65535; 65536; 65537; 300000];
  (* scan_channel's digest of its range, through its fixed buffer. The
     range is the value (header and data) on Marshal, and the value and
     the 16 bytes after it on Analyze. A range of 0 or 1 byte holds no
     value, so the shortest ranges are a small int's. *)
  List.iter (fun (g, range) -> check ut (sprintf "UT7 scan_channel, %s grammar, range of %d bytes" (gname g) range) (fun () ->
      let vlen = match g with S.Marshal -> range | S.Analyze -> range - 16 in
      let v = if vlen = 21 then Marshal.to_string (opaque 0) [] else Marshal.to_string (blob (vlen - 25)) [] in
      eq_int "the value's length" vlen (String.length v);
      let pre = 100 in
      let file = String.make pre 'p' ^ v ^ "16 digest bytes." ^ String.make 37 't' in
      let fb = Bytes.of_string file in
      with_temp_file file (fun path ->
          let c, got, digest = with_in path (fun ic ->
              S.scan_channel (context (ctx g).S.route S.Intern_scan) g ic
                ~pos:(Int64.of_int pre) ~size:(Int64.of_int (String.length file))) in
          eq_int "range" range got;
          eq_str "digest against binding_digest" (hex (S.binding_digest fb ~pos:pre ~len:range)) (hex digest);
          eq_str "digest against the definition" (hex (chunk_digest fb ~pos:pre ~len:range)) (hex digest);
          let h = header v in
          eq_int "bytes" vlen c.S.bytes;
          eq_int "objects" h.nobj c.S.objects;
          eq_int "words" h.whsize c.S.words)))
    (List.concat_map (fun g -> List.map (fun r -> g, r)
                         ((match g with S.Marshal -> 21 | S.Analyze -> 37) :: [65535; 65536; 65537; 300000]))
       both);
  (* MarshalScan.Make over an input that hands out the value
     ("abcdefghijkl", 5) in three chunks: its 20-byte header, which the
     scan's first refill fills; the block's and the string's first bytes,
     which [byte] refills; the string's 12 bytes, which the scan skips
     (keep:false) from a third refill, and the int. Each way the check
     names, at each of the three refills, raises the refill check's
     Invalid_argument; a first window [first] (default empty, lo = hi = 0)
     that breaks the rule raises the start check's; the same input keeping
     the rule scans the value. *)
  let v = Marshal.to_string (opaque "abcdefghijkl", opaque 5) [] in
  let scan ?(first = (0, 0)) fault =
    let lo, hi = first in
    let src = { Faulty_input.win = { S.buf = Bytes.make 32 '\000'; lo; hi }; s = v;
                sizes = [20; 2; String.length v - 22]; at = 0; refills = 0; fault } in
    let st = Faulty_scan.start (ctx S.Marshal) S.Marshal ~keep:false src ~remaining:(String.length v) in
    let i1 = Faulty_scan.next st in
    let i2 = Faulty_scan.next st in
    let i3 = Faulty_scan.next st in
    let c = Faulty_scan.finish st in
    src.Faulty_input.refills, [i1; i2; i3], c
  in
  check ut "UT7 Make over an input that keeps the window's rule, in three chunks" (fun () ->
      let h = header v in
      eq_int "header" 20 h.hlen;
      same_bytes "data" "\xA0\x2Cabcdefghijkl\x45" (String.sub v h.hlen h.data_len);
      let refills, items, c = scan None in
      eq_int "refills" 3 refills;
      if items <> [S.Block (0, 0, 2); S.String (1, ""); S.Int 5] then
        failf "items: not Block (0, 0, 2), String (1, \"\"), Int 5";
      expect_counts S.Marshal ~len:(String.length v) ~objects:h.nobj ~words:h.whsize ~lookups:0 c);
  List.iter (fun (f, broken) ->
      List.iter (fun (k, site) ->
          check ut (sprintf "UT7 Make over an input whose refill %d (%s) %s" k site broken) (fun () ->
              match scan (Some (k, f)) with
              | _ -> failf "scanned, no Invalid_argument"
              | exception Invalid_argument m -> eq_str "Invalid_argument" "MarshalScan: Input.refill" m))
        [1, "the header's"; 2, "a byte's"; 3, "a skip's"])
    [Empty, "returns with lo = hi"; Past_end, "sets hi past Bytes.length buf"; Negative_lo, "sets lo below 0"];
  List.iter (fun (first, broken) ->
      check ut (sprintf "UT7 Make over an input whose first window %s" broken) (fun () ->
          match scan ~first None with
          | _ -> failf "scanned, no Invalid_argument"
          | exception Invalid_argument m -> eq_str "Invalid_argument" "MarshalScan: Input.window" m))
    [(0, 33), "has hi past Bytes.length buf"; (-1, 4), "has lo below 0"; (5, 3), "has lo above hi"]

(* UT8: forward blocks built by Analyze.instantiate, in a child process
   with a minor heap of 4,096 words, so that collections run inside
   Analyze.instantiate's passes. *)

let ut8_flag = "--marshalScan-ut8-child"

(* The child: 100,000 items (a forward block holding a double, a string, a
   block, a chain of 2 or 3 forward blocks ending at a double) marshalled,
   then Analyze.parse_string_with_counts, Analyze.instantiate and
   Gc.full_major. Exit 0 only when every forward block has tag 250, size 1
   and a double or a forward block as its field, and the value is the one
   marshalled. *)
let ut8_child () =
  let n = 100_000 in
  let value i = float_of_int i +. 0.5 in
  let item i =
    let chain =
      if i mod 2 = 0 then Obj.repr (Lazy.from_val (Lazy.from_val (value i +. 1.)))
      else Obj.repr (Lazy.from_val (Lazy.from_val (Lazy.from_val (value i +. 2.)))) in
    (Lazy.from_val (value i), string_of_int i, Array.make 2 i, chain) in
  let s = Marshal.to_string (Array.init n item) [] in
  let errors = ref 0 and forwards = ref 0 in
  let bad fmt = Printf.ksprintf (fun m -> incr errors; if !errors <= 20 then prerr_endline m) fmt in
  let minor_heap = (Gc.get ()).Gc.minor_heap_size in
  if minor_heap <> 4096 then bad "a minor heap of %d words, not 4096: OCAMLRUNPARAM=s=4096 did not apply" minor_heap;
  let before = (Gc.quick_stat ()).Gc.minor_collections in
  let res = Analyze.instantiate (fst (Analyze.parse_string_with_counts (ctx S.Analyze) s)) in
  if (Gc.quick_stat ()).Gc.minor_collections = before then bad "no minor collection ran in Analyze.instantiate";
  Gc.full_major ();
  (* [depth] forward blocks from [x], the last one holding the double [d] *)
  let chain what x depth d =
    let rec follow k x =
      if k > depth then begin
        if not (Obj.is_block x && Obj.tag x = Obj.double_tag && Float.equal (Obj.obj x : float) d) then
          bad "%s: the chain does not end at the double %g" what d
      end else if Obj.is_block x && Obj.tag x = Obj.forward_tag && Obj.size x = 1 then begin
        incr forwards;
        let f = Obj.field x 0 in
        if Obj.is_block f && (Obj.tag f = Obj.double_tag || Obj.tag f = Obj.forward_tag) then follow (k + 1) f
        else bad "%s: forward block %d holds neither a double nor a forward block" what k
      end else
        bad "%s: link %d is not a forward block of size 1 (tag %d)" what k (if Obj.is_block x then Obj.tag x else -1)
    in
    follow 1 x in
  if Obj.is_int res || Obj.tag res <> 0 || Obj.size res <> n then bad "the root is not a block of %d fields" n
  else
    for i = 0 to n - 1 do
      let t = Obj.field res i in
      if Obj.is_int t || Obj.tag t <> 0 || Obj.size t <> 4 then bad "item %d is not a block of 4 fields" i
      else begin
        chain (sprintf "item %d, field 0" i) (Obj.field t 0) 1 (value i);
        let str = Obj.field t 1 in
        if not (Obj.is_block str && Obj.tag str = Obj.string_tag && String.equal (Obj.obj str) (string_of_int i)) then
          bad "item %d: field 1 is not the string %d" i i;
        let blk = Obj.field t 2 in
        if not (Obj.is_block blk && Obj.tag blk = 0 && Obj.size blk = 2 && (Obj.obj blk : int array) = [| i; i |]) then
          bad "item %d: field 2 is not the block [| %d; %d |]" i i i;
        if i mod 2 = 0 then chain (sprintf "item %d, field 3" i) (Obj.field t 3) 2 (value i +. 1.)
        else chain (sprintf "item %d, field 3" i) (Obj.field t 3) 3 (value i +. 2.)
      end
    done;
  (* one in field 0, two or three in field 3 *)
  let expected = n + 2 * ((n + 1) / 2) + 3 * (n / 2) in
  if !forwards <> expected then bad "%d forward blocks found, %d expected" !forwards expected;
  if !errors = 0 then 0 else 1

let ut8 () =
  let exe = Sys.executable_name in
  let env =
    Array.of_list ("OCAMLRUNPARAM=s=4096" ::
                   List.filter (fun e -> not (String.starts_with ~prefix:"OCAMLRUNPARAM=" e))
                     (Array.to_list (Unix.environment ()))) in
  let out = Filename.temp_file "marshalScan_ut8" ".log" in
  Fun.protect ~finally:(fun () -> Sys.remove out) (fun () ->
      let fd = Unix.openfile out [Unix.O_WRONLY; Unix.O_TRUNC] 0o600 in
      let pid = Fun.protect ~finally:(fun () -> Unix.close fd) (fun () ->
          Unix.create_process_env exe [| exe; ut8_flag |] env Unix.stdin fd fd) in
      let rec wait () =
        match Unix.waitpid [] pid with
        | _, status -> status
        | exception Unix.Unix_error (Unix.EINTR, _, _) -> wait () in
      let status = wait () in
      let log = read_file out in
      match status with
      | Unix.WEXITED 0 -> ()
      | Unix.WEXITED k -> assert_failure (sprintf "the UT8 child exited %d:\n%s" k log)
      | Unix.WSIGNALED k ->
        assert_failure (sprintf "the UT8 child was killed by signal %d%s:\n%s" k
                          (if k = Sys.sigsegv then " (SIGSEGV)" else "") log)
      | Unix.WSTOPPED k -> assert_failure (sprintf "the UT8 child stopped on signal %d" k))

(* UT9: the rules that depend on the runtime (32-bit vs 64-bit), through
   the scanner's [runtime] argument, so that this 64-bit run checks the
   rules of a 32-bit runtime too. *)

let r32 = { S.word_size = 32; max_int = 1 lsl 30 - 1 }
let r64 = { S.word_size = 64; max_int }

(* The codes only a 64-bit runtime reads, and their text on a 32-bit one. *)
let codes_64 = [0x03; 0x13; 0x14; 0x15; 0x16; 0x17]
let t_ill = "input_value: ill-formed message"
let t_too_large = "input_value: integer too large"

(* The item codes of a value that Marshal.to_string wrote with a small
   header, in stream order: what the stream holds, read without the
   scanner. *)
let item_codes s =
  let h = header s and out = ref [] in
  iter_items s ~pos:h.hlen ~stop:(h.hlen + h.data_len) (fun c _ -> out := c :: !out);
  !out

let t_int b n = sprintf "an item at byte %d declares %d, more than this runtime's int holds" b n
let t_int_header n what = sprintf "its marshal header declares %d %s, more than this runtime's int holds" n what
(* The size of the value, from its end; [t_size_at_least]: a lower bound of
   it, from the end of a string on Analyze (32-bit value-size limit). *)
let t_size n = sprintf "its marshal value is %d bytes, more than a 32-bit rocqchk can hold (16,777,211)" n
let t_size_at_least n =
  sprintf "its marshal value is at least %d bytes, more than a 32-bit rocqchk can hold (16,777,211)" n
let t_objects_32 n = sprintf "its marshal header declares %d objects, more than a 32-bit rocqchk can hold (16,777,211)" n

(* A CODE_STRING32 value of [total] bytes, header included, and its words
   on 32 and on 64 bits. *)
let string_value total =
  let len = total - 25 in
  let words32 = 1 + (len + 4) / 4 and words64 = 1 + (len + 8) / 8 in
  mk ~nobj:1 ~words:words64 ~size32:words32 ("\x0A" ^ be 4 len ^ String.make len 's'), words32, words64

let ut9_rows () =
  let j = "\x19_j\x00" ^ be 8 5 in
  let max32 = 1 lsl 30 - 1 in
  let above = [1 lsl 30; 0x7FFFFFF0; 0xFFFFFFFC] in
  let d = double ~big:true 1.5 ^ double ~big:true (-2.25) in
  let dl = double ~big:false 1.5 ^ double ~big:false (-2.25) in
  let limit = 16_777_211 in
  let fits, fits32, _ = string_value limit and over, _, over64 = string_value (limit + 1) in
  (* on Analyze, the value and the 16 bytes of its digest *)
  let fits_a, fits_a32, _ = string_value (limit - 16) and over_a, _, over_a64 = string_value (limit - 15) in
  let fits_a = fits_a ^ trailer and over_a = over_a ^ trailer in
  List.concat [
    (* _j as CODE_CUSTOM_FIXED: on 32 bits a new object of 4 words *)
    rows ~runtime:r32 "CODE_CUSTOM_FIXED _j, 32 bits" (mk ~nobj:1 ~words:3 ~size32:4 j) (acc 1 4);
    rows ~runtime:r32 "a block holding CODE_CUSTOM_FIXED _j, 32 bits"
      (mk ~nobj:2 ~words:5 ~size32:6 ("\x90" ^ j)) (acc 2 6);
    rows ~runtime:r64 "CODE_CUSTOM_FIXED _j, 64 bits" (mk ~nobj:1 ~words:3 ~size32:4 j)
      (Refuse (t_custom 20 "_j"));
    rows ~runtime:r32 "CODE_CUSTOM _j, 32 bits" (mk ~nobj:1 ~words:3 ~size32:4 ("\x12_j\x00" ^ be 8 5))
      (Refuse (t_custom 20 "_j"));
    rows ~runtime:r32 "CODE_CUSTOM_LEN _j, 32 bits"
      (mk ~nobj:1 ~words:3 ~size32:4 ("\x18_j\x00" ^ be 4 8 ^ be 8 8 ^ be 8 5)) (Refuse (t_custom 20 "_j"));
    rows ~runtime:r32 "CODE_CUSTOM_FIXED _i, 32 bits" (mk ~nobj:1 ~words:3 ("\x19_i\x00" ^ be 4 5))
      (Refuse (t_custom 20 "_i"));
    (* the big magic *)
    rows2 ~runtime:r32 "big header, 32 bits" (mk ~big:true ~nobj:3 ~words:9 list123)
      (Stock "input_value: object too large to be read back on a 32-bit platform") Noncritical;
    rows ~runtime:r64 "big header, 64 bits" (mk ~big:true ~nobj:3 ~words:9 list123) (acc 3 9);
    (* the word size field the runtime reads: (1, 1.5), 2 objects, 5 words
       on 64 bits and 6 on 32; the other field holds 0. The double is a
       CODE_DOUBLE_LITTLE item, or with [~big] a CODE_DOUBLE_BIG one, which
       takes the same 3 words on 32 bits *)
    (let pair ?(big = false) size32 size64 =
       mk ~nobj:2 ~words:size64 ~size32 ("\xA0\x41" ^ (if big then "\x0B" else "\x0C") ^ double ~big 1.5) in
     List.concat [
       List.concat_map (fun (big, p) -> List.concat [
           rows2 ~runtime:r32 (p ^ "word size at bytes 12-15 one below, 32 bits") (pair ~big 5 0)
             (Refuse (t_words 5 6)) (acc 2 6);
           rows ~runtime:r32 (p ^ "word size at bytes 12-15 equal, 32 bits") (pair ~big 6 0) (acc 2 6);
           rows2 ~runtime:r32 (p ^ "word size at bytes 12-15 one above, 32 bits") (pair ~big 7 0)
             (Refuse (t_words 7 6)) (acc 2 6) ])
         [false, ""; true, "CODE_DOUBLE_BIG, "];
       rows2 ~runtime:r64 "word size at bytes 16-19 one below, 64 bits" (pair 0 4) (Refuse (t_words 4 5)) (acc 2 5);
       rows ~runtime:r64 "word size at bytes 16-19 equal, 64 bits" (pair 0 5) (acc 2 5);
       rows2 ~runtime:r64 "word size at bytes 16-19 one above, 64 bits" (pair 0 6) (Refuse (t_words 6 5)) (acc 2 5) ]);
    (* each unsigned field with max_int 2^30 - 1: 2^30 - 1 passes on to the
       next rule, every value above is refused before any comparison *)
    rows2 ~runtime:r32 "data_len 2^30 - 1, 32 bits" (l123 ~data_len:max32 ())
      (Refuse (t_datalen max32 7)) (acc 3 9);
    (* on Analyze the next rule is the object count a 32-bit rocqchk can hold *)
    rows2 ~runtime:r32 "num_objects 2^30 - 1, 32 bits" (l123 ~nobj:max32 ())
      (Refuse (t_nobj_data max32 7)) (Refuse (t_objects_32 max32));
    rows2 ~runtime:r32 "word size 2^30 - 1, 32 bits" (l123 ~size32:max32 ())
      (Refuse (t_words max32 9)) (acc 3 9);
    rows ~runtime:r32 "CODE_STRING32 of length 2^30 - 1, 32 bits"
      (mk ~nobj:1 ~words:2 ("\x0A" ^ be 4 max32 ^ "abcd")) (Refuse (t_bytes 20 max32 4));
    rows2 ~runtime:r32 "CODE_DOUBLE_ARRAY32 of length 2^30 - 1, 32 bits"
      (mk ~nobj:1 ~words:2 ~size32:3 (byte code_floats32_native ^ be 4 max32 ^ double ~big:false 1.5))
      (Refuse (t_bytes 20 (8 * max32) 8)) (Refuse (t_code 20 code_floats32_native));
    rows ~runtime:r32 "CODE_SHARED32 of offset 2^30 - 1, 32 bits"
      (mk ~nobj:1 ~words:2 ("\x90\x06" ^ be 4 max32)) (Refuse (t_ref (1 - max32) 21 1));
  ]
  @ List.concat_map (fun v -> List.concat [
      rows2 ~runtime:r32 (sprintf "data_len %d, 32 bits" v) (l123 ~data_len:v ())
        (Refuse (t_int_header v "data bytes")) (acc 3 9);
      rows ~runtime:r32 (sprintf "num_objects %d, 32 bits" v) (l123 ~nobj:v ())
        (Refuse (t_int_header v "objects"));
      rows2 ~runtime:r32 (sprintf "word size %d, 32 bits" v) (l123 ~size32:v ())
        (Refuse (t_int_header v "heap words")) (acc 3 9);
      rows ~runtime:r32 (sprintf "CODE_STRING32 of length %d, 32 bits" v)
        (mk ~nobj:1 ~words:2 ("\x0A" ^ be 4 v ^ "abcd")) (Refuse (t_int 20 v));
      rows2 ~runtime:r32 (sprintf "CODE_DOUBLE_ARRAY32 of length %d, 32 bits" v)
        (mk ~nobj:1 ~words:2 ~size32:3 (byte code_floats32_native ^ be 4 v ^ double ~big:false 1.5))
        (Refuse (t_int 20 v)) (Refuse (t_code 20 code_floats32_native));
      rows ~runtime:r32 (sprintf "CODE_SHARED32 of offset %d, 32 bits" v)
        (mk ~nobj:1 ~words:2 ("\x90\x06" ^ be 4 v)) (Refuse (t_int 21 v)) ])
    above
  (* on Analyze, a header object count above the value limit of a 32-bit
     runtime: at the limit header check 5 decides *)
  @ [ row ~runtime:r32 "num_objects 16,777,211 on Analyze, 32 bits" S.Analyze
        (l123 ~nobj:limit ()) (Refuse (t_nobj_after limit 7));
      row ~runtime:r32 "num_objects 16,777,212 on Analyze, 32 bits" S.Analyze
        (l123 ~nobj:(limit + 1) ()) (Refuse (t_objects_32 (limit + 1)));
      row ~runtime:r64 "num_objects 16,777,212 on Analyze, 64 bits" S.Analyze
        (l123 ~nobj:(limit + 1) ()) (Refuse (t_nobj_after (limit + 1) 7)) ]
  (* blocks whose header word is above 2^30 - 1, their size not *)
  @ List.concat_map (fun n ->
      rows ~runtime:r32 (sprintf "CODE_BLOCK32 of %d fields, 32 bits" n)
        (mk ~nobj:1 ~words:(1 + n) (blk32 0 n ^ String.make n '\x41')) (acc 1 (1 + n)))
    [1 lsl 20; 1 lsl 22 - 1]
  (* the size of the value: Sys.max_string_length on 32 bits, no limit on
     64; on Analyze the value's one string ends where the value does, so
     the size is refused at that string's end, as a lower bound *)
  @ List.concat [
    [ row ~runtime:r32 "value of 16,777,211 bytes, 32 bits" S.Marshal fits (acc 1 fits32);
      row ~runtime:r32 "value of 16,777,212 bytes, 32 bits" S.Marshal over (Refuse (t_size (limit + 1)));
      row ~runtime:r64 "value of 16,777,212 bytes, 64 bits" S.Marshal over (acc 1 over64);
      row ~runtime:r32 "value of 16,777,195 bytes and its digest, 32 bits" S.Analyze fits_a
        (acc ~len:(limit - 16) 1 fits_a32);
      row ~runtime:r32 "value of 16,777,196 bytes and its digest, 32 bits" S.Analyze over_a
        (Refuse (t_size_at_least (limit + 1)));
      row ~runtime:r64 "value of 16,777,196 bytes and its digest, 64 bits" S.Analyze over_a
        (acc ~len:(limit - 15) 1 over_a64) ] ]
  (* on Analyze, the size checked at a string, before its bytes: a block of
     a CODE_STRING32 string of [len] bytes and an int, then the 16 bytes of
     the digest. The string's bytes end at byte 26 + len, the value at
     27 + len. With 26 + len + 16 = 16,777,211 the string passes and the
     value's end is refused, with the value's size; with one byte more the
     string is refused, with the size at its own end as a lower bound (the
     value's end would give 16,777,213). *)
  @ (let block len =
       mk ~nobj:2 ~words:(4 + (len + 8) / 8) ~size32:(4 + (len + 4) / 4)
         ("\xA0\x0A" ^ be 4 len ^ String.make len 's' ^ "\x40") ^ trailer in
     let len = limit - 42 in
     let past = block (len + 1) in
     [ row ~runtime:r32 "a string ending 16 bytes before 16,777,211, then an int: the value's end refused, 32 bits"
         S.Analyze (block len) (Refuse (t_size (limit + 1)));
       row ~runtime:r32 "a string ending 15 bytes before 16,777,211, then an int: the string refused, 32 bits"
         S.Analyze past (Refuse (t_size_at_least (limit + 1)));
       row ~runtime:r64 "a string ending 15 bytes before 16,777,211, then an int, 64 bits" S.Analyze
         past (acc ~len:(28 + len) 2 (4 + (len + 9) / 8)) ])
  (* the stack: a chain of 2^22 + 1 blocks of one field, whose frames (the
     root's, and one for each block) pass 2^22 entries, accepted with exact
     counts under the 32-bit rules (4 MiB, under the 32-bit size of a
     value). That depth is all this row shows: [~runtime] changes the
     runtime-dependent rules, not the type of the stack, and Sys.max_array_length is
     2^54 - 1 on the 64-bit runs of this test, so an [array] stack passes
     it too. That a 32-bit rocqchk holds more frames than its
     Sys.max_array_length (2^22 - 1) rests on the type of the stack alone,
     a Bigarray (ScanPool.frames). *)
  @ (let n = 1 lsl 22 + 1 in
     rows ~runtime:r32 "a chain of 2^22 + 1 blocks of one field, its frames past 2^22, exact counts, 32 bits"
       (mk ~nobj:n ~words:(2 * n) (String.make n '\x90' ^ "\x40")) (acc n (2 * n)))
  (* the codes only a 64-bit runtime reads: on 32 bits refused at their
     code byte; on 64 bits handled per grammar *)
  @ List.concat_map (fun (name, nobj, size32, size64, lookups, data, analyze64) ->
      let s = mk ~nobj ~words:size64 ~size32 data in
      let text = if Char.equal data.[0] '\x03' then t_too_large else t_ill in
      rows2 ~runtime:r32 (name ^ ", 32 bits") s (Stock text) Noncritical
      @ rows2 ~runtime:r64 (name ^ ", 64 bits") s (acc ~lookups nobj size64) analyze64)
    [ "CODE_INT64", 0, 0, 0, 0, "\x03" ^ be 8 (1 lsl 40), acc 0 0;
      "CODE_BLOCK64", 1, 3, 3, 0, "\x13" ^ be 8 (2 lsl 10) ^ "\x41\x42", acc 1 3;
      "CODE_SHARED64", 2, 5, 5, 1, "\xA0\x90\x41\x14" ^ be 8 1, Refuse (t_code 23 0x14);
      "CODE_STRING64", 1, 2, 2, 0, "\x15" ^ be 8 3 ^ "abc", Refuse (t_code 20 0x15);
      "CODE_DOUBLE_ARRAY64_BIG", 1, 5, 3, 0, "\x16" ^ be 8 2 ^ d, Refuse (t_code 20 0x16);
      "CODE_DOUBLE_ARRAY64_LITTLE", 1, 5, 3, 0, "\x17" ^ be 8 2 ^ dl, Refuse (t_code 20 0x17) ]

let ut9 ut =
  run_rows ut "UT9" (ut9_rows ());
  (* each UT1 value as Marshal.to_string wrote it: the words counted at
     64 bits against bytes 16-19, and at 32 bits, where the value holds no
     code only a 64-bit runtime reads, against bytes 12-15 *)
  List.iter (fun cs ->
      let v = cs.value in
      List.iter (fun g ->
          check ut (sprintf "UT9 %s, words at 64 bits, %s grammar" cs.cname (gname g)) (fun () ->
              eq_int "words against bytes 16-19" (uint v 16 4) (accepted ~runtime:r64 g v ~pos:0).S.words);
          if not (List.exists (fun c -> List.mem c codes_64) (item_codes v)) then
            check ut (sprintf "UT9 %s, words at 32 bits, %s grammar" cs.cname (gname g)) (fun () ->
                eq_int "words against bytes 12-15" (uint v 12 4) (accepted ~runtime:r32 g v ~pos:0).S.words))
        (if cs.analyze then both else [S.Marshal]))
    (ut1_cases ())

(* UT10: Analyze's stock API, whose signatures a reader of .vo files
   outside the checker is built against: the functor Make over an input of
   three members (its type, input_byte, input_binary_int), whose result
   has the unary parse of S, and parse_channel and parse_string. Each route
   reads a value with sharing back, the shared string one string, and
   refuses a cyclic one in a context of placeholders. Make, and
   parse_channel on a channel that is not a regular file (a pipe), store
   one marshal frame, the header and the data bytes it declares, from the
   bytes the input gives, and require the value to take that whole frame:
   a declared data length one byte short or one byte long is refused
   there, where parse_string and parse_channel on a regular file ignore it,
   as the counted routes of UT3 do. Those two routes read the frame alone,
   so a trailer after it stays unread; an input's own exception escapes
   as it is, with no read after it; and a huge declaration with few bytes
   allocates for the bytes read only. *)

let (_ : in_channel -> Analyze.data * Analyze.obj Analyze.LargeArray.t) = Analyze.parse_channel
let (_ : string -> Analyze.data * Analyze.obj Analyze.LargeArray.t) = Analyze.parse_string

(* The input and the parser of a functor consumer of Analyze, member for
   member: Make must take an input of these three members alone, and give
   a parser of this unary parse. *)
module type Byte_input = sig
  type t
  val input_byte : t -> int
  val input_binary_int : t -> int
end

module type Unary_parser = sig
  type input
  val parse : input -> Analyze.data * Analyze.obj Analyze.LargeArray.t
end

(* An input of the bytes of [c_src] before [c_stop], from [c_at]: a read at
   [c_stop] raises [Source_end] with the cursor. [c_calls] counts the reads,
   the raising one included. Its input_binary_int, which no parse calls,
   raises [Binary_int_called]. *)
type cursor = { c_src : string; c_stop : int; mutable c_at : int; mutable c_calls : int }

exception Source_end of int
exception Binary_int_called

let cursor ?stop s =
  { c_src = s; c_stop = (match stop with Some k -> k | None -> String.length s); c_at = 0; c_calls = 0 }

module Cursor_input : Byte_input with type t = cursor = struct
  type t = cursor
  let input_byte c =
    c.c_calls <- c.c_calls + 1;
    if c.c_at >= c.c_stop then raise (Source_end c.c_at);
    let b = Char.code c.c_src.[c.c_at] in
    c.c_at <- c.c_at + 1;
    b
  let input_binary_int _ = raise Binary_int_called
end

module Legacy : Unary_parser with type input = cursor = Analyze.Make (Cursor_input)

(* The same parser, under Analyze's own S. *)
module Legacy_s : Analyze.S with type input = cursor = Legacy

let ut10 ut =
  (* [at_value bytes f]: [f ic], [ic] at the value [bytes] of a file that
     holds other bytes before and after it; [stop bytes]: that value's end
     in the file *)
  let junk = "junk" and trailing = "trailing" in
  let at_value bytes f =
    with_temp_file (junk ^ bytes ^ trailing) (fun path -> with_in path (fun ic ->
        seek_in ic (String.length junk);
        f ic)) in
  let stop bytes = Int64.of_int (String.length junk + String.length bytes) in
  (* [with_pipe bytes f]: [f ic], [ic] reading a pipe that holds [bytes],
     fewer than a pipe's capacity, its writer closed *)
  let with_pipe bytes f =
    let r, w = Unix.pipe ~cloexec:true () in
    let ic = Unix.in_channel_of_descr r in
    Fun.protect ~finally:(fun () -> close_in_noerr ic) (fun () ->
        Fun.protect ~finally:(fun () -> Unix.close w) (fun () ->
            let n = String.length bytes in
            let rec put k = if k < n then put (k + Unix.write_substring w bytes k (n - k)) in
            put 0);
        set_binary_mode_in ic true;
        f ic) in
  (* the bytes a channel has left *)
  let rest ic =
    let b = Buffer.create 16 in
    (try while true do Buffer.add_channel b ic 1 done with End_of_file -> ());
    Buffer.contents b in
  let placeholders file = { (ctx S.Analyze) with S.file; library = "<unknown>"; segment = "<unknown>" } in
  let s = String.make (opaque 3) 's' in
  let honest = (s, s, [1; 2; 3], opaque 1.5) in
  let hbytes = Marshal.to_string honest [] in
  let rebuilt what r =
    let v : string * string * int list * float = Obj.obj (Analyze.instantiate r) in
    if v <> honest then failf "%s: the value built is not the one marshalled" what;
    let (a, b, _, _) = v in
    if a != b then failf "%s: the string shared in the value marshalled is two strings in the value built" what in
  check ut "UT10 parse_channel on a value with sharing" (fun () ->
      at_value hbytes (fun ic ->
          let r = Analyze.parse_channel ic in
          if not (Int64.equal (stop hbytes) (LargeFile.pos_in ic)) then
            failf "the channel is at byte %Ld, not at the value's end, byte %Ld"
              (LargeFile.pos_in ic) (stop hbytes);
          rebuilt "parse_channel" r));
  check ut "UT10 parse_string on a value with sharing" (fun () ->
      rebuilt "parse_string" (Analyze.parse_string hbytes));
  (* The functor over a three-member input *)
  check ut "UT10 Make over a three-member input, on a value with sharing" (fun () ->
      let c = cursor hbytes in
      rebuilt "Make" (Legacy.parse c);
      eq_int "the bytes Make read" (String.length hbytes) c.c_at;
      eq_int "the reads Make made" (String.length hbytes) c.c_calls);
  let t2 = String.make (opaque 2) 't' in
  let second = (t2, [t2; t2]) in
  let sbytes = Marshal.to_string second [] in
  check ut "UT10 Make on two concatenated values, then a trailer it does not read" (fun () ->
      let first_end = String.length hbytes in
      let second_end = first_end + String.length sbytes in
      (* a read of the trailer raises Source_end *)
      let c = cursor ~stop:second_end (hbytes ^ sbytes ^ trailing) in
      rebuilt "Make, the first value" (Legacy_s.parse c);
      eq_int "the cursor after the first value" first_end c.c_at;
      let v : string * string list = Obj.obj (Analyze.instantiate (Legacy_s.parse c)) in
      eq_int "the cursor after the second value" second_end c.c_at;
      if v <> second then failf "Make, the second value: the value built is not the one marshalled";
      match v with
      | a, [b; d] -> if a != b || b != d then failf "Make, the second value: its shared string is not one string"
      | _ -> failf "Make, the second value: not a string and a list of two");
  let source_end what ~stop:k bytes =
    check ut (sprintf "UT10 Make, the input ends %s" what) (fun () ->
        let c = cursor ~stop:k bytes in
        match Legacy.parse c with
        | _ -> failf "Make returned a value"
        | exception Source_end at ->
          eq_int "the byte where the input's exception was raised" k at;
          eq_int "the reads, the one that raised included" (k + 1) c.c_calls
        | exception e -> failf "Make raised %s, not the input's own exception" (Printexc.to_string e)) in
  source_end "before the header" ~stop:0 hbytes;
  source_end "inside the small header" ~stop:10 hbytes;
  source_end "inside the big header" ~stop:25 (l123 ~big:true ());
  source_end "inside the data" ~stop:(String.length hbytes - 1) hbytes;
  check ut "UT10 Make on a bad magic number reads the 20 bytes of a header" (fun () ->
      let c = cursor ("BAD!" ^ String.sub (l123 ()) 4 23 ^ trailing) in
      match Legacy.parse c with
      | _ -> failf "Make returned a value"
      | exception Failure m ->
        eq_str "the failure" "input_value: bad object" m;
        eq_int "the bytes Make read" 20 c.c_at
      | exception e -> failf "Make raised %s, expected stock's Failure" (Printexc.to_string e));
  check ut "UT10 Make on an item no library holds" (fun () ->
      expect_refused "Make" (placeholders "<input>") (t_codeptr 20)
        (fun () -> Legacy.parse (cursor (mk ~nobj:0 ~words:0 ("\x10" ^ be 4 0 ^ String.make 16 '\x00')))));
  (* The pipe: no length, no seek *)
  check ut "UT10 parse_channel on a pipe: the value, then the trailer unread" (fun () ->
      with_pipe (hbytes ^ trailing) (fun ic ->
          rebuilt "parse_channel on a pipe" (Analyze.parse_channel ic);
          eq_str "the bytes after the value" trailing (rest ic)));
  check ut "UT10 parse_channel on a pipe with a buffered prefix" (fun () ->
      with_pipe (junk ^ hbytes ^ trailing) (fun ic ->
          eq_str "the prefix" junk (really_input_string ic (String.length junk));
          rebuilt "parse_channel on a pipe after a buffered prefix" (Analyze.parse_channel ic);
          eq_str "the bytes after the value" trailing (rest ic)));
  check ut "UT10 parse_channel on a regular file with a buffered prefix" (fun () ->
      with_temp_file (junk ^ hbytes ^ trailing) (fun path -> with_in path (fun ic ->
          eq_str "the prefix" junk (really_input_string ic (String.length junk));
          let r = Analyze.parse_channel ic in
          if not (Int64.equal (stop hbytes) (LargeFile.pos_in ic)) then
            failf "the channel is at byte %Ld, not at the value's end, byte %Ld"
              (LargeFile.pos_in ic) (stop hbytes);
          eq_str "the bytes after the value" trailing (rest ic);
          rebuilt "parse_channel after a buffered prefix" r)));
  check ut "UT10 parse_channel on a pipe that ends inside the data" (fun () ->
      with_pipe (String.sub hbytes 0 (String.length hbytes - 1)) (fun ic ->
          match Analyze.parse_channel ic with
          | _ -> failf "parse_channel returned a value"
          | exception End_of_file -> ()
          | exception e -> failf "parse_channel raised %s, not the channel's End_of_file" (Printexc.to_string e)));
  (* A file that ends inside the value: the counted route's refusal, with
     the bytes the file has as its bound, and no other route after it *)
  check ut "UT10 parse_channel on a regular file that ends inside the value" (fun () ->
      with_temp_file (junk ^ String.sub (l123 ()) 0 26) (fun path -> with_in path (fun ic ->
          seek_in ic (String.length junk);
          expect_refused "parse_channel" (placeholders "<channel>") (t_fields 24 2 1)
            (fun () -> Analyze.parse_channel ic))));
  (* Changed acceptance on the frame routes: a declared data length one
     byte short (LIST123 in a frame of 26 bytes: its third cell needs 2
     bytes, 1 is left) or one byte long (the value ends 1 byte before its
     frame) is refused there; the bounded routes ignore it. *)
  let list_value r : int list = Obj.obj (Analyze.instantiate r) in
  List.iter (fun (what, bytes, reason) ->
      check ut (sprintf "UT10 Make refuses a data_len one byte %s" what) (fun () ->
          expect_refused "Make" (placeholders "<input>") reason (fun () -> Legacy.parse (cursor bytes)));
      check ut (sprintf "UT10 parse_channel on a pipe refuses a data_len one byte %s" what) (fun () ->
          with_pipe bytes (fun ic ->
              expect_refused "parse_channel on a pipe" (placeholders "<channel>") reason
                (fun () -> Analyze.parse_channel ic)));
      check ut (sprintf "UT10 parse_string ignores a data_len one byte %s" what) (fun () ->
          if list_value (Analyze.parse_string bytes) <> [1; 2; 3] then
            failf "parse_string: the value built is not [1; 2; 3]");
      check ut (sprintf "UT10 parse_channel on a regular file ignores a data_len one byte %s" what) (fun () ->
          at_value bytes (fun ic ->
              let v = list_value (Analyze.parse_channel ic) in
              let value_end = Int64.of_int (String.length junk + 20 + String.length list123) in
              if not (Int64.equal value_end (LargeFile.pos_in ic)) then
                failf "the channel is at byte %Ld, not at the value's end, byte %Ld"
                  (LargeFile.pos_in ic) value_end;
              if v <> [1; 2; 3] then failf "parse_channel: the value built is not [1; 2; 3]")))
    [ "short", l123 ~data_len:6 (), t_fields 24 2 1;
      "long, with a byte after the value", l123 ~data_len:8 () ^ "\x00", t_ends 8 7 ];
  (* parse_channel's decision through its seek seam: [seek_with ?fault ()]
     is a seek that records each call, makes the real lseek, and on the
     third call, the put-back, gives [fault] the real put-back's result.
     The real put-back first keeps the descriptor where the channel has
     it, so that a read after the refusal shows that nothing was read. *)
  let seek_with ?fault () =
    let calls = ref [] in
    let seek fd off cmd =
      calls := (off, cmd) :: !calls;
      let r = Unix.LargeFile.lseek fd off cmd in
      match fault with
      | Some f when List.length !calls = 3 -> f r
      | Some _ | None -> r
    in
    seek, (fun () -> List.rev !calls) in
  let start = Int64.of_int (String.length junk) in
  let seek_name = function
    | Unix.SEEK_SET -> "SEEK_SET" | Unix.SEEK_CUR -> "SEEK_CUR" | Unix.SEEK_END -> "SEEK_END" in
  let seeks calls = String.concat ", " (List.map (fun (off, cmd) -> sprintf "%Ld %s" off (seek_name cmd)) calls) in
  (* the offset, the end, then the put-back at the offset *)
  let expect_seeks calls =
    eq_str "the seeks" (seeks [0L, Unix.SEEK_CUR; 0L, Unix.SEEK_END; start, Unix.SEEK_SET]) (seeks calls) in
  let expect_position ic =
    if not (Int64.equal start (LargeFile.pos_in ic)) then
      failf "the channel is at byte %Ld, not at byte %Ld, where it was" (LargeFile.pos_in ic) start in
  let put_back_failed = "Analyze.parse_channel: the offset of the channel's descriptor could not be put back" in
  let put_back_fault what fault =
    check ut (sprintf "UT10 restore-error: the put-back %s" what) (fun () ->
        with_temp_file (junk ^ hbytes ^ trailing) (fun path -> with_in path (fun ic ->
            seek_in ic (String.length junk);
            let seek, calls = seek_with ~fault () in
            (match Analyze.regular_file_end_with ~seek ic with
             | _ -> failf "regular_file_end_with returned, expected Sys_error"
             | exception Sys_error m -> eq_str "the Sys_error" put_back_failed m
             | exception e -> failf "regular_file_end_with raised %s, expected Sys_error" (Printexc.to_string e));
            expect_seeks (calls ());
            expect_position ic;
            eq_str "the bytes at the channel's position" hbytes (really_input_string ic (String.length hbytes))))) in
  put_back_fault "raises Unix_error" (fun _ -> raise (Unix.Unix_error (Unix.EIO, "lseek", "")));
  put_back_fault "gives another offset" (fun r -> Int64.add r 1L);
  check ut "UT10 restore-error honest control: a regular file" (fun () ->
      let contents = junk ^ l123 ~data_len:6 () ^ trailing in
      with_temp_file contents (fun path -> with_in path (fun ic ->
          seek_in ic (String.length junk);
          let size = Int64.of_int (String.length contents) in
          let expect_size what = function
            | Some n -> if not (Int64.equal size n) then failf "%s: the end at %Ld, not %Ld" what n size
            | None -> failf "%s: no end for a regular file" what
          in
          expect_size "the real lseek" (Analyze.regular_file_end_with ~seek:Unix.LargeFile.lseek ic);
          let seek, calls = seek_with () in
          expect_size "the real lseek, counted" (Analyze.regular_file_end_with ~seek ic);
          expect_seeks (calls ());
          expect_position ic;
          (* parse_channel's own decision, with the real lseek: the counted
             route, which ignores the short data length that the frame
             route refuses *)
          if list_value (Analyze.parse_channel ic) <> [1; 2; 3] then
            failf "parse_channel: the value built is not [1; 2; 3]")));
  check ut "UT10 restore-error honest control: a pipe, decided by fstat with no seek" (fun () ->
      with_pipe hbytes (fun ic ->
          let seek, calls = seek_with () in
          (match Analyze.regular_file_end_with ~seek ic with
           | None -> ()
           | Some n -> failf "regular_file_end_with gave the end %Ld for a pipe" n);
          eq_int "the seeks" 0 (List.length (calls ()));
          rebuilt "parse_channel on the pipe after the decision" (Analyze.parse_channel ic)));
  (* Allocation: a frame is stored from the bytes the input gives, never
     from its declaration, and the scan's bound is the bytes stored *)
  let limit = 1 lsl 20 in
  let bounded what f =
    let before = Gc.allocated_bytes () in
    let outcome = match f () with v -> Ok v | exception e -> Error e in
    let used = Gc.allocated_bytes () -. before in
    if used > float_of_int limit then failf "%s: %.0f bytes allocated, more than %d" what used limit;
    outcome in
  let huge what ~stop:k bytes =
    check ut (sprintf "UT10 Make, %s, with %d bytes" what k) (fun () ->
        match bounded "Make" (fun () -> Legacy.parse (cursor ~stop:k bytes)) with
        | Ok _ -> failf "Make returned a value"
        | Error (Source_end at) -> eq_int "the byte where the input's exception was raised" k at
        | Error e -> failf "Make raised %s, not the input's own exception" (Printexc.to_string e)) in
  huge "a data_len of 2^32 - 1" ~stop:21 (mk ~data_len:0xFFFFFFFF ~nobj:1 ~words:1 "\x40");
  huge "a big header's data_len of 2^40" ~stop:33 (mk ~big:true ~data_len:(1 lsl 40) ~nobj:1 ~words:1 "\x40");
  let t_frame d =
    sprintf "its marshal header declares %Lu data bytes, whose frame length this runtime cannot represent" d in
  let unrepresentable what bytes d =
    check ut (sprintf "UT10 Make, %s" what) (fun () ->
        let c = cursor bytes in
        (match bounded "Make" (fun () -> Legacy.parse c) with
         | Ok _ -> failf "Make returned a value"
         | Error e -> expect_refused "Make" (placeholders "<input>") (t_frame d) (fun () -> raise e));
        eq_int "the bytes Make read, the header's" 32 c.c_at) in
  unrepresentable "a big header's data_len past max_int less the header"
    (mk ~big:true ~data_len:(max_int - 31) ~nobj:1 ~words:1 "\x40") (Int64.of_int (max_int - 31));
  unrepresentable "a big header's data_len of 2^64 - 1"
    (big_magic ^ be 4 0 ^ String.make 8 '\xFF' ^ be 8 1 ^ be 8 1 ^ "\x40") (-1L);
  let refused_bounded what bytes reason =
    check ut (sprintf "UT10 Make, %s" what) (fun () ->
        match bounded "Make" (fun () -> Legacy.parse (cursor bytes)) with
        | Ok _ -> failf "Make returned a value"
        | Error e -> expect_refused "Make" (placeholders "<input>") reason (fun () -> raise e)) in
  refused_bounded "an object count of 2^31 in a frame of 21 bytes"
    (mk ~nobj:(1 lsl 31) ~words:1 "\x40") (t_nobj_after (1 lsl 31) 1);
  refused_bounded "a block of 2^22 - 1 fields in a frame of 26 bytes"
    (mk ~nobj:1 ~words:(1 lsl 22) (blk32 0 (1 lsl 22 - 1) ^ "\x41")) (t_fields 20 (1 lsl 22 - 1) 1);
  refused_bounded "a string of 2^31 bytes in a frame of 29 bytes"
    (mk ~nobj:1 ~words:1 ("\x0A" ^ be 4 (1 lsl 31) ^ "abcd")) (t_bytes 20 (1 lsl 31) 4);
  (* The pool: a frame buffer that an earlier frame filled is bounded by the
     new frame's bytes, and a graph keeps none of it *)
  check ut "UT10 Make after a warmed pool: the frame's bytes bound it, not the buffer's" (fun () ->
      let long_string = String.make (opaque 60_000) 'x' in
      let v : string = Obj.obj (Analyze.instantiate (Legacy.parse (cursor (Marshal.to_string long_string [])))) in
      eq_int "the long string's length" 60_000 (String.length v);
      (* the buffer now holds 'x' from byte 25 on: a string item of 200
         bytes with 3 bytes left in its frame must not read them *)
      expect_refused "Make" (placeholders "<input>") (t_bytes 20 200 3)
        (fun () -> Legacy.parse (cursor (mk ~nobj:1 ~words:2 "\x09\xC8abc")));
      rebuilt "Make after a refused frame" (Legacy.parse (cursor hbytes));
      if not (String.equal v long_string) then
        failf "the long string built first changed when later frames were read");
  let rec cyclic = 1 :: 2 :: cyclic in
  let cbytes = Marshal.to_string cyclic [] in
  (* the cell of 1, the cell of 2, then the shared item at byte 24, which
     names the cell of 1 *)
  let reason = t_cycle 24 0 in
  check ut "UT10 the cyclic list, the stream" (fun () ->
      let h = header cbytes in
      same_bytes "data" "\xA0\x41\xA0\x42\x04\x02" (String.sub cbytes h.hlen h.data_len));
  let refused what file parse =
    check ut (sprintf "UT10 %s on the cyclic list" what) (fun () ->
        let expected = { (ctx S.Analyze) with S.file; library = "<unknown>"; segment = "<unknown>" } in
        expect_refused what expected reason parse) in
  refused "parse_channel" "<channel>" (fun () -> at_value cbytes Analyze.parse_channel);
  refused "parse_string" "<string>" (fun () -> Analyze.parse_string cbytes);
  refused "Make" "<input>" (fun () -> Legacy.parse (cursor cbytes));
  refused "parse_channel on a pipe" "<channel>" (fun () -> with_pipe cbytes Analyze.parse_channel);
  (* the counted route with cycles=false, votour's, admits the same graph *)
  check ut "UT10 the cyclic list through the counted route with cycles=false" (fun () ->
      let _, counts = Analyze.parse_string_with_counts { (ctx S.Analyze) with S.cycles = false } cbytes in
      eq_int "the bytes read" (String.length cbytes) counts.S.bytes;
      eq_int "the shared items" 1 counts.S.lookups)

let () =
  if Array.length Sys.argv = 2 && String.equal Sys.argv.(1) ut8_flag then
    exit (match ut8_child () with
        | code -> code
        | exception e -> prerr_endline ("UT8 child: " ^ Printexc.to_string e); 2)
  else
    run_tests __FILE__ (open_log_out_ch __FILE__) [
      ut_test "UT1 each accepted marshal code, against Marshal.from_channel" ut1;
      ut_test "UT2 each refused item and disallowed tag, each length bound at its limit" ut2;
      ut_test "UT3 header and framing checks 1-9, in order" (fun ut -> run_rows ut "UT3" (ut3_rows ()));
      ut_test "UT4 three-colour cycle detection" ut4;
      ut_test "UT5 a chain 1,000,000 deep" ut5;
      ut_test "UT6 differential oracle on Dep snapshots" ut6;
      ut_test "UT7 chunked binding digest and input window invariant" ut7;
      mk_test "UT8 forward blocks built by Analyze.instantiate" (TestCase ut8);
      ut_test "UT9 32-bit runtime rules" ut9;
      ut_test "UT10 Analyze.parse_channel and parse_string with their stock signatures" ut10;
    ]
