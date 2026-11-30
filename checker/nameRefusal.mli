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

(** The messages of rocqchk's refusals of a name whose parts the environment
    does not give its user part, and of a primitive inductive registration.
    Each name is quoted through
    [CheckNames.quote], the library being checked ([Mod_checking]) is named
    when there is one, and each message is one line. *)

val explain_ill_formed : string -> KerName.t -> KerName.t -> KerName.t -> Pp.t
(** [explain_ill_formed kind user occ env_can]: the body of the message of
    [IllFormedConstant] or [IllFormedInductive] ([kind] is "Constant" or
    "Inductive"), without the "Type error: " prefix that
    [Coqchk_main.explain_exn] adds. *)

val explain_name_error : Type_errors.name_error -> Pp.t
(** The message of a [Type_errors.NameError]. *)

val explain_recarg_label :
  MutInd.t -> KerName.t -> KerName.t -> KerName.t option -> Pp.t
(** [explain_recarg_label block label_user label_can env_can]: the message of
    [CheckInductive.RecargLabel]. *)

val explain_ind_registration :
  MutInd.t -> MutInd.t -> CPrimitives.prim_ind_ex -> Pp.t
(** [explain_ind_registration declared stored prim]: the message of
    [Mod_checking.IndRegistration]. *)

val explain_registration_refused :
  MutInd.t -> int -> CPrimitives.prim_ind_ex -> Pp.t -> Pp.t
(** [explain_registration_refused mind packet prim reason]: the message of
    [CheckInductive.RegistrationRefused]. *)

val explain_inconsistent_prim_registration : MutInd.t -> Pp.t
(** The message of an inconsistent primitive inductive registration
    ([Mod_checking]). *)

val explain_unknown_ind_registration : MutInd.t -> Pp.t
(** The message of a retroknowledge registration of an unknown inductive
    ([Mod_checking]). *)

val explain_unknown_const_registration : Constant.t -> Pp.t
(** The message of a retroknowledge registration of an unknown constant
    ([Mod_checking]). *)

val explain_incompatible_declarations :
  'a Primred.action_kind -> 'a -> 'a -> Pp.t
(** The message of a [Primred.IncompatibleDeclarations]. *)

val explain_inductive_error : Type_errors.inductive_error -> Pp.t
(** The message of a [Type_errors.InductiveError], without the environment it
    carries. *)

val explain_inductive_mismatch : MutInd.t -> string -> Pp.t
(** [explain_inductive_mismatch mind field]: the message of a
    [CheckInductive.InductiveMismatch]. *)

val explain_bad_constant : Constant.t -> Pp.t -> Pp.t
(** [explain_bad_constant cst why]: the message of a
    [Mod_checking.BadConstant]. *)
