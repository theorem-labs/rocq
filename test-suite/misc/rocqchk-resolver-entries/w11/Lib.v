(* misc/rocqchk_resolver_entries.sh, row w11 (R6's Q5): an honest library
   that exercises the transport of a nested module type's own resolver
   through the functor's parameter renaming (kernel/subtyping.ml
   bind_path_exactly), with a Definition that unfolds the included name. T
   declares t : Set and z : t; F (X : T) holds a module type N that includes
   X and defines w : t := z; PS (X : T) holds a module type N that includes
   X and defines w : X.t := X.z. G : PS := F checks F against PS, a
   functor-vs-functor check: Subtyping.check_modtypes renames F's parameter
   to PS's in subst1, and the nested module type N's own resolver (its
   Include aliases of t and z) must be transported through subst1 before
   Subtyping.bind_path_exactly binds N's path. Without the transport the
   head's rocq compile refuses the library (rc 129); with it the head
   compiles and rocqchk accepts it, and the base (P) accepts it too. *)
Module Type T. Parameter t : Set. Parameter z : t. End T.
Module F (X : T). Module Type N. Include X. Definition w : t := z. End N. End F.
Module Type PS (X : T). Module Type N. Include X. Definition w : X.t := X.z. End N. End PS.
Module G : PS := F.
