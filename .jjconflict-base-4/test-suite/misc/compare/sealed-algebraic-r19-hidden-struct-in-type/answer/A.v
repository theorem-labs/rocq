(* The honest answer: M as a structure that includes F EC, and EC.c
   proved with Defined; it passes. *)

Module Type CT. Parameter c : True. End CT.
Module EC. Lemma c : True. Proof. exact I. Defined. End EC.
Module Type S. End S.
Module G (Y : CT).
  Module H : S.
    Definition hidden : Prop := Y.c = I.
  End H.
End G.
Module F (X : CT).
  Module Type T.
    Module H : S.
      Definition hidden : Prop := X.c = I.
    End H.
  End T.
  Module N : T := G X.
End F.
Module Type Empty. End Empty.
Module M : Empty. Include F EC. End M.
