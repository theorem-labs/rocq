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
   the prover can depend on the checker.

   A library has millions of blocks, and it is written when the compilation
   already holds the most memory. So each block of the result is made once and
   is itself what later blocks are compared with, and a table has 32 bits for
   each block and its final size from the start: a table that doubles leaves
   its earlier copies to the garbage collector. *)

exception Unsupported of string

let unsupported fmt = Printf.ksprintf (fun s -> raise (Unsupported s)) fmt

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

let tag_bits = 10

(* An [Int64.t] is a custom block, which has no tag of its own in OCaml. *)
let int64_tag = 301

type table = (int32, Bigarray.int32_elt, Bigarray.c_layout) Bigarray.Array1.t

let table n : table =
  let a = Bigarray.Array1.create Bigarray.int32 Bigarray.c_layout n in
  Bigarray.Array1.fill a (-1l);
  a

let get (a : table) i = Int32.to_int (Bigarray.Array1.get a i)
let set (a : table) i n = Bigarray.Array1.set a i (Int32.of_int n)

type nodes = {
  source : string;
  made : Obj.t array; (* the blocks of the result *)
  mutable count : int;
  slots : table; (* open addressing over [made]; -1 is free *)
}

let make_nodes source objects =
  let rec size n = if 2 * n >= 3 * objects then n else size (2 * n) in
  { source; made = Array.make objects (Obj.repr 0); count = 0; slots = table (size 1024) }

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

let rec same_bytes s v p q n =
  if n >= 8 then
    Int64.equal (String.get_int64_le s p) (String.get_int64_le v q)
    && same_bytes s v (p + 8) (q + 8) (n - 8)
  else n = 0 || (Char.equal s.[p] v.[q] && same_bytes s v (p + 1) (q + 1) (n - 1))

(* The node with this hash for which [same] holds, or a new one that [make] makes. *)
let node t hash same make =
  (* A product moves a difference only up, and a slot is taken from the low bits. *)
  let hash = (hash lxor (hash lsr 32)) land max_int in
  let mask = Bigarray.Array1.dim t.slots - 1 in
  let rec find k =
    let id = get t.slots k in
    if id < 0 then begin
      let id = t.count in
      t.made.(id) <- make ();
      t.count <- id + 1;
      set t.slots k id;
      id
    end
    else if same t.made.(id) then id
    else find ((k + 1) land mask)
  in
  find (hash land mask)

let raw_node t tag pos len =
  let s = t.source in
  let float_at pos = Int64.float_of_bits (String.get_int64_le s pos) in
  let bits_at pos f = Int64.equal (Int64.bits_of_float f) (String.get_int64_le s pos) in
  let same, make =
    if tag = Obj.string_tag then
      (fun o -> Obj.tag o = tag &&
        (let v : string = Obj.obj o in String.length v = len && same_bytes s v pos 0 len)),
      (fun () -> Obj.repr (String.sub s pos len))
    else if tag = Obj.double_tag then
      (fun o -> Obj.tag o = tag && bits_at pos (Obj.obj o)),
      (fun () -> Obj.repr (float_at pos))
    else if tag = Obj.double_array_tag then
      (fun o -> Obj.tag o = tag &&
        (let v : float array = Obj.obj o in
         8 * Array.length v = len &&
         (let rec go i = i = Array.length v || (bits_at (pos + 8 * i) v.(i) && go (i + 1)) in go 0))),
      (fun () -> Obj.repr (Array.init (len / 8) (fun i -> float_at (pos + 8 * i))))
    else
      (fun o -> Obj.tag o = Obj.custom_tag && Int64.equal (Obj.obj o) (String.get_int64_be s pos)),
      (fun () -> Obj.repr (String.get_int64_be s pos))
  in
  node t (hash_bytes s tag pos len) same make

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
  if objects > 0x3FFFFFFF then unsupported "%d blocks, too many for its tables" objects;
  let t = make_nodes source objects in
  let node_of = table objects in
  let seen = ref 0 in
  let replaced = ref false in
  let open_ = { header = stack 1024; number = stack 1024; missing = stack 1024 } in
  (* The fields read so far of the open blocks, and an integer for each that
     stands for it in a hash, since the address of a block changes. *)
  let keys = stack 1024 in
  let fields = ref (Array.make 1024 (Obj.repr 0)) in
  let root = ref None in
  let block_node tag size =
    let start = keys.size - size in
    let fields = !fields in
    let hash = ref (mix 1 ((size lsl tag_bits) lor tag)) in
    for i = start to keys.size - 1 do hash := mix !hash keys.data.(i) done;
    let same o =
      Obj.tag o = tag && Obj.size o = size
      && (let rec go i = i = size || (Obj.field o i == fields.(start + i) && go (i + 1)) in go 0)
    in
    let make () =
      let o = Obj.new_block tag size in
      for i = 0 to size - 1 do Obj.set_field o i fields.(start + i) done;
      o
    in
    let id = node t !hash same make in
    keys.size <- start;
    id
  in
  let rec give key value =
    let top = open_.header.size - 1 in
    if top < 0 then root := Some value
    else begin
      if keys.size = Array.length !fields then
        fields := Array.append !fields (Array.make keys.size (Obj.repr 0));
      !fields.(keys.size) <- value;
      push keys key;
      let missing = open_.missing.data.(top) - 1 in
      open_.missing.data.(top) <- missing;
      if replace && top = 0 && missing = 1 then set node_of 1 (key asr 1);
      if missing = 0 then begin
        let header = open_.header.data.(top) in
        let id = block_node (header land (1 lsl tag_bits - 1)) (header lsr tag_bits) in
        set node_of open_.number.data.(top) id;
        open_.header.size <- top;
        open_.number.size <- top;
        open_.missing.size <- top;
        give_node id
      end
    end
  and give_node id = give (2 * id + 1) t.made.(id)
  in
  let give_int n = give (2 * n) (Obj.repr n) in
  let block tag size =
    if tag >= Obj.lazy_tag then unsupported "a lazy value or an object (tag %d)" tag
    else if size = 0 then
      if tag = 0 then give (-1) (Obj.repr [||])
      else unsupported "a block with tag %d and no field" tag
    else begin
      push open_.header ((size lsl tag_bits) lor tag);
      push open_.number !seen;
      push open_.missing size;
      incr seen
    end
  in
  let bytes tag len =
    let id = raw_node t tag !pos len in
    pos := !pos + len;
    set node_of !seen id;
    incr seen;
    give_node id
  in
  let shared distance =
    let number = !seen - distance in
    if replace && number = 1 && open_.missing.data.(0) = 1 then replaced := true;
    let id = get node_of number in
    if id < 0 then unsupported "a cyclic value";
    give_node id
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
    else if code >= 0x40 then give_int (code land 0x3F)
    else if code >= 0x20 then bytes Obj.string_tag (code land 0x1F)
    else match code with
      | 0x00 -> give_int (signed 1)
      | 0x01 -> give_int (signed 2)
      | 0x02 -> give_int (signed 4)
      | 0x03 -> give_int (signed 8)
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
    | Some value -> value
  in
  let value = items () in
  if not replace then value
  else if not !replaced then unsupported "no reference to the value to replace"
  else Obj.field value 2

let canonical (type a) (v : a) : a =
  Obj.obj (read ~replace:false (Marshal.to_string v []))

let canonical_with (type a b) ~(old : b) ~(fresh : b) (v : a) : a =
  Obj.obj (read ~replace:true (Marshal.to_string (old, fresh, v) []))
