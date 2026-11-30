(* misc/rocqchk_resolver_entries.sh, row w7 (R6's Q1): an honest library
   that exercises the transport of a nested module type's own resolver
   through the functor's parameter renaming (kernel/subtyping.ml
   bind_path_exactly). F (X : T) holds a module type N that includes X and
   declares y : X.t; PS (X : T) holds a module type N that includes X and
   declares y : t. G : PS := F checks F against PS, a functor-vs-functor
   check: Subtyping.check_modtypes renames F's parameter to PS's in subst1,
   and the nested module type N's own resolver (its Include alias of t) must
   be transported through subst1 before Subtyping.bind_path_exactly binds
   N's path. Without the transport the head's rocq compile refuses the
   library (rc 129); with it the head compiles and rocqchk accepts it, and
   the base (P) accepts it too. *)
Module Type T. Parameter t : Set. End T.
Module F (X : T). Module Type N. Include X. Parameter y : X.t. End N. End F.
Module Type PS (X : T). Module Type N. Include X. Parameter y : t. End N. End PS.
Module G : PS := F.
