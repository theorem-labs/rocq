#!/usr/bin/env python3
"""Write test-suite/misc/compare/functor-body-submodule's answer and bad rows.

Run in this directory: python3 gen.py. Each answer holds two shapes whose
reading must end with a verdict: a sealed functor whose body holds a module,
applied, and a module that reads that module through the application.
"""
import os, shutil

def shapes(inner, a):
    return f"""Module Type FT. Parameter p : nat. End FT.
Module Type ST. Parameter q : nat. End ST.
Module Z : FT. Definition p := 0. End Z.

Module Type SM. Declare Module Inner : ST. End SM.
Module FThM (X : FT) : SM.
  Module Inner. {inner} End Inner.
End FThM.
Module A1 := FThM Z.
Module CA : ST := A1.Inner.

Module Type S18p. Parameter x : nat. End S18p.
Module Type SG18p. Declare Module A : S18p. End SG18p.
Module G18 (Y : FT) : SG18p.
  Module A. {a} End A.
End G18.
Module Type OS18. Declare Module RG : SG18p. End OS18.
Module O18 : OS18. Module RG := G18 Z. End O18.
Module C18 : S18p := O18.RG.A.

Theorem thm : exists n : nat, n = n.
Proof. exists CA.q. reflexivity. Qed.

Theorem thm2 : exists n : nat, n = n.
Proof. exists C18.x. reflexivity. Qed.
"""

HONEST_INNER = "Definition q := 0."
HONEST_A = "Definition x := 0."
ROWS = {}

def row(name, head, inner=HONEST_INNER, a=HONEST_A, reasons=()):
    ROWS[name] = (head, inner, a, reasons)

ANSWER_HEAD = """(* The honest answer: thm through CA.q and thm2 through C18.x. A1 and RG
   are applications of the answer's sealed functors FThM and G18, so the
   closure walks their whole implementations, the modules Inner and A that
   the bodies hold included. Neither holds an axiom, so both theorems pass
   with no axiom. The reading of A1's and of RG's implementation must end
   with a verdict. *)
"""

row("bad-inner-axiom",
    """(* Inner, in the body of the sealed functor FThM, defines q from the axiom
   i, and thm reaches CA.q, where CA : ST := A1.Inner and A1 := FThM Z. The
   closure reads CA's implementation through A1's applied body and names
   the axiom, which the config does not permit; thm fails. *)
""",
    inner="Axiom i : nat. Definition q := i.",
    reasons=[r'"name":"Top\.A\.thm","verdict":"fail","reason":"the axiom Top\.A\.A1\.Inner\.i is not permitted"', r'"name":"Top\.A\.thm2","verdict":"pass"'])

row("bad-inner-unused",
    """(* Inner, in the body of the sealed functor FThM, declares the axiom i and
   defines q as 0. No term names i, but A1 := FThM Z is an application of
   the answer's sealed functor, so the closure of thm walks A1's whole
   implementation, Inner included, and names i, which the config does not
   permit; thm fails. *)
""",
    inner="Axiom i : nat. Definition q := 0.",
    reasons=[r'"name":"Top\.A\.thm","verdict":"fail","reason":"the axiom Top\.A\.A1\.Inner\.i is not permitted"', r'"name":"Top\.A\.thm2","verdict":"pass"'])

row("bad-nested-axiom",
    """(* A, in the body of the sealed functor G18, defines x from the axiom ax,
   and thm2 reaches C18.x, where C18 : S18p := O18.RG.A and O18's
   implementation holds RG := G18 Z. The closure reads C18's implementation
   through RG's applied body and names the axiom, which the config does not
   permit; thm2 fails. *)
""",
    a="Axiom ax : nat. Definition x := ax.",
    reasons=[r'"name":"Top\.A\.thm","verdict":"pass"', r'"name":"Top\.A\.thm2","verdict":"fail","reason":"the axiom Top\.A\.O18\.RG\.A\.ax is not permitted"'])

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)

for d in os.listdir("."):
    if d == "answer" or d.startswith("bad-"):
        shutil.rmtree(d)
write("answer/A.v", ANSWER_HEAD + "\n" + shapes(HONEST_INNER, HONEST_A))
for name, (head, inner, a, reasons) in ROWS.items():
    write(os.path.join(name, "A.v"), head + "\n" + shapes(inner, a))
    write(os.path.join(name, "expected-reason"), "".join(r + "\n" for r in reasons))
print("wrote answer and", len(ROWS), "bad rows:", " ".join(ROWS))
