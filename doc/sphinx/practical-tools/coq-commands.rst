.. _therocqcommands:

The Rocq Prover commands
========================

There are several Rocq commands:

+ ``rocqide``: a graphical integrated development environment, described
  :ref:`here <coqintegrateddevelopmentenvironment>`.  In addition, there are
  several other IDEs such as Proof General, vsCoq and Coqtail that are not
  included with the Coq installation.
+ ``rocq``: the main entry point for the Rocq prover
+ ``rocqchk``: the Rocq checker (validation of compiled libraries) (also available through ``rocq check``)

Many of the parameters to start these tools are shared and are described below.
Passing the `-help` option on the command line will print a summary of the
available command line parameters.  There are also man pages for each of these,
but they are probably less current than `-help` or this document.

.. _interactive-use:

Interactive use (rocq repl)
---------------------------

The Rocq toplevel (or read-eval-print-loop) is run
by the command ``rocq repl`` (equivalently, `rocq top`).

There is also a byte-code toplevel `rocq repl-with-drop` based on an OCaml toplevel.
You can switch to the OCaml toplevel with the command ``Drop.``,
and come back to the Rocq toplevel with the command ``#go;;``.

.. flag:: Rocqtop Exit On Error

   This :term:`flag`, off by default, causes `rocq top` to exit with status code
   ``1`` if a command produces an error instead of recovering from it.

Batch compilation (rocq compile)
--------------------------------

The ``rocq compile`` (equivalently, `rocq c`) command compiles
a Rocq proof script file with a ".v" suffix
to create a compiled file with a ".vo" suffix.  (See :ref:`compiled-files`.)
The last component of the filename must be a valid Rocq identifier as described in
:ref:`lexical-conventions`; it should contain only letters, digits or
underscores (_) with a ".v" suffix on the final component.
For example ``/bar/foo/toto.v`` is valid, but ``/bar/foo/to-to.v`` is not.

We recommend specifying a :term:`logical path` (which is also the module name)
with the `-R` or the `-Q` options.
Generally we recommend using utilities such as `make` (using `rocq makefile`
to generate the `Makefile`) or `dune` to build Rocq projects.
See :ref:`rocq_makefile` and :ref:`building_dune`.

.. example:: Compiling and loading a single file

   If `foo.v` is in Rocq's current directory, you can use `rocq c foo.v`
   to compile it and then `Require foo.` in your script.  But this
   doesn't scale well for larger projects.

   Generally it's better to define a new module:
   To compile `foo.v` as part of a module `Mod1` that is rooted
   at `.` (i.e. the directory containing `foo.v`), run `rocq c -Q . Mod1 foo.v`.

   To make the module available in `RocqIDE`, include the following line in the
   `_CoqProject` file (see :ref:`rocq_makefile`) in the directory from which you
   start `RocqIDE` or give it as an argument to the ``rocqide`` command.
   *<PATH>* is the pathname of the directory containing the module,
   which can be an absolute path or relative to Rocq's current directory.  For now,
   you must close and reload a named script file for `RocqIDE` to pick up the change,
   or restart `RocqIDE`.
   The project file name is configurable in `Edit / Preferences / Project`.

      .. rocqdoc::
         -R <PATH> Mod1

.. _system_config:

System configuration
--------------------

Running `rocq` (or the `coq` compatibility commands) will fail if it
cannot find certain expected files (except for subcommands like
`rocq wc` which do not need to find anything).

The files are searched according to Rocq's build time configuration,
the location of the `rocq` executable and the available command line
arguments and environment variables.

.. note::

   If `configure` is not explicitly called, it is equivalent to
   `configure -relocatable`.

Let `$root` be the parent directory of the directory of the `rocq`
executable (typically `rocq` is `$root/bin/rocq`, or
`$root\\bin\\rocq.exe` on Windows).

Let `$libdirconf` be the value passed to `configure -libdir`, or
`coq/lib` if `libdir` was not used.

Let `$libdir` be

- if the `coqlib` command line argument was used, its value

- otherwise, if the `ROCQLIB` environment variable is defined, its value

- otherwise, if the deprecated `COQLIB` environment variable is defined, its value

- otherwise, if `$libdirconf` is absolute, its value

- otherwise, if `$root/$libdirconf/theories/Init/Prelude.vo` exists or
  Rocq was configured with `-relocatable`, `$root/$libdirconf`

- otherwise, if Rocq was configured with `-prefix $prefix`, `$prefix/$libdirconf`
  (if the user gave a relative `$prefix`, it is turned into an absolute
  path based on the working directory of the `configure` invocation)

.. note::

   Rocq must be configured with either `-prefix` or `-relocatable`.

   If `$libdirconf` is relative, and `-prefix` was used, usually either
   `$root/$libdirconf/theories/Init/Prelude.vo` does not exist so we
   use `$prefix/$libdirconf`, or it is the same as `$prefix/$libdirconf`.
   If `-relocatable` was used we only have `$root/$libdirconf`.

.. exn:: The path for Rocq libraries is wrong.

   Unless `-boot` was passed, Rocq fails with this error if
   `$libdir/theories/Init/Prelude.vo` does not exist.

Unless `-boot` was passed, Rocq acts as though `-R $libdir/theories
Corelib -Q $libdir/user-contrib ""` was passed.

Let `$runtimelib` be

- if the `ROCQRUNTIMELIB` environment variable is defined, its value

- otherwise, if the deprecated `COQCORELIB` environment variable is defined, its value

- otherwise, `$libdir/../rocq-runtime`

.. exn:: The path for Rocq plugins is wrong.

   Unless `-boot` was passed, Rocq fails with this error if
   `$runtimelib/plugins` does not exist.

If `-boot` was not passed, Rocq will add `$runtimelib/..` to the
OCamlfind search path (as though `-I $runtimelib/..` was passed).

