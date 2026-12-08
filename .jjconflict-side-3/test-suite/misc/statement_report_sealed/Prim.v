(* Objects for misc/statement_report_sealed.sh: an application whose type
   holds a primitive. FPrim is unsealed, so LP's type is FPrim's body, which
   gives padd as the implementation does: the type hides nothing, LP is not
   walked whole, and neither padd, int nor unused is named. A closure that
   took the type's primitive as no body would seal LP and name them. rocqchk's
   own check of LP stops on the type's primitive (kernel/subtyping.ml refuses
   a primitive in a signature), so the script admits this library and never
   checks it. *)

From Corelib Require Import PrimInt63.

Module Type EP0.
End EP0.

Module EP1 : EP0.
End EP1.

Module FPrim (X : EP0).
  Primitive padd := #int63_add.
  Axiom unused : False.
  Definition w : nat := 0.
End FPrim.

Module LP := FPrim EP1.

Definition s := LP.w.
