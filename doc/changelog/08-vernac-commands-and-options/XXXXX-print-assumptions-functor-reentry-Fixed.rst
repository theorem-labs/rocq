- **Fixed:**
  :cmd:`Print Assumptions` named no axiom, named the axiom of an
  argument that the definition does not use, or did not end, when a
  functor was entered again inside its own application: each argument
  is now resolved where the application writes it, and each functor is
  walked under the bindings of its own parameters alone
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
