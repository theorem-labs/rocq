(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** The checker's scan of one marshalled value of a [.vo] segment: on its
    own, which builds nothing (before [Marshal.from_bytes] decodes the
    value, or with nothing decoded), or item by item, while
    [Analyze.Make.parse] builds its graph from the items the scan returns.

    One pass over the stream, in the stream's own order, which is a pre-order
    walk of the value: each object index is white before its allocation, grey
    until its last field and that field's whole subtree are read, black
    after. A shared item whose target is grey is a cycle; one whose target is
    white is an invalid reference; one whose target is black is sharing. The
    state is one byte per object index and an explicit stack of
    (object index, fields left): no OCaml recursion over the stream. Every
    allocation the scan makes is sized by a count that has already passed its
    bound (the bytes left).

    Two grammars: [Analyze], the codes [Analyze.Make.parse] decodes (the
    validated route), and [Marshal], what OCaml 4.14's [intern_rec] decodes
    safely (the unvalidated route, [Marshal.from_bytes] /
    [Marshal.from_channel]). Both refuse the items no library holds (block
    tags above [Obj.last_non_constant_constructor_tag] but a forward block of
    size 1 whose field is a double or such a forward block, code and infix
    pointers, every custom block but, on a 32-bit runtime, [_j] as
    [CODE_CUSTOM_FIXED], float arrays of length 0). Only the [Marshal]
    grammar reads the header's data length and word size, and requires the
    header's data length, object count and the word size that the running
    runtime reads to equal what the items need (the [Dep] rule). *)

