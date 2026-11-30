- **Fixed:**
  ``rocqchk`` refuses a crafted ``.vo`` whose delta resolver holds an entry
  that no alias check reads and that the rule the checker applies does not
  accept: a key no declaration holds, a key outside or above the resolver's
  owner, or a target that nothing the library or a library loaded before it
  declares. Such an entry could rename a declaration under conversion, which
  ``rocqchk`` accepted before this change; files written by coqc pass. ``rocqchk``
  also prints a module typing error as a refusal
  (``Error: Module typing error: ...``) instead of letting the exception
  escape as an anomaly
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
