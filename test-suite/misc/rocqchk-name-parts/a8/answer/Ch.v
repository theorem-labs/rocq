Definition f (x : nat) := x.
Definition g (x : nat) := S x.
Theorem t : forall x, f x = f x.
Proof. reflexivity. Qed.
