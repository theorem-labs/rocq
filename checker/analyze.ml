(** Memory reification *)

module LargeArray :
sig
  type 'a t
  val empty : 'a t
  val length : 'a t -> int
  val make : int -> 'a -> 'a t
  val get : 'a t -> int -> 'a
  val set : 'a t -> int -> 'a -> unit
end =
struct

  let max_length = Sys.max_array_length

  type 'a t = 'a array array * 'a array
  (** Invariants:
      - All subarrays of the left array have length [max_length].
      - The right array has length < [max_length].
  *)

  let empty = [||], [||]

  let length (vl, vr) =
    (max_length * Array.length vl) + Array.length vr

  let make n x =
    let k = n / max_length in
    let r = n mod max_length in
    let vl = Array.init k (fun _ -> Array.make max_length x) in
    let vr = Array.make r x in
    (vl, vr)

  let get (vl, vr) n =
    let k = n / max_length in
    let r = n mod max_length in
    let len = Array.length vl in
    if k < len then vl.(k).(r)
    else if k == len then vr.(r)
    else invalid_arg "index out of bounds"

  let set (vl, vr) n x =
    let k = n / max_length in
    let r = n mod max_length in
    let len = Array.length vl in
    if k < len then vl.(k).(r) <- x
    else if k == len then vr.(r) <- x
    else invalid_arg "index out of bounds"

end

type data =
| Int of int (* value *)
| Ptr of int (* pointer *)
| Atm of int (* tag *)
| Fun of int (* address *)

type obj =
| Struct of int * data array (* tag × data *)
| Int64 of Int64.t (* Primitive integer *)
| Float64 of float (* Primitive float *)
| String of string

module type Input =
sig
  type t
  val input_byte : t -> int
  val input_binary_int : t -> int
end

module type S =
sig
  type input
  val parse : input -> (data * obj LargeArray.t)
end

(* All routes use this scanner-backed graph decoder. The legacy functor
   below first materializes a frame; the bounded routes parse directly. *)
module Counted(M : MarshalScan.Input) =
struct

module Scan = MarshalScan.Make(M)

