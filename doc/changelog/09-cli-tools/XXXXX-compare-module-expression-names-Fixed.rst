- **Fixed:**
  ``rocqchk -compare`` refuses a transparent body that the answer gives to
  a constant that the challenge leaves without a body, does not state as
  data, and names only in the fields of a sealed module whose
  implementation is a module expression (an alias or a functor
  application). The names that this rule reads held the fields of a
  sealed structure, but not the fields that the comparator computes for a
  module expression and compares one by one with an answer's structure;
  they now hold those too, where the comparison compares them one by one,
  that is where the answer gives the module another form, at any depth: in
  a submodule, a functor's body, the type of a declared module and the
  computed fields themselves. A module expression whose fields the
  comparator does not compute, such as an application of a sealed
  functor, or that the answer keeps as the same expression, adds no name
  of the fields computed from it: the comparator compares none of them one
  by one. With ``F`` declaring ``Parameter g : True \/ True``,
  ``Definition which := g = or_introl I`` and an admitted
  ``thm : which``, and ``Module M : S := F E`` where ``S`` hides ``g``,
  an answer that gave ``M`` as a structure with ``g := or_introl I``
  proved ``M.thm`` by reflexivity and passed; it is now refused on
  ``M.g``
  (`#XXXXX <https://github.com/rocq-prover/rocq/pull/XXXXX>`_,
  by Sami Jawhar).