type grammar =
| Analyze  (** the validated route: what [Analyze] decodes *)
| Marshal  (** the [Dep] route: what OCaml's [intern_rec] decodes safely *)

(** The load route of the library whose segment is scanned. *)
type route =
| Rec            (** a library checked from the command line ([Rec] or [Root] intern mode) *)
| Dep_validated  (** a dependency in the [validated] set: read with [Analyze] *)
| Dep            (** a dependency read without validation ([-norec] dependency, [-admit]) *)
| Challenge      (** a challenge file of [-compare], or one of its dependencies *)

val grammar_of_route : route -> grammar
(** The grammar a library read on that route is read with: [Analyze] for
    [Rec] and [Dep_validated], the routes stock validates; [Marshal] for
    [Dep] and [Challenge]. The loader's one rule of which route is
    validated. *)

(** Where the scan runs. *)
type site =
| Decode       (** the scan that precedes a decode ([CheckLibrary.marshal_in_at], [read_opaque_table]) *)
| Intern_scan  (** the scan of a [Hashed] opaque table in [CheckLibrary.intern_opaques], which decodes nothing *)

type context = {
  file : string;      (** the path the loader opened *)
  library : string;   (** the library being interned ([Names.DirPath.to_string] of the name it was looked up by) *)
  segment : string;   (** the [ObjFile] segment name: [summary], [library] or [opaques] *)
  route : route;
  site : site;
  cycles : bool;      (** refuse a cycle: [true] for the checker, [false] only for [votour] *)
}

(** {6 Refusals} *)

type refusal = {
  r_file : string;
  r_library : string;
  r_segment : string;
  r_reason : string;
}

exception Load_refused of refusal
(** Every loader refusal of the scan (header bounds, count or size
    mismatches, disallowed item codes or tags, invalid references, cycles,
    and runtime limits). Its registered [CErrors] handler prints
    [refusal_text] as one [Pp.str], with no break hint, so
    [CErrors.exit_code] is 1. *)

val refusal_text : refusal -> string
(** [Corrupted file "<file>": library <library>, segment <segment>: <reason>. Try to rebuild it.] *)

val is_load_refusal : exn -> bool
(** The one predicate the catch sites of [Check_closure.constant_node] and
    [Coqchk_main.print_statement_report] call to let a loader refusal through. *)

val refuse : context -> string -> 'a
(** [refuse ctx reason] raises [Load_refused] for [ctx]'s file, library and segment. *)

(** {6 The runtime whose rules apply} *)

type runtime = {
  word_size : int;  (** [Sys.word_size] *)
  max_int : int;    (** [max_int] *)
}
(** The runtime-dependent rules read these: on 32 bits, the words of
    strings, doubles and float arrays,
    [_j] as [CODE_CUSTOM_FIXED] accepted, the big header and the codes only
    a 64-bit runtime reads refused in the runtime's own words, the word size
    field at bytes 12-15 of the small header, each unsigned 4-byte count,
    length or offset that the grammar reads above [max_int] refused (the
    22-bit size of a [CODE_BLOCK32] always fits), and a value of more than
    16,777,211 bytes ([Sys.max_string_length] on 32 bits) refused, on the
    [Analyze] grammar already at a header that declares more objects than
    that, or at a string that ends past it. *)

(** {6 Counts} *)

type counts = {
  bytes : int;    (** stream bytes the scan read: the header and the items *)
  objects : int;  (** objects allocated (blocks of size > 0, strings, doubles, float arrays, custom blocks) *)
  edges : int;    (** tree edges plus shared items *)
  lookups : int;  (** colour lookups: one per shared item *)
  words : int;    (** heap words the items need, as [intern_rec] allocates them on the runtime's word size *)
}

(** {6 Scans}

    Header and framing checks. Checks 1-5 run in order on the header,
    checks 1-3 in [caml_input_val]'s order. Check 6 runs at each read of an
    item's bytes, but for the contents of a string or a float array, which
    the item's length bound keeps before the limit. Checks 7 and 8 run at
    each allocation, and checks 7-9 at the end of the value, each time in
    check order:
    + Empty stream (0 bytes available): stock ["premature end of file"].
    + Truncated header (fewer than 20 bytes, or big magic with fewer than
      12 more bytes): stock ["input_value: truncated object"].
    + Bad magic (neither small [0x8495A6BE] nor big [0x8495A6BF]), or big
      magic on a 32-bit runtime: stock ["input_value: bad object"] or
      ["input_value: object too large to be read back on a 32-bit platform"].
      Then, on a small header and before check 4, each unsigned 4-byte
      field the grammar reads ([Marshal]: the data length, the object
      count and the word size that the runtime reads; [Analyze]: the
      object count) must not exceed the runtime's [max_int] (only a 32-bit
      runtime's [max_int] is below 2^32 - 1): [Load_refused]. A big
      header's 8-byte data length and object count are compared as
      [Int64]s by checks 4 and 5; check 8 compares the word size
      saturated at [max_int].
    + Declared data length ([Marshal] only): must not exceed the bytes left
      after the header (and on 32 bits, [hlen + data_len] must fit within
      [Sys.max_string_length]).
    + Declared object count: must not exceed [data_len] ([Marshal]) or the
      bytes left after the header ([Analyze]; and on 32 bits,
      [Sys.max_string_length]).
    + Truncated item data: an item needs a byte past the limit ([hlen +
      data_len] on [Marshal], [remaining] on [Analyze]): [Load_refused] on
      [Marshal], stock ["input_value: truncated object"] on [Analyze].
    + Object count mismatch: allocated objects must equal the header's
      declared count (checked on allocation when exceeding, and at end).
    + Heap word count mismatch ([Marshal] only): allocated heap words must
      equal the header's declared word size, saturated at [max_int]
      (checked on allocation when exceeding, and at end).
    + Trailing bytes ([Marshal] only): at the end of the value, consumed
      bytes must equal [hlen + data_len]. *)

val bytes_left : pos:int64 -> size:int64 -> int
(** The bytes of a file of [size] bytes from [pos], as an [int] ([max_int]
    when more): none from a position outside the file. *)

val scan_string : ?runtime:runtime -> context -> grammar -> string -> pos:int -> counts
(** [scan_string ctx g s ~pos] scans the one value at [pos] of [s], header
    first; the bytes of [s] after [pos] are the bytes left in the file.
    [counts.bytes] is the number of bytes the value takes from [pos]
    (header plus data). [Marshal]: header checks 1-9, each where the list
    above runs it (checks 1-3 raise stock's [System.error_corrupted] texts,
    checks 4-9 [Load_refused]), plus the per-item grammar, arity/length,
    reference, cycle and disallowed-item checks. [Analyze]: header checks
    1-3 and 6, and on a 32-bit runtime the codes only a 64-bit one reads,
    raise a [Failure], a non-critical exception that
    [CheckLibrary.marshal_in_at] maps to [Corrupted file "<f>"] as stock
    does; header checks 5 and 7 (objects counted against the header's
    [objects]) and the other per-item [Analyze] checks raise
    [Load_refused]. [runtime] (default: the running runtime's,
    which every other scan applies): the runtime-dependent rules that
    apply; the unit tests give another. *)

val scan_channel :
  context -> grammar -> in_channel -> pos:int64 -> size:int64 -> counts * int * Digest.t
(** The [Hashed] scan: reads the value at [pos] of a file of
    [size] bytes sequentially through a fixed 65,536-byte buffer, builds
    nothing, and returns the counts, the length of the authoritative range
    and the binding digest of exactly the range's bytes, all from that one
    pass. The range is, for [Analyze], the value and the 16 bytes after it
    (read, not compared); for [Marshal], the header and its data length's
    bytes. Refuses as [scan_string] does. *)

val binding_digest : Bytes.t -> pos:int -> len:int -> Digest.t
(** The MD5 of the concatenation of the MD5s of the consecutive 65,536-byte
    chunks of [len] bytes from [pos], the last chunk shorter (none when
    [len = 0]). [scan_channel] computes the same digest of its range. *)

(** {6 Snapshots}

    A snapshot is the one copy of the bytes of one value that is scanned
    and then decoded, in the first [len] bytes of the
    process's snapshot buffer. *)

val with_snapshot_buffer : int -> (Bytes.t -> 'a) -> 'a
(** [with_snapshot_buffer n f] calls [f] on a buffer of at least [n]
    bytes that nothing else writes while [f] runs (a nested call gets
    another buffer), and reuses it once [f] returns: [f]'s result holds no
    part of it. *)

val read_snapshot :
  context -> in_channel -> pos:int64 -> size:int64 -> (Bytes.t -> len:int -> 'a) -> 'a
(** The [Dep] path: [read_snapshot ctx ic ~pos ~size f] reads the marshal
    header at [pos] of a file of [size] bytes, applies header checks 1-5 to
    it, then reads the header and its data length's bytes once
    into the first [len] bytes of a buffer of [with_snapshot_buffer], and
    calls [f] on the buffer and [len]. *)

val scan_snapshot : context -> Bytes.t -> len:int -> counts
(** [scan_string] with [Marshal] on the first [len] bytes of a buffer: a
    snapshot that [read_snapshot] made, or the range that
    [CheckLibrary.read_opaque_table] read. The value at the buffer's start
    takes [counts.bytes] of those bytes, at most [len]. On [Marshal] the
    value admitted takes exactly its header's [hlen + data_len] bytes
    (header check 9), so [Marshal.from_bytes snapshot 0] reads exactly
    [counts.bytes] bytes, all of them scanned; on [read_snapshot]'s [len],
    which is that header's, [counts.bytes] is [len]. *)

(** {6 The item-level interface}

    What [Analyze.Make.parse] calls, item by item, so that it builds its
    indexed graph from this decoder and this colour state in its one pass:
    [start] reads and checks the header and takes the
    state, [objects] sizes the graph, each [next] returns the next item of
    the walk, already checked against the item, disallowed-item and colour
    rules but for a forward block's field rule, which the next call checks
    on its field, and [finish] checks the end of the value. The items
    come in the stream's
    pre-order: the item after a [Block] of size [n] is its field 0, and its
    [n] fields, each with its whole subtree, come before the next field of
    the enclosing block; the value has ended once the root's item and its
    subtree are read. Every refusal is raised by [start], [next] or
    [finish], before the caller allocates anything a refused count sizes.
    The scans above are this interface with nothing built. *)

(** The bytes of an input that the scan reads in place: [buf]'s bytes from
    [lo] to [hi] are the input's next bytes, and [0 <= lo <= hi <=
    Bytes.length buf]. The scan takes bytes by moving [lo] towards [hi],
    and reads no byte of [buf] outside that range. It checks the rule on
    the window it starts with and after each refill, and raises
    [Invalid_argument] where the rule is broken ([Input]). *)
type window = {
  buf : Bytes.t;
  mutable lo : int;
  mutable hi : int;
}

module type Input =
sig
  type t
  val window : t -> window
  (** The input's window, the same record for the whole scan. The window
      that [Make.start] finds, before it reads the header, may be empty
      ([lo = hi]); one that breaks the window's rule makes it raise
      [Invalid_argument]. *)
  val refill : t -> unit
  (** Called when the scan needs a byte and [lo = hi]: puts the input's
      next bytes in the window ([lo < hi] after it), or raises
      [End_of_file] at the end of the input. A refill that returns with the
      window not holding a byte of [buf] ([0 <= lo < hi <= Bytes.length
      buf]) makes the scan raise [Invalid_argument]. *)
end

module Bytes_input :
sig
  include Input
  val make : Bytes.t -> pos:int -> len:int -> t
  (** The [len] bytes of the buffer from [pos], read in place; [End_of_file]
      after them. *)
end

(** One item of the stream. An object index is the number of objects
    allocated before it: the index a shared item names. *)
type item =
| Int of int                     (** a small int or [CODE_INT*]: its value *)
| Shared of int                  (** a shared item: the index of the object it names, black (or grey, a cycle, when [ctx.cycles] is false) *)
| Atom of int                    (** a block of size 0, which has no index: its tag *)
| Block of int * int * int       (** a new block: its index, tag and size (> 0) *)
| String of int * string         (** a new string: its index, and its bytes when the scan keeps them, else [""] *)
| Double of int * float          (** a new double: its index, and its value when the scan keeps it, else [0.] *)
| Float_array of int * int       (** a new float array: its index and length; [Marshal] grammar only *)
| Custom of int * int64          (** a [_j] custom block, its index and value: on a 32-bit runtime only, which stores a 63-bit primitive integer in one, decoded as an [Int64.t] *)

module Make (I : Input) :
sig
  type t

  val start : context -> grammar -> keep:bool -> I.t -> remaining:int -> t
  (** [start ctx g ~keep i ~remaining] reads the header from [i], whose
      stream holds [remaining] bytes from the header's first byte (the bytes
      left in the file), applies header checks 1-5 to it as [scan_string]
      does, and takes the colour state, one byte per declared object.
      [keep]: [String] and [Double] items carry their bytes and value. On the
      [Analyze] grammar, the stock framing failures (header checks 1-3 and 6)
      are [Failure]s. An [End_of_file] of [i] while the header is read fails
      header check 1 or 2, and one after the header passes through [next].
      The runtime-dependent rules are the running runtime's. *)

  val objects : t -> int
  (** The header's object count, bounded by header check 5: what the caller's graph
      may be sized by. *)

  val next : t -> item
  (** The next item, after the per-item grammar, disallowed-item and colour
      checks, but for a forward block's field rule, which the next call
      checks on its field. Header check 6 runs at each read of the item's
      bytes but a string's or a float array's contents, header check 7 at
      each allocation, and on [Marshal] header check 8 too, and on
      [Analyze] the 32-bit value-size limit at each string. A [Block]'s
      size and a [String]'s length are at most the
      bytes left before the limit (the end of the data on [Marshal], of the
      stream on [Analyze]), less one for each field still owed.
      [Invalid_argument] once the value has ended. *)

  val finish : t -> counts
  (** Header checks 7-9 at the end of the value ([Analyze]: header check 7,
      then the 32-bit value-size limit), and the counts; the colour state and the stack go
      back to be reused. [Invalid_argument] before the value has ended. *)
end
