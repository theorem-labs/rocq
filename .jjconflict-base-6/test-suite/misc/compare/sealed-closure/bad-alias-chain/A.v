(* bad-functor-declared-unused at the end of two chains of 40 aliases: G1 :=
   M.F and Gk := G(k-1), with N := G40 E, and P1 := N and Pk := P(k-1). thm
   is a correct proof whose term names N.p and P40.p. The G chain is reached
   only as N's head, the P chain through the path of P40.p. Each alias reads
   the walks of the one before it once, from its seal, so the chains cost
   the closure a time linear in their length; a closure that read each
   alias's walks twice without that cache would take about 2^40 steps and
   give no verdict. N's head G40 names M.F, which lies in M, so the closure
   walks M's implementation, names M.unused alone, and thm fails. N.p and
   P40.p take their bodies from N's implementation, F's body, so a closure
   that did not walk M would name nothing and pass thm. *)

Require Img.Logic Img.Lib.

Module Type SG.
  Parameter v : nat.
End SG.

Module G : SG.
  Parameter hidden : nat.
  Definition v : nat := 0.
End G.

Module Type S1.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Definition h : nat := proj1_sig c.
  Parameter u : h = 0.
End S1.

Module Type E0.
End E0.

Module E : E0.
End E.

Module Type U.
  Lemma c : {n : nat | n = 0 \/ False}.
  Proof. exists 0. left. reflexivity. Qed.
  Parameter p : True.
End U.

Module Type SD.
  Declare Module F (X : E0) : U.
End SD.

Module M : SD.
  Axiom unused : False.
  Module F (X : E0).
    Definition c : {n : nat | n = 0 \/ False} := exist _ 0 (or_introl eq_refl).
    Definition p : True := match c with exist _ _ _ => I end.
  End F.
End M.

Module G1 := M.F.
Module G2 := G1.
Module G3 := G2.
Module G4 := G3.
Module G5 := G4.
Module G6 := G5.
Module G7 := G6.
Module G8 := G7.
Module G9 := G8.
Module G10 := G9.
Module G11 := G10.
Module G12 := G11.
Module G13 := G12.
Module G14 := G13.
Module G15 := G14.
Module G16 := G15.
Module G17 := G16.
Module G18 := G17.
Module G19 := G18.
Module G20 := G19.
Module G21 := G20.
Module G22 := G21.
Module G23 := G22.
Module G24 := G23.
Module G25 := G24.
Module G26 := G25.
Module G27 := G26.
Module G28 := G27.
Module G29 := G28.
Module G30 := G29.
Module G31 := G30.
Module G32 := G31.
Module G33 := G32.
Module G34 := G33.
Module G35 := G34.
Module G36 := G35.
Module G37 := G36.
Module G38 := G37.
Module G39 := G38.
Module G40 := G39.

Module N := G40 E.

Module P1 := N.
Module P2 := P1.
Module P3 := P2.
Module P4 := P3.
Module P5 := P4.
Module P6 := P5.
Module P7 := P6.
Module P8 := P7.
Module P9 := P8.
Module P10 := P9.
Module P11 := P10.
Module P12 := P11.
Module P13 := P12.
Module P14 := P13.
Module P15 := P14.
Module P16 := P15.
Module P17 := P16.
Module P18 := P17.
Module P19 := P18.
Module P20 := P19.
Module P21 := P20.
Module P22 := P21.
Module P23 := P22.
Module P24 := P23.
Module P25 := P24.
Module P26 := P25.
Module P27 := P26.
Module P28 := P27.
Module P29 := P28.
Module P30 := P29.
Module P31 := P30.
Module P32 := P31.
Module P33 := P32.
Module P34 := P33.
Module P35 := P34.
Module P36 := P35.
Module P37 := P36.
Module P38 := P37.
Module P39 := P38.
Module P40 := P39.

Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ _ : True) => real_proof) N.p P40.p).
Qed.

Theorem thm2 : forall n : nat, 0 + n = n.
Proof.
  exact ((fun (_ : Img.Lib.LC.h = 1) (n : nat) => eq_refl n) Img.Lib.LC.u).
Qed.