If `-boot` was not passed and no `-nI` argument was passed, Rocq will
also add an implicit `-nI $runtimelib/kernel` for :tacn:`native_compute`
(so if you use `-boot` and native compute you must use `-nI`).

Then, regardless of `-boot`, Rocq will search for OCamlfind package `rocq-runtime`.

.. exn:: Could not find package rocq-runtime.

   Rocq fails with this error if OCamlfind package `rocq-runtime` could not be found.

Customization at launch time
---------------------------------

Command parameters
------------------

There are 3 mechanisms for passing parameters to Rocq commands.
In order of importance they are:

- :ref:`command line options <command-line-options>`,
- :ref:`environment variables <customization-by-environment-variables>` and
- the `coqrc` start up script

`coqrc` start up script
~~~~~~~~~~~~~~~~~~~~~~~

When Rocq is launched, it can implicitly prepend a startup script to any document
it reads, whether it is an interactive session or a file to compile.
The startup script can come from a configuration directory or it can be
specified on the command line.

Coq uses the first file found in this list as the startup script:

- ``$XDG_CONFIG_HOME/coqrc.<VERSION>``
- ``$XDG_CONFIG_HOME/coqrc``
- ``$HOME/.coqrc.<VERSION>``
- ``$HOME/.coqrc``

where ``$XDG_CONFIG_HOME`` is an environment variable.  ``$HOME`` is the user's
home directory.  ``<VERSION>`` is the version of Rocq (as shown by `rocq --version`,
for example).

``-init-file file`` on the command line uses the specified file instead of a startup
script from a configuration directory.  ``-q`` prevents the use of a startup script.

.. _customization-by-environment-variables:

Environment variables
~~~~~~~~~~~~~~~~~~~~~

``$ROCQPATH`` can be used to specify the :term:`load path`. It is a list of directories separated by
``:`` (``;`` on Windows). Coq will also honor ``$XDG_DATA_HOME`` and
``$XDG_DATA_DIRS`` (see Section :ref:`logical-paths-load-path`).
The added loadpaths are considered installed, see :cmd:`Print LoadPath`.

.. TODO PR: Correct ref above?

Makefiles generated by `rocq makefile` call other Rocq commands. In this case, they look for
the commands in directory specified by ``$COQBIN``. If this variable is
not set, they look for the commands in the executable path.

.. _ROCQ_COLORS:

``$ROCQ_COLORS`` can be used to specify the set
of colors used by ``rocq repl`` to highlight its output. It uses the same
syntax as the ``$LS_COLORS`` variable from GNU’s ls, that is, a colon-separated
list of assignments of the form :n:`name={*; attr}` where
``name`` is the name of the corresponding highlight tag and each ``attr`` is an
ANSI escape code. The list of highlight tags can be retrieved with the
``-list-tags`` command-line option of ``rocq repl``.

The string uses ANSI escape codes to represent attributes.  For example:

        ``export ROCQ_COLORS=”diff.added=4;48;2;0;0;240:diff.removed=41”``

sets the highlights for added text in diffs to underlined (the 4) with a background RGB
color (0, 0, 240) and for removed text in diffs to a red background.
Note that if you specify ``ROCQ_COLORS``, the predefined attributes are ignored.

.. _OCAMLRUNPARAM:

``$OCAMLRUNPARAM``, described
`here <https://caml.inria.fr/pub/docs/manual-ocaml/runtime.html#s:ocamlrun-options>`_,
can be used to specify certain runtime and memory usage parameters.  In most cases,
experimenting with these settings will likely not cause a significant performance difference
and should be harmless.

If the variable is not set, Rocq uses the
`default values <https://caml.inria.fr/pub/docs/manual-ocaml/libref/Gc.html#TYPEcontrol>`_,
except that ``space_overhead`` is set to 120 and ``minor_heap_size`` is set to 32Mwords
(256MB with 64-bit executables or 128MB with 32-bit executables).

.. todo: Using the same text "here" for both of the links in the last 2 paragraphs generates
   an incorrect warning: coq-commands.rst:4: WARNING: Duplicate explicit target name: "here".
   The warning doesn't even have the right line number. :-(

.. todo how about ROCQLIB, ROCQRUNTIMELIB, DOCDIR

.. _ROCQ_PROFILE_COMPONENTS:

Specifies which components produce events when using the
:ref:`profiling` system. It is a comma separated list of
component names, possibly prefixed by `-` to negate it.

If the variable is not set, all components produce events.
If it starts with `-`, all components not in the list produce events.
Otherwise only components in the list produce events.

Component names are internally defined, but `command` which corresponds to
the interpretation of one command is particularly notable.

.. _command-line-options:

Command line options
~~~~~~~~~~~~~~~~~~~~

The following command-line options are recognized by the commands ``rocq compile``
and ``rocq repl``, unless stated otherwise:

:-I *directory*, -include *directory*: Add physical path *directory*
  to the OCaml loadpath, which is needed to load OCaml object code files
  (``.cmo`` or ``.cmxs``).  Subdirectories are not included.
  See the command :cmd:`Declare ML Module`.

  Directories added with ``-I`` are searched after the current directory,
  in the order in which they were given on the command line

.. TODO PR: is that right about Declare ML Module? it's not a directory like -I

  .. seealso::

     The :cmd:`Declare ML Module` command.

.. _-Q-option:

