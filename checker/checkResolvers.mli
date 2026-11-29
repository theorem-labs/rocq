(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** An entry of a delta resolver, key and target: an [Equiv] hint, or a
    module equivalence. *)
type resolver_entry =
  | KnEntry of Names.KerName.t * Names.KerName.t
  | MpEntry of Names.ModPath.t * Names.ModPath.t

(** Why [check_resolvers] refuses an entry: the stored hash of its key is not
    its name's; its key is outside the resolver's owner and declared; its
    key is a strict prefix of the owner; or no alias check reads it, and its
    target has another label, is declared nowhere, or, for a key at a
    rewrite-rules field, is not a rewrite-rules field. *)
type unjustified_entry =
  | StoredHash
  | DeclaredOutside
  | AboveOwner
  | TargetLabel
  | TargetUndeclared
  | TargetNotRules

(** [Root]: the root of the resolver is not its owner. *)
type unjustified =
  | Root
  | Entry of resolver_entry * unjustified_entry

exception UnjustifiedEntry of {
  library : Names.DirPath.t;
  owner : Names.ModPath.t;
  why : unjustified;
}

(** [check_resolvers env library mb] refuses with [UnjustifiedEntry] a delta
    resolver that the module [mb] of [library] stores, when its root is not
    its owner's path or it has an entry that the alias checks of
    [Mod_checking.check_module] do not read and that the rule written in
    checkResolvers.ml does not accept. [env] holds the libraries loaded
    before [library]. *)
val check_resolvers : Environ.env -> Names.DirPath.t -> Mod_declarations.module_body -> unit
