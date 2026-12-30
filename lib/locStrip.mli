(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** Typed removal of source locations, for the objects that a library
    compiled with [rocq compile -write-interface] stores (see the strip
    function of [Libobject.object_declaration]).

    A {e stripper} for a type ['a] is a function ['a -> 'a] written against
    the type: it returns a copy of its argument in which every field of type
    [Loc.t] holds {!fixed} and every field of type [Loc.t option] holds
    [None], and in which nothing else differs. A stripper never inspects the
    runtime shape of a value, so it cannot erase a value that only looks like
    a location. *)

exception Unknown of {
    what : string;  (** what has no stripper *)
    loc : Loc.t option;  (** of the innermost located node around it *)
    owner : string option;  (** the name of the object that holds it *)
  }
(** Raised by a stripper that reaches a value it cannot strip by type, such
    as a generic argument or an extension with no registered stripper. The
    library is then not written: [Libobject.strip_locations] turns the
    exception into an error for the user. *)

val unknown : string -> 'a
(** [unknown what] raises [Unknown] with no location and no owner. *)

val owned : string -> ('a -> 'b) -> 'a -> 'b
(** [owned name f x] is [f x], and names the owner of what [f] cannot
    strip. *)

val fixed : Loc.t
(** The fixed value that replaces a field of type [Loc.t]. *)

val loc : Loc.t -> Loc.t
(** Always {!fixed}. *)

val loc_opt : Loc.t option -> Loc.t option
(** Always [None]. *)

val cast : ('a -> 'b) -> 'a CAst.t -> 'b CAst.t
(** Strip the location of the node and map its value. *)

val leaf : 'a CAst.t -> 'a CAst.t
(** {!cast} for a node whose value holds no location, such as a [lident],
    an [lname] or a [qualid]. *)

val dast : ('a -> 'b) -> ('a, 'c) DAst.t -> ('b, 'c) DAst.t
(** {!cast} for a [DAst] node; a delayed value is forced. *)

val located : ('a -> 'b) -> 'a Loc.located -> 'b Loc.located
(** {!cast} for a [Loc.located] pair. *)
