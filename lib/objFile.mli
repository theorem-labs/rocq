(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

val magic_number : int32

type 'a segment = private {
  name : string;
  pos : int64;
  len : int64;
  hash : Digest.t;
}

type 'a id = private { id : string }
(** Private to ensure the phantom tag is injective *)

type in_handle
type out_handle

val make_id : string -> 'a id

exception Bad_vo of { bad_file : string; bad_segment : string; bad_reason : string }
(** The file is not a well-formed object file: its segment [bad_segment] (or
    its ["table of segments"]) is refused for [bad_reason]. Printed as
    [Corrupted file "<file>": segment <segment>: <reason>. Try to rebuild it.],
    a user error (exit code 1). [open_in], [get_segment] and
    [marshal_in_segment] raise it. *)

val check_name_length :
  left:int64 -> max_len:int -> to_int:(int32 -> int) -> int32 ->
  [ `Name of int | `Negative | `Past_end | `Too_long ]
(** [check_name_length ~left ~max_len ~to_int nlen] judges the length [nlen]
    of an entry's name in the table of segments, [left] bytes being left in
    the file after it, on a runtime whose longest string has [max_len] bytes
    and whose conversion of an [int32] is [to_int]. The first rule that holds
    decides: [nlen < 0] is [`Negative]; more than [left] is [`Past_end]; more
    than [max_len] is [`Too_long]; else [`Name (to_int nlen)]. Every test is
    on [nlen] itself, before [to_int]. *)

val name_length_reason : entry:int -> max_len:int -> int32 -> string
(** The reason of [Bad_vo] for the entry [entry] (from 0) of the table whose
    name length [check_name_length] found [`Negative] or [`Too_long]. *)

val with_table_reader : file:string -> (unit -> 'a) -> 'a
(** [with_table_reader ~file f] runs [f], the reader of the header and the
    table of segments of [file], and maps its exceptions, in this order:
    [End_of_file] to the user error [<file>: premature end of file. Try to
    rebuild it.]; [Failure s] and [Sys_error s] to [<file>: <s>. Try to
    rebuild it.]; [System.Bad_magic_number], [System.Bad_version_number] and
    [Bad_vo] are raised again; any other non-critical exception
    ([CErrors.noncritical]) becomes [Bad_vo] of the table of segments; a
    critical one passes unchanged. *)

val open_in : file:string -> in_handle
val close_in : in_handle -> unit
val marshal_in_segment : in_handle -> segment:'a id -> 'a * Digest.t
val get_segment : in_handle -> segment:'a id -> 'a segment
val segments : in_handle -> Obj.t segment CString.Map.t

val open_out : file:string -> out_handle
val close_out : out_handle -> unit
val marshal_out_segment : out_handle -> segment:'a id -> 'a -> unit
val marshal_out_binary : out_handle -> segment:'a id -> out_channel * (unit -> unit)
(** [marshal_out_binary oh segment] is a low level, stateful, API returning
    [oc, stop]. Once called no other API can be used on the same [oh] and only
    [Stdlib.output_*] APIs should be used on [oc]. [stop ()] must be invoked in
    order to signal that all data was written to [oc] (which should not be used
    afterwards). Only after calling [stop] the other API can be used on [oh]. *)
