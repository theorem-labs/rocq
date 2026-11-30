(* misc/rocqchk_resolver_entries.sh, row w10: an honest control with F's and
   PS's nested module type N declaring y : X.t and no Include, so N has no own
   Include alias.  An honest library that compiles and is accepted at the head
   and at the base (P). *)
Module Type T. Parameter t : Set. End T.
Module F (X : T). Module Type N. Parameter y : X.t. End N. End F.
Module Type PS (X : T). Module Type N. Parameter y : X.t. End N. End PS.
Module G : PS := F.
