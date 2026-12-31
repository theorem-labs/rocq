(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

open Names

(** This module provides functions to load, open and save
  libraries. Libraries correspond to the subclass of modules that
  coincide with a file on disk (the ".vo" files). Libraries on the
  disk comes with checksums (obtained with the [Digest] module), which
  are checked at loading time to prevent inconsistencies between files
  written at various dates.
*)

(** Type of libraries loaded in memory *)
type library_t

(** Whether a library of a required closure is fully loaded (its objects are
    replayed) or only safe-loaded (imported kernel-side, full-qualified names
    only). *)
type require_mode = ModeFull | ModeSafe

(** {6 ... }
    Require = load in the environment *)
val require_library : (require_mode * library_t) list -> unit

(** Intern from a .vo file located by libresolver *)
module Intern : sig
  module Provenance : sig
    type t = string * string
    (** A pair of [kind, object], for example ["file",
        "/usr/local/foo.vo"], used for error messages. *)
  end

  type t = DirPath.t -> (library_t, Exninfo.iexn) Result.t * Provenance.t
end

val intern_from_file : CUnix.physical_path ->
  (library_t, Exninfo.iexn) Result.t * Intern.Provenance.t

(** Intern the dependency closure of the given roots, compute per-library
    modes ([cmd_safe] is the command mode: [false] for [Require], [true] for
    [Require (safe)]), register the syntactic part and return the interp-side
    closure tagged with the computed modes. *)
val require_library_syntax_from_dirpath
  : cmd_safe:bool
  -> intern:Intern.t
  -> DirPath.t Loc.located list
  -> (require_mode * library_t) list

(** {6 Start the compilation of a library } *)

(** End the compilation of a library and save it to a ".vo" file, or a
    ".vos" file, depending on the todo_proofs argument.

    [output_native_objects]: when producing vo objects, also compile
    the native-code version.

    [interface]: also write there the interface of the library: the
    summary, library and vm segments of the file, byte for byte, and an
    opaque table of as many entries, all empty, so that the library digest
    that an importer records is the file's. Then no object of the library
    stores a source position, in either file ([Libobject.strip_locations]), and
    the bytes of these segments depend on their value alone ([MarshalCanon]).
    An object whose positions cannot be removed, or a value that cannot be
    copied, is an error, raised before either file is written. An interface
    already there is removed before the file is written.
    [rocq compile -write-interface] gives it. *)

val sorted_context_set : Univ.ContextSet.t -> Univ.ContextSet.t
(** The same levels and constraints, added to empty sets in their order: the
    trees of the two sets then depend on their elements alone. *)

type 'doc todo_proofs =
 | ProofsTodoNone (* for .vo *)
 | ProofsTodoSomeEmpty of Future.UUIDSet.t (* for .vos *)

val save_library_to :
  ?interface:string ->
  'document todo_proofs ->
  output_native_objects:bool ->
  DirPath.t -> string -> unit

(** Save library to library_t format, that can be used later in
    [require_library_syntax_from_dirpath] *)
val save_library : DirPath.t -> library_t

(** {6 Interrogate the status of libraries } *)

  (** - Tell if a library is loaded *)
val library_is_loaded : DirPath.t -> bool

(** - Tell which libraries are loaded, in the order by which they were loaded. *)
val loaded_libraries : unit -> DirPath.t list

val library_compiled : DirPath.t -> Safe_typing.compiled_library

(** {6 Native compiler. } *)
val native_name_from_filename : string -> string

(** {6 Opaque tables} *)

(** Changes whenever the opaque proofs of a loaded library can have changed:
    at each library file read, also by a [Require] that then fails, which can
    replace the opaque proofs of a library that stays loaded. The rollback of
    a failed command does not undo that, and does not change
    [Global.env ()]. The opaque proofs of the library being compiled are part
    of the state and are not counted. *)
val opaque_tables_generation : unit -> int

(** [content_digests ()] maps a loaded library to a digest of its name, of
    the digest its file records for its declarations, of the digest the file
    its opaque-proof table was read from records for that table, and of the
    same digest of every library it depends on, transitively; [None] for a
    library that is not loaded, such as the one being compiled. Two processes
    that give a library the same digest have loaded the same declarations and
    opaque proofs for it and for everything it depends on, as far as the
    digests the files record tell. A library whose opaque table was replaced
    by a later, failing [Require] gets [None], since its proofs then come from
    a file whose own dependencies this library does not record. The function
    memoizes: call it again after a library or an opaque table is loaded. *)
val content_digests : unit -> (DirPath.t -> Digest.t option)

(** {6 Opaque accessors} *)
val indirect_accessor : Global.indirect_accessor
[@@deprecated
  "(8.20) Most commands should not be accessing opaque data. \
   Use coqpp's \"opaque_access\" state specifier if you actually need it."]
