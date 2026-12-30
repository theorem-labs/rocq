- **Added:**
  ``-write-interface`` option of ``rocq compile``, which writes ``file.vos``
  beside ``file.vo``: the same library with the opaque proofs left out. Neither
  file holds a source position, the fresh universe levels are numbered by place,
  and the bytes of ``file.vos`` depend only on the values it holds. So an edit of
  an opaque proof that keeps its universe constraints leaves ``file.vos`` as it
  was, but for the cases that the manual names, and a file that imports the
  library need not be compiled again. See :ref:`command-line-options`
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
