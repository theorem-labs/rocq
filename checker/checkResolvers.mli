(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** An entry of a delta resolver: a key and a target for an [Equiv] hint or a
    module equivalence, or the key alone for an [Inline] hint. *)
type resolver_entry =
  | KnEntry of Names.KerName.t * Names.KerName.t
  | MpEntry of Names.ModPath.t * Names.ModPath.t
  | InlineKey of Names.KerName.t

(** Why [check_resolvers] refuses an entry: the stored hash of its key is not
    its name's; its key is outside the resolver's owner ([OutsideOwner]); its
    key is a strict prefix of the owner ([AboveOwner]); no alias check reads
    it, and its target has another label, is declared nowhere, or, for a key
    at a rewrite-rules field, is not a rewrite-rules field; or it is a
    module-path entry keyed at the owner or at a module nested in it through
    modules that are no functors, whose target is another path, which nothing
    declares ([ModuleTargetUndeclared]). An [Inline] key is refused only when
    it is outside or above the owner. *)
type unjustified_entry =
  | StoredHash
  | OutsideOwner
  | AboveOwner
  | TargetLabel
  | TargetUndeclared
  | TargetNotRules
  | ModuleTargetUndeclared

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
    its owner's path or it has an entry that the rule written in
    checkResolvers.ml does not accept: one that the alias checks of
    [Mod_checking.check_module] do not read, or a module-path entry to
    another path, keyed at the owner or at a module nested in it through
    modules that are no functors. [env] holds the libraries loaded before
    [library]. *)
val check_resolvers : Environ.env -> Names.DirPath.t -> Mod_declarations.module_body -> unit
