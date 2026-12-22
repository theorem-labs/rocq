- **Changed:**
  ``rocq dep`` asks the system for the absolute path of each folder of its
  load path once, and keeps the answer; it asked again for each name under
  which it records each file, four system calls each time, which took most
  of its time over a large ``-R`` tree under a sandbox such as gVisor, where
  system calls are slow
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
