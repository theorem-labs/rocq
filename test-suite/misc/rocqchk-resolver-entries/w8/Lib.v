(* misc/rocqchk_resolver_entries.sh, row w8 (R6's Q2): the mirror of w7,
   with F's nested module type N declaring y : t and PS's declaring y : X.t.
   An honest library that compiles and is accepted at the head and at the
   base (P) with or without the transport of the nested module type's own
   resolver (kernel/subtyping.ml bind_path_exactly): it is kept as a honest
   control alongside w7, w9 and w11, the rows the transport repairs. *)
Module Type T. Parameter t : Set. End T.
Module F (X : T). Module Type N. Include X. Parameter y : t. End N. End F.
Module Type PS (X : T). Module Type N. Include X. Parameter y : X.t. End N. End PS.
Module G : PS := F.
