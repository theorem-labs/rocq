(* A, in the body of the sealed functor G18, defines x from the axiom ax,
   and thm2 reaches C18.x, where C18 : S18p := O18.RG.A and O18's
   implementation holds RG := G18 Z. The closure reads C18's implementation
   through RG's applied body and names the axiom, which the config does not
   permit; thm2 fails. *)

Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Z : FT. Definition p := 0. End Z.

Module Type SM. Declare Module Inner : ST. End SM.
Module FThM (X : FT) : SM.
  Module Inner. Definition q := 0. End Inner.
End FThM.
Module A1 := FThM Z.
Module CA : ST := A1.Inner.

Module Type S18p. Parameter x : nat. End S18p.
Module Type SG18p. Declare Module A : S18p. End SG18p.
Module G18 (Y : FT) : SG18p.
  Module A. Axiom ax : nat. Definition x := ax. End A.
End G18.
Module Type OS18. Declare Module RG : SG18p. End OS18.
Module O18 : OS18. Module RG := G18 Z. End O18.
Module C18 : S18p := O18.RG.A.

Theorem thm : exists n : nat, n = n.
Proof. exists CA.q. reflexivity. Qed.

Theorem thm2 : exists n : nat, n = n.
Proof. exists C18.x. reflexivity. Qed.
