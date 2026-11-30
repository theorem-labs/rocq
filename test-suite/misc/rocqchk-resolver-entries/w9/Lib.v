(* misc/rocqchk_resolver_entries.sh, row w9: an honest library.  Both
   F (X : T) and PS (X : T) hold a module type N that Includes X and declares
   y : t.  G : PS := F checks F against PS.  It compiles and is accepted at
   the head and at the base (P). *)
Module Type T. Parameter t : Set. End T.
Module F (X : T). Module Type N. Include X. Parameter y : t. End N. End F.
Module Type PS (X : T). Module Type N. Include X. Parameter y : t. End N. End PS.
Module G : PS := F.
