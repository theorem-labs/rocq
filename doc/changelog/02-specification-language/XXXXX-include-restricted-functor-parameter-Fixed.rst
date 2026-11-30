- **Fixed:**
  :cmd:`Include` of a functor whose restricted signature comes from a
  parameter that is out of scope (a functor parameter outside its
  functor) failed with the anomaly ``Uncaught exception Not_found.`` in
  place of its error message. The message now names the parameter
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
