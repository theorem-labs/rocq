(* misc/rocqchk_name_parts.sh, rows A6-block-*: stored terms of an
   inductive block (mind_nf_lc, mind_user_lc, mind_arity_ctxt,
   mind_user_arity, mind_params_ctxt, PrimRecord tys) and the end-to-end
   exploit A6-block-boom. g is True and A.g is False; ref_Ag mentions A.g
   and False so the forger can take their kernel names from this library. *)
Definition g (_ : nat) : Prop := True.
Module A.
  Definition g (_ : nat) : Prop := False.
End A.
Definition ref_Ag : Prop := A.g 0 /\ False.
Inductive T : Set := K : g 0 -> T.
Inductive TN : Set := KN : g 0 -> TN.
Inductive TP (x : g 0) : Set := KP : TP x.
Inductive TI : g 0 -> Set := KI : forall y, TI y.
Set Primitive Projections.
Record Rec : Set := mkRec { rf : g 0 }.
Unset Primitive Projections.
Definition boom : True := match K I return True with K h => h end.
