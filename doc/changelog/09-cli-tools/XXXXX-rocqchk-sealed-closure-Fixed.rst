- **Fixed:**
  the axioms and relaxed typing conditions that ``rocqchk -compare`` and
  ``rocqchk -statement-report`` find for a constant now include those of every
  declaration of the implementation of each sealed module of the answer that the
  walk reaches, and of each module inside it but functors. A declaration lies in
  a module when its user or its canonical name does, and a head of an
  application or of an alias is read through the aliases and applications it
  names, and a functor parameter as the argument bound to it. The walk reaches
  the outermost sealed module (``Module X : T. ... End X.``,
  ``Module X : T := E.``, or a sealed application) that a walked declaration
  lies in, and each sealed module that the head of a module it lies in, or a
  head it leads to, is or lies in. The kernel checks a sealed module's signature
  in the environment of its whole implementation, and each argument of an
  application against its parameter's type, so the signature or the type can
  rest on a declaration that no term names. An application is sealed when its
  head or a head it leads to is or lies in a sealed module, and, outside the
  libraries the answer cannot write, when its type leaves a constant without a
  body, or opaque, that its implementation defines, gives as a primitive, or
  lacks, or drops a constant, an inductive, a module or a rewrite rule that its
  implementation declares, or keeps a constant or an inductive whose
  declaration in its implementation carries a relaxed typing flag that
  the type's does not, in it or in a module inside it, or when its
  implementation cannot be read. For each object the walk reaches outside the
  libraries that the answer cannot write, it also walks the object's
  declaration in the type of each module its user name lies in, with that
  declaration's typing flags, but in a module written ``Module X. ... End X.``
  or ``Declare Module X : T.``, which has only its type. Outside those
  libraries, it also walks the object's implementation declarations with their
  typing flags, and follows what they name in the implementation: the one on
  its user name, where it takes a constant with a body or an inductive from the
  final environment, and, where its canonical name differs (as for a copy made
  by ``Include``), the one on its canonical name, whichever declaration it
  takes. Outside those libraries, it also walks the object's declaration at each
  module that the reading of its implementation passes through (each alias step
  and each application step, with the step's parameters bound to its arguments),
  in the implementation view, with its typing flags: in the type of the step's
  implementation, in the type of a parameter that the step is reached through,
  in the type that each module on the step's path gives it, but a module written
  ``Module X. ... End X.`` or ``Declare Module X : T.``, and at the steps of
  each parent's reading; it seals nothing and adds no reading, and a declaration
  whose step walk cannot end (more than 65536 such types for one module, or step
  lookups nested more than 1024 deep) is an axiom too. Outside those
  libraries, it also follows the object to each canonical name that an
  implementation's resolver gives its user or canonical name where the
  environment does not: an ``Include`` inside the body of a functor applied
  through a functor parameter leaves the applied module's own name in the
  environment, and the application's implementation resolver names the included
  declaration. For each inductive whose user name lies outside the libraries
  that the answer cannot write, it also walks its arity as the user wrote it,
  which the kernel types and converts; :cmd:`Print Assumptions` walks only its
  reduced form. The walk followed terms only, so with a signature that gives
  ``c`` an opaque body, ``h`` the body ``proj1_sig c`` and ``u : h = 1`` no
  body, and an implementation whose ``c`` uses ``Axiom ax : False``, a proof of
  ``0 = 1`` from ``M.c`` and ``M.u`` was found to rest on no axiom; it now
  rests on ``M.ax``. A declaration the walk reaches through a name outside the
  libraries that the answer cannot write that lies in a module whose
  implementation it cannot read (a module whose reading cannot end, which only a
  library written by other means than the kernel holds, or a reading that nests
  more than 1024 readings of aliases and applications, after which the module
  whose reading failed stays unread for the run; or a module of such a library
  that applies a functor whose body is a structure), where that module is sealed
  or lies in a sealed one, is now an axiom itself. A module whose head reading
  cannot end (a cycle, more than 1024 nested readings, or a head whose seal is
  unread) is taken as sealed and unread, also when its own implementation can be
  read, and a declaration whose seals walk a sealed implementation whose walk
  cannot end (more than 65536 modules, or modules nested more than 1024 deep) is
  an axiom too. The implementation of an application of a functor whose body is
  a structure is now read, unless the module lies in a library that the answer
  cannot write; it was taken from the signature. The sealed modules of a library
  that the answer cannot write (for ``-compare``, a pre-checked or shared one;
  for ``-statement-report``, one read from the checker's own library roots) are
  not walked whole, unless the answer writes an alias, an ``Include`` or a
  functor application of one of them or of a module that lies in one; such a
  sealed module that applies a functor whose body is a structure is then unread.
  The module that a functor application names is now the module the kernel
  names: an argument is read where the application is written, so a functor
  entered again with its arguments in another order no longer reads another
  argument's module
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
