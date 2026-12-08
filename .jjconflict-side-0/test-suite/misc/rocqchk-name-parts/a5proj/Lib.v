(* misc/rocqchk_name_parts.sh, rows A5-proj-other-record-before and
   A5-proj-other-record-after (p6): a primitive projection whose
   inductive gets another record's user part (R2) with its canonical part
   (R) kept, proving False with no axiom. pb has the forged projection
   before an honest occurrence of the same projection; pa has an honest
   occurrence before the forged one. *)
Set Primitive Projections.
Record R : Set := Build_R { f : True }.
Record R2 : Set := Build_R2 { f2 : False }.
Unset Primitive Projections.
Definition ref_R2 : Prop := R2 -> False.
Definition fst_p (A B : Prop) (x : A) (_ : B) : A := x.
Definition snd_p (A B : Prop) (_ : A) (y : B) : B := y.
Definition pb : True := fst_p True True (Build_R I).(f) (Build_R I).(f).
Definition pa : True := snd_p True True (Build_R I).(f) (Build_R I).(f).
