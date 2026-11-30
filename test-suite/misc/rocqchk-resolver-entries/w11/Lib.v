(* misc/rocqchk_resolver_entries.sh, row w11: an honest library with a
   Definition that unfolds the included name.  T declares t : Set and z : t;
   F (X : T) holds a module type N that Includes X and defines w : t := z;
   PS (X : T) holds a module type N that Includes X and defines
   w : X.t := X.z.  G : PS := F checks F against PS.  It compiles and is
   accepted at the head and at the base (P). *)
Module Type T. Parameter t : Set. Parameter z : t. End T.
Module F (X : T). Module Type N. Include X. Definition w : t := z. End N. End F.
Module Type PS (X : T). Module Type N. Include X. Definition w : X.t := X.z. End N. End PS.
Module G : PS := F.
