#!/usr/bin/env python3
"""Deterministic generator of honest Rocq module shapes.

Writes one ``.v`` file per shape into OUT (argv[1], default ``corpus``).  Every
file defines a module structure in an *implementation* and checks it against a
*signature* that declares the same structure, so the kernel's module subtyping
runs -- also under functors, which is where module subtyping's canonical-name
transport is most subtle.  The shapes exercise, nested at most three deep:

  * module types nested in module types and in functors;
  * ``Include`` of a functor parameter and of a module type;
  * functor parameters, and functors of functors;
  * ``with Module`` and ``with Definition``;
  * module aliases and aliases of aliases;
  * a nested functor whose body includes its own parameter;
  * sealing (``:``) and transparent ascription (``<:``);

with fields of several kinds (``Parameter``, ``Definition``, ``Inductive`` and
its constructors used in a later field, and a field whose type names a
parameter's field ``X.t`` or an included field ``t``).

Every shape is well-typed Rocq that a correct checker accepts; only ``Set``
and small inductive types defined in each file are used, so the corpus is
self-contained and compiles with ``-noinit``.  No randomness: the output is a
pure function of this source.

The base-refused shapes (``f3`` with one or two aliasing steps) are honest
Rocq that the base release refuses at ``rocq compile`` and this build accepts.
Their names are listed in ``base-refused.list`` beside ``shapes.list``.
"""
import itertools
import os
import sys

OUT = "corpus"  # the output directory; set by main().

# A parameter/included module type with an abstract carrier and one value.
T = "Module Type T. Parameter t : Set. Parameter z : t. End T.\n"

_names = []
_base_refused = []


def emit(name, src):
    _names.append(name)
    with open(os.path.join(OUT, name + ".v"), "w") as f:
        f.write(src)


# -- small reusable builders ------------------------------------------------

def paths(incl):
    """Ways to name the abstract carrier of parameter X: via Include (t) or the
    parameter path (X.t).  ``t`` is only in scope when X is included."""
    return ["t", "X.t"] if incl else ["X.t"]


def zexpr(incl):
    return "z" if incl else "X.z"


def extra_lines(extra):
    """Fields added, identically, to both the implementation and the signature.
    ``ind`` is an Inductive whose constructor is used in a later Definition."""
    if extra == "c":
        return ["Inductive b : Set := b0.", "Definition c : b := b0."]
    if extra == "ind":
        return ["Inductive d : Set := D0 | D1 (m : d).",
                "Definition e : d := D1 D0."]
    return []


def seal(gname, asc, signame, implname, alias):
    """``Module G <asc> SIG := IMPL`` preceded by 0..2 aliasing steps."""
    cur = implname
    out = []
    if alias >= 1:
        out.append("Module %s_a1 := %s." % (implname, cur)); cur = implname + "_a1"
    if alias >= 2:
        out.append("Module %s_a2 := %s." % (implname, cur)); cur = implname + "_a2"
    out.append("Module %s %s %s := %s." % (gname, asc, signame, cur))
    return out


def nested_axes():
    """The seven axes f1 and f2 iterate, in one place: the ascription, whether
    X is Included, the path spelling on the implementation and the signature
    side (both depend on Include), the kind of the y field, the extra fields
    and the number of aliasing steps."""
    for asc, incl in itertools.product([":", "<:"], [True, False]):
        for pI, pS in itertools.product(paths(incl), paths(incl)):
            for ykind, extra, alias in itertools.product(
                    ["param", "def"], ["none", "c", "ind"], [0, 1]):
                yield asc, incl, pI, pS, ykind, extra, alias


