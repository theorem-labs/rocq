(* rocq#22930 (fixed upstream by rocq#22931, commit d97f79c0), built like upstream
   test-suite/bugs/bug_22930.v with the stack below the PUSHACCMANY chain painted with [false]:
   the unfixed VM copies stale stack slots, so it computes [exploit] as [false] where ordinary
   reduction gives [true]. Upstream's exploit0 and exploit1 as written crash rocq compile on the
   fork (SIGSEGV); this variant does not (BET-2314 R1 variant scan, V_p6_c5_let_false). *)
Definition dirty (x : bool) : bool :=
  match x with true => true | false => true end.

Definition exploit : bool :=
  let a := (let p1 := false in let p2 := false in let p3 := false in let p4 := false in
            let p5 := false in let p6 := false in dirty p6) in
  let b0 := (let _ := true in a) in
  let b1 := (let _ := true in b0) in
  let b2 := (let _ := true in b1) in
  let b3 := (let _ := true in b2) in
  let b4 := (let _ := true in b3) in
  match b4 with true => true | false => false end.

Definition exploit_true : exploit = true := eq_refl.

Fail Definition exploit_false : exploit = false := eq_refl false <: exploit = false.
