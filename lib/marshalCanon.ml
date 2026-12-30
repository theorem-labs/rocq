(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(* The value is read from its marshalled bytes and not from memory, where a
   table of blocks would need their addresses, which the garbage collector
   changes. [Analyze] of the checker reads the same format, but no library of
   the prover can depend on the checker. *)

exception Unsupported of string

let unsupported fmt = Printf.ksprintf (fun s -> raise (Unsupported s)) fmt

(* Arrays that grow: a library has millions of blocks, and a list or a table
   of OCaml values for each of them would take several times their memory. *)
type stack = { mutable data : int array; mutable size : int }

let stack n = { data = Array.make n 0; size = 0 }

let push s x =
  if s.size = Array.length s.data then begin
    let data = Array.make (2 * s.size) 0 in
    Array.blit s.data 0 data 0 s.size;
    s.data <- data
  end;
  s.data.(s.size) <- x;
  s.size <- s.size + 1

(* A field is [2 * n] for the integer [n], and [2 * i + 1] for node [i]. Two
   kinds of nodes have no tag of their own in OCaml: an integer that this
   leaves no bit for, and an [Int64.t], which is a custom block. *)
let big_int_tag = 300
let int64_tag = 301

let tag_bits = 10

(* The fields of a node of raw bytes are where they start and how many they are. *)
let is_raw tag =
  tag = Obj.string_tag || tag = Obj.double_tag || tag = Obj.double_array_tag || tag = int64_tag

type nodes = {
  source : string;
  headers : stack; (* the size and the tag of each node *)
  starts : stack; (* where its fields start in [fields] *)
  hashes : stack;
  fields : stack;
  mutable slots : int array; (* open addressing; -1 is free *)
}

let make_nodes source = {
  source;
  headers = stack 65536;
  starts = stack 65536;
  hashes = stack 65536;
  fields = stack 262144;
  slots = Array.make 131072 (-1);
}

let mix h x = (h lxor x) * 0x2127599b + 0x1e3779b9 lxor (h lsr 29)

let hash_bytes s tag pos len =
  let h = ref (mix tag len) in
  let i = ref 0 in
  while !i + 8 <= len do
    h := mix !h (Int64.to_int (String.get_int64_le s (pos + !i)));
    i := !i + 8
  done;
  while !i < len do
    h := mix !h (Char.code s.[pos + !i]);
    incr i
  done;
  !h

let rec same_ints a p q n = n = 0 || (a.(p) = a.(q) && same_ints a (p + 1) (q + 1) (n - 1))

let rec same_bytes s p q n =
  if n >= 8 then
    Int64.equal (String.get_int64_le s p) (String.get_int64_le s q)
    && same_bytes s (p + 8) (q + 8) (n - 8)
  else n = 0 || (Char.equal s.[p] s.[q] && same_bytes s (p + 1) (q + 1) (n - 1))

let grow_slots t =
  let slots = Array.make (2 * Array.length t.slots) (-1) in
  let mask = Array.length slots - 1 in
  for i = 0 to t.headers.size - 1 do
    let k = ref (t.hashes.data.(i) land mask) in
    while slots.(!k) >= 0 do k := (!k + 1) land mask done;
    slots.(!k) <- i
  done;
  t.slots <- slots

(* The node whose fields are the last [size] of [t.fields]. They are dropped
   again where an equal node is there. The fields of a node are nodes made
   before it, so equal fields are equal integers. *)
let node t tag size =
  let start = t.fields.size - size in
  let a = t.fields.data in
  let header = (size lsl tag_bits) lor tag in
  let hash =
    if is_raw tag then hash_bytes t.source tag a.(start) a.(start + 1)
    else begin
      let h = ref (mix 1 header) in
      for i = start to t.fields.size - 1 do h := mix !h a.(i) done;
      !h
    end
  in
  (* A product moves a difference only up, and a slot is taken from the low bits. *)
  let hash = (hash lxor (hash lsr 32)) land max_int in
  let same i =
    t.hashes.data.(i) = hash && t.headers.data.(i) = header
    && (let q = t.starts.data.(i) in
        if is_raw tag then
          a.(q + 1) = a.(start + 1) && same_bytes t.source a.(q) a.(start) a.(start + 1)
        else same_ints a q start size)
  in
  let mask = Array.length t.slots - 1 in
  let k = ref (hash land mask) in
  while t.slots.(!k) >= 0 && not (same t.slots.(!k)) do k := (!k + 1) land mask done;
  if t.slots.(!k) >= 0 then begin
    t.fields.size <- start;
    t.slots.(!k)
  end
  else begin
    let id = t.headers.size in
    push t.headers header;
    push t.starts start;
    push t.hashes hash;
    t.slots.(!k) <- id;
    if 2 * t.headers.size > Array.length t.slots then grow_slots t;
    id
  end

let low32 = (1 lsl 32) - 1

let int_field t n =
  if (n lsl 1) asr 1 = n then 2 * n
  else begin
    push t.fields (n asr 32);
    push t.fields (n land low32);
    2 * node t big_int_tag 2 + 1
  end

(* The blocks whose fields are being read, from the outermost one. *)
type frames = {
  header : stack;
  number : stack; (* the number that Marshal refers to it by *)
  missing : stack; (* how many of its fields are still to come *)
}

(* [replace] is for the value [(old, fresh, v)], in which the second block that
   Marshal counts is [old]: the result is [v], in which each reference to [old]
   is one to [fresh]. *)
let read ~replace source =
  let t = make_nodes source in
  let pos = ref 0 in
  let byte () =
    let c = Char.code source.[!pos] in
    incr pos;
    c
  in
  let unsigned n =
    let r = ref 0 in
    for _ = 1 to n do r := (!r lsl 8) lor byte () done;
    !r
  in
  let signed n =
    let unused = max 0 (Sys.int_size - 8 * n) in
    (unsigned n lsl unused) asr unused
  in
  let objects =
    match String.sub source 0 4 with
    | "\132\149\166\190" -> pos := 8; let n = unsigned 4 in pos := 20; n
    | "\132\149\166\191" -> pos := 16; let n = unsigned 8 in pos := 32; n
    | _ -> unsupported "marshalled data with another header"
  in
  let node_of = Array.make objects (-1) in
  let seen = ref 0 in
  let replaced = ref false in
  let open_ = { header = stack 1024; number = stack 1024; missing = stack 1024 } in
  let values = stack 1024 in
  let root = ref None in
  let rec give field =
    let top = open_.header.size - 1 in
    if top < 0 then root := Some field
    else begin
      push values field;
      let missing = open_.missing.data.(top) - 1 in
      open_.missing.data.(top) <- missing;
      if replace && top = 0 && missing = 1 then node_of.(1) <- field asr 1;
      if missing = 0 then begin
        let header = open_.header.data.(top) in
        let size = header lsr tag_bits in
        for i = values.size - size to values.size - 1 do push t.fields values.data.(i) done;
        values.size <- values.size - size;
        let id = node t (header land (1 lsl tag_bits - 1)) size in
        node_of.(open_.number.data.(top)) <- id;
        open_.header.size <- top;
        open_.number.size <- top;
        open_.missing.size <- top;
        give (2 * id + 1)
      end
    end
  in
  let block tag size =
    if tag >= Obj.lazy_tag then unsupported "a lazy value or an object (tag %d)" tag
    else if size = 0 then
      if tag = 0 then give (2 * node t 0 0 + 1)
      else unsupported "a block with tag %d and no field" tag
    else begin
      push open_.header ((size lsl tag_bits) lor tag);
      push open_.number !seen;
      push open_.missing size;
      incr seen
    end
  in
  let bytes tag len =
    push t.fields !pos;
    push t.fields len;
    pos := !pos + len;
    let id = node t tag 2 in
    node_of.(!seen) <- id;
    incr seen;
    give (2 * id + 1)
  in
  let shared distance =
    let number = !seen - distance in
    if replace && number = 1 && open_.missing.data.(0) = 1 then replaced := true;
    let id = node_of.(number) in
    if id < 0 then unsupported "a cyclic value";
    give (2 * id + 1)
  in
  let custom () =
    let stop = String.index_from source !pos '\000' in
    let name = String.sub source !pos (stop - !pos) in
    if not (String.equal name "_j") then unsupported "a custom block (%s)" name;
    pos := stop + 1;
    bytes int64_tag 8
  in
  (* The codes of runtime/caml/intext.h. *)
  let item () =
    let code = byte () in
    if code >= 0x80 then block (code land 0xF) ((code lsr 4) land 0x7)
    else if code >= 0x40 then give (2 * (code land 0x3F))
    else if code >= 0x20 then bytes Obj.string_tag (code land 0x1F)
    else match code with
      | 0x00 -> give (int_field t (signed 1))
      | 0x01 -> give (int_field t (signed 2))
      | 0x02 -> give (int_field t (signed 4))
      | 0x03 -> give (int_field t (signed 8))
      | 0x04 -> shared (unsigned 1)
      | 0x05 -> shared (unsigned 2)
      | 0x06 -> shared (unsigned 4)
      | 0x14 -> shared (unsigned 8)
      | 0x08 -> let h = unsigned 4 in block (h land 0xFF) (h lsr 10)
      | 0x13 -> let h = unsigned 8 in block (h land 0xFF) (h lsr 10)
      | 0x09 -> bytes Obj.string_tag (unsigned 1)
      | 0x0A -> bytes Obj.string_tag (unsigned 4)
      | 0x15 -> bytes Obj.string_tag (unsigned 8)
      | 0x0C -> bytes Obj.double_tag 8
      | 0x0E -> bytes Obj.double_array_tag (8 * unsigned 1)
      | 0x07 -> bytes Obj.double_array_tag (8 * unsigned 4)
      | 0x12 | 0x19 -> custom ()
      | _ -> unsupported "the code 0x%02x" code
  in
  let rec items () = match !root with
    | None -> item (); items ()
    | Some field -> field
  in
  let field = items () in
  if not replace then t, field
  else begin
    if not !replaced then unsupported "no reference to the value to replace";
    t, t.fields.data.(t.starts.data.(field asr 1) + 2)
  end

let build t field =
  let made = Array.make t.headers.size (Obj.repr 0) in
  let value field =
    if field land 1 = 0 then Obj.repr (field asr 1) else made.(field asr 1)
  in
  let get start i = t.fields.data.(start + i) in
  let float_at pos = Int64.float_of_bits (String.get_int64_le t.source pos) in
  let make tag size start =
    if tag = Obj.string_tag then Obj.repr (String.sub t.source (get start 0) (get start 1))
    else if tag = Obj.double_tag then Obj.repr (float_at (get start 0))
    else if tag = Obj.double_array_tag then
      Obj.repr (Array.init (get start 1 / 8) (fun i -> float_at (get start 0 + 8 * i)))
    else if tag = int64_tag then Obj.repr (String.get_int64_be t.source (get start 0))
    else if tag = big_int_tag then Obj.repr ((get start 0 lsl 32) lor get start 1)
    else if size = 0 then Obj.repr [||]
    else begin
      let b = Obj.new_block tag size in
      for i = 0 to size - 1 do Obj.set_field b i (value (get start i)) done;
      b
    end
  in
  for i = 0 to t.headers.size - 1 do
    let header = t.headers.data.(i) in
    made.(i) <- make (header land (1 lsl tag_bits - 1)) (header lsr tag_bits) t.starts.data.(i)
  done;
  value field

let canonical (type a) (v : a) : a =
  let t, root = read ~replace:false (Marshal.to_string v []) in
  Obj.obj (build t root)

let canonical_with (type a b) ~(old : b) ~(fresh : b) (v : a) : a =
  let t, root = read ~replace:true (Marshal.to_string (old, fresh, v) []) in
  Obj.obj (build t root)