# -- F1: a module type nested in a functor (the probe/R6 family) -------------
# Functor F(X:T) whose body declares only a nested module type N; its signature
# functor-type PS(X:T) declares the matching N.  N's field type is written via
# the included name t or the parameter path X.t -- convertible, so the shapes
# are honest; the two sides may spell it differently (resolver transport).
def f1():
    for asc, incl, pI, pS, ykind, extra, alias in nested_axes():
        name = "Sh_f1_%04d" % len(_names)
        incl_l = ["Include X."] if incl else []
        ex = extra_lines(extra)
        if ykind == "param":
            yi = "Parameter y : %s." % pI
            ys = "Parameter y : %s." % pS
        else:
            v = zexpr(incl)
            yi = "Definition y : %s := %s." % (pI, v)
            ys = "Definition y : %s := %s." % (pS, v)
        nimpl = incl_l + ex + [yi]
        nsig = incl_l + ex + [ys]
        src = [T, "Module F (X : T).", " Module Type N."]
        src += ["  " + l for l in nimpl]
        src += [" End N.", "End F.",
                "Module Type PS (X : T).", " Module Type N."]
        src += ["  " + l for l in nsig]
        src += [" End N.", "End PS."]
        src += seal("G", asc, "PS", "F", alias)
        emit(name, "\n".join(src) + "\n")


# -- F2: a functor with a direct (non-nested-module-type) body --------------
# Here the body is a real structure, so components are matched by ordinary
# subtyping: the implementation may give a Definition where the signature asks a
# Parameter (concrete <= abstract).  Exercises Include-of-parameter + path +
# Parameter/Definition under a functor.
def f2():
    for asc, incl, pI, pS, ykind, extra, alias in nested_axes():
        name = "Sh_f2_%04d" % len(_names)
        incl_l = ["Include X."] if incl else []
        ex = extra_lines(extra)
        # the extra fields must match by subtyping; keep them identical on
        # both sides (an Inductive must be equal, a Definition c implements
        # itself).
        if ykind == "param":
            yi = "Parameter y : %s." % pI
        else:
            yi = "Definition y : %s := %s." % (pI, zexpr(incl))
        ys = "Parameter y : %s." % pS
        bimpl = incl_l + ex + [yi]
        bsig = incl_l + ex + [ys]
        src = [T, "Module F (X : T)."]
        src += [" " + l for l in bimpl]
        src += ["End F.", "Module Type PS (X : T)."]
        src += [" " + l for l in bsig]
        src += ["End PS."]
        src += seal("G", asc, "PS", "F", alias)
        emit(name, "\n".join(src) + "\n")


# -- F3: a module type nested in a module type, Include of a module type, in a
#        plain (non-functor) module sealed against a signature of the same
#        shape, reached through zero, one or two aliasing steps -------------
# Impl's N is word for word S's N, so every shape is honest Rocq.  The aliased
# forms (one or two aliasing steps) are the base-refused shapes: the base
# release refuses each at `rocq compile`
# ("Error: Signature components for field N.z do not match"), because, checking
# the alias against its signature, it renames the signature's names, including
# the fields of the nested module type, through the alias's whole delta
# resolver, which carries an entry at the nested module type's own path, and
# that entry renames N's field one way on the stored side and another on the
# signature side, so the two no longer match.  This build binds each nested
# module type's path to its own resolver, so the whole-module resolver no
# longer renames the names below it, and accepts the shapes.  The direct form
# (no aliasing step) the base accepts.  The aliased forms are appended to
# base-refused.list.
def f3():
    base = "Module Type Base. Parameter t : Set. Parameter z : t. End Base.\n"
    for asc in [":", "<:"]:
        for ykind in ["param", "def"]:
            for extra in ["none", "c", "ind"]:
                for alias in [0, 1, 2]:
                    name = "Sh_f3_%04d" % len(_names)
                    ex = extra_lines(extra)
                    if ykind == "param":
                        y = "Parameter y : t."
                    else:
                        y = "Definition y : t := z."
                    n = ["Include Base."] + ex + [y]
                    sig = ["Module Type S.", " Module Type N."]
                    sig += ["  " + l for l in n]
                    sig += [" End N.", "End S."]
                    impl = ["Module Impl.", " Module Type N."]
                    impl += ["  " + l for l in n]
                    impl += [" End N.", "End Impl."]
                    src = [base] + sig + impl + seal("M", asc, "S", "Impl", alias)
                    emit(name, "\n".join(src) + "\n")
                    if alias >= 1:
                        _base_refused.append(name)


