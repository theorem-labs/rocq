(* C4: a sealed module whose implementation field list the forger makes
   cyclic (one cons cell whose tail is itself). *)
Module Type S. Parameter q : Type. End S.
Module M : S. Definition q := Prop. End M.
Definition s := M.q.
