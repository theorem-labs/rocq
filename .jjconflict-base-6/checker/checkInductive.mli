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
open Environ

type ind_retroknowledge = (int * CPrimitives.prim_ind_ex) option

exception InductiveMismatch of MutInd.t * string
(** Some field of the inductive is different from what the kernel infers. *)

exception RecargLabel of {
  block : MutInd.t; label_user : KerName.t; label_can : KerName.t; env_can : KerName.t option }
(** A label of the stored recursive-argument tree of a packet of [block]
    whose canonical part [label_can] is not [env_can]: the canonical part of
    [block] for a label of the block's own inductives, else the one that the
    environment gives the user part [label_user] ([None]: it has none). *)

exception RegistrationRefused of { ind : inductive; prim : CPrimitives.prim_ind_ex; reason : Pp.t }
(** [Safe_typing.check_register_ind] refused the registration of [ind] as
    the primitive inductive type [prim], with the user error [reason]. *)

val check_register_ind : inductive -> 'a CPrimitives.prim_ind -> Declarations.mind_specif -> unit
(** [Safe_typing.check_register_ind], raising [RegistrationRefused]. *)

(*s The following function does checks on inductive declarations. *)

val check_inductive : env -> MutInd.t -> Declarations.mutual_inductive_body -> ind_retroknowledge -> env