:-Q *directory dirpath*: Makes the `.vo` files in a :term:`package` available for
  loading with the :cmd:`Require` command by adding new entries to the :term:`load path`.
  The entries map the
  :term:`logical path` *dirpath* to the physical path *directory*.  Then Rocq
  recursively adds load path entries for subdirectories.  For example, `-Q . Lib`
  may add the logical path `Lib.SubDir.File`, which maps to the file
  `./SubDir/File.vo`.

  Only subdirectories and files that follow the lexical conventions for
  :n:`@ident`\s are included.  Subdirectories named ``CVS`` or
  ``_darcs`` are excluded. Some operating systems or file systems are
  more restrictive.  For example, Linux’s ext4 file system limits filenames
  to 255 bytes.  The
  default on NTFS (Windows) and HFS+ (MacOS X) file systems is to
  disallow two files in the same directory with names that differ only in their
  case.

  Loading files from packages made available with `-Q` must include
  the :term:`logical name` of the package in `From` clause of the :cmd:`Require`
  command *or* provide a fully qualified name.

  The added loadpath is considered local, see :cmd:`Print LoadPath`.

:-R *directory dirpath*: Similar to ``-Q`` *directory dirpath*, but allows using
  :cmd:`Require` with a partially qualified name (i.e. without a `From` clause).

:-top *dirpath*: Set the logical module name to :n:`@dirpath` for the
  `rocq repl` interactive session. If no module name is specified,
  `rocq repl` will default to ``Top``. `rocq compile` does not accept this option
  because the logical module name is inferred from the name of
  the input file and the corresponding `-R` / `-Q` options.
:-exclude-dir *directory*: Exclude any subdirectory named *directory*
  while processing options such as -R and -Q. By default, only the
  conventional version control management directories named ``CVS``
  and ``_darcs`` are excluded.
:-nois, -noinit: Start from an empty state instead of loading the `Init.Prelude`
  module.
:-init-file *file*: Load *file* as the resource file instead of
  loading the default resource file from the standard configuration
  directories.
:-q: Do not to load the default resource file.
:-l *file*, -load-vernac-source *file*: Load and execute the Rocq
  script from *file.v*.
:-lv *file*, -load-vernac-source-verbose *file*: Load and execute the
  Rocq script from *file.v*. Write its contents to the standard output as
  it is executed.
:-require *qualid*: Load Rocq compiled library :n:`@qualid`.
  This is equivalent to running :cmd:`Require` :n:`@qualid`
  (note: the short form `-r *qualid*` is intentionally not provided to
  prevent the risk of collision with `-R`).

  .. _interleave-command-line:

  .. note::

     Note that the relative order of this command-line option and its
     variants (`-ri`, `-re`, `-rfrom`, `-refrom`, `-rifrom`)  and of the `-set` and
     `-unset` options matters since the various :cmd:`Require`,
     :cmd:`Require Import`, :cmd:`Require Export`, :cmd:`Set` and
     :cmd:`Unset` commands will be executed in the order specified on
     the command-line.

:-ri *qualid*, -require-import *qualid*: Load Rocq compiled library :n:`@qualid` and import it.
  This is equivalent to running :cmd:`Require Import` :n:`@qualid`.
  See the :ref:`note above <interleave-command-line>` regarding the order
  of command-line options.
:-re *qualid*, -require-export *qualid*: Load Rocq compiled library :n:`@qualid` and transitively import it.
  This is equivalent to running :cmd:`Require Export` :n:`@qualid`.
  See the :ref:`note above <interleave-command-line>` regarding the order
  of command-line options.
:-rfrom *dirpath qualid*, -require-from *dirpath qualid*: Load Rocq compiled library :n:`@qualid`.
  This is equivalent to running :cmd:`From <From … Require>`
  :n:`@dirpath` :cmd:`Require <From … Require>` :n:`@qualid`.
  See the :ref:`note above <interleave-command-line>` regarding the order
  of command-line options.
:-rifrom *dirpath qualid*, -require-import-from *dirpath qualid*:
  Load Rocq compiled library :n:`@qualid` and import it.  This is
  equivalent to running :cmd:`From <From … Require>` :n:`@dirpath`
  :cmd:`Require Import <From … Require>` :n:`@qualid`.  See the
  :ref:`note above <interleave-command-line>` regarding the order of
  command-line options.
:-refrom *dirpath qualid*, -require-export-from *dirpath qualid*:
  Load Rocq compiled library :n:`@qualid` and transitively import it.
  This is equivalent to running :cmd:`From <From … Require>`
  :n:`@dirpath` :cmd:`Require Export <From … Require>` :n:`@qualid`.
  See the :ref:`note above <interleave-command-line>` regarding the
  order of command-line options.
:-load-vernac-object *qualid*: Obsolete synonym of :n:`-require qualid`.
:-batch: Exit just after argument parsing. Available for ``rocq repl`` only.
:-verbose: Output the content of the input file as it is compiled.
  This option is available for ``rocq compile`` only.
:-native-compiler (yes|no|ondemand): Enable the :tacn:`native_compute`
  reduction machine and precompilation to ``.cmxs`` files for future use
  by :tacn:`native_compute`.
  Setting ``yes`` enables :tacn:`native_compute`; it also causes Rocq
  to precompile the native code for future use; all dependencies need
  to have been precompiled beforehand. Setting ``no`` disables
  :tacn:`native_compute` which defaults back to :tacn:`vm_compute`; no files are precompiled.
  Setting ``ondemand`` enables :tacn:`native_compute`
  but disables precompilation; all missing dependencies will be recompiled
  every time :tacn:`native_compute` is called.

  .. _native-compiler-options:

  .. deprecated:: 8.14

     This flag has been deprecated in favor of calling :ref:`rocq native-precompile <rocqnative>`. The
     toolchain has been adapted to transparently rely on the latter, so if you
     use :ref:`rocq_makefile` there is nothing to do. Otherwise you should
     substitute calls to `rocq c -native-compiler yes` to calls to `rocq compile` followed
     by `rocq native-precompile` on the resulting `vo` file.

  .. versionchanged:: 8.13

     The default value is set at configure time,
     ``-config`` can be used to retrieve it.
     All this can be summarized in the following table:

  .. list-table::
     :header-rows: 1

     * - ``configure``
       - ``rocq compile``
       - ``native_compute``
       - outcome
       - requirements
     * - yes
       - yes (default)
       - native_compute
       - ``.cmxs``
       - ``.cmxs`` of deps
     * - yes
       - no
       - vm_compute
       - none
       - none
     * - yes
       - ondemand
       - native_compute
       - none
       - none
     * - no
       - yes, no, ondemand
       - vm_compute
       - none
       - none
     * - ondemand
       - yes
       - native_compute
       - ``.cmxs``
       - ``.cmxs`` of deps
     * - ondemand
       - no
       - vm_compute
       - none
       - none
     * - ondemand
       - ondemand (default)
       - native_compute
       - none
       - none

