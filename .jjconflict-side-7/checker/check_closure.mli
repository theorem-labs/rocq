(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

(** The statement report of [rocqchk -statement-report FILE]. *)

type request = {
  req_name : string;  (** a label, printed back as given *)
  req_model : string;  (** the constant whose closure is reported *)
  req_trusted : string option;  (** the constant whose type it must have *)
}

val read_requests : string -> request list
(** One request per line, [<name> <model> [<trusted>|-]], the tokens
    separated by single spaces; a constant is named by the string
    [Names.Constant.to_string] prints. Blank lines and lines starting with [#]
    are skipped. A tab or carriage return on any line is an error.
    @raise CErrors.UserError on any other line. *)

val print : library:(Names.DirPath.t -> bool) -> Environ.env ->
  (Names.Constant.t -> Opaqueproof.opaque -> Opaqueproof.opaque_proofterm) ->
  request list -> unit
(** Print the report, one line per message on the feedback channel:

    {v
STATEMENT REPORT
statement <name> <model> <trusted|-> <verdict> <axiom-count> <flag-count>
axiom <name> <constant>
flag <name> <kind> <object>
END STATEMENT REPORT
    v}

    The verdict is [match] when [Definition f := model] ([Polymorphic] when
    the trusted constant is) is accepted for the field [Parameter f : T] of a
    sealing module type, T being the trusted constant's type and universes:
    the model's type is cumulative to T, a needed universe constraint being
    added when it is consistent with the environment (a polymorphic model at
    a monomorphic T is taken at fresh universes; a polymorphic T requires the
    model's universe context to be T's, and adds no constraint). It is
    [universes-differ] when the types need universe constraints the
    environment or T's context refuses, when the universe contexts differ,
    and for every polymorphic model whose universe context has sort variables
    or constraints: elaborating the definition can minimize those, and the
    check does not replay it, so the sealing may still accept such a model.
    It is [mismatch] when the types are not convertible, and otherwise
    [model-missing], [trusted-missing], or
    [not-requested] (no trusted constant).

    The verdict is about the two constants as the kernel stores them.
    Implicit arguments are elaboration data that the kernel never sees, so a
    model declared with maximal implicit arguments reads [match] when its
    type is the statement's. Whether a bare alias [Definition f := model]
    then elaborates depends on the context it is written in, which this
    checker does not see.

    The axioms are the constants without a body that the selected proof
    witness of the model constant's body and type reaches, and the objects
    that the sentences below add. A public term uses a body-bearing
    declaration in the final environment; a bodyless public declaration uses
    its module implementation, and its dependencies continue in that
    implementation view. This keeps an implementation proof's typing
    conditions from being replaced by an independent signature proof. Literal
    and array terms also reach their registered primitive type. For each
    inductive whose user name lies outside the libraries the answer cannot
    write, the closure also walks its arity as the user wrote it, which the
    kernel types and converts; [Print Assumptions] walks only its reduced form.
    An object lies in a module when its user or its canonical name does. A head
    of an application or of an alias is read through the aliases and
    applications it names, and a functor parameter as the argument bound to it.
    For each object reached, every declaration of the implementation of the
    outermost sealed module ([Module X : T. ... End X.], [Module X : T := E.],
    or a sealed application) that it lies in, of each sealed module that the
    head of a module it lies in, or a head it leads to, is or lies in, and of
    each module inside them but functors, is reached too: the kernel checked
    the signature in the environment of the whole implementation, and each
    argument against its parameter's type, so the signature or the type can
    rest on a declaration that no term names. An application is sealed when its
    head or a head it leads to is or lies in a sealed module, and, outside the
    libraries the answer cannot write, when its type leaves a constant without a
    body, or opaque, that its implementation defines, gives as a primitive, or
    lacks, or drops a constant, an inductive, a module or a rewrite rule that
    its implementation declares, or keeps a constant or an inductive whose
    declaration in its implementation carries a relaxed typing flag that
    the type's does not, in it or in a module inside it, or when its
    implementation cannot be read. For each object reached outside the libraries
    the answer cannot write, the closure also walks the object's declaration in
    the type of each module its user name lies in, with that declaration's
    typing flags, but in a module written [Module X. ... End X.] or
    [Declare Module X : T.], which has only its type. Outside those
    libraries, the closure also walks the object's implementation
    declarations, in the implementation view, with their typing flags: the
    one on its user name, where a constant with a body or an inductive is
    selected from the environment, and, where its canonical name differs (as
    for a copy made by [Include]), the one on its canonical name, whichever
    declaration is selected. Outside those libraries, the closure also walks the
    object's declaration at each module that the reading of its implementation
    passes through (each alias step and each application step, with the step's
    parameters bound to its arguments), in the implementation view, with typing
    flags: in the type of the step's implementation, in the type of a parameter
    that the step is reached through, in the type that each module on the step's
    path gives it, but a module written [Module X. ... End X.] or
    [Declare Module X : T.], and at the steps of each parent's reading; it seals
    nothing and adds no reading, and an object whose step walk cannot end (more
    than 65536 such types for one module, or step lookups nested more than 1024
    deep) is an axiom too. Outside those libraries, it also follows the object
    to each canonical name that an implementation's resolver gives its user or
    canonical name where the environment does not: an [Include] inside the body
    of a functor applied through a functor parameter leaves the applied module's
    own name in the environment, and the application's implementation resolver
    names the included object. An object reached that lies in a module whose
    implementation the checker cannot read (a module whose reading cannot end,
    which only a library written by other means than the kernel holds, or a
    reading that nests more than 1024 readings of aliases and applications,
    after which the module whose reading failed stays unread for the run; or,
    for an object reached through a name outside a library the answer cannot
    write, a module of that library that applies a functor whose body is a
    structure), where that module is sealed or lies in a sealed one, is an axiom
    too, a constant with a body or an inductive included. A module whose head
    reading cannot end (a cycle, more than 1024 nested readings, or a head whose
    seal is unread) is taken as sealed and unread, also when its own
    implementation can be read. An object whose seals walk a sealed
    implementation whose walk cannot end (more than 65536 modules, or modules
    nested more than 1024 deep) is an axiom too. None of these rules holds for
    an object whose name lies in a library that [library] says the answer cannot
    write: such a library's sealed modules are not walked whole, and the closure
    follows only the terms it reaches there. A module of such a library that
    applies a functor whose body is a structure is not read: a term that names
    one of its fields reaches the field as the environment declares it, or as an
    axiom where the environment holds none. An alias, an [Include] or a functor
    application that the answer writes of a library's sealed module, or of a
    module that lies in one, names it under the answer's own path, and that
    sealed module is walked whole, or is unread where it applies a functor whose
    body is a structure. The flags are the relaxed typing conditions of what
    they reach: [type-in-type], [unsafe-fixpoint], [unchecked-eliminations],
    [assumed-positive], [uip] and [indices-not-mattering]. Statements keep
    request order; axioms and flags are sorted.

    The names on [axiom] and [flag] lines are printed names, not identities:
    the constant [g] of a module [Q] of the library [R.P] and the constant
    [g] of the library [R.P.Q] both print [R.P.Q.g]. No grader may check
    these lines against a permitted list by name; [rocqchk -compare] judges
    each axiom and flag by the object itself ([axioms_and_flags]). *)

val reported_as_axiom : exn -> bool
(** Whether an opaque body whose read raised this exception is reported as an
    axiom, with a warning: a non-critical exception ([CErrors.noncritical])
    that is not a loader refusal ([MarshalScan.is_load_refusal]), which ends
    the run instead. *)

(** {6 The closure, for [rocqchk -compare]} *)

val library_of : Names.ModPath.t -> Names.DirPath.t option
(** The library a module path lies in; [None] under a functor parameter. *)

type closure_state

val closure_state : library:(Names.DirPath.t -> bool) -> Environ.env ->
  (Names.Constant.t -> Opaqueproof.opaque -> Opaqueproof.opaque_proofterm) -> closure_state
(** A state the walk's caches live in; share one across the constants of a
    run. [library dp] says whether the library [dp] is one the answer cannot
    write, from where its file came, never from its name ([print]). *)

val axioms_and_flags :
  closure_state -> Names.Constant.t ->
  (string * Names.GlobRef.t) list * (string * string * Names.GlobRef.t) list
(** The axioms the constant's proof reaches, each with the name it prints,
    sorted by that name, and the relaxed typing flags [(kind, printed
    object, object)] it rests on, sorted by kind and printed name. An axiom
    or a flag's object is the object itself: two objects that print the
    same name are two entries ([R.P.Q.g] can be the constant [g] of the
    library [R.P.Q] or the constant [g] of a module [Q] of the library
    [R.P]). A flag of an inductive block names its first inductive. The
    closure is the one the statement report walks ([print]). *)
