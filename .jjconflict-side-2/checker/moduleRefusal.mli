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

(** The messages of rocqchk's refusals of a library's modules. A module
    typing error has the words of vernac/himsg.ml, without the terms and the
    universes it carries; each name is quoted through [CheckNames.quote]; and
    each message is one line, so that dev/ci/forge-check.sh matches it. *)

val typing : Modops.module_typing_error -> Pp.t
(** The message of a [Modops.ModuleTypingError] outside the check of a
    library's modules. *)

val typing_refused :
  DirPath.t -> (KerName.t * KerName.t) option -> Modops.module_typing_error -> Pp.t
(** [typing_refused library entry error]: the message of a module typing
    error raised while checking [library], naming the delta-resolver [entry]
    (key -> canonical) that provoked it, when there is one. *)

val unknown_module : DirPath.t -> ModPath.t -> Pp.t
(** [unknown_module library mp]: the message for a module path [mp] that is
    not in the environment while [library] is checked. *)

val unjustified : DirPath.t -> ModPath.t -> CheckResolvers.unjustified -> Pp.t
(** [unjustified library owner why]: the message of a
    [CheckResolvers.UnjustifiedEntry] for the resolver of [owner] in
    [library]. *)