:-native-output-dir *dir*: Set the directory in which to put the aforementioned
  ``.cmxs`` for :tacn:`native_compute`. Defaults to ``.coq-native``.
:-output-directory *dir*, -output-dir *dir*: Sets the output directory for commands that
  write output to files, such as :ref:`extraction` commands, :cmd:`Redirect` and :cmd:`Print Universes`.
:-vos: Indicate Rocq to skip the processing of opaque proofs
  (i.e., proofs ending with :cmd:`Qed` or :cmd:`Admitted`), output a ``.vos`` files
  instead of a ``.vo`` file, and to load ``.vos`` files instead of ``.vo`` files
  when interpreting :cmd:`Require` commands.
:-vok: Indicate Rocq to check a file completely, to load ``.vos`` files instead
  of ``.vo`` files when interpreting :cmd:`Require` commands. No ``.vo`` file is written.
:-record-timeouts: *Rocq compile only*. Write ``file.timeouts.json`` beside the
  output file, holding
  ``{"format":2,"armed":A,"fired":F,"object_sha256":H}``, where ``A`` counts
  the timeouts this compilation armed (:tacn:`timeout`, :cmd:`Timeout`,
  :opt:`Default Timeout` and the Ltac2 ``Control.timeout`` and
  ``Control.timeoutf``), ``F`` counts those that expired, and ``H`` is the
  SHA-256 of the bytes of the output file, as 64 lowercase hexadecimal
  characters in a string, or ``null`` when this compilation wrote no output
  file. A failing compilation therefore records ``null`` even where the
  output file of an earlier compilation is still at that path: it did not
  write those bytes, so its counts do not describe them.
  The hash binds the record to the object, so a reader can refuse a
  record that sits beside another object. A record of an
  earlier compilation is removed before the compilation starts, and the new one
  is written at exit, after the output file on success and after the error
  message on failure, so a compilation killed by a signal Rocq does not catch,
  such as ``SIGKILL``, leaves no record. A tactic worker of the ``par:``
  selector sends back what it armed and what fired, and a task whose answer is
  lost counts as one armed timeout that fired, so a compilation that lost one
  never reports zero; the
  option refuses ``-async-proofs`` and ``-vos``, whose delegated proofs send
  nothing back. The record is named after the base name of the output file, so
  a ``.vo`` and a ``.vok`` compilation of one file share it, and a ``-vok``
  compilation, which writes no output file, records ``null`` over whatever the
  ``.vo`` compilation recorded. Without the
  option nothing is removed or written.
