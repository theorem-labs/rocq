(* M as a structure, with g opaque and thm admitted: refused for the
   form of M. *)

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
  Lemma g : True \/ True. Proof. left; exact I. Qed.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End M.
