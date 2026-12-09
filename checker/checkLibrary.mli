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

val indirect_accessor : Opaqueproof.opaque -> Opaqueproof.opaque_proofterm
(** The body of an opaque constant of a loaded library, from that library's
    table of opaque proofs. The table is read, and kept, the first time this
    process needs it, so this serves the main process as well as a worker. *)

val trace_checker_scan : string -> unit
(** Under [-d checker-scan] only: writes the line, as is, on standard error,
    through [Format.err_formatter]'s output functions, and flushes. The
    checker-scan trace lines ([intern], [scan], [opaques ...],
    [challenge load ...]) are all written through it. The line is given
    without its newline, which [trace_checker_scan] writes after it. *)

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