:-write-interface: *Rocq compile only*. Also write ``file.vos`` beside
  ``file.vo``: the interface of the library, made of the summary, library and
  vm segments of ``file.vo`` byte for byte and of an opaque table with as many
  entries, all empty. A library compiled with the interface laid at
  ``file.vo``'s path records the digest of ``file.vo``, so it loads beside
  ``file.vo``, and :ref:`rocqchk <rocqchk>` over the real ``file.vo`` checks the
  opaque proofs. Unlike the ``.vos`` file of ``-vos``, the interface keeps the
  private universe constraints of opaque proofs.

  Under the option, both files are written without the source positions that
  the objects of the library hold, so a comment or a layout change leaves them
  as they were. Some values have no function that removes their positions: the
  arguments of an ssreflect tactic inside ``ltac:(...)``, such as
  ``move=> /ltac:(move=> x)``, and those of a plugin that gives none for an
  argument, a user reduction or an Ltac2 syntax class. An object that holds
  such a value is an error, and neither file is written. The error names the
  kind of the object, the value, and the object where it has a name. An object
  of a kind that a plugin defines without such a function is written as it is,
  and nothing reports a position that it holds.

  Under the option, the bytes that the two files share depend only on the
  values that they hold, and not on how the compilation came to them. Equal
  parts of a value are written one time, and the universe constraints of the
  library in a sorted order. So two equal values that an object of a plugin
  holds are one value in the library, also where they can change in place, as
  references do.
  A cyclic value, a lazy value, an object or a custom block that is no 64-bit
  integer is an error, and neither file is written.

  The library does not say which constant or inductive type its universe
  constraints come from: in a file that imports it, :cmd:`Print Universes` names
  the library as the source of a constraint. In the file itself, it still names
  the constant or inductive type, until the end of the module that holds it.

  Under the option, the fresh universe levels are numbered by place. Outside
  proofs, each command starts a new part of the file, but for a query and a
  command under :cmd:`Fail` or :cmd:`Succeed`. A proof has two parts, one for
  its statement and script and one for the command that ends it. Inside a proof,
  each command that is no proof step has a range of its own in the proof's part,
  with the same exceptions. The ``k``-th level that range ``r`` of part ``p``
  makes has the number ``100000000000 * p + 100000000 * r + k``, and a level
  that has no name of its own is printed with it: ``file.300000000001`` is the
  first level of part 3.

  So an edit of an opaque proof that keeps its statement and the universe
  constraints of the library leaves the interface as it was, but for these:

  - In a proof that itself holds a command with a lasting effect, such as
    :cmd:`Hint Resolve`, the numbers move when an edit adds or removes another
    such command or a command that goes back, such as :cmd:`Undo`. The first
    such command also moves the levels that the proof keeps after it. Each of
    them takes a range for the file and one for each open proof, so with more
    than about 250 of them in one proof, the numbers of the later parts can move
    too.
  - The levels that the proof keeps are in the library, also without a
    constraint, as in ``exact (let T := Type in I)``. So the edit must keep as
    many of them, with the same numbers: a level gets another number where the
    edit makes more levels before it, or turns a script into ``Proof term.``.
  - The end of a proof under :cmd:`Fail` or :cmd:`Succeed` before its real end,
    such as ``Fail Qed.`` or ``Succeed Admitted.``, and a ``Fail Definition`` or
    ``Succeed Definition`` after a command with a lasting effect: the levels that
    the proof keeps after it get other numbers, also if that definition makes no
    level. After the end of a proof under :cmd:`Fail` or :cmd:`Succeed`, so does
    what a nested proof declares at its :cmd:`Qed`, such as the hint of an
    :cmd:`Instance`.
  - In a section, a proof without :cmd:`Proof using` that uses another section
    variable: the lemma then takes that variable when the section ends.
  - A proof that makes levels which nothing keeps: Rocq then builds the
    constraints of that proof again, without those of the form ``Set <= u``
    and with one constraint for two equal levels. They mean the same, but the
    library holds other ones.
  - The lemma of :tacn:`abstract`, and a scheme that a tactic such as
    :tacn:`rewrite` makes when it first needs it, stay in the library after
    ``Proof term.``, where an :cmd:`Undo` follows them in the proof, in a file
    that :cmd:`Load` reads and in an opaque :cmd:`Let`.
  - An ``abstract`` lemma can decide the order in which a polymorphic constant
    of a section holds its constraints, if it has the same ones.
  - A :cmd:`Fail` before a :cmd:`Module` with parameters in the proof moves the
    numbers of later module parameters.

  A polymorphic constant whose proof ends with :cmd:`Defined` can bind its levels
  in another order than without the option, if the proof holds a command with a
  lasting effect, and after it a ``Fail Definition``, a ``Succeed Definition`` or
  an :cmd:`Undo`, or before it a ``Fail Qed.``. An explicit instance such as
  ``c@{u v}`` then gives its levels in that other order. Levels that the
  statement of ``c`` declares keep the order in which it names them.

  The option runs the goals of the ``par:`` selector in the main process, as
  ``-async-proofs-tac-j 0`` does. ``par:`` then accepts a tactic that leaves a
  goal unsolved, which is an error where a worker runs it. The option refuses
  ``-async-proofs``, whose workers name levels after themselves, ``-vos`` and
  ``-vok``, which write no ``.vo`` file, and a 32-bit machine, whose integers
  are too short for these numbers.
:-w (all|none|w₁,…,wₙ): Configure the display of warnings. This
  option expects all, none or a comma-separated list of warning names or
  categories (see Section :ref:`controlling-display`).
:-color (on|off|auto):  Enable or disable color output.
  Default is auto, meaning color is shown only if
  the output channel supports ANSI escape sequences.
:-diffs (on|off|removed): *Rocq repl only*.  Controls highlighting of differences
  between proof steps.  ``on`` highlights added tokens, ``removed`` highlights both added and
  removed tokens.  Requires that ``-color`` is enabled.  (see Section
  :ref:`showing_diffs`).
:-beautify: Pretty-print each command to *file.beautified* when
  compiling *file.v*, in order to get old-fashioned
  syntax/definitions/notations.
:-emacs, -ide-slave: Start a special toplevel to communicate with a
  specific IDE.
:-impredicative-set: Change the logical theory of Rocq by declaring the
   sort :g:`Set` impredicative.

   .. warning::

      This is known to be inconsistent with some
      standard axioms of classical mathematics such as the functional
      axiom of choice or the principle of description.
:-type-in-type: Collapse the universe hierarchy of Rocq.

  .. warning:: This makes the logic inconsistent.
:-skip-qed-typecheck: Do not let the kernel typecheck the proof of an opaque
  constant (one closed with :cmd:`Qed`) when it is declared, as if the
  :flag:`Skip Qed Typecheck` flag were on for every proof of the file:
  ``Unset Skip Qed Typecheck`` does not turn this option off. The proof term,
  its universe constraints and its section variables are computed and stored
  exactly as without this option, so libraries that depend on this one see
  the same library; only the table of opaque proofs records which proofs were
  not typechecked. This is meant for builds
  whose :file:`.vo` files are all checked afterwards by ``rocqchk``, which
  typechecks every opaque proof regardless of this option.
  :cmd:`Print Assumptions` reports each constant whose proof was not
  typechecked. Subproofs declared by :tacn:`abstract` are still typechecked
  when the tactic runs.
  A Rocq built after ``./configure -qed-kernel-check forced`` refuses this
  option before it reads any file, and its ``-help`` does not list it;
  ``rocq -config`` then prints ``QED_KERNEL_CHECK=forced``. The default,
  ``-qed-kernel-check optional``, prints ``QED_KERNEL_CHECK=optional``.

  .. warning:: A library compiled with this option can contain an ill-typed
     proof, for instance one built with ``exact_no_check``, until ``rocqchk``
     has checked it.
:-mangle-names *ident*: *Experimental.* Do not depend on this option. Replace
  Rocq's auto-generated name scheme with names of the form *ident0*, *ident1*,
  etc. Within Rocq, the :flag:`Mangle Names` flag turns this behavior on,
  and the :opt:`Mangle Names Prefix` option sets the prefix to use. This feature
  is intended to be used as a linter for developments that want to be robust to
  changes in the auto-generated name scheme. The options are provided to
  facilitate tracking down problems.
