(* The challenge of declared-functors: functors that the type of a declared
   module, or the seal of a sealed one, writes. A declared module has no
   implementation elsewhere, but on the answer's side the comparator reads
   a functor's signature as its implementation only where it reached the
   functor through implementations alone, and the type of a declared
   module or of a sealed one, and the copy that an alias makes of one, is
   no such place. answer/ is the honest answer, the challenge with main
   proved; it must pass. Each bad-<row>/ writes one module in another form
   whose fields would come from such a functor, and must be refused for
   that module's form:
   bad-alias-copy-declared-functor: N as the alias of the declared P, whose
   type SP writes H.R as the application G A;
   bad-alias-copy-sealed-functor: N as the alias of O, a module sealed by
   SP, whose own G defines k;
   bad-declared-type-functor: the type S of the declared D writes R as the
   application G X;
   bad-declared-implemented-application: D2 declared with S2, which writes
   R as the application G X, where the challenge implements D2 as a
   structure. *)

Module Type T.
  Parameter x : nat.
End T.

Module X.
  Definition x : nat := 1.
End X.

Module Type E.
End E.

Module Type SR.
  Parameter k : nat.
End SR.

Module Type SP.
  Module G (A : E).
    Parameter k : nat.
  End G.
  Module H (A : E).
    Module R := G A.
  End H.
End SP.

Declare Module P : SP.

Module N.
  Module G (A : E).
    Parameter k : nat.
  End G.
  Module H (A : E).
    Module R.
      Parameter k : nat.
    End R.
  End H.
End N.

Module Type S.
  Module G (A : T).
    Parameter k : nat.
  End G.
  Module R : SR.
    Parameter k : nat.
  End R.
End S.

Declare Module D : S.

Module Type S2.
  Module G (A : T).
    Parameter k : nat.
  End G.
  Module R := G X.
End S2.

Module D2 : S2.
  Module G (A : T).
    Parameter k : nat.
  End G.
  Module R : SR.
    Parameter k : nat.
  End R.
End D2.

Theorem main : True.
Proof.
Admitted.
