(************************************************************************)
(*         *      The Rocq Prover / The Rocq Development Team           *)
(*  v      *         Copyright INRIA, CNRS and contributors             *)
(* <O___,, * (see version control and CREDITS file for authors & dates) *)
(*   \VV/  **************************************************************)
(*    //   *    This file is distributed under the terms of the         *)
(*         *     GNU Lesser General Public License Version 2.1          *)
(*         *     (see LICENSE file for the text of the license)         *)
(************************************************************************)

val check : Environ.env -> Names.Constant.t -> Mod_subst.substitution list
  -> Cooking.cooking_info list -> Constr.constr -> Constr.types
  -> stock:(Environ.env -> Constr.constr -> Constr.types -> unit) -> unit
(** [check env kn sub ci body ty ~stock]: [env] is the environment of the
    opaque constant [kn] (after [push_subgraph]), [body] its cooked body
    (after [subst_mps_list sub]), [ty] its statement ([const_type]), [sub]
    and [ci] its module substitutions and cooking information
    ([Opaqueproof.repr]). [stock env body ty] is the stock check. Accepts
    when [stock] accepts the body and the statement with some section
    variables named and some applications of section constants bound once
    each, by constants, in the environment (checkDischarged.ml says which,
    and why the verdict stays [stock]'s). Otherwise runs [stock env body ty]
    once, whose verdict and error stand; without [share_reduction], with
    rewrite rules allowed, for a body with no block, with [sub] not empty,
    for an [env] with named variables, without 16 bytes of /dev/urandom for
    the module path of those constants, with a debug component on that this
    check does not vouch for, with ROCQ_VMZNATIVE_DUMP set, or with
    ROCQ_VM_BINNUM_STATS set to anything but "0", runs only that.

    Before the rewritten check runs, the leaf gate falls back unless, among
    the leaves of the cooked body, of the statement and of the declarations
    of the inductives that their matches read, no two constants have one
    user name and two canonical names (nor two inductives or constructors
    one user mutual inductive and two canonical ones), and no constant
    names the module path of those constants; checkDischarged.ml says why
    that suffices.

    A native cast in the body or the statement under the named variables
    makes [check] fall back too, before the rewritten check runs. In the
    body, where [leq_constr_univs] does not accept the cast's two types,
    the stock check compares them closed over the whole rel context, the
    block included, where the rewritten check has the named variables in
    the environment instead. checkDischarged.ml says why one in the
    statement falls back too.

    The rewritten check is accepted only when it accepted and wrote
    nothing: anything it writes abandons it and is dropped, and [stock]
    then runs on the cooked body and writes its own. So what rocqchk prints
    while it checks a file is what rocqchk without this check prints, with
    one exception, stated and not closed: where the bytecode
    compiler refuses to compile a global for size (kernel/vmerrors.ml), it
    prints "Cannot compile code for virtual machine..." and its slot is
    cached anyway, so a rewritten check that is the first to compile such a
    global holds that line back and nothing prints it again. It removes a
    line and never adds one, so it cannot push a stream past a reader's
    limit, and it changes no verdict, exit code or stdout.

    The two environment switches above are the two that write a record of
    this check's own VM work past the formatter whose output the check
    captures: ROCQ_VM_BINNUM_STATS, whose counts of the machine's routines
    an abandoned check's VM work would raise, printed by each process after
    its checking has ended, which a test of the suite shows; and
    ROCQ_VMZNATIVE_DUMP, whose file is written to a channel of its own while
    a body is compiled, so a line only this check wrote would neither be
    caught nor abandon it - a precaution, with no case known where this
    check writes a line the stock check does not.
    checkDischarged.ml says why, which debug components the check vouches
    for, and which other switches of the VM print nothing and are left out.

    An interrupt or memory exhausted ends it as it ends [stock]. With
    ROCQCHK_COOK_CROSS_CHECK set (test only), raises an anomaly when putting
    the variables and those applications back does not give the cooked
    terms (the body and the statement under the named variables, their
    types, the bound applications' values and types, and the cooked body
    from the named variables and the body under them), or when the stock
    check's [HConstr.of_constr] of the cooked body, in [env], gives a term
    that is not [Constr.equal] to it (it makes no separate assertion that
    raw names or stored hashes are preserved ([Constr.equal] compares
    canonical names, and [KerName.equal] can also reject unequal cached
    hashes)). With
    ROCQCHK_DISCHARGED_TRACE set (test only), prints to stderr "rocqchk:
    the rewritten check accepted <kn>" or "rocqchk: the stock check ran
    for <kn>", followed by " (the leaf gate)" when a leaf clash
    ([Leaf_clash]) made it fall back, or by " (a native cast)" when a
    native cast ([Native_cast]) did; unset, it prints nothing. With
    ROCQCHK_CAPTURE_RAISE set (test only), the rewritten check's capture of
    its output raises [Sys.Break], [Out_of_memory] or a [Failure], or writes
    text, at the points of the capture that the variable names
    (checkDischarged.ml says how); so the run ends with that exception, or
    falls back to [stock] where the text was written, and never accepts a
    body that [stock] refuses. *)

val accepted_silently : (unit -> bool) -> bool
(** [accepted_silently f] runs [f] with the output functions of
    [Format.err_formatter] swapped for ones that only note whether a
    character was written, flushes what [f] left pending while they are
    swapped, and restores the functions it found on every exit, an
    exception included, outside a window that checkDischarged.ml names. It
    is true when [f] returned true and wrote nothing, false when [f]
    returned false or wrote; an exception of [f] is raised again in
    preference to one of that flush, which is raised where [f] returned.
    Exported for the unit test of that restore
    (test-suite/unit-tests/checker/checkDischarged_capture_test.ml); [check]
    is its one caller in rocqchk. *)