:-set *string*: Enable flags and set options. *string* should be
   :n:`@setting_name=value`, the value is interpreted according to the
   type of the option. For flags :n:`@setting_name` is equivalent to
   :n:`@setting_name=true`. For instance ``-set "Universe Polymorphism"``
   will enable :flag:`Universe Polymorphism`. Note that the quotes are
   shell syntax, Rocq does not see them.
   See the :ref:`note above <interleave-command-line>` regarding the order
   of command-line options.
:-unset *string*: As ``-set`` but used to disable options and flags.
  *string* must be :n:`"@setting_name"`.
  See the :ref:`note above <interleave-command-line>` regarding the order
  of command-line options.
:-compat *version*: same as ``-compat-from Stdlib Rocq<version>``
  (or ``Rocq`` when version is ``8.*``)
:-compat-from *root* *library*: Loads a file that sets a few options to maintain
  partial backward-compatibility with a previous version. This is
  equivalent to ``-require-import-from <root> <library>``
  except that a non existing file only produces a warning (so that the option can
  be uniformly used on older versions that didn't offer the compat file yet).
  Note that the :ref:`explanations above
  <interleave-command-line>` regarding the order of command-line
  options apply, and this could be relevant if you are resetting some
  of the compatibility options.
:-dump-glob *file*: Dump references for global names in file *file*
  (to be used by rocq doc, see :ref:`rocqdoc`). By default, if *file.v* is being
  compiled, *file.glob* is used.
:-no-glob: Disable the dumping of references for global names.
:-image *file*: Set the binary image to be used by ``rocq compile`` to be *file*
  instead of the standard one. Not of general use.
:-bindir *directory*: Set the directory containing Rocq binaries to be
  used by ``rocq compile``. It is equivalent to doing export COQBIN= *directory*
  before launching ``rocq compile``.
:-where: Print the location of Rocq’s standard library and exit.
:-config: Print the locations of Rocq’s binaries, dependencies, and
  libraries, then exit.
:-filteropts: Print the list of command line arguments that `rocq repl` has
  recognized as options and exit.
:-v: Print Rocq’s version and exit.
:-list-tags: Print the highlight tags known by Rocq as well as their
  currently associated color and exit.
:-h, --help: Print a short usage and exit.
:-time: Output timing information for each command to standard output.
:-time-file *file*: Output timing information for each command to the given file.
:-profile *file*: Output :ref:`profiling` information to the given file.

.. _profiling:

Profiling
---------

Use the `rocq compile` command line argument `-profile` or the environment
variable `PROFILE` in `rocq makefile`, to generate profiling information in
`Google trace format <https://docs.google.com/document/d/1CvAClvFfyA5R-PhYUmn5OOQtYMH4h6I0nSsKchNAySU/edit>`.

The output gives the duration and event counts for the execution of
components of Rocq (for instance `process` for the whole file,
`command` for each command, `pretyping` for elaboration).

Environment variable :ref:`ROCQ_PROFILE_COMPONENTS <ROCQ_PROFILE_COMPONENTS>` can be used to filter
which components produce events. This may be needed to reduce the
size of the generated file.

The generated file can be visualized with
<https://ui.perfetto.dev> (which can directly load the `.gz`
compressed file produced by `rocq makefile`) or processed using any
JSON-capable system.

Events are annotated with additional information in the `args` field
(either on the beginning `B` or end `E` event):

- `major` and `minor` indicate how many major and minor words were allocated during the event.

- `subtimes` indicates how much time was spent in sub-components and
  how many times each subcomponent was profiled during the event
  (including subcomponents which do not appear in
  `ROCQ_PROFILE_COMPONENTS`).

- for the `command` event, `cmd` displays the precise location of the
  command and a compressed representation of it (like the `-time` header),
  and `line` is the start line of the command.

.. _compiled-interfaces:

Compiled interfaces (produced using ``-vos``)
----------------------------------------------

Compiled interfaces help saving time while developing Rocq formalizations,
by compiling the formal statements exported by a library independently of
the proofs that it contains.

   .. warning::

      Compiled interfaces should only be used for development purposes.
      At the end of the day, one still needs to proof check all files
      by producing standard ``.vo`` files. (Technically, when using ``-vos``,
      fewer universe constraints are collected.)
      Moreover, this feature is still experimental, it may be subject to
      change without prior notice.

**Principle.**

The compilation using ``rocq c -vos foo.v`` produces a file called ``foo.vos``,
which is similar to ``foo.vo`` except that all opaque proofs are skipped in
the compilation process.

The compilation using ``rocq c -vok foo.v`` checks that the file ``foo.v``
correctly compiles, including all its opaque proofs.

When compiling a file ``bar.v`` that depends on ``foo.v`` (for example via
a ``Require Foo.`` command), if the compilation command is ``rocq c -vos bar.v``
or ``rocq c -vok bar.v``, then the file ``foo.vos`` gets loaded (instead of
``foo.vo``). A special case is if file ``foo.vos`` exists and has empty
contents, and ``foo.vo`` exists, then ``foo.vo`` is loaded.

Empty `.vos` and `.vok` files are created by the `.vo` targets of
`rocq makefile`, and an empty `.vok` by the `.vok` targets of `rocq
makefile`.

Appart from the aforementioned case where ``foo.vo`` can be loaded in place
of ``foo.vos``, in general the ``.vos`` and ``.vok`` files live totally
independently from the ``.vo`` files.

**Dependencies generated by ``rocq makefile``.**

The files ``foo.vos`` and ``foo.vok`` both depend on ``foo.v``.

Furthermore, if a file ``foo.v`` requires ``bar.v``, then ``foo.vos``
and ``foo.vok`` also depend on ``bar.vos``.

Note, however, that ``foo.vok`` does not depend on ``bar.vok``.
Hence, as detailed further, parallel compilation of proofs is possible.