# -- F4: functors of functors ----------------------------------------------
def yw(ykind):
    """The y (on X) and w (on Y) fields the two-parameter f4 shapes share."""
    if ykind == "param":
        return "Parameter y : X.t.", "Parameter w : Y.t."
    return "Definition y : X.t := X.z.", "Definition w : Y.t := Y.z."


def f4():
    # (a) a two-argument functor; both parameters' carriers named by path.
    for asc in [":", "<:"]:
        for ykind in ["param", "def"]:
            for alias in [0, 1]:
                name = "Sh_f4a_%04d" % len(_names)
                yi, wi = yw(ykind)
                src = [T, "Module F (X : T) (Y : T).", " " + yi, " " + wi, "End F.",
                       "Module Type PS (X : T) (Y : T).",
                       " Parameter y : X.t.", " Parameter w : Y.t.", "End PS."]
                src += seal("G", asc, "PS", "F", alias)
                emit(name, "\n".join(src) + "\n")
    # (b) a functor whose body is a functor (functor-returning-functor).
    for asc in [":", "<:"]:
        for ykind in ["param", "def"]:
            for alias in [0, 1]:
                name = "Sh_f4b_%04d" % len(_names)
                yi, wi = yw(ykind)
                src = [T, "Module F (X : T).", " Module Inner (Y : T).",
                       "  " + yi, "  " + wi, " End Inner.", "End F.",
                       "Module Type PS (X : T).", " Module Inner (Y : T).",
                       "  Parameter y : X.t.", "  Parameter w : Y.t.",
                       " End Inner.", "End PS."]
                src += seal("G", asc, "PS", "F", alias)
                emit(name, "\n".join(src) + "\n")
    # (c) functor-of-functor with a nested module type that includes the inner
    #     parameter; depth three (F > Inner > N), both parameters in scope, with
    #     a field named via the included carrier t and one via the path Y.t.
    for asc in [":", "<:"]:
        for pS in ["t", "Y.t"]:
            name = "Sh_f4c_%04d" % len(_names)
            src = [T, "Module F (X : T).", " Module Inner (Y : T).",
                   "  Module Type N.", "   Include Y.",
                   "   Parameter y : X.t.", "   Parameter w : t.",
                   "  End N.", " End Inner.", "End F.",
                   "Module Type PS (X : T).", " Module Inner (Y : T).",
                   "  Module Type N.", "   Include Y.",
                   "   Parameter y : X.t.", "   Parameter w : %s." % pS,
                   "  End N.", " End Inner.", "End PS."]
            src += seal("G", asc, "PS", "F", 0)
            emit(name, "\n".join(src) + "\n")


# -- F5: with Module and with Definition ------------------------------------
def f5():
    # (a) with Definition: fix a concrete field in a refined module type.
    for asc in [":", "<:"]:
        for v in ["z2", "o2"]:
            name = "Sh_f5a_%04d" % len(_names)
            src = ["Inductive two : Set := z2 | o2.",
                   "Module Type T2. Parameter t : Set. Parameter n : two. End T2.",
                   "Module Type T2r := T2 with Definition n := %s." % v,
                   "Module Impl %s T2r." % asc,
                   " Definition t : Set := two.",
                   " Definition n : two := %s." % v,
                   "End Impl."]
            emit(name, "\n".join(src) + "\n")
    # (b) with Module: fix a submodule of a refined module type to a concrete
    #     module.  The implementation's M must be (an alias of) Mz; a sealed copy
    #     would be a distinct module and break the with-Module equality, so M is
    #     always an alias (directly, or an alias of an alias).
    head = [T,
            "Inductive two : Set := z2 | o2.",
            "Module Mz : T.", " Definition t : Set := two.",
            " Definition z : two := z2.", "End Mz.",
            "Module Type HASM. Declare Module M : T. End HASM.",
            "Module Type HASMr := HASM with Module M := Mz."]
    for asc in [":", "<:"]:
        for mform in ["direct", "alias"]:
            name = "Sh_f5b_%04d" % len(_names)
            if mform == "direct":
                mlines = ["Module M := Mz."]
            else:
                mlines = ["Module Ma := Mz.", "Module M := Ma."]
            src = list(head) + ["Module Impl %s HASMr." % asc]
            src += [" " + l for l in mlines] + ["End Impl."]
            emit(name, "\n".join(src) + "\n")
    # (c) with Module under a functor: a functor whose result type carries the
    #     with-Module binding.
    for asc in [":", "<:"]:
        name = "Sh_f5c_%04d" % len(_names)
        src = list(head) + ["Module F (Y : T) %s HASMr." % asc,
                            " Module M := Mz.", "End F."]
        emit(name, "\n".join(src) + "\n")


