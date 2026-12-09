- **Fixed:**
  ``rocqchk`` refuses a ``.vo`` file whose marshalled data holds a cycle, a
  reference that names no object before it, a marshal header that declares
  more objects than the bytes after it can hold, an item that declares more
  fields or bytes than the bytes after it can hold, a header whose object
  count differs from the objects of its data, or an item that no library
  holds: a block whose tag is above
  ``Obj.last_non_constant_constructor_tag`` (246 and above on OCaml 4.14),
  except a forward block of size 1 whose field is a float or another such
  forward block; a code or infix pointer; a custom block; a float array of
  length 0. On a library read without validation, the header's data length
  must also fit in the file and, with its heap size, equal what the data
  needs; on a validated library, a marshal code that ``rocqchk``'s own
  reader does not decode is refused. On a 32-bit OCaml runtime, ``rocqchk``
  follows that runtime: it accepts the custom block ``_j``
  (``CODE_CUSTOM_FIXED``) that holds such a build's primitive integers,
  compares the header's 32-bit heap size on a library read without
  validation, and refuses a big header, a code that only a 64-bit runtime
  reads, a header field that it reads (on a validated library, only the
  object count) or an item's length or offset above its ``max_int``, and a
  marshalled value of more than 16,777,211 bytes (on a validated library,
  counting the 16-byte digest after it). ``rocqchk`` scans each segment it
  reads (summary, library, opaque proofs) for these before it rebuilds the
  segment's value, for every library and at every ``-j``, and the run then
  ends with exit code 1 on a line that starts with
  ``Fatal Error: User error: Corrupted file`` and names the file, the
  library, the segment and what is wrong (see :ref:`rocqchk`), except that
  on a 32-bit runtime a big header and a code that only a 64-bit runtime
  reads keep OCaml's own texts. Such a file could make ``rocqchk`` loop
  until it was killed, overflow its stack, run out of memory, fail with an
  anomaly or a segmentation fault, or accept it. With ``-j``, the main
  process now scans each table of opaque proofs when it reads the library,
  so these refusals
  also apply to a table that no process reads, such as that of a challenge
  library of ``-compare``; the process that reads the table later reads its
  bytes once, checks their digest against that of the scanned bytes, and
  decodes those bytes only, so a table that changed during the run is
  refused with the reason
  ``its opaque proofs changed while it was being checked``. A refusal of
  this form made while ``-statement-report`` or ``-compare`` reads an
  opaque proof ends the run with exit code 1, where such an error was a
  warning; a proof that the file does not store still gives a warning.
  ``-d checker-scan`` prints the loader's ``intern``, ``scan``,
  ``opaques`` and ``challenge load`` lines.
  The checker library's ``Analyze.parse_string``, ``Analyze.parse_channel``
  and ``Analyze.Make`` now use the validated scan.
  They refuse cycles.
  They refuse invalid object references.
  They refuse block tags above ``Obj.last_non_constant_constructor_tag``
  (245 on OCaml 4.14), except valid forward blocks.
  A valid forward block has size 1.
  Its field must be a float or another valid forward block.
  ``Analyze.Make`` first stores one marshal frame.
  ``Analyze.parse_channel`` uses this frame route when its capability check
  returns no regular-file bound, as on a pipe.
  These frame routes additionally refuse a declared data length shorter or
  longer than the value.
  Earlier versions ignored the declared data length on these routes.
  ``Analyze.parse_string`` still ignores the declared data length.
  ``Analyze.parse_channel`` still ignores it on measurable regular files.
  ``rocqchk`` still ignores it when reading a library with validation
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
