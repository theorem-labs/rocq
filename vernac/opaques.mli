(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

type 'a const_entry_body = 'a Entries.proof_output Future.computation

(** When set, {!declare_defined_opaque} does not let the kernel check the
    proof, and records it as not checked. Default [false]. The
    [-skip-qed-typecheck] option sets it. The [Skip Qed Typecheck] flag has
    the same effect on each proof declared while it is on. Neither takes
    effect when [Coq_config.qed_kernel_check_forced] holds: in a Rocq
    configured with [-qed-kernel-check forced], the kernel checks every proof
    whatever this reference holds, and turning the flag on is a user error. *)
val skip_qed_typecheck : bool ref

val declare_defined_opaque : ?feedback_id:Stateid.t -> poly:bool ->
  Opaqueproof.opaque_handle -> Safe_typing.private_constants const_entry_body -> unit
val declare_private_opaque : Safe_typing.exported_opaque -> unit

(** A table of opaque proofs. Each entry also records whether the kernel did
    not check the proof, see {!skip_qed_typecheck}. *)
type opaque_disk

val get_opaque_disk : Opaqueproof.opaque_handle -> opaque_disk -> (Opaqueproof.opaque_proofterm * bool) option
val set_opaque_disk : Opaqueproof.opaque_handle -> Opaqueproof.opaque_proofterm -> opaque_disk -> unit

val get_current_opaque : Opaqueproof.opaque_handle -> (Opaqueproof.opaque_proofterm * bool) option
val get_current_constraints : Opaqueproof.opaque_handle -> Univ.ContextSet.t option

val dump : ?except:Future.UUIDSet.t -> unit -> opaque_disk * Opaqueproof.opaque_handle Future.UUIDMap.t

(** Rewrite every stored proof term of a dumped table ([-merge-inductives]
    undoing a merge before the table is written out). *)
val map_disk : (Constr.t -> Constr.t) -> opaque_disk -> opaque_disk

(** A table of as many entries as the given one, each empty: the opaque
    table of a library's interface ([-write-interface]). *)
val erase_disk : opaque_disk -> opaque_disk

module Summary :
sig
  type t
  val init : unit -> unit
  val freeze : unit -> t
  val unfreeze : t -> unit
  val join : ?except:Future.UUIDSet.t -> unit -> unit
end
