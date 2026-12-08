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
open Mod_declarations
open Environ

(** [check_subtypes state env mp_sub mp_super super] checks that the module
    at [mp_sub] has a type which is a subtype of [super] (expected to live
    at [mp_super]).

    [direct] may be set when the fields of the module at [mp_sub] are part
    of [env], unsubstituted — e.g. the current interactive module, a module
    already added to the environment, or a module about to be closed. The
    fields are then looked up in the environment on demand instead of
    walking (and strengthening) the whole signature eagerly, which makes the
    check proportional to the size of [super] instead of the size of the
    subtype's signature. *)
val check_subtypes : ?direct:bool -> ('a, Conversion.graph_inconsistency) Conversion.universe_state -> env -> ModPath.t -> ModPath.t -> module_type_body -> 'a

(** Check that a declaration whose user and canonical names differ is a valid
    alias of the canonical declaration already present in the environment.
    An alias must keep its target's label (the invariant of [Mod_subst]).
    A constant alias must be a definition: coqc writes an alias only for a
    field it strengthened to [Def]. A refusal is [AliasMismatch]. *)
val check_constant_alias : env -> Constant.t -> Declarations.constant_body -> unit
val check_inductive_alias :
  env -> MutInd.t -> Declarations.mutual_inductive_body -> MutInd.t option -> unit

(** The part of [check_inductive_alias] that reads no declaration: the labels
    of the two names, and the presence of the target in the environment. It
    runs no conversion, so it can run before the block is typed. It returns
    the target that [check_inductive_alias] then compares the block with, or
    [None] when the names agree. A refusal is [AliasMismatch]. *)
val check_inductive_alias_name : env -> MutInd.t -> MutInd.t option

(** [AliasMismatch (user, canonical, e)]: the alias of [canonical] under the
    name [user] is refused with the module typing error [e]. *)
exception AliasMismatch of KerName.t * KerName.t * Modops.module_typing_error

val check_polymorphic_universes :
  Environ.env ->
  UVars.AbstractContext.t -> UVars.AbstractContext.t ->
  bool

(** Successful field checks are cached; cached verdicts remain valid as
    long as the global environment evolves monotonically. This function
    must be called whenever the global state is rolled back in time
    (e.g. Undo, Reset, document navigation), as rolling back may remove
    universe constraints that cached verdicts rely on. *)
val flush_cache : unit -> unit