# -- F6: module aliases of aliases ------------------------------------------
# The functor + nested-module-type structure the base accepts, reached through
# two aliasing steps.  The zero- and one-step forms are the f1 shapes with
# Include (field spelled t against X.t); only the alias of an alias adds
# coverage, so this family generates that step alone.
def f6():
    for asc in [":", "<:"]:
        for alias in [2]:
            name = "Sh_f6_%04d" % len(_names)
            src = [T, "Module F (X : T).", " Module Type N.",
                   "  Include X.", "  Parameter y : t.", " End N.", "End F.",
                   "Module Type PS (X : T).", " Module Type N.",
                   "  Include X.", "  Parameter y : X.t.", " End N.", "End PS."]
            src += seal("G", asc, "PS", "F", alias)
            emit(name, "\n".join(src) + "\n")


# -- F7: a nested functor whose body includes its own parameter -------------
# A shape the families above do not cover, in a few variants (sealed ``:`` and
# transparently ascribed ``<:``, with and without an aliasing step): a nested
# FUNCTOR H (Y : T) whose body Includes its parameter Y and adds a field named
# via the included carrier t; the implementation defines the same H, sealed as
# M : S := Impl (family f7a).  Also the same H wrapped in an outer functor
# F (X : T), checked against PS (X : T) (family f7b).  The base release and
# this build both accept every variant.
_H_BODY = [" Module H (Y : T).", "  Include Y.",
           "  Parameter y : t.", " End H."]


def f7():
    # (a) nested functor including its parameter, as a plain sealed module.
    for asc in [":", "<:"]:
        for alias in [0, 1]:
            name = "Sh_f7a_%04d" % len(_names)
            sig = ["Module Type S."] + _H_BODY + ["End S."]
            impl = ["Module Impl."] + _H_BODY + ["End Impl."]
            src = [T] + sig + impl + seal("M", asc, "S", "Impl", alias)
            emit(name, "\n".join(src) + "\n")
    # (b) the same nested functor inside an outer functor F (X : T).
    for asc in [":", "<:"]:
        for alias in [0, 1]:
            name = "Sh_f7b_%04d" % len(_names)
            impl = ["Module F (X : T)."] + _H_BODY + ["End F."]
            sig = ["Module Type PS (X : T)."] + _H_BODY + ["End PS."]
            src = [T] + impl + sig + seal("G", asc, "PS", "F", alias)
            emit(name, "\n".join(src) + "\n")


def main():
    global OUT
    OUT = sys.argv[1] if len(sys.argv) > 1 else "corpus"
    os.makedirs(OUT, exist_ok=True)
    f1(); f2(); f3(); f4(); f5(); f6(); f7()
    with open(os.path.join(OUT, "shapes.list"), "w") as f:
        for n in _names:
            f.write(n + "\n")
    with open(os.path.join(OUT, "base-refused.list"), "w") as f:
        for n in _base_refused:
            f.write(n + "\n")
    print("generated %d shapes into %s (%d base-refused)"
          % (len(_names), OUT, len(_base_refused)))


if __name__ == "__main__":
    main()
