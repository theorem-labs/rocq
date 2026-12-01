- **Fixed:**
  ``rocqchk`` refuses a crafted ``.vo`` whose stored registration of a
  primitive inductive type gives the inductive type that the library
  declares another canonical name, in any of its entries. It checked the
  registration only against the inductive type of the same user name, and
  then put it in force for later libraries with the stored canonical name,
  which conversion compares: ``B`` registered as the primitive ``bool``
  under the canonical name of another inductive type ``U`` let a later
  primitive operator return ``U`` and give a closed proof of ``False`` with
  no axiom but the primitive declarations. It also refuses a registration
  of an inductive type that only the body of a functor declares, which
  coqc never writes. Files written by coqc pass, including an identical
  registration stored twice, a registration through a module alias or an
  ``Include``, and one made inside a module sealed by a module type.
  The refusals this entry adds -- a registration under another canonical
  name, and one declared only in a functor body -- it used to accept.
  ``rocqchk`` now prints every fatal registration refusal as an
  ``Error: ..., in library ...``: both these new ones and the refusals it
  already made but printed otherwise -- a ``User error:`` for an
  inconsistent primitive inductive registration, for the registration of an
  unknown inductive or constant, and for a registered block whose shape does
  not match the primitive inductive type; the constant's name and the reason
  with no ``Error:`` for a refused registration of a primitive type; an
  anomaly for a second registration of a primitive type or inductive type
  that differs from the first, which it meets both while it checks a library
  and while it loads one; and, for a registration whose packet index is past
  its block, an anomaly when the block is the library's own and a
  ``User error:`` when it is an earlier library's
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
