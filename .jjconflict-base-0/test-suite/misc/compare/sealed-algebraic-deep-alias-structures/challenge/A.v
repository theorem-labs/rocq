(* The chain of sealed-algebraic-deep-alias: 40 aliases nested in one
   another, each Bk holding N := B(k-1). The honest answer gives each Bk
   as nested structures of the same depth, the innermost empty, so at
   each level the comparator pairs an alias N with a structure and
   compares the fields that it computes from the alias one at a time.
   The answer gives the admitted p a transparent body, so the comparator
   collects the names that rule (2) of eq_const_body reads
   (checker/check_compare.ml) along the same pairs. The case guards that
   this reads no alias twice: each level is one pair whose fields are
   computed once. Nothing names p and the answer proves thm, so the
   honest answer passes. *)

Module B0.
End B0.
Module B1.
  Module N := B0.
End B1.
Module B2.
  Module N := B1.
End B2.
Module B3.
  Module N := B2.
End B3.
Module B4.
  Module N := B3.
End B4.
Module B5.
  Module N := B4.
End B5.
Module B6.
  Module N := B5.
End B6.
Module B7.
  Module N := B6.
End B7.
Module B8.
  Module N := B7.
End B8.
Module B9.
  Module N := B8.
End B9.
Module B10.
  Module N := B9.
End B10.
Module B11.
  Module N := B10.
End B11.
Module B12.
  Module N := B11.
End B12.
Module B13.
  Module N := B12.
End B13.
Module B14.
  Module N := B13.
End B14.
Module B15.
  Module N := B14.
End B15.
Module B16.
  Module N := B15.
End B16.
Module B17.
  Module N := B16.
End B17.
Module B18.
  Module N := B17.
End B18.
Module B19.
  Module N := B18.
End B19.
Module B20.
  Module N := B19.
End B20.
Module B21.
  Module N := B20.
End B21.
Module B22.
  Module N := B21.
End B22.
Module B23.
  Module N := B22.
End B23.
Module B24.
  Module N := B23.
End B24.
Module B25.
  Module N := B24.
End B25.
Module B26.
  Module N := B25.
End B26.
Module B27.
  Module N := B26.
End B27.
Module B28.
  Module N := B27.
End B28.
Module B29.
  Module N := B28.
End B29.
Module B30.
  Module N := B29.
End B30.
Module B31.
  Module N := B30.
End B31.
Module B32.
  Module N := B31.
End B32.
Module B33.
  Module N := B32.
End B33.
Module B34.
  Module N := B33.
End B34.
Module B35.
  Module N := B34.
End B35.
Module B36.
  Module N := B35.
End B36.
Module B37.
  Module N := B36.
End B37.
Module B38.
  Module N := B37.
End B38.
Module B39.
  Module N := B38.
End B39.
Module B40.
  Module N := B39.
End B40.

Theorem p : True.
Admitted.

Theorem thm : True.
Admitted.
