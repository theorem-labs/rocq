- **Changed:**
  the kernel's module subtyping check (``Subtyping.check_subtypes``, which
  ``coqc`` and ``rocqchk`` share) now binds the path of each functor and
  module type nested in the signature it checks against to that nested
  functor's or module type's own delta resolver, instead of the resolver of
  the whole module that holds it. As a result ``coqc`` now compiles and
  accepts some honest libraries it refused before, among them: a module
  ``M <: S`` whose ``S`` declares a functor with its own inductive type while
  ``M``'s functor obtains that inductive by an ``Include`` of another module;
  a module alias of an alias that holds a nested module type, passed to a
  functor whose parameter type declares a module type of the same name; and a
  sealed module holding a nested module type and a functor, passed through two
  aliases to a functor whose parameter type declares that module type. The
  test-suite's modules and primitive files, and rocq-stdlib V9.2.0, still
  compile and pass ``rocqchk``
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
