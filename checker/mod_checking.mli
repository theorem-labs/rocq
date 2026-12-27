(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** The library whose declarations are being checked, if any, for the
    messages of [Coqchk_main.explain_exn]. [with_library lib f] runs [f]
    with [lib] as the library, and puts back the one before when [f]
    returns; when [f] raises, [lib] stays, for the printer to read. *)
val current_library : unit -> Names.DirPath.t option
val with_library : Names.DirPath.t option -> (unit -> 'a) -> 'a

val set_indirect_accessor :
  (Names.Constant.t -> Opaqueproof.opaque -> Opaqueproof.opaque_proofterm) -> unit
(** The body of an opaque constant, given the constant and its handle. *)

val compile_module_bytecode : Environ.env -> Vmlibrary.t -> Names.ModPath.t ->
  'a Mod_declarations.generic_module_body ->
  Vmlibrary.t * 'a Mod_declarations.generic_module_body
(** Recompile the VM bytecode of every constant of a module (type) body from its
    body, discarding whatever code the [.vo] file claims, and add it to the given
    table. *)

val check_module : Environ.env -> Names.Cset.t Names.Cmap.t -> Retroknowledge.action list -> Names.ModPath.t -> Mod_declarations.module_body -> Names.Cset.t Names.Cmap.t

(** The refusals of [check_module] that name the library it checks.
    [ModuleTypingRefused]: a module typing error, and when an alias check
    raised it, the alias: its user name and its canonical name.
    [UnknownModule]: a module expression names [mp], which the environment
    does not hold. *)
exception ModuleTypingRefused of {
  library : Names.DirPath.t;
  entry : (Names.KerName.t * Names.KerName.t) option;
  error : Modops.module_typing_error;
}
exception UnknownModule of { library : Names.DirPath.t; mp : Names.ModPath.t }

exception BadConstant of Names.Constant.t * Pp.t

(** The refusals that [check_module] raises as [RegistrationError], of a
    library's stored registrations of an inductive or a constant: an
    inconsistent primitive inductive registration, a registration of an
    unknown inductive, a registration of an unknown constant, and a stored
    registration of a primitive inductive type that no visit of its user
    part consumed. The other registration refusals go elsewhere: a primitive
    type's registration as [BadConstant], a second registration of a
    primitive type or inductive type that differs from the first as
    [Primred.IncompatibleDeclarations], a registered block's shape as
    [CheckInductive.RegistrationRefused], and a registration whose packet
    index is past its block as [Type_errors.NameError (NoPacket _)]. *)
type registration_error =
  | InconsistentPrimitiveRegistration of Names.MutInd.t
  | UnknownIndRegistration of Names.MutInd.t
  | UnknownConstRegistration of Names.Constant.t
  | IndRegistration of { declared : Names.MutInd.t; stored : Names.MutInd.t; prim : CPrimitives.prim_ind_ex }
      (** [stored] is the stored registration's name, [declared] the name
          that the last visit of its user part declared, and [prim] the
          primitive inductive type. *)

exception RegistrationError of registration_error

(** Record assumptions hidden by module signatures without type checking. *)
val collect_module_opaques : Environ.env -> Names.Cset.t Names.Cmap.t -> Names.ModPath.t -> Mod_declarations.module_body -> Names.Cset.t Names.Cmap.t
