(* Inner, in the body of the sealed functor FThM, defines q from the axiom
   i, and thm reaches CA.q, where CA : ST := A1.Inner and A1 := FThM Z. The
   closure reads CA's implementation through A1's applied body and names
   the axiom, which the config does not permit; thm fails. *)

Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Z : FT. Definition p := 0. End Z.

Module Type SM. Declare Module Inner : ST. End SM.
Module FThM (X : FT) : SM.
  Module Inner. Axiom i : nat. Definition q := i. End Inner.
End FThM.
Module A1 := FThM Z.
Module CA : ST := A1.Inner.

Module Type S18p. Parameter x : nat. End S18p.
Module Type SG18p. Declare Module A : S18p. End SG18p.
Module G18 (Y : FT) : SG18p.
  Module A. Definition x := 0. End A.
End G18.
Module Type OS18. Declare Module RG : SG18p. End OS18.
Module O18 : OS18. Module RG := G18 Z. End O18.
Module C18 : S18p := O18.RG.A.

Theorem thm : exists n : nat, n = n.
Proof. exists CA.q. reflexivity. Qed.

Theorem thm2 : exists n : nat, n = n.
Proof. exists C18.x. reflexivity. Qed.
