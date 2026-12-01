- **Fixed:**
  ``rocqchk`` refuses a crafted ``.vo`` in which a name of a term has a
  canonical part other than the one the environment gives its user part.
  The kernel's sharing of the leaves of a term compared their user parts
  only, so such a name after an honest one of the same user part in the
  same term was checked as the honest one; the caches of the module
  substitution that ``rocqchk`` applies to an opaque proof likewise gave
  such a name the honest one's image. ``rocqchk`` now also checks the
  canonical parts that a library stores outside its terms: the labels of
  the recursive-argument tree of an inductive type, a projection's own name
  and the names of rewrite rules. A name whose user part the environment
  does not hold, an index past its inductive block or its constructors, or
  a projection of a field or record that does not exist is refused with an
  ``Error:`` message, where ``rocqchk`` stopped with an anomaly or a user
  error. Each of these refusals quotes the name, both of its parts, and the
  library being checked. ``rocqchk`` likewise prints an inductive-type
  error, an inductive mismatch and a refused constant it meets while
  checking a library as an ``Error: ..., in library ...`` (a kernel typing
  error, such as ``Type error: CantApplyNonFunctional``, keeps its words),
  and ``rocq compile`` reports a name the environment does not hold, an
  index past its block or constructors, or a projection whose parameter
  count, record or field index does not match, as a named error (the name
  and its kind) instead of an anomaly or a user error that does not name
  it. ``rocq compile``, like ``rocqchk``, refuses a projection whose own
  name is not its field's in the inductive's module path (on its user part
  or its canonical part), which the base accepted. coqc never writes one,
  as it builds a projection's name from its inductive. Files written by
  coqc pass
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
