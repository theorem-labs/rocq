(** Representation of data allocated on the OCaml heap. *)
type data =
| Int of int
| Ptr of int
| Atm of int (* tag *)
| Fun of int (* address *)

type obj =
| Struct of int * data array (* tag × data *)
| Int64 of Int64.t (* Primitive integer *)
| Float64 of float (* Primitive float *)
| String of string

module LargeArray :
sig
  type 'a t
  val empty : 'a t
  val length : 'a t -> int
  val make : int -> 'a -> 'a t
  val get : 'a t -> int -> 'a
  val set : 'a t -> int -> 'a -> unit
end
(** A data structure similar to arrays but allowing to overcome the 2^22 length
    limitation on 32-bit architecture. *)

val parse_channel : in_channel -> (data * obj LargeArray.t)
(** [parse_channel ch] reads the marshalled value at the position of [ch]
    with [MarshalScan]'s [Analyze] grammar, in the context [ctx] that names
    the file ["<channel>"] and the library and the segment ["<unknown>"],
    and refuses cycles, and leaves [ch] at the byte after the value. Before
    it reads anything, it decides how: when the descriptor of [ch] is a
    regular file whose end it can measure and then put back at the offset
    it had, it is [fst (parse_channel_with_counts ctx ch)], with that end as
    the file's length; otherwise, as on a pipe, it reads the value's frame
    as [Make] does, with [input_byte], and does not seek. A measurement that
    moved the descriptor's offset and could not put it back raises
    [Sys_error], and nothing is read. *)

val regular_file_end_with :
  seek:(Unix.file_descr -> int64 -> Unix.seek_command -> int64) -> in_channel -> int64 option
(** The seek seam of [regular_file_end], the decision that [parse_channel]
    makes before it reads anything, with no other use: [regular_file_end]
    is [regular_file_end_with ~seek:Unix.LargeFile.lseek], and a test gives
    its own [seek] to make the put-back fail or return another offset; no
    other caller calls it. [regular_file_end_with ~seek ch] is [Some size]
    when [Unix.LargeFile.fstat] finds the descriptor of [ch] a regular file,
    and [seek] gives its offset, then its end at [size], then puts the
    offset back and gives that offset again; [None], with no [seek] called,
    when the descriptor is not a regular file or [fstat] fails, and [None]
    when the first or the second [seek] raises [Unix.Unix_error]. When the
    put-back raises [Unix.Unix_error] or gives another offset, it raises
    [Sys_error] before anything is read from [ch]. *)

val parse_string : string -> (data * obj LargeArray.t)
(** [parse_string s] is [fst (parse_string_with_counts ctx s)], where [ctx]
    names the file ["<string>"] and the library and the segment
    ["<unknown>"], and refuses cycles. *)

val parse_channel_with_counts :
  MarshalScan.context -> in_channel -> (data * obj LargeArray.t) * MarshalScan.counts
(** [parse_channel_with_counts ctx ch] reads the marshalled value at the
    position of [ch] with [MarshalScan]'s [Analyze] grammar and the context
    [ctx], the bytes left in the file after that position bounding it, and
    returns the entry point and the reification of the memory, and the
    scan's counts, leaving [ch] at the byte after the value. [ch] must be
    seekable: this reads its length ([LargeFile.in_channel_length]) and
    seeks it to the value's end, which raise [Sys_error] on a pipe. A
    refused stream raises [MarshalScan.Load_refused], or, for stock framing
    failures ([MarshalScan.scan_string]), [Failure] or [End_of_file], each
    before anything is allocated from the count or the item it refuses. *)

val parse_bytes_with_counts :
  MarshalScan.context -> Bytes.t -> len:int -> (data * obj LargeArray.t) * MarshalScan.counts
(** [parse_channel_with_counts] on the value at the start of the first
    [len] bytes of a buffer, those bytes bounding it. *)

val parse_string_with_counts :
  MarshalScan.context -> string -> (data * obj LargeArray.t) * MarshalScan.counts
(** [parse_bytes_with_counts] on a whole string. *)

(** {6 Functorized version} *)

module type Input =
sig
  type t
  val input_byte : t -> int
  (** Input a single byte *)

  val input_binary_int : t -> int
  (** Input a big-endian 31-bits signed integer *)
end
(** Type of inputs *)

module type S =
sig
  type input
  val parse : input -> (data * obj LargeArray.t)
  (** Return the entry point and the reification of the memory out of a
      marshalled structure. *)
end

module Make (M : Input) : S with type input = M.t
(** Functorized version of the previous code. [parse i] reads one marshal
    frame with [M.input_byte] alone: its 20-byte header (32 for a big
    header), then the data bytes the header declares. It stores the frame
    in chunks allocated as bytes arrive, not in a buffer sized from the
    declaration. A frame whose length cannot fit in a native [int] is
    refused before its data is read. No length or seek operation is
    required from [M].

    The complete stored frame bounds the same scanner-backed graph
    decoder as the counted functions. Its context names the file
    ["<input>"] and the library and segment ["<unknown>"], and refuses
    cycles. This route uses storage linear in the frame size, with a
    fixed-size replay window; the returned graph retains none of it.

    Changed malformed-input acceptance: unlike the counted routes and
    [parse_string], which ignore [data_len], this route requires the value
    to consume the whole stored frame. It refuses a declaration shorter
    or longer than the value. An oversized declaration can consume
    following bytes before refusal; no rollback is promised. On success,
    [i] has given exactly one frame, leaving following bytes unread.

    An unknown magic is refused after the first 20 bytes. Scanner
    refusals raise [MarshalScan.Load_refused] or, for stock framing
    failures, [Failure]. Exceptions from [M.input_byte], including
    [End_of_file] inside the header or body, escape unchanged; no parsing
    or retry follows a source exception. *)

val instantiate : data * obj LargeArray.t -> Obj.t
(** Create the OCaml object out of the reified representation. A forward
    block of size 1 is created only once its field is, so that no
    collection can meet it before its field is set. *)
