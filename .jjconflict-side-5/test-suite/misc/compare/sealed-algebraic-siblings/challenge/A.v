(* Sibling sealed applications nested in functor bodies, 28 deep: each
   Fi holds A : S := F(i-1) X and B : S := F(i-1) X. The honest answer
   keeps every expression and proves thm with Defined, so the comparator
   collects the names that rule (2) of eq_const_body reads
   (checker/check_compare.ml). The case guards that this collection
   expands no expression that the comparator's walk does not expand: the
   walk compares each A and B by its expression alone. With the
   collection of 2ee41f39, which expanded them, the 24-deep shape took
   115 s (Job bet895-measure812-m6vwt), and each level doubles it. *)

Module Type ET. End ET.
Module Type S. End S.
Module F0 (X : ET). End F0.
Module F1 (X : ET). Module A : S := F0 X. Module B : S := F0 X. End F1.
Module F2 (X : ET). Module A : S := F1 X. Module B : S := F1 X. End F2.
Module F3 (X : ET). Module A : S := F2 X. Module B : S := F2 X. End F3.
Module F4 (X : ET). Module A : S := F3 X. Module B : S := F3 X. End F4.
Module F5 (X : ET). Module A : S := F4 X. Module B : S := F4 X. End F5.
Module F6 (X : ET). Module A : S := F5 X. Module B : S := F5 X. End F6.
Module F7 (X : ET). Module A : S := F6 X. Module B : S := F6 X. End F7.
Module F8 (X : ET). Module A : S := F7 X. Module B : S := F7 X. End F8.
Module F9 (X : ET). Module A : S := F8 X. Module B : S := F8 X. End F9.
Module F10 (X : ET). Module A : S := F9 X. Module B : S := F9 X. End F10.
Module F11 (X : ET). Module A : S := F10 X. Module B : S := F10 X. End F11.
Module F12 (X : ET). Module A : S := F11 X. Module B : S := F11 X. End F12.
Module F13 (X : ET). Module A : S := F12 X. Module B : S := F12 X. End F13.
Module F14 (X : ET). Module A : S := F13 X. Module B : S := F13 X. End F14.
Module F15 (X : ET). Module A : S := F14 X. Module B : S := F14 X. End F15.
Module F16 (X : ET). Module A : S := F15 X. Module B : S := F15 X. End F16.
Module F17 (X : ET). Module A : S := F16 X. Module B : S := F16 X. End F17.
Module F18 (X : ET). Module A : S := F17 X. Module B : S := F17 X. End F18.
Module F19 (X : ET). Module A : S := F18 X. Module B : S := F18 X. End F19.
Module F20 (X : ET). Module A : S := F19 X. Module B : S := F19 X. End F20.
Module F21 (X : ET). Module A : S := F20 X. Module B : S := F20 X. End F21.
Module F22 (X : ET). Module A : S := F21 X. Module B : S := F21 X. End F22.
Module F23 (X : ET). Module A : S := F22 X. Module B : S := F22 X. End F23.
Module F24 (X : ET). Module A : S := F23 X. Module B : S := F23 X. End F24.
Module F25 (X : ET). Module A : S := F24 X. Module B : S := F24 X. End F25.
Module F26 (X : ET). Module A : S := F25 X. Module B : S := F25 X. End F26.
Module F27 (X : ET). Module A : S := F26 X. Module B : S := F26 X. End F27.
Module F28 (X : ET). Module A : S := F27 X. Module B : S := F27 X. End F28.
Theorem thm : True. Admitted.
