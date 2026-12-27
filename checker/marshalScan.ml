(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(* The scan of one marshalled value of a .vo segment. This file holds the
   item decoder (including 32-bit vs 64-bit runtime rules), the three-colour
   cycle state, the disallowed-item rules, the header and framing checks,
   the binding digest, the refusal [Load_refused] and its text, and which
   grammar each load route reads ([grammar_of_route]). Elsewhere:
   CheckLibrary holds the validated route's stock texts and its digest
   compare, the binding digest's compare, the changed-table refusal and the
   [-d checker-scan] trace lines; Coqchk_main prints the refusal
   ([explain_exn]); Check_closure and Coqchk_main let it pass through their
   statement-report handlers. The layout of the stream is OCaml 4.14's
   (runtime/caml/intext.h, runtime/intern.c). *)

type grammar =
| Analyze
| Marshal

type route =
| Rec
| Dep_validated
| Dep
| Challenge

let grammar_of_route = function
| Rec | Dep_validated -> Analyze
| Dep | Challenge -> Marshal

type site =
| Decode
| Intern_scan

type context = {
  file : string;
  library : string;
  segment : string;
  route : route;
  site : site;
  cycles : bool;
}

(* Refusals *)

type refusal = {
  r_file : string;
  r_library : string;
  r_segment : string;
  r_reason : string;
}

exception Load_refused of refusal

let refusal_text r =
  Printf.sprintf "Corrupted file \"%s\": library %s, segment %s: %s. Try to rebuild it."
    r.r_file r.r_library r.r_segment r.r_reason

(* One [Pp.str], with no break hint: the formatter keeps the whole text on
   the line of the fatal prefix, where diagnostic consumers read it. The
   handler is what gives the exception the exit code 1. *)
let () = CErrors.register_handler (function
  | Load_refused r -> Some (Pp.str (refusal_text r))
  | _ -> None)

let is_load_refusal = function
| Load_refused _ -> true
| _ -> false

let refuse ctx reason =
  raise (Load_refused {
      r_file = ctx.file; r_library = ctx.library; r_segment = ctx.segment;
      r_reason = reason })

(* A refusal stock already makes, in stock's words (header checks 1-3 and
   OCaml's [intern_rec] messages). On the [Marshal] grammar, the text of
   [System.marshal_in] for the same failure of [Marshal.from_channel]. On
   the [Analyze] grammar, a [Failure], which [CheckLibrary.marshal_in_at]
   turns into [Corrupted file "<f>"], matching stock, as it does every
   non-critical exception of the parse but [Load_refused]. *)
let stock ctx g msg = match g with
| Marshal -> System.error_corrupted ctx.file msg
| Analyze -> failwith msg

(* Runtime-dependent rules (32-bit vs 64-bit) *)

type runtime = {
  word_size : int;
  max_int : int;
}

let running = { word_size = Sys.word_size; max_int }

(* Each runtime-dependent rule is one of these functions of the runtime,
   called where the scan checks the header or item rule that depends on
   word size or [max_int] (the value size limit: at the header on
   [Marshal]; at each string and at the end of the value on [Analyze]),
   except one: the size of a CODE_BLOCK32 item, read byte by byte where
   [Make.item] reads that code, so that its header word is never formed as
   one [int]. Every other header and item rule holds on both runtimes. *)

let[@inline] wide rt = Int.equal rt.word_size 64

let word_bytes rt = rt.word_size / 8

(* The heap words [intern_rec] allocates for a string of [len] bytes, a
   double, a float array of [n] doubles and a [_j] custom block
   (runtime/intern.c). A string's, on 64 bits, divides by the constant 8
   rather than by [word_bytes rt]. *)
let[@inline] string_words rt len =
  if wide rt then 1 + (len + 8) / 8 else 1 + (len + word_bytes rt) / word_bytes rt

let double_words rt = 1 + 8 / word_bytes rt

let float_array_words rt n = 1 + n * (8 / word_bytes rt)

let custom_j_words rt = 2 + 8 / word_bytes rt

(* Accepted custom blocks: none on 64 bits; on 32 bits, where [Uint63.t] is
   an [Int64.t] (kernel/uint63_31.ml), the [_j] block that runtime/ints.c
   writes, CODE_CUSTOM_FIXED and 8 bytes. *)
let honest_custom rt ~code ~id =
  not (wide rt) && Int.equal code 0x19 && String.equal id "_j"

(* What a 32-bit runtime says of a code that only a 64-bit one reads
   (runtime/intern.c compiles those cases only under ARCH_SIXTYFOUR). *)
let[@inline] unread_code rt code =
  if wide rt then None
  else match code with
  | 0x03 -> Some "input_value: integer too large"
  | 0x13 | 0x14 | 0x15 | 0x16 | 0x17 -> Some "input_value: ill-formed message"
  | _ -> None

(* Header check 3: the big magic, which a 32-bit runtime refuses in its own
   words. *)
let rule_big_header ctx g rt =
  if not (wide rt) then
    stock ctx g "input_value: object too large to be read back on a 32-bit platform"

(* The offset of the small header's word size field that the runtime
   reads (header check 8). *)
let small_words_offset rt = if wide rt then 16 else 12

let[@inline] int_holds rt v = Int64.compare v (Int64.of_int rt.max_int) <= 0

(* Each field of the small header that the grammar reads ([Marshal]: the
   data length, the object count and the word size; [Analyze]: the object
   count), unsigned on 4 bytes, is an int of the runtime: above its
   [max_int] it is refused before any header check compares it. The big
   header, read on 64 bits only, has 8-byte fields: header checks 4 and 5
   compare its data length and object count as [Int64]s, and header
   check 8 compares its word size saturated at [max_int]. *)
let rule_header_ints ctx g rt ~data_len ~objects ~words =
  let fits what v =
    if not (int_holds rt v) then
      refuse ctx (Printf.sprintf "its marshal header declares %Lu %s, more than this runtime's int holds"
                    v what)
  in
  match g with
  | Marshal -> fits "data bytes" data_len; fits "objects" objects; fits "heap words" words
  | Analyze -> fits "objects" objects

(* An unsigned 4-byte field of the item at [at] (the offset of
   CODE_SHARED32, the length of CODE_STRING32 and CODE_DOUBLE_ARRAY32),
   refused above the runtime's [max_int] before any rule compares it. *)
let[@inline] rule_item_int ctx rt ~at v =
  if not (int_holds rt v) then
    refuse ctx (Printf.sprintf "an item at byte %d declares %Lu, more than this runtime's int holds"
                  at v)

(* The most bytes a value may take, its 16-byte digest included on the
   [Analyze] grammar: on 32 bits, Sys.max_string_length (Max_wosize,
   2^22 - 1 words of 4 bytes, less one byte), which a snapshot of the value
   must fit; no limit on 64 bits. *)
let[@inline] value_limit rt = if wide rt then None else Some 16_777_211

(* [m >= 0] in decimal, its digits in groups of three separated by commas:
   the limit as the refusals print it. *)
let with_commas m =
  let s = string_of_int m in
  let b = Buffer.create 16 in
  String.iteri (fun i c ->
      if i > 0 && Int.equal ((String.length s - i) mod 3) 0 then Buffer.add_char b ',';
      Buffer.add_char b c) s;
  Buffer.contents b

(* [n] is the value's size, or with [~at_least] a lower bound of it, as the
   refusal then says. *)
let[@inline] rule_value_size ctx rt ~at_least n = match value_limit rt with
| Some m when n > m ->
  refuse ctx (Printf.sprintf "its marshal value is %s%d bytes, more than a 32-bit rocqchk can hold (%s)"
                (if at_least then "at least " else "") n (with_commas m))
| Some _ | None -> ()

(* On the [Analyze] grammar, whose value's size is known only at its end:
   a header object count above the same limit, each object taking at least
   one byte of the value, refused at the header, before the colour state
   and the graph it sizes. *)
let rule_object_limit ctx rt objects = match value_limit rt with
| Some m when Int64.compare objects (Int64.of_int m) > 0 ->
  refuse ctx (Printf.sprintf "its marshal header declares %Lu objects, more than a 32-bit rocqchk can hold (%s)"
                objects (with_commas m))
| Some _ | None -> ()

(* The size on the [Analyze] grammar: the bytes of the value up to [upto]
   and the 16 of the digest after it. Checked at the end of the value, where
   that is the value's size, and, before its bytes are read, at the end of
   each string ([~at_least]), whose bytes the validated decode keeps in
   one string ([Make.take_string]) that cannot hold more: the value then
   takes at least that many bytes. [Marshal] checked the value's size at
   its header. *)
let[@inline] rule_analyze_size ctx g rt ~at_least ~upto = match g with
| Analyze -> rule_value_size ctx rt ~at_least (if upto > max_int - 16 then max_int else upto + 16)
| Marshal -> ()

(* Counts *)

type counts = {
  bytes : int;
  objects : int;
  edges : int;
  lookups : int;
  words : int;
}

(* The binding digest *)

let chunk_size = 65536

(* The MD5s of consecutive chunks, concatenated; [chunks_digest] is the
   binding digest. [binding_digest] and the channel reader of [scan_channel]
   both build it through [add_chunk], so they agree by construction. *)
let add_chunk acc b off len = Buffer.add_string acc (Digest.subbytes b off len)

let chunks_digest acc = Digest.string (Buffer.contents acc)

let binding_digest b ~pos ~len =
  if pos < 0 || len < 0 || pos > Bytes.length b - len then
    invalid_arg "MarshalScan.binding_digest";
  let acc = Buffer.create (16 * (len / chunk_size + 1)) in
  let off = ref 0 in
  while !off < len do
    add_chunk acc b (pos + !off) (min chunk_size (len - !off));
    off := !off + chunk_size
  done;
  chunks_digest acc

(* The header and framing checks 1-9 that the comments below cite: see the .mli. *)

let magic_small = 0x8495A6BEl
let magic_big = 0x8495A6BFl

type header = {
  hlen : int;           (* 20 or 32 *)
  h_data_len : int;     (* [Marshal]: as declared (header check 4 bounds it); [Analyze]: not read *)
  h_objects : int;      (* bounded by header check 5 *)
  h_words : int;        (* [Marshal]: as declared, [max_int] when it does not fit; [Analyze]: not read *)
  h_words_declared : int64;  (* the declared word size, unsigned, for header check 8's text *)
}

let unsigned32 b off = Int64.logand (Int64.of_int32 (Bytes.get_int32_be b off)) 0xFFFFFFFFL

(* An unsigned 64-bit field as an [int], [max_int] when it does not fit: every
   such field is compared with a count that does. *)
let saturate v =
  if Int64.compare v 0L < 0 || Int64.compare v (Int64.of_int max_int) > 0 then max_int
  else Int64.to_int v

(* Reads and checks the header of a value whose stream holds [remaining]
   bytes from the header's first byte, into the first 20 or 32 bytes of [b]
   (32 bytes long), with the rules of the runtime [rt]. [fill b off len]
   puts at most [len] next bytes of the stream at [off] of [b] and says how
   many; fewer means the stream ended. Header checks 1-5 run in order, which
   is [caml_input_val]'s: 20 bytes, then 12 more for a big magic, then the
   magic, then the fields. Exactly the header's bytes are taken from the
   stream. *)
let read_header ctx g rt ~remaining ~fill b =
  let n = fill b 0 (min 20 remaining) in
  (* header check 1 *)
  if n = 0 then stock ctx g "premature end of file";
  (* header check 2 *)
  if n < 20 then stock ctx g "input_value: truncated object";
  let magic = Bytes.get_int32_be b 0 in
  let big = Int32.equal magic magic_big in
  if big && fill b 20 (min 12 (remaining - 20)) < 12 then
    stock ctx g "input_value: truncated object";
  (* header check 3: the magic of OCaml 5.1's compressed values, 0x8495A6BD,
     is one of these *)
  if not big && not (Int32.equal magic magic_small) then stock ctx g "input_value: bad object";
  if big then rule_big_header ctx g rt;
  let hlen, data_len, objects, words =
    if big then 32, Bytes.get_int64_be b 8, Bytes.get_int64_be b 16, Bytes.get_int64_be b 24
    else 20, unsigned32 b 4, unsigned32 b 8, unsigned32 b (small_words_offset rt)
  in
  if not big then rule_header_ints ctx g rt ~data_len ~objects ~words;
  let after = remaining - hlen in
  let h_objects = match g with
  | Marshal ->
    (* header check 4 *)
    if Int64.compare data_len 0L < 0 || Int64.compare data_len (Int64.of_int after) > 0 then
      refuse ctx (Printf.sprintf
                    "its marshal header declares %Lu data bytes, more than the %d bytes left in the file"
                    data_len after);
    rule_value_size ctx rt ~at_least:false (hlen + Int64.to_int data_len);
    (* header check 5 *)
    if Int64.compare objects 0L < 0 || Int64.compare objects data_len > 0 then
      refuse ctx (Printf.sprintf
                    "its marshal header declares %Lu objects, more than its %Lu data bytes can hold"
                    objects data_len);
    Int64.to_int objects
  | Analyze ->
    rule_object_limit ctx rt objects;
    (* header check 5 *)
    if Int64.compare objects 0L < 0 || Int64.compare objects (Int64.of_int after) > 0 then
      refuse ctx (Printf.sprintf
                    "its marshal header declares %Lu objects, more than the %d bytes after the header can hold"
                    objects after);
    Int64.to_int objects
  in
  { hlen; h_data_len = saturate data_len; h_objects; h_words = saturate words; h_words_declared = words }

(* The item-level scan *)

type window = {
  buf : Bytes.t;
  mutable lo : int;
  mutable hi : int;
}

(* The window's rule, [0 <= lo <= hi <= Bytes.length buf]: the bytes from
   [lo] to [hi] are in the buffer. *)
let[@inline] in_buffer w = 0 <= w.lo && w.lo <= w.hi && w.hi <= Bytes.length w.buf

(* [refill src], the input's refill of the window [w] where the scan needs
   a byte and [w.lo = w.hi], then the window's rule with that byte in it:
   the scan reads the window in place with no bound check of its own, so a
   refill that breaks the rule raises [Invalid_argument] here, once per
   refill. *)
let[@inline] refill_window refill src w =
  refill src;
  if not (w.lo < w.hi && in_buffer w) then
    invalid_arg "MarshalScan: Input.refill"

(* Moves [w] past the input's [n] next bytes, refilling it where reads of
   those bytes would, so that a channel's chunks, and the binding digest
   built from them, are the same; [End_of_file] when the input ends
   first. *)
let[@inline] advance refill src w n =
  let left = ref n in
  while !left > 0 do
    if w.lo >= w.hi then refill_window refill src w;
    let k = Stdlib.Int.min !left (w.hi - w.lo) in
    w.lo <- w.lo + k;
    left := !left - k
  done

module type Input =
sig
  type t
  val window : t -> window
  val refill : t -> unit
end

type item =
| Int of int
| Shared of int
| Atom of int
| Block of int * int * int
| String of int * string
| Double of int * float
| Float_array of int * int
| Custom of int * int64

(* The kind of the item [Make.step] read, whose numbers are in the scan's
   [it_*] fields: the scan alone ([Make.run]) builds no [item]; [Make.next]
   makes one from these. *)
type kind =
| K_int
| K_shared
| K_atom
| K_block
| K_string
| K_double
| K_float_array
| K_custom

(* The colour of each object index, one byte each. A double and an accepted
   forward block are told apart from other black objects for the
   forward-block field rule; a grey forward block is one whose field passed
   that rule. *)
let white = '\000'
let grey = '\001'
let grey_forward = '\002'
let black = '\003'
let black_double = '\004'
let black_forward = '\005'

let tag_limit = Obj.last_non_constant_constructor_tag

(* An identifier is printed escaped and cut, so that a crafted one can
   neither break the refusal's line nor make it long. *)
let id_print_max = 64

(* The index [count - o] that a shared item of offset [o] names, in
   decimal: from [o64], the offset as read, unsigned, when given (a
   CODE_SHARED64 offset may pass [max_int], and the index is then negative
   and up to 20 digits long), else from [o]. *)
let named_index count o o64 = match o64 with
| None -> string_of_int (count - o)
| Some v ->
  let c = Int64.of_int count in
  if Int64.unsigned_compare v c <= 0 then Int64.to_string (Int64.sub c v)
  else Printf.sprintf "-%Lu" (Int64.sub v c)

(* The annotations ask flambda (for example OCaml 4.14 with
   ocaml-option-flambda, built by [dune build -p], whose release profile
   adds -O3 -unbox-closures) to inline the functor at each application
   ([@@inline]), and [step], [item] and most functions they call on the
   common items ([@inline]), so that each input's scan can be one loop
   with no OCaml call for each item: such a call saves every live
   register, and an item is a few bytes. Without flambda the functor is
   not inlined, and [I.refill] and [I.window] are calls through its
   argument. *)
module Make (I : Input) =
struct

  type t = {
    ctx : context;
    grammar : grammar;
    rt : runtime;
    keep : bool;
    src : I.t;
    win : window;  (* [I.window src]: the bytes the scan reads in place *)
    header : header;
    limit : int;  (* the byte, from the header's first, that no item may read *)
    mutable pos : int;  (* bytes read, from the header's first *)
    state : Bytes.t;  (* from [ScanPool.state_pool]; its first [h_objects] bytes are the colours *)
    mutable count : int;
    mutable words : int;
    mutable edges : int;
    mutable lookups : int;
    (* The stack, from [ScanPool.stack_pool]: object index (-1 for the
       frame of the root) and fields left. [pending] is the sum of the
       fields left, each of which needs at least one more byte. *)
    mutable s_index : ScanPool.frames;
    mutable s_left : ScanPool.frames;
    mutable sp : int;
    mutable pending : int;
    (* The forward block whose field the next item is, and its byte, or -1;
       [new_forward] says that the block just read is a forward block that
       is accepted if its field is right. *)
    mutable forward : int;
    mutable forward_at : int;
    mutable new_forward : bool;
    (* The numbers of the item [step] read last, which [next] makes its
       [item] of: [it_index] the new object's index or a shared item's
       target; [it_value] an int's value, an atom's or a block's tag, or a
       float array's length; [it_size] a block's size; with [keep],
       [it_string] a string's bytes and [it_double] a double's value;
       [it_bits] a [_j] block's value. *)
    mutable it_index : int;
    mutable it_value : int;
    mutable it_size : int;
    mutable it_string : string;
    mutable it_double : float;
    mutable it_bits : int64;
  }

  (* Puts at most [len] next bytes of the input at [off] of [b], fewer only
     at the end of the input, and says how many. *)
  let fill src w b off len =
    let rec go k =
      if Int.equal k len then k
      else if w.lo < w.hi || (match refill_window I.refill src w with () -> true | exception End_of_file -> false) then begin
        let n = Stdlib.Int.min (len - k) (w.hi - w.lo) in
        Bytes.blit w.buf w.lo b (off + k) n;
        w.lo <- w.lo + n;
        go (k + n)
      end
      else k
    in
    go 0

  (* [start] with the rules of the runtime [rt], which only [scan_string]
     chooses. It checks the window's rule once, on the window the scan
     starts with, which may be empty ([lo = hi]); [refill_window] checks it
     after each refill. *)
  let start_with rt ctx grammar ~keep src ~remaining =
    if remaining < 0 then invalid_arg "MarshalScan.Make.start";
    let win = I.window src in
    if not (in_buffer win) then
      invalid_arg "MarshalScan: Input.window";
    let header = read_header ctx grammar rt ~remaining ~fill:(fill src win) (Bytes.create 32) in
    let limit = match grammar with
    | Marshal -> header.hlen + header.h_data_len
    | Analyze -> remaining
    in
    (* sized by [h_objects] only now that header check 5 has bounded it *)
    let state = ScanPool.take ScanPool.state_pool header.h_objects in
    Bytes.fill state 0 header.h_objects white;
    let s_index, s_left = ScanPool.take ScanPool.stack_pool 64 in
    s_index.{0} <- -1;
    s_left.{0} <- 1;
    { ctx; grammar; rt; keep; src; win; header; limit; pos = header.hlen; state;
      count = 0; words = 0; edges = 0; lookups = 0;
      s_index; s_left; sp = 1; pending = 1;
      forward = -1; forward_at = 0; new_forward = false;
      it_index = 0; it_value = 0; it_size = 0; it_string = ""; it_double = 0.; it_bits = 0L }

  let start ctx grammar ~keep src ~remaining = start_with running ctx grammar ~keep src ~remaining

  let objects st = st.header.h_objects

  let finished st = Int.equal st.sp 0

  (* Header check 6: an item needs a byte past the data. *)
  let[@inline] need st n =
    if n > st.limit - st.pos then match st.grammar with
    | Marshal ->
      refuse st.ctx (Printf.sprintf "its marshal data runs past the %d bytes its header declares"
                       st.header.h_data_len)
    | Analyze -> stock st.ctx st.grammar "input_value: truncated object"

  (* The next byte, read in place: [buf]'s bytes from [lo] to [hi] are in
     the buffer (the window's rule, which [start_with] checks on the window
     the scan starts with and [refill_window] after each refill), so the
     read needs no bound check of its own. *)
  let[@inline] byte st =
    let w = st.win in
    if w.lo >= w.hi then refill_window I.refill st.src w;
    let c = Char.code (Bytes.unsafe_get w.buf w.lo) in
    w.lo <- w.lo + 1;
    st.pos <- st.pos + 1;
    c

  let skip st n =
    advance I.refill st.src st.win n;
    st.pos <- st.pos + n

  (* An unsigned big-endian number on [n] bytes, [max_int] when it does not
     fit: every such number is a length or an offset that a bound compares. *)
  let[@inline] uint st n =
    need st n;
    let acc = ref 0 in
    for _ = 1 to n do
      let c = byte st in
      acc := if !acc > max_int lsr 8 then max_int else (!acc lsl 8) lor c
    done;
    !acc

  (* An unsigned 4-byte field of the item at [at], read as an [Int64],
     which holds it on every runtime, then bounded to the runtime's
     [max_int] ([rule_item_int]). Its two halves are [int]s on every runtime. *)
  let[@inline] uint32 st ~at =
    need st 4;
    let b0 = byte st in
    let b1 = byte st in
    let b2 = byte st in
    let b3 = byte st in
    let v = Int64.logor (Int64.shift_left (Int64.of_int ((b0 lsl 8) lor b1)) 16)
        (Int64.of_int ((b2 lsl 8) lor b3)) in
    rule_item_int st.ctx st.rt ~at v;
    Int64.to_int v

  (* Signed, as [Analyze] reads them; [INT64] keeps its low 63 bits, as
     [Val_long] and stock [Analyze] do. *)
  let[@inline] sint st n =
    need st n;
    let acc = ref 0 in
    for _ = 1 to n do acc := (!acc lsl 8) lor byte st done;
    let bits = 8 * n in
    if bits < Sys.int_size && !acc land (1 lsl (bits - 1)) <> 0 then !acc lor ((-1) lsl bits)
    else !acc

  let int64_bits st ~little =
    need st 8;
    let v = ref 0L in
    for k = 0 to 7 do
      let c = Int64.of_int (byte st) in
      v := if little then Int64.logor !v (Int64.shift_left c (8 * k))
        else Int64.logor (Int64.shift_left !v 8) c
    done;
    !v

  (* The bytes left that a new item can use: those before the limit, less
     one for each field still owed. *)
  let room st = Stdlib.Int.max 0 (st.limit - st.pos - st.pending)

  (* A block declares more fields than the bytes left can hold. *)
  let[@inline] bound_fields st ~at n =
    let r = room st in
    if n > r then
      refuse st.ctx (Printf.sprintf
                       "an item at byte %d declares %d fields, more than the %d bytes left can hold"
                       at n r)

  (* A string or a float array declares more bytes than are left. *)
  let[@inline] bound_bytes st ~at n =
    let r = room st in
    if n > 0 && n > r then
      refuse st.ctx (Printf.sprintf "an item at byte %d declares %d bytes, more than the %d bytes left"
                       at n r)

  (* Header checks 7-9: all three on the [Marshal] grammar; header check 7
     alone on [Analyze]. [final]: the value has ended. Checks 7 and 8
     refuse a count at the allocation that takes it past the header's, and
     a count below the header's when the value ends; check 9 runs only
     when the value ends. Each call runs its checks in check order. *)
  let rule_counts st ~final =
    let h = st.header in
    (* header check 7 *)
    if st.count > h.h_objects || (final && st.count < h.h_objects) then
      refuse st.ctx (Printf.sprintf "its marshal header declares %d objects and its data holds %d"
                       h.h_objects st.count);
    match st.grammar with
    | Analyze -> ()
    | Marshal ->
      (* header check 8 *)
      if st.words > h.h_words || (final && st.words < h.h_words) then
        refuse st.ctx (Printf.sprintf "its marshal header declares %Lu heap words and its data needs %d"
                         h.h_words_declared st.words);
      (* header check 9 *)
      if final && st.pos < st.limit then
        refuse st.ctx (Printf.sprintf "its marshal header declares %d data bytes and its value ends after %d"
                         h.h_data_len (st.pos - h.hlen))

  (* A new object: its index is the count before it. A count above the
     header's is refused by header check 7 before the state is written. *)
  let[@inline] alloc st ~words colour =
    let i = st.count in
    st.count <- i + 1;
    st.words <- st.words + words;
    (* the root fills no object's field: every other object is a tree edge *)
    if st.sp > 1 then st.edges <- st.edges + 1;
    rule_counts st ~final:false;
    Bytes.set st.state i colour;
    i

  (* A marshal code the [Analyze] grammar does not handle. *)
  let refuse_code st ~at ~code =
    refuse st.ctx (Printf.sprintf
                     "an item at byte %d has the marshal code 0x%02x, which a checked library cannot hold"
                     at code)

  (* Block tag rule: a block tag above the runtime's last constructor tag,
     except a forward block of size 1, whose field [check_forward] reads.
     Returns whether the block is such a forward block. *)
  let rule_tag st ~at ~tag ~size =
    if tag <= tag_limit then false
    else if Int.equal tag Obj.forward_tag && Int.equal size 1 then true
    else
      refuse st.ctx (Printf.sprintf
                       "an item at byte %d is a block with tag %d and size %d, which no library holds"
                       at tag size)

  (* Forward-block field rule: a double, a forward block that [rule_tag]
     accepts, or a shared item naming one of these. The item just read is
     of kind [kind]. *)
  let check_forward st kind =
    let ok = match kind with
    | K_double -> true
    | K_block -> st.new_forward
    | K_shared ->
      let c = Bytes.get st.state st.it_index in
      Char.equal c black_double || Char.equal c black_forward
    | K_int | K_atom | K_string | K_float_array | K_custom -> false
    in
    if not ok then
      refuse st.ctx (Printf.sprintf
                       "an item at byte %d is a forward block whose field is not a double or a forward block, which no library holds"
                       st.forward_at);
    Bytes.set st.state st.forward grey_forward;
    st.forward <- -1

  (* Code and infix pointers are never present in checked libraries. *)
  let rule_pointer st ~at ~infix =
    refuse st.ctx (Printf.sprintf "an item at byte %d is %s, which no library holds"
                     at (if infix then "an infix pointer" else "a code pointer"))

  (* Custom blocks outside the accepted set ([honest_custom]). *)
  let rule_custom st ~at ~id =
    let shown =
      if String.length id > id_print_max then String.escaped (String.sub id 0 id_print_max) ^ "..."
      else String.escaped id
    in
    refuse st.ctx (Printf.sprintf "an item at byte %d is a custom block %s, which no library holds"
                     at shown)

  (* Float arrays: on [Marshal], a float array of length 0 is refused; on
     [Analyze], which has no float array, the code itself is refused.
     Returns the length. *)
  let rule_float_array st ~at ~code ~len_bytes =
    (match st.grammar with
     | Analyze -> refuse_code st ~at ~code
     | Marshal -> ());
    let n = if Int.equal len_bytes 4 then uint32 st ~at else uint st len_bytes in
    if Int.equal n 0 then
      refuse st.ctx (Printf.sprintf "an item at byte %d is a float array of length 0, which no library holds"
                       at);
    n

  (* Shared item and colour rule: the item at [at]
     names the object [count - o], [o] its offset as read, but a
     CODE_SHARED64 offset above [max_int], passed as [max_int]; [o64], given
     for that code alone, is the offset as read, unsigned, for the
     refusal's text. *)
  let[@inline] shared st ~at ?o64 o =
    if Int.equal o 0 || o > st.count
       || (match st.grammar with Marshal -> Int.equal st.header.h_objects 0 | Analyze -> false)
    then
      refuse st.ctx (Printf.sprintf "object %s named at byte %d is not one of the %d objects before it"
                       (named_index st.count o o64) at st.count);
    let t = st.count - o in
    st.lookups <- st.lookups + 1;
    st.edges <- st.edges + 1;
    let c = Bytes.get st.state t in
    if st.ctx.cycles && (Char.equal c grey || Char.equal c grey_forward) then
      refuse st.ctx (Printf.sprintf
                       "its value holds a cycle: the item at byte %d refers back to object %d, which contains it"
                       at t);
    st.it_index <- t;
    K_shared

  let[@inline] block st ~at ~tag ~size =
    let forward = rule_tag st ~at ~tag ~size in
    st.it_value <- tag;
    if Int.equal size 0 then K_atom
    else begin
      bound_fields st ~at size;
      let i = alloc st ~words:(1 + size) grey in
      st.new_forward <- forward;
      st.it_index <- i;
      st.it_size <- size;
      K_block
    end

  (* [len] next bytes as a string. *)
  let take_string st len =
    let b = Bytes.create len in
    if fill st.src st.win b 0 len < len then raise End_of_file;
    st.pos <- st.pos + len;
    Bytes.unsafe_to_string b

  let[@inline] string st ~at len =
    bound_bytes st ~at len;
    let i = alloc st ~words:(string_words st.rt len) black in
    rule_analyze_size st.ctx st.grammar st.rt ~at_least:true ~upto:(st.pos + len);
    st.it_index <- i;
    if st.keep then st.it_string <- take_string st len else skip st len;
    K_string

  let[@inline] double st ~little =
    need st 8;
    let i = alloc st ~words:(double_words st.rt) black_double in
    st.it_index <- i;
    if st.keep then st.it_double <- Int64.float_of_bits (int64_bits st ~little) else skip st 8;
    K_double

  let float_array st ~at ~code ~len_bytes =
    let n = rule_float_array st ~at ~code ~len_bytes in
    bound_bytes st ~at (if n > max_int / 8 then max_int else 8 * n);
    let i = alloc st ~words:(float_array_words st.rt n) black in
    skip st (8 * n);
    st.it_index <- i;
    st.it_value <- n;
    K_float_array

  (* The identifier of a custom item, up to its NUL, which must come before
     the limit; at most [id_print_max + 1] of its bytes are kept. *)
  let identifier st =
    let b = Buffer.create 16 in
    let rec go () =
      need st 1;
      match byte st with
      | 0 -> Buffer.contents b
      | c -> if Buffer.length b <= id_print_max then Buffer.add_char b (Char.chr c); go ()
    in
    go ()

  (* A [_j] block: a new object and its 8 bytes. *)
  let custom_j st =
    need st 8;
    let i = alloc st ~words:(custom_j_words st.rt) black in
    st.it_index <- i;
    st.it_bits <- int64_bits st ~little:false;
    K_custom

  let custom st ~at ~code =
    let id = identifier st in
    if honest_custom st.rt ~code ~id then custom_j st else rule_custom st ~at ~id

  let[@inline] int st v =
    st.it_value <- v;
    K_int

  (* One item, by its marshal code: its kind, its numbers in the [it_*]
     fields. *)
  let[@inline] item st ~at =
    need st 1;
    let code = byte st in
    (* On a 32-bit runtime, the codes only a 64-bit one reads *)
    (match unread_code st.rt code with
     | Some text -> stock st.ctx st.grammar text
     | None -> ());
    if code >= 0x80 then block st ~at ~tag:(code land 0xF) ~size:((code lsr 4) land 0x7)
    else if code >= 0x40 then int st (code land 0x3F)
    else if code >= 0x20 then string st ~at (code land 0x1F)
    else match code with
    | 0x00 -> int st (sint st 1)
    | 0x01 -> int st (sint st 2)
    | 0x02 -> int st (sint st 4)
    | 0x03 -> int st (sint st 8)
    | 0x04 -> shared st ~at (uint st 1)
    | 0x05 -> shared st ~at (uint st 2)
    | 0x06 -> shared st ~at (uint32 st ~at)
    | 0x14 ->
      (match st.grammar with
       | Analyze -> refuse_code st ~at ~code
       | Marshal ->
         let o64 = int64_bits st ~little:false in
         shared st ~at ~o64 (saturate o64))
    | 0x08 ->
      (* Size of a CODE_BLOCK32 header: the header word, tag in its
         low byte and size above bit 10, is not formed as one [int], since
         a block of 2^20 fields or more has a header word above a 32-bit
         runtime's [max_int] (runtime/extern.c); its size, 22 bits, is an
         int of every runtime. *)
      need st 4;
      let b0 = byte st in
      let b1 = byte st in
      let b2 = byte st in
      let tag = byte st in
      block st ~at ~tag ~size:((b0 lsl 14) lor (b1 lsl 6) lor (b2 lsr 2))
    | 0x13 ->
      need st 8;
      let hi = uint st 4 in
      let lo = uint st 4 in
      block st ~at ~tag:(lo land 0xFF) ~size:((hi lsl 22) lor (lo lsr 10))
    | 0x09 -> string st ~at (uint st 1)
    | 0x0A -> string st ~at (uint32 st ~at)
    | 0x15 ->
      (match st.grammar with
       | Analyze -> refuse_code st ~at ~code
       | Marshal -> string st ~at (uint st 8))
    | 0x0B -> double st ~little:false
    | 0x0C -> double st ~little:true
    | 0x0D | 0x0E -> float_array st ~at ~code ~len_bytes:1
    | 0x07 | 0x0F -> float_array st ~at ~code ~len_bytes:4
    | 0x16 | 0x17 -> float_array st ~at ~code ~len_bytes:8
    | 0x10 -> rule_pointer st ~at ~infix:false
    | 0x11 -> rule_pointer st ~at ~infix:true
    | 0x12 | 0x18 | 0x19 -> custom st ~at ~code
    | _ ->
      (match st.grammar with
       | Analyze -> refuse_code st ~at ~code
       | Marshal -> stock st.ctx st.grammar "input_value: ill-formed message")

  let[@inline] push st i size =
    if Int.equal st.sp (Bigarray.Array1.dim st.s_index) then begin
      st.s_index <- ScanPool.grow_frames st.s_index st.sp;
      st.s_left <- ScanPool.grow_frames st.s_left st.sp
    end;
    st.s_index.{st.sp} <- i;
    st.s_left.{st.sp} <- size;
    st.sp <- st.sp + 1;
    st.pending <- st.pending + size

  (* Every object whose last field's subtree is read turns black. *)
  let pop_finished st =
    while st.sp > 0 && Int.equal st.s_left.{st.sp - 1} 0 do
      let i = st.s_index.{st.sp - 1} in
      if i >= 0 then
        Bytes.set st.state i
          (if Char.equal (Bytes.get st.state i) grey_forward then black_forward else black);
      st.sp <- st.sp - 1
    done

  (* The next item of the walk, after its checks: its kind, its numbers in
     the [it_*] fields. *)
  let[@inline] step st =
    let top = st.sp - 1 in
    st.s_left.{top} <- st.s_left.{top} - 1;
    st.pending <- st.pending - 1;
    let at = st.pos in
    st.new_forward <- false;
    let kind = item st ~at in
    if st.forward >= 0 then check_forward st kind;
    (match kind with
     | K_block ->
       push st st.it_index st.it_size;
       if st.new_forward then begin st.forward <- st.it_index; st.forward_at <- at end
     | K_int | K_shared | K_atom | K_string | K_double | K_float_array | K_custom -> ());
    pop_finished st;
    kind

  let next st =
    if finished st then invalid_arg "MarshalScan.Make.next";
    match step st with
    | K_int -> Int st.it_value
    | K_shared -> Shared st.it_index
    | K_atom -> Atom st.it_value
    | K_block -> Block (st.it_index, st.it_value, st.it_size)
    | K_string -> String (st.it_index, st.it_string)
    | K_double -> Double (st.it_index, st.it_double)
    | K_float_array -> Float_array (st.it_index, st.it_value)
    | K_custom -> Custom (st.it_index, st.it_bits)

  (* The end of the value: header checks 7-9 on [Marshal], which checked
     the 32-bit value-size limit at the header; on [Analyze], header
     check 7, then that limit, with the 16 bytes of the digest that follow
     the value counted. The scan's buffers go back to their pools. *)
  let finish st =
    if not (finished st) then invalid_arg "MarshalScan.Make.finish";
    rule_counts st ~final:true;
    rule_analyze_size st.ctx st.grammar st.rt ~at_least:false ~upto:st.pos;
    ScanPool.give ScanPool.state_pool st.state;
    ScanPool.give ScanPool.stack_pool (st.s_index, st.s_left);
    { bytes = st.pos; objects = st.count; edges = st.edges; lookups = st.lookups;
      words = st.words }

  (* The scan alone, with the rules of the runtime [rt]: every item,
     nothing built. *)
  let run rt ctx grammar src ~remaining =
    let st = start_with rt ctx grammar ~keep:false src ~remaining in
    while not (finished st) do ignore (step st) done;
    finish st

end [@@inline]

(* Scans *)

module Bytes_input =
struct
  type t = window

  let make b ~pos ~len =
    if pos < 0 || len < 0 || pos > Bytes.length b - len then invalid_arg "MarshalScan.Bytes_input.make";
    { buf = b; lo = pos; hi = pos + len }

  let window w = w

  (* The window is the whole input. *)
  let refill _ = raise End_of_file
end

module Bytes_scan = Make (Bytes_input)

let scan_string ?(runtime = running) ctx g s ~pos =
  if pos < 0 || pos > String.length s then invalid_arg "MarshalScan.scan_string";
  let len = String.length s - pos in
  Bytes_scan.run runtime ctx g (Bytes_input.make (Bytes.unsafe_of_string s) ~pos ~len) ~remaining:len

(* Reads at most [len] bytes of [ic] at [off] of [b], fewer only at the end
   of the file, and says how many. *)
let input_upto ic b off len =
  let rec go n =
    if Int.equal n len then n
    else match input ic b (off + n) (len - n) with
    | 0 -> n
    | k -> go (n + k)
  in
  go 0

(* The channel's bytes from the value's first, in consecutive chunks of
   [chunk_size] bytes read into one buffer, from [ScanPool.chunk_pool],
   which is the window's; each chunk the scan has wholly consumed is added
   to the binding digest before the buffer is refilled. *)
module Channel_input =
struct
  type t = {
    ic : in_channel;
    win : window;        (* [buf] the chunk, [lo] its next byte, [hi] the bytes of it read *)
    mutable left : int;  (* the bytes of the file after the chunk, by its size *)
    mutable base : int;  (* the bytes consumed before the chunk *)
    chunks : Buffer.t;
  }

  let make ic ~left =
    { ic; win = { buf = ScanPool.take ScanPool.chunk_pool chunk_size; lo = 0; hi = 0 }; left; base = 0;
      chunks = Buffer.create 64 }

  let window r = r.win

  let refill r =
    let w = r.win in
    if w.hi > 0 then begin
      add_chunk r.chunks w.buf 0 w.hi;
      r.base <- r.base + w.hi
    end;
    let want = min chunk_size r.left in
    let n = input_upto r.ic w.buf 0 want in
    (* a short read is the file's end, before the size it was measured at *)
    r.left <- (if n < want then 0 else r.left - n);
    w.lo <- 0;
    w.hi <- n;
    if Int.equal n 0 then raise End_of_file

  let consumed r = r.base + r.win.lo

  let digest r =
    if r.win.lo > 0 then add_chunk r.chunks r.win.buf 0 r.win.lo;
    chunks_digest r.chunks

  let release r = ScanPool.give ScanPool.chunk_pool r.win.buf
end

module Channel_scan = Make (Channel_input)

(* A position before the file's start, which a crafted table of segments
   can give, has no bytes left, as a position at or past its end has. *)
let bytes_left ~pos ~size =
  if Int64.compare pos 0L < 0 then 0
  else
    let n = Int64.sub size pos in
    if Int64.compare n 0L < 0 then 0
    else if Int64.compare n (Int64.of_int max_int) > 0 then max_int
    else Int64.to_int n

(* A file that ends before the size it was measured at, inside the bytes
   the header declares: on [Marshal], what [Marshal.from_channel] says of a
   file shorter than its header; on [Analyze], [End_of_file], as stock's
   parse raises it. *)
let truncated ctx g f = match g with
| Analyze -> f ()
| Marshal ->
  try f () with End_of_file -> stock ctx g "input_value: truncated object"

let scan_channel ctx g ic ~pos ~size =
  let remaining = bytes_left ~pos ~size in
  LargeFile.seek_in ic pos;
  let src = Channel_input.make ic ~left:remaining in
  let c = truncated ctx g (fun () -> Channel_scan.run running ctx g src ~remaining) in
  (* On [Analyze], the range holds the 16 bytes of the digest after the
     value, read and not compared; fewer is [End_of_file], as stock's
     [Digest.input] raises it. *)
  (match g with
   | Analyze -> advance Channel_input.refill src (Channel_input.window src) 16
   | Marshal -> ());
  let len = Channel_input.consumed src in
  let digest = Channel_input.digest src in
  Channel_input.release src;
  (c, len, digest)

let with_snapshot_buffer n f =
  let b = ScanPool.take ScanPool.snapshot_pool n in
  let r = f b in
  ScanPool.give ScanPool.snapshot_pool b;
  r

let read_snapshot ctx ic ~pos ~size f =
  let remaining = bytes_left ~pos ~size in
  LargeFile.seek_in ic pos;
  let b = Bytes.create 32 in
  let h = read_header ctx Marshal running ~remaining ~fill:(input_upto ic) b in
  (* [h_data_len] is at most the bytes left in the file (header check 4); the channel
     is at the byte after the header, whose bytes [read_header] read once *)
  let len = h.hlen + h.h_data_len in
  with_snapshot_buffer len (fun snap ->
      Bytes.blit b 0 snap 0 h.hlen;
      truncated ctx Marshal (fun () -> really_input ic snap h.hlen h.h_data_len);
      f snap ~len)

let scan_snapshot ctx snap ~len =
  Bytes_scan.run running ctx Marshal (Bytes_input.make snap ~pos:0 ~len) ~remaining:len
