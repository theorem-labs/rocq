(* c5as client: it names the sealed module's opaque proof M.q through the module alias A := T.X, so a
   report reaches q's body through the alias's implementation.                                           *)
Require T.X.
Module A := T.X.
Definition use := A.M.q.
