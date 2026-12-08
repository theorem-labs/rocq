(* misc/rocqchk_name_parts.sh, rows A6-proj-name and A6-proj-label: the
   honest library. pp's body holds one primitive projection of R, r1, whose
   Proj node stores its own name (projection_repr's constant). A forged
   name gets the canonical part r2 (A6-proj-name), or is r2 in both parts
   (A6-proj-label), a kernel name that dr2 names. *)
Set Primitive Projections.
Record R : Set := mkR { r1 : nat; r2 : nat }.
Unset Primitive Projections.
Definition dr2 : R -> nat := r2.
Definition pp (r : R) : nat := r.(r1).
