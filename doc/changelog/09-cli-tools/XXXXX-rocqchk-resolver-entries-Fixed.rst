- **Fixed:**
  ``rocqchk`` refuses a crafted ``.vo`` whose delta resolver holds an entry
  that no alias check reads and that the rule the checker applies does not
  accept. The walk accepts an entry whose key is below the resolver's owner
  and holds no declaration of it when the entry's target is declared by the
  library or by a library loaded before it, with the key's label for a
  kernel name (the entries coqc writes for a functor application, a module
  alias or a ``with`` clause); it refuses a key above or outside the owner,
  a key whose stored hash is not its name's, and an entry whose target
  nothing declares or that has another label. Such an entry could rename a
  declaration under conversion, which ``rocqchk`` accepted before this
  change; files written by coqc pass. ``rocqchk``
  also prints a module typing error as a refusal
  (``Error: Module typing error: ...``) instead of letting the exception
  escape as an anomaly
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
