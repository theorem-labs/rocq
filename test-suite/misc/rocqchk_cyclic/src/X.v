(* An honest library with one opaque proof, q. The U1-U5 items, the
   malformed headers and framings, the summary edits of S1-S4 and M5-M8
   and the vmlibrary edit of S16 are edits of its X.vo; B1-B4 read it as
   it is. *)
Theorem q : Type. Proof. exact Prop. Qed.
Definition s : Type := q.
