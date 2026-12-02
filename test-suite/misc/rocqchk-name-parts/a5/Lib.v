(* misc/rocqchk_name_parts.sh, row A5: the honest library. A forged match
   on I gets the canonical part J, and a forged projection of R the
   canonical part R2 (kernel names that dJ's and dR2's types hold). cb's
   match on I is the first of its term, ca's second match the second; pb's
   projection of R the first of its term, pa's second the second. *)
Unset Elimination Schemes.
Inductive I : Set := i1 | i2.
Inductive J : Set := j1 | j2.
Set Primitive Projections.
Record R : Set := mkR { r1 : nat; r2 : nat }.
Record R2 : Set := mkR2 { s1 : nat; s2 : nat }.
Unset Primitive Projections.
Set Elimination Schemes.
Definition dJ : J -> J := fun x => x.
Definition dR2 : R2 -> R2 := fun x => x.
Definition cb : nat := match i1 with i1 => 0 | i2 => 1 end.
Definition ca : nat := (match i1 with i1 => 0 | i2 => 1 end) + (match i2 with i1 => 0 | i2 => 1 end).
Definition pb (x : R) : nat := x.(r1).
Definition pa (x : R) : nat := x.(r1) + x.(r1).