In addition, ``rocq makefile`` generates for a file ``foo.v`` a target
``foo.required_vos`` which depends on the list of ``.vos`` files that
``foo.vos`` depends upon (excluding ``foo.vos`` itself). As explained
next, the purpose of this target is to be able to request the minimal
working state for editing interactively the file ``foo.v``.

.. warning::

   When writing a custom build system, be aware that ``rocq dep`` only
   produces dependencies related to ``.vos`` and ``.vok`` if the
   ``-vos`` command line flag is passed. This is to maintain
   compatibility with dune (see `ocaml/dune#2642 on github
   <https://github.com/ocaml/dune/issues/2842>`_).

**Typical compilation of a set of file using a build system.**

Assume a file ``foo.v`` that depends on two files ``f1.v`` and ``f2.v``. The
command ``make foo.required_vos`` will compile ``f1.v`` and ``f2.v`` using
the option ``-vos`` to skip the proofs, producing ``f1.vos`` and ``f2.vos``.
At this point, one is ready to work interactively on the file ``foo.v``, even
though it was never needed to compile the proofs involved in the files ``f1.v``
and ``f2.v``.

Assume a set of files ``f1.v ... fn.v`` with linear dependencies. The command
``make vos`` enables compiling the statements (i.e. excluding the proofs) in all
the files. Next, ``make -j vok`` enables compiling all the proofs in parallel.
Thus, calling ``make -j vok`` directly enables taking advantage of a maximal
amount of parallelism during the compilation of the set of files.

Note that this comes at the cost of parsing and typechecking all definitions
twice, once for the ``.vos`` file and once for the ``.vok`` file. However, if
files contain nontrivial proofs, or if the files have many linear chains of
dependencies, or if one has many cores available, compilation should be faster
overall.

**Need for Proof using**

When a theorem is in a section, typechecking the statement of the theorem
may be insufficient to deduce the type of the statement at the end
of the section. For example, the proof of the theorem may make use of section
variables or section hypotheses that are not mentioned in the statement of the
theorem.

For this reason, proofs in sections should begin with :cmd:`Proof using`
instead of :cmd:`Proof`.  The `using` clause should give
the names of the section variables that are required for the proof
that are not involved in the typechecking of the statement. See :flag:`Suggest Proof Using`.
(Note it's fine to use ``Proof using.`` instead of ``Proof.`` for proofs that are not
in a section.)

When using ``-vos``, proofs in sections with :cmd:`Proof using` are skipped.  Proofs
in sections without :cmd:`Proof using` are fully processed (much slower).

**Interaction with standard compilation**

When compiling a file ``foo.v`` using ``rocq compile`` invoked through
the makefile generated by `rocq makefile` for a `.vo` target, an empty
file ``foo.vos`` and an empty file ``foo.vok`` are created in addition
to the regular output file ``foo.vo``. If ``rocq compile`` is
subsequently invoked on some other file ``bar.v`` using option
``-vos`` or ``-vok``, and that ``bar.v`` requires ``foo.v``, if Rocq
finds an empty file ``foo.vos``, then it will load ``foo.vo`` instead
of ``foo.vos``.

The purpose of this feature is to allow users to benefit from the ``-vos``
option even if they depend on libraries that were compiled in the traditional
manner (i.e., never compiled using the ``-vos`` option).

.. _rocqchk:

Compiled libraries checker (rocqchk)
----------------------------------------

The ``rocqchk`` command takes a list of library paths as argument, described either
by their logical name or by their physical filename, which must end in ``.vo``. The
corresponding compiled libraries (``.vo`` files) are searched in the path,
recursively processing the libraries they depend on. The content of all these
libraries is then type checked. The effect of ``rocqchk`` is only to return with
normal exit code in case of success, and with positive exit code if an error has
been found. Error messages are not deemed to help the user understand what is
wrong. In the current version, it does not modify the compiled libraries to mark
them as successfully checked.

Note that non-logical information is not checked. By logical
information, we mean the type and optional :term:`body` associated with names.
It excludes for instance anything related to the concrete syntax of
objects (customized syntax rules, association between short and long
names), implicit arguments, etc.

``rocqchk`` refuses a library that holds a name it may print, such as the
name of the library, of a constant, of an inductive type, of a constructor or
of a functor parameter, when that name is not made of identifiers, for
instance when it holds a blank or a line break. Rocq's own commands never
write such a name: only a plugin, or a modified ``.vo`` file, can. Printed,
such a name could forge a line of the checker's output.

