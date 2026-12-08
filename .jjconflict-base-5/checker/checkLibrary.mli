(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

open CUnix
open Names
open Safe_typing

type section_path = {
  dirpath : string list;
  basename : string;
}

type object_file =
| PhysicalFile of physical_path
| LogicalFile of section_path

val path_of_dirpath : DirPath.t -> section_path
(** A library's full logical name as a [LogicalFile] names it: its last
    component is the [basename], and the others, last first, the [dirpath].
    @raise Failure on the empty name. *)

type logical_path = DirPath.t

val default_root_prefix : DirPath.t

val add_load_path : physical_path * logical_path -> unit

val recheck_library : ?output_context:bool -> safe_environment ->
  norec:object_file list ->
  admit:object_file list ->
  check:object_file list -> safe_environment * Cset.t Cmap.t

val unchecked : unit -> DirPath.t list
(** The libraries the last [recheck_library] imported without a kernel check,
    in the order it imported them: the [admit] libraries with their
    dependencies, and the dependencies of the [norec] libraries that no
    [check] library depends on. A library given with [norec] or [check] is
    never one of them. *)

val library_name : object_file -> DirPath.t
(** The full logical name the load path gives a library named on the command
    line, as [recheck_library] resolves it: a [.vo] file is named after the
    logical path its directory is bound to.
    @raise CErrors.UserError when the library is not found. *)

val indirect_accessor :
  Constant.t -> Opaqueproof.opaque -> Opaqueproof.opaque_proofterm
(** [indirect_accessor kn o]: the body of the opaque constant [kn] of a loaded
    library, from the table of opaque proofs that its handle [o] names. The
    table is read, and kept, the first time this process needs it, so this
    serves the main process as well as a worker.
    @raise MarshalScan.Load_refused when the handle names a library with no
    table, or a [DirPath.t] that is not a list of strings, when its index is
    not an integer or is outside the table, or when the table, read for the
    first time, is refused: its bytes changed since the library was
    interned, or it fails [Validate]. *)

val trace_checker_scan : string -> unit
(** Under [-d checker-scan] only: writes the line, as is, on standard error,
    through [Format.err_formatter]'s output functions, and flushes. The
    checker-scan trace lines ([intern], [scan], [opaques ...],
    [challenge load ...]) are all written through it. The line is given
    without its newline, which [trace_checker_scan] writes after it. *)

val library_context :
  route:MarshalScan.route -> file:string -> DirPath.t -> string -> MarshalScan.context
(** [library_context ~route ~file dir segment]: the context of the segment
    [segment] of the library [dir] read from [file] on [route], in which
    [MarshalScan.refuse] refuses it. Its library is the name of [dir] through
    [CheckNames.text], rendered once for all of the library's segments: a
    refusal escapes and cuts each piece it takes from a [.vo] file once. *)

(** {6 The refusal of an opaque proof's handle} *)

val refusal_library : Constant.t -> DirPath.t
(** The library a refusal of the constant's handle names: the root of its
    user name, [ModPath.dp (Constant.modpath kn)], never its canonical one. *)

val refusal_file_from :
  recorded:(DirPath.t -> string option) -> locate:(DirPath.t -> string option) ->
  DirPath.t -> string
(** The file a refusal names for a library: the one [recorded] gives, else
    the one [locate] gives, else [no file of library <l> is loaded], the
    library's name through [CheckNames.text]. *)

val outside_table_reason : index:int -> length:int -> string
(** The reason of the refusal of a handle whose [index] is outside its
    table of [length] entries. The index prints as its number, or as
    [(not an integer)] when it is a block, which a crafted file read
    unvalidated can give a handle ([Opaqueproof.repr_handle] is the
    identity). *)

val missing_table_reason : constant:Constant.t -> table:DirPath.t -> index:int -> string
(** The reason of the refusal of the constant's handle that names [index] of
    the table of the library [table], which no loaded library holds. It names
    the constant by its user name, then [(canonical <name>)] when its
    canonical name differs, each name and [table] through
    [CheckNames.text]. A crafted file read unvalidated can give a handle
    any [table] and any [index]: a [table] that is not a list of strings
    prints as [(not a library name)], and an [index] that is not an integer
    as [(not an integer)]. *)

(** {6 The challenge side of [rocqchk -compare]} *)

type tables
(** This module's per-library tables: the loaded libraries, their tables of
    opaque proofs, the dependency graph and the load path. They are keyed by
    library name, and the challenge libraries have the answer's names, so the
    two sides each need a set of their own. *)

val fresh_tables : unit -> tables
(** Empty library tables, with the load path as it is. *)

val swap_tables : tables -> tables
(** [swap_tables t] installs [t] and returns what was there. *)

type challenge_library

val intern_challenge :
  physical_path list -> DirPath.t list ->
  (DirPath.t * challenge_library) list * (DirPath.t * challenge_library) list
(** [intern_challenge files shared] reads the challenge [files] and their
    dependencies, then the [shared] libraries and theirs, in dependency
    order, without importing any of them into an environment. The first
    result is the files' closure, the second every library read, the files'
    closure first. A library both reach is read once. *)

val challenge_deps :
  (DirPath.t * challenge_library) list -> (DirPath.t * (DirPath.t * vodigest) array) list
(** The dependency digests each interned library records. *)

val challenge_files :
  (DirPath.t * challenge_library) list -> (DirPath.t * physical_path) list
(** The file each interned library was read from, as the loader recorded
    it. *)

val import_challenge :
  safe_environment -> (DirPath.t * challenge_library) list -> safe_environment
(** Import the interned libraries without checking them. *)

val library_file : DirPath.t -> physical_path
(** The file the load path resolves a library name to. *)

val library_univs : DirPath.t -> Univ.ContextSet.t
(** The universe context set that the file of a loaded library records: the
    levels it declares and its constraints, as the kernel adds them when it
    loads that file. It reads the library tables in place, which are the
    answer's outside a challenge load ([swap_tables]), so call it outside
    one. *)

val interned_deps : unit -> (DirPath.t * (DirPath.t * vodigest) array) list
(** The dependency digests every library interned so far records. *)

val interned_files : unit -> (DirPath.t * physical_path) list
(** The file each library loaded so far was read from, as the loader
    recorded it. *)

val cycle_reason : DirPath.t list -> string
(** [cycle_reason chain] is the reason of the refusal of a summary whose
    dependencies close a cycle: [its dependencies form a cycle: ] then the
    names of [chain] joined by [ -> ], as one text through [CheckNames.text].
    [chain] is the whole cycle, its first library repeated at its end:
    [[T.A; T.B; T.A]] gives [T.A -> T.B -> T.A]. *)
