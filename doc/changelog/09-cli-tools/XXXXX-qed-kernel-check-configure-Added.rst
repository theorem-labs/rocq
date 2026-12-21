- **Added:**
  ``./configure -qed-kernel-check forced`` builds a Rocq whose kernel
  typechecks every opaque proof at :cmd:`Qed`: ``rocq compile`` refuses its
  ``-skip-qed-typecheck`` option, turning the :flag:`Skip Qed Typecheck`
  flag on is an error, and a plugin that sets
  ``Opaques.skip_qed_typecheck`` no longer skips the check. ``rocq -config``
  prints ``QED_KERNEL_CHECK=forced`` for such a Rocq, and
  ``QED_KERNEL_CHECK=optional`` for the default,
  ``-qed-kernel-check optional``
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
