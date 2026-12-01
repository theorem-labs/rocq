- **Fixed:**
  ``rocqchk`` refuses a crafted ``.vo`` whose delta resolver holds an entry
  that no alias check reads and that the rule the checker applies does not
  accept. The walk accepts an entry keyed below the resolver's owner that no
  declaration holds when its target is declared by the library or by a
  library loaded before it: with the key's label for a kernel-name entry,
  and whatever the last label for a module-path entry (the entries coqc
  writes for a functor application, a module alias or a ``with`` clause). It
  refuses a key above or outside the owner (an ``Inline`` hint's key
  included), a key whose stored hash is not its name's, a kernel-name entry
  whose target has another label or that nothing declares, a key at a
  rewrite-rules field whose target is not a rewrite-rules field, a
  module-path entry keyed at the owner or at a module nested in it whose
  target is another path that nothing declares, and a delta resolver whose
  root is not the module it resolves. Such an entry could rename a
  declaration under conversion, which ``rocqchk`` accepted before this
  change; files written by coqc pass. ``rocqchk``
  also prints a module typing error as a refusal
  (``Error: Module typing error: ...``) instead of letting the exception
  escape as an anomaly
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
