(* A library root of the image that holds the application FThZ := FTh Z of
   the sealed functor FTh, whose body defines q from the axiom a, and the
   sealed O21, whose implementation holds the application RG := G21 Z and
   the sealed C : S21 := RG.A, whose x is the axiom ax, and y := C.x. The
   checker reads a library's modules by the terms it reaches, and it does
   not read a library's application of a functor whose body is a
   structure: a term that names FThZ.q reaches FThZ.q, which has no body,
   and a term that names O21.y reaches O21.C.x, as Print Assumptions reads
   them. *)

Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Z : FT. Definition p := 0. End Z.
Module FTh (X : FT) : ST. Axiom a : nat. Definition q := a. End FTh.
Module FThZ := FTh Z.

Module Type S21. Parameter x : nat. End S21.
Module Type SG21. Declare Module A : S21. End SG21.
Module G21 (Y : FT) : SG21. Module A. Axiom ax : nat. Definition x := ax. End A. End G21.
Module Type OS21. Parameter y : nat. End OS21.
Module O21 : OS21. Module RG := G21 Z. Module C : S21 := RG.A. Definition y := C.x. End O21.