This tool can be used for several purposes. One is to check that a
compiled library provided by a third-party has not been forged and
that loading it cannot introduce inconsistencies [#]_. Another point is
to get an even higher level of security. Since ``rocq repl`` can be extended
with custom tactics, possibly ill-typed code, it cannot be guaranteed
that the produced compiled libraries are correct. ``rocqchk`` is a
standalone verifier, and thus it cannot be tainted by such malicious
code.

Command-line options ``-Q``, ``-R``, ``-where`` and ``-impredicative-set`` are supported
by ``rocqchk`` and have the same meaning as for ``rocq repl``. As there is no notion of
relative paths in object files ``-Q`` and ``-R`` have exactly the same meaning.

:-norec *module*: Check *module* but do not check its dependencies.
:-admit *module*: Do not check *module* and any of its dependencies,
  unless explicitly required.
:-o: At exit, print a summary about the context. List the names of all
  assumptions and variables (constants without a :term:`body`). The axioms
  of a functor application are read in the functor's body, under the
  application's name. That reading stops at an application read inside 64
  nested applications, and where it would take more than 100000 steps:
  each functor it resolves, through aliases, partial applications and
  functors defined by expressions, costs one step, and one more for each
  name in its path after the library or functor parameter it starts from
  (``Lib.F`` costs two steps, ``Lib.M.F`` three).
  A library can reach these two bounds; every other stop needs a crafted
  ``.vo``, such as one that holds an alias cycle. Where the reading stops,
  no summary is printed and ``rocqchk`` ends with an error (exit code 1),
  even on a library it otherwise accepts.
:-silent: Do not write progress information to the standard output.
:-j *n*: Check opaque proofs in parallel, using up to *n* processes at the
  same time (the default is 1). The bodies of opaque constants are checked by
  worker processes, created with ``fork``: up to *n*-1 while the main process
  checks everything else, then up to *n* while the main process waits for
  them and hands out the opaque proofs that are left. A
  library is accepted only if every worker exits normally. A worker that has
  run for longer than its budget (see ``-worker-budget``) stops after the proof
  it is checking and hands its remaining proofs back to the main process,
  which queues them again for another process; each proof is still checked
  exactly once. More processes use more memory. This option is not available
  on Windows, and is ignored with ``-profile``.
:-worker-budget *s*: With ``-j``, the time in seconds (default 20) after which
  a worker process stops, once it has completed one check, and gives the proofs
  it has not checked back to the main process. A worker lives for the budget
  plus the time of its last proof. Workers share the memory of the main process
  and copy more of it the longer they live, so a smaller budget bounds the
  memory they use. ``0`` makes a worker check a single proof.
:-cost-hints *file*: With ``-j``, the expected cost of each library's checks,
  one ``library seconds`` pair per line, the library by its full name; a later
  line for a library replaces an earlier one. The queued proofs of costlier
  libraries are given to workers first, and a worker checks them first in its
  batch, so a long proof does not wait behind cheaper ones. The costs only
  decide that order: the same libraries are accepted and rejected with or
  without them, but when several proofs are wrong, which one is reported, and
  so the exit code, can differ, as it can between two runs with ``-j``. Lines
  that are not such a pair are skipped; anything but a regular file of at most
  16 MiB that can be read to its end is ignored with a warning.
:-statement-report *file*: After checking, print a report on named
  constants, before the summary of ``-o``. Each line of *file* is a
  request ``name model trusted``, its tokens separated by single spaces:
  *name* is a label printed back as given, and *model* and *trusted* are
  fully qualified constant names as ``rocqchk`` prints them. *trusted* may
  be ``-`` or left out. Blank lines and lines starting with ``#`` are skipped;
  any other line, and any line with a tab or a carriage return, is an error,
  reported before any library is loaded. For each request, the report says
  whether ``Definition f := model`` (``Polymorphic`` when *trusted* is) is
  accepted in a module sealed by a signature that declares *trusted*'s type:
  ``match`` when the type of *model* is cumulative to the type of *trusted*
  under universe constraints consistent with the environment (a polymorphic
  *model* is taken at fresh universes against a monomorphic *trusted*, and
  against a polymorphic *trusted* its universe context must be *trusted*'s);
  ``mismatch`` when the types are not convertible; ``universes-differ`` when
  they need universe constraints that the environment or *trusted* refuses,
  when the universe contexts differ, and for every polymorphic *model* whose
  universe context has sort variables or constraints, because elaborating
  the definition can minimize those and the check does not replay it;
  ``not-requested`` with no *trusted*;
  ``model-missing`` or ``trusted-missing`` when a name is not in the
  environment. The verdict is about the two constants as the kernel stores
  them. Implicit arguments are elaboration data that the kernel never sees,
  so a *model* declared with maximal implicit arguments reads ``match``
  when its type is *trusted*'s; whether a bare alias ``Definition f :=
  model`` then elaborates depends on the context it is written in, which
  ``rocqchk`` does not see. It also lists the
  axioms and relaxed typing conditions that its selected proof witness reaches.
  A public declaration uses the environment; a bodyless public declaration
  uses its module implementation and then follows references in that
  implementation view. This prevents an independent signature proof from
  hiding a relaxed implementation proof. Integer, float and string literals
  and arrays also reach their registered primitive type.
  The report is printed between the lines ``STATEMENT REPORT`` and
  ``END STATEMENT REPORT``, one line per statement, axiom and condition:

  .. code-block:: text

     STATEMENT REPORT
     statement <name> <model> <trusted|-> <verdict> <axiom-count> <condition-count>
     axiom <name> <constant>
     flag <name> <condition> <object>
     END STATEMENT REPORT

  It does not change the exit status. If the report stops after its start
  line, it has no ``END STATEMENT REPORT`` line and the checker emits a
  warning. A program that reads the report must treat such a stream as no
  report, not as partial evidence. The report stops this way at a name it
  would print that is not made of identifiers, for instance the name of a
  constant that a term of an admitted library names but no library declares.

Environment variable ``$ROCQLIB`` can be set to override the location of
the standard library.

The algorithm for deciding which modules are checked or admitted is
the following: assuming that ``rocqchk`` is called with argument ``M``, option
``-norec N``, and ``-admit A``. Let us write :math:`\overline{S}` for the
set of reflexive transitive dependencies of set :math:`S`. Then:

+ Modules :math:`C = \overline{M} \backslash \overline{A} \cup M \cup N` are loaded and type checked before being added
  to the context.
+ And :math:`M \cup N \backslash C` is the set of modules that are loaded and added to the
  context without type checking. Basic integrity checks (checksums) are
  nonetheless performed.

As a rule of thumb, -admit can be used to tell Rocq that some libraries
have already been checked. So ``rocqchk A B`` can be split in ``rocqchk A`` &&
``rocqchk B -admit A`` without type checking any definition twice. Of
course, the latter is slightly slower since it makes more disk access.
It is also less secure since an attacker might have replaced the
compiled library ``A`` after it has been read by the first command, but
before it has been read by the second command.

.. [#] Ill-formed non-logical information might for instance bind
  Corelib.Init.Logic.True to short name False, so apparently False is
  inhabited, but using fully qualified names, Corelib.Init.Logic.False will
  always refer to the absurd proposition, what we guarantee is that
  there is no proof of this latter constant.
