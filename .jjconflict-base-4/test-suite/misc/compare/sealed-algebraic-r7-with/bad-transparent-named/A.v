(* M as a structure whose g is transparent, which the field which names,
   and whose thm is proved by reflexivity: refused on Top.A.M.g. *)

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
  Definition g : True \/ True := or_introl I.
  Definition which : Prop := g = or_introl I.
  Theorem thm : which. Proof. reflexivity. Qed.
End M.
