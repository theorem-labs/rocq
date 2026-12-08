(* The honest answer: M as a structure, with g opaque and thm admitted;
   thm fails by its own axiom only. *)

Module Type S.
  Parameter which : Prop.
  Parameter thm : which.
End S.
Module Type ET. End ET.
Module E. End E.
Module E2. End E2.
Module Type SW.
  Parameter k : nat.
  Parameter which : Prop.
  Parameter thm : which.
End SW.
Module FW (X : ET).
  Definition k : nat := 0.
  Parameter g : True \/ True.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End FW.
Module M : SW with Definition k := 0.
  Definition k : nat := 0.
  Lemma g : True \/ True. Proof. left; exact I. Qed.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Admitted.
End M.
