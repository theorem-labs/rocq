(* M as a structure whose g is transparent and whose thm is proved by
   reflexivity: refused for the form of M. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module F (X : ET).
  Parameter g : True \/ True.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End F.
Module G (X : ET) : S := F X.
Module M : S.
  Definition g : True \/ True := or_introl I.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Proof. reflexivity. Qed.
End M.