(* One pass over the stream: [Scan] reads the header and each item, and
   checks them before it returns them: the header's object count and each
   block's size and string's length against the bytes left, invalid
   references, cycles when [ctx.cycles], and the codes and the items no
   checked library holds (a forward block's field when the next item is
   read). So nothing here is allocated from a count or a size before it
   has passed its bound. The scan's own refusals raise
   [MarshalScan.Load_refused]; a failure stock reports in its own words
   raises [Failure], among them an input that ends inside the header and
   an item that needs a byte past the [remaining] bytes. An input that
   holds fewer bytes than [remaining] and ends after the header raises
   [End_of_file]. This builds the indexed graph from the items the scan
   returns. The graph has the header's object count of entries, which the
   value must allocate exactly ([Scan.finish]). Returns the graph and the
   scan's counts. *)
let parse ctx ~remaining chan =
  let st = Scan.start ctx MarshalScan.Analyze ~keep:true chan ~remaining in
  let memory = LargeArray.make (Scan.objects st) (Struct ((-1), [||])) in
  let fill_obj = function
  | MarshalScan.Int n -> Int n, None
  | MarshalScan.Shared i -> Ptr i, None
  | MarshalScan.Atom tag -> Atm tag, None
  | MarshalScan.Block (i, tag, size) ->
    let nblock = Array.make size (Atm (-1)) in
    let () = LargeArray.set memory i (Struct (tag, nblock)) in
    Ptr i, Some nblock
  | MarshalScan.String (i, s) ->
    let () = LargeArray.set memory i (String s) in
    Ptr i, None
  | MarshalScan.Double (i, f) ->
    let () = LargeArray.set memory i (Float64 f) in
    Ptr i, None
  (* A 32-bit runtime stores a 63-bit primitive integer in a [_j] custom
     block, which the scanner returns on that runtime alone; it is decoded
     as an [Int64]. *)
  | MarshalScan.Custom (i, v) ->
    let () = LargeArray.set memory i (Int64 v) in
    Ptr i, None
  | MarshalScan.Float_array _ ->
    invalid_arg "Analyze.parse: an item outside the Analyze grammar"
  in
  let rec fill block off accu =
    if Int.equal (Array.length block) off then
      match accu with
      | [] -> ()
      | (block, off) :: accu -> fill block off accu
    else
      let data, nobj = fill_obj (Scan.next st) in
      let () = block.(off) <- data in
      let block, off, accu = match nobj with
      | None -> block, succ off, accu
      | Some nblock -> nblock, 0, ((block, succ off) :: accu)
      in
      fill block off accu
  in
  let ans = [|Atm (-1)|] in
  let () = fill ans 0 [] in
  let counts = Scan.finish st in
  (ans.(0), memory), counts

let parse ctx ~remaining chan : _ * _ =
  NewProfile.profile "analyze"
    (fun () -> parse ctx ~remaining chan)
    ()

end [@@inline]

(* The channel's bytes from the value's first, read ahead into one buffer
   from [ScanPool.chunk_pool]: at each refill, what one [input] gives, at
   most what the channel holds at that moment. [parse_channel_from] puts
   the channel back at the byte after the value. *)
module IChannel =
struct
  type t = { ic : in_channel; win : MarshalScan.window }

  let window r = r.win

  let refill r =
    let w = r.win in
    let n = input r.ic w.MarshalScan.buf 0 (Bytes.length w.MarshalScan.buf) in
    if Int.equal n 0 then raise End_of_file;
    w.MarshalScan.lo <- 0;
    w.MarshalScan.hi <- n
end

module PChannel = Counted(IChannel)
module PBytes = Counted(MarshalScan.Bytes_input)

(* The bytes of the file of [size] bytes from [start], the channel's
   position, which the value read there may use: what bounds the header's
   object count and each item. The value read, the channel is at its last
   byte's successor, where a read of one byte at a time leaves it. *)
let parse_channel_from ctx ch ~start ~size =
  let remaining = MarshalScan.bytes_left ~pos:start ~size in
  let buf = ScanPool.take ScanPool.chunk_pool 65536 in
  let src = { IChannel.ic = ch; win = { MarshalScan.buf; lo = 0; hi = 0 } } in
  let (_, counts) as r = PChannel.parse ctx ~remaining src in
  LargeFile.seek_in ch (Int64.add start (Int64.of_int counts.MarshalScan.bytes));
  ScanPool.give ScanPool.chunk_pool buf;
  r

let parse_channel_with_counts ctx ch =
  let start = LargeFile.pos_in ch in
  parse_channel_from ctx ch ~start ~size:(LargeFile.in_channel_length ch)

let parse_bytes_with_counts ctx b ~len =
  PBytes.parse ctx ~remaining:len (MarshalScan.Bytes_input.make b ~pos:0 ~len)

let parse_string_with_counts ctx s =
  parse_bytes_with_counts ctx (Bytes.unsafe_of_string s) ~len:(String.length s)

(* The stock entry points' context: placeholder names, and cycles refused. *)
let default_context file = {
  MarshalScan.file; library = "<unknown>"; segment = "<unknown>"; route = MarshalScan.Rec;
  site = MarshalScan.Decode; cycles = true }

(* A materialized frame is replayed through one fixed window. The first
   chunk is the window's borrowed buffer; later chunks are copied into it
   only after its previous bytes have been consumed. *)
module IFrame =
struct
  type t = { win : MarshalScan.window; mutable chunks : Bytes.t list }

  let window r = r.win

  let refill r = match r.chunks with
  | [] -> raise End_of_file
  | chunk :: chunks ->
    let len = Bytes.length chunk in
    Bytes.blit chunk 0 r.win.MarshalScan.buf 0 len;
    r.win.MarshalScan.lo <- 0;
    r.win.MarshalScan.hi <- len;
    r.chunks <- chunks
end

module PFrame = Counted(IFrame)

(* The two magics of a marshal header (runtime/caml/intext.h). *)
let magic_small = 0x8495A6BEl
let magic_big = 0x8495A6BFl

(* The byte-reader route materializes one frame, then runs the same
   counted graph decoder as the bounded routes. Only header framing is
   read here: the shared scanner still owns every item and graph check.
   Storage grows by fixed-size chunks as bytes arrive, not by the declared
   length. No single buffer has to hold the whole frame.

   The small header is 20 bytes, with the unsigned data length in bytes
   4-7; the big header is 32 bytes, with that length in bytes 8-15. An
   unknown magic is passed to the scanner after the same first 20 bytes
   that its header reader takes. Source exceptions escape unchanged.

   Only a complete stored frame is given to the scanner. Its bound is
   exactly the bytes obtained, never a declaration or a pooled capacity.
   Analyze ignores data_len, so this adapter also requires the parsed
   value to consume that whole frame. An oversized declaration may have
   consumed following bytes before that refusal; no rollback is promised. *)
let parse_frame ctx read_byte i =
  let header = Bytes.create 32 in
  let read b ~pos ~len =
    for k = pos to pos + len - 1 do Bytes.set b k (Char.chr (read_byte i)) done
  in
  read header ~pos:0 ~len:20;
  let magic = Bytes.get_int32_be header 0 in
  let hlen, data_len =
    if Int32.equal magic magic_big then begin
      read header ~pos:20 ~len:12;
      32, Bytes.get_int64_be header 8
    end
    else if Int32.equal magic magic_small then
      20, Int64.logand (Int64.of_int32 (Bytes.get_int32_be header 4)) 0xFFFFFFFFL
    else 20, 0L
  in
  (* A negative [data_len] represents an unsigned length above Int64.max_int.
     The frame length must fit the scanner's native-int byte count. *)
  if Int64.compare data_len 0L < 0
     || Int64.compare data_len (Int64.of_int (max_int - hlen)) > 0 then
    MarshalScan.refuse ctx (Printf.sprintf
                              "its marshal header declares %Lu data bytes, whose frame length this runtime cannot represent"
                              data_len);
  let len = hlen + Int64.to_int data_len in
  let chunk_size = 65536 in
  let buf = ScanPool.take ScanPool.chunk_pool chunk_size in
  Bytes.blit header 0 buf 0 hlen;
  let first_len = min chunk_size len in
  read buf ~pos:hlen ~len:(first_len - hlen);
  let rec collect left chunks =
    if Int.equal left 0 then List.rev chunks
    else begin
      (* Obtain a byte before allocating another chunk. A huge declaration
         with a short source allocates only for bytes actually reached. *)
      let first = Char.chr (read_byte i) in
      let n = min chunk_size left in
      let chunk = Bytes.create n in
      Bytes.set chunk 0 first;
      read chunk ~pos:1 ~len:(n - 1);
      collect (left - n) (chunk :: chunks)
    end
  in
  let chunks = collect (len - first_len) [] in
  let src = { IFrame.win = { MarshalScan.buf; lo = 0; hi = first_len }; chunks } in
  let r, counts = PFrame.parse ctx ~remaining:len src in
  if not (Int.equal counts.MarshalScan.bytes len) then
    MarshalScan.refuse ctx (Printf.sprintf
                              "its marshal header declares %d data bytes and its value ends after %d"
                              (len - hlen) (counts.MarshalScan.bytes - hlen));
  ScanPool.give ScanPool.chunk_pool buf;
  r

module Make(M : Input) =
struct

type input = M.t

let parse i = parse_frame (default_context "<input>") M.input_byte i

end

(* The decision of [parse_channel], made before it reads anything:
   [Some size] when the descriptor of [ch] is a regular file whose end, at
   [size], is measured, and the descriptor's offset then put back where it
   was, which leaves the position of [ch] as it was; [None] when it is not
   a regular file, or when [fstat] or a seek fails before the offset has
   moved (a seek that fails leaves the offset as it was: POSIX lseek). When
   putting the offset back fails or gives another offset, the position of
   [ch] is unknown: this raises [Sys_error], before anything is read.
   [LargeFile.in_channel_length], which raises the same [Sys_error] whether
   or not it moved the offset, cannot tell those cases apart, and [st_size]
   alone does not measure a regular file of a pseudo file system, which can
   give 0 while it has bytes. [regular_file_end_with ~seek] makes that
   decision with [seek] as the descriptor's seek, which is
   [Unix.LargeFile.lseek] in [regular_file_end]: the seam exists so that a
   test can make the put-back fail or return another offset. *)
let regular_file_end_with ~seek ch =
  let fd = Unix.descr_of_in_channel ch in
  let open Unix.LargeFile in
  match fstat fd with
  | exception Unix.Unix_error _ -> None
  | { st_kind = Unix.S_REG; _ } ->
    (match seek fd 0L Unix.SEEK_CUR with
     | exception Unix.Unix_error _ -> None
     | offset ->
       match seek fd 0L Unix.SEEK_END with
       | exception Unix.Unix_error _ -> None
       | size ->
         let restored =
           try Int64.equal (seek fd offset Unix.SEEK_SET) offset
           with Unix.Unix_error _ -> false
         in
         if not restored then
           raise (Sys_error "Analyze.parse_channel: the offset of the channel's descriptor could not be put back");
         Some size)
  | _ -> None

let regular_file_end ch = regular_file_end_with ~seek:Unix.LargeFile.lseek ch

let parse_channel ch =
  let ctx = default_context "<channel>" in
  match regular_file_end ch with
  | Some size -> fst (parse_channel_from ctx ch ~start:(LargeFile.pos_in ch) ~size)
  | None -> parse_frame ctx input_byte ch

let parse_string s = fst (parse_string_with_counts (default_context "<string>") s)

(* An accepted forward block ([Obj.forward_tag], size 1) is built only once
   its field exists. [Obj.new_block] fills a new block with [()], and a
   collection that meets a forward block whose field is not a double, a
   forward block or a lazy block replaces every pointer to it by that field
   (runtime/minor_gc.c; the major GC's mark alike), so a forward block
   allocated in the first pass and filled in the second could be lost to
   its [()]. The scanner admits a forward block only when its field is a
   double or such a forward block, so each chain of forward blocks ends at
   a double, which the first pass builds. Between the passes each chain is
   built from its end, on an explicit stack, each block by [Obj.with_tag],
   which copies the field into the new block before anything else can
   allocate (runtime/obj.c). *)
let instantiate (p, mem) =
  let len = LargeArray.length mem in
  let ans = LargeArray.make len (Obj.repr 0) in
  let is_forward tag blk = Int.equal tag Obj.forward_tag && Int.equal (Array.length blk) 1 in
  let forward_field i = match LargeArray.get mem i with
  | Struct (tag, blk) when is_forward tag blk -> Some blk.(0)
  | Struct _ | Int64 _ | Float64 _ | String _ -> None
  in
  (* First pass: initialize the subobjects, but the forward blocks *)
  let has_forward = ref false in
  for i = 0 to len - 1 do
    match LargeArray.get mem i with
    | Struct (tag, blk) ->
      if is_forward tag blk then has_forward := true
      else LargeArray.set ans i (Obj.new_block tag (Array.length blk))
    | Int64 i64 -> LargeArray.set ans i (Obj.repr i64)
    | Float64 f -> LargeArray.set ans i (Obj.repr f)
    | String str -> LargeArray.set ans i (Obj.repr str)
  done;
  let get_data = function
  | Int n -> Obj.repr n
  | Ptr p -> LargeArray.get ans p
  | Atm tag -> Obj.new_block tag 0
  | Fun _ -> assert false (* We shouldn't serialize closures *)
  in
  (* The forward blocks: from each one not built yet, follow the chain of
     forward blocks not built yet that its field starts, then build them
     from the last. [state]: '\001' once on the stack, '\002' once built. *)
  if !has_forward then begin
    let state = Bytes.make len '\000' in
    for i = 0 to len - 1 do
      if Option.has_some (forward_field i) && Char.equal (Bytes.get state i) '\000' then begin
        let stack = ref [] in
        let next = ref (Some i) in
        while Option.has_some !next do
          let j = Option.get !next in
          Bytes.set state j '\001';
          stack := j :: !stack;
          next := match forward_field j with
            | Some (Ptr k) when Option.has_some (forward_field k) ->
              (match Bytes.get state k with
               | '\000' -> Some k
               | '\001' -> invalid_arg "Analyze.instantiate: a cycle of forward blocks"
               | _ -> None)
            | Some _ | None -> None
        done;
        List.iter (fun j ->
            let field = get_data (Option.get (forward_field j)) in
            LargeArray.set ans j (Obj.with_tag Obj.forward_tag (Obj.repr (Some field)));
            Bytes.set state j '\002')
          !stack
      end
    done
  end;
  (* Second pass: set the pointers, but of the forward blocks *)
  for i = 0 to len - 1 do
    match LargeArray.get mem i with
    | Struct (tag, blk) ->
      if not (is_forward tag blk) then
        let obj = LargeArray.get ans i in
        for k = 0 to Array.length blk - 1 do
          Obj.set_field obj k (get_data blk.(k))
        done
    | Int64 _
    | Float64 _
    | String _ -> ()
  done;
  get_data p

let instantiate pmem : Obj.t =
  NewProfile.profile "instantiate" (fun () -> instantiate pmem) ()
