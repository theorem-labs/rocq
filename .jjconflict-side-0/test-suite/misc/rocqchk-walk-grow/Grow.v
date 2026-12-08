(* The honest library that misc/statement_report_forged.sh compiles, and
   that forge.ml turns, one shape to a copy, into a library coqc refuses to
   write. Each comment names the shape and what forge.ml makes of the
   modules under it. *)
Inductive unit : Set := tt.

Module Type S. End S.
Module A. End A.

(* grow-pair: Gg's Grow := Fg A. RGrow : TG := Fg A is sealed by TG, so its
   implementation is walked whole: RGrow.Grow is Gg A, whose Grow is Fg A,
   whose Grow is Gg A, and so on, one module deeper at each step, while each
   reading nests only one or two others. The walk cannot end within its
   bound, so RGrow.d, whose body names no axiom, is an axiom. *)
Module Gg (X : S). Module Grow := A. End Gg.
Module Fg (X : S). Module Grow := Gg X. Definition d : unit := tt. End Fg.
Module Type TG. Definition d : unit := tt. End TG.
Module RGrow : TG := Fg A.

(* missing-chain: each Pk's G names the module Missing, which does not
   exist, and each Pk with k > 0 := P(k-1).F, where F := G. The reading of
   Pk reads P(k-1), which finds nothing, then takes P(k-1).F from the
   environment, which leads to P(k-1).G and reads P(k-1) again: a reader
   that does not keep a reading that found nothing reads P0 2^30 times. *)
Module P0. Module G := A. Module F := G. Axiom x : unit. End P0.
Module P1. Module G := A. Module F := G. Axiom x : unit. End P1.
Module P2. Module G := A. Module F := G. Axiom x : unit. End P2.
Module P3. Module G := A. Module F := G. Axiom x : unit. End P3.
Module P4. Module G := A. Module F := G. Axiom x : unit. End P4.
Module P5. Module G := A. Module F := G. Axiom x : unit. End P5.
Module P6. Module G := A. Module F := G. Axiom x : unit. End P6.
Module P7. Module G := A. Module F := G. Axiom x : unit. End P7.
Module P8. Module G := A. Module F := G. Axiom x : unit. End P8.
Module P9. Module G := A. Module F := G. Axiom x : unit. End P9.
Module P10. Module G := A. Module F := G. Axiom x : unit. End P10.
Module P11. Module G := A. Module F := G. Axiom x : unit. End P11.
Module P12. Module G := A. Module F := G. Axiom x : unit. End P12.
Module P13. Module G := A. Module F := G. Axiom x : unit. End P13.
Module P14. Module G := A. Module F := G. Axiom x : unit. End P14.
Module P15. Module G := A. Module F := G. Axiom x : unit. End P15.
Module P16. Module G := A. Module F := G. Axiom x : unit. End P16.
Module P17. Module G := A. Module F := G. Axiom x : unit. End P17.
Module P18. Module G := A. Module F := G. Axiom x : unit. End P18.
Module P19. Module G := A. Module F := G. Axiom x : unit. End P19.
Module P20. Module G := A. Module F := G. Axiom x : unit. End P20.
Module P21. Module G := A. Module F := G. Axiom x : unit. End P21.
Module P22. Module G := A. Module F := G. Axiom x : unit. End P22.
Module P23. Module G := A. Module F := G. Axiom x : unit. End P23.
Module P24. Module G := A. Module F := G. Axiom x : unit. End P24.
Module P25. Module G := A. Module F := G. Axiom x : unit. End P25.
Module P26. Module G := A. Module F := G. Axiom x : unit. End P26.
Module P27. Module G := A. Module F := G. Axiom x : unit. End P27.
Module P28. Module G := A. Module F := G. Axiom x : unit. End P28.
Module P29. Module G := A. Module F := G. Axiom x : unit. End P29.
Module P30. Module G := A. Module F := G. Axiom x : unit. End P30.
