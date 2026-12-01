
(* Appended to Lib.v to make the donor library: compiled at the same path
   and logical name, its kernel names are those of Lib.v, and it declares
   nosuch and NoInd, which Lib.v lacks. *)
Definition nosuch (x : nat) : nat := x.
Inductive NoInd : Set := noc.
Definition dnosuch : nat -> nat := nosuch.
Definition dnoind : NoInd -> NoInd := fun x => x.
