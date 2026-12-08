- **Fixed:**
  ``rocqchk`` failed with an anomaly (exit code 129) or a segmentation
  fault, printed bytes of memory, or accepted the file, on some damaged or
  crafted ``.vo`` files: an opaque proof index outside its table, or a
  table that no loaded library holds; libraries whose dependencies form a
  cycle or name a dependency by the empty path; a missing ``summary``,
  ``library`` or ``opaques`` segment; a negative segment position; a
  segment name length that is negative or longer than the runtime's
  longest string; a summary that is not a record of 5 fields whose third
  is a string (some of which it accepted); a value that fails validation.
  Each now ends the run with exit code 1 and the error ``Corrupted file
  "<file>": library <library>, segment <segment>: <reason>. Try to rebuild
  it.``, at every ``-j``, also when ``-statement-report``, ``-compare`` or
  ``-o`` reads the opaque proof. A segment position at or past the end of
  the file is refused without seeking or reading, with the usual
  ``Corrupted file "<file>"`` error (``premature end of file`` for a
  dependency). An operating-system error reading a segment inside the
  file is also reported as a corrupted file, not as an anomaly.
  A segment name longer than the rest of the file allocates
  nothing and is still reported as ``premature end of file``. A text that
  ``rocqchk`` prints from a ``.vo`` file in its errors is cut to its first
  1024 bytes when it is longer, and is escaped in these new errors, in a
  quoted name and wherever it is cut. ``rocq compile`` and
  ``rocq native-precompile`` report a missing segment or a bad segment name
  length as ``Corrupted file "<file>": segment <segment>: <reason>. Try to
  rebuild it.`` instead of an anomaly. Every tool prints the OCaml version
  read from a ``.vo`` file escaped, and cut to its first 64 bytes when it
  is longer
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
