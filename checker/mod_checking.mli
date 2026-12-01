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

val set_indirect_accessor : (Opaqueproof.opaque -> Opaqueproof.opaque_proofterm) -> unit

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

(** The refusal of a stored registration of the primitive inductive type
    [prim] that no visit of its user part consumed: [stored] is the name it
    stores, [declared] the name that the last visit of that user part
    declared. *)
exception IndRegistration of { declared : Names.MutInd.t; stored : Names.MutInd.t; prim : CPrimitives.prim_ind_ex }

(** The registration refusals of a checked library: an inconsistent
    primitive inductive registration, a registration of an unknown
    inductive, and a registration of an unknown constant. *)
type registration_error =
  | InconsistentPrimitiveRegistration of Names.MutInd.t
  | UnknownIndRegistration of Names.MutInd.t
  | UnknownConstRegistration of Names.Constant.t

exception RegistrationError of registration_error

(** Record assumptions hidden by module signatures without type checking. *)
val collect_module_opaques : Environ.env -> Names.Cset.t Names.Cmap.t -> Names.ModPath.t -> Mod_declarations.module_body -> Names.Cset.t Names.Cmap.t
