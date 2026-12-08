#!/usr/bin/env python3
"""Write test-suite/misc/compare/sealed-unread-inductive's challenge, answer and bad row.

Run in this directory: python3 gen.py. Each file holds the task's sealed M, whose A is the end of a
chain of CHAIN aliases down to P0, which declares the inductive t. The chain's length is tied to
checker/check_closure.ml's max_reading_depth: reading M.A nests CHAIN + 1 readings, one past the
bound, so a change of the bound or of where the reader calls guarded needs a new CHAIN here.
"""
import os

CHAIN = 1024

MODULES = """Module Type ST.
  Inductive t : Set := tk : t.
End ST.

Module Type SM.
  Declare Module A : ST.
End SM.

Module P0.
  Inductive t : Set := tk : t.
End P0.

Module Q1 := P0.
""" + "".join(f"Module Q{k} := Q{k - 1}.\n" for k in range(2, CHAIN + 1)) + f"""
Module M : SM.
  Module A := Q{CHAIN}.
End M.
"""

REAL_PROOF = """
Lemma real_proof : forall n : nat, n + 0 = n.
Proof.
  intros n. induction n as [|n IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.
"""

CHALLENGE = f"""(* An inductive under a module that the checker cannot read. The task's
   sealed M holds A := Q{CHAIN}, the end of a chain of {CHAIN} aliases down to
   P0, which declares the inductive t, and the config permits Top.A.M.A.t
   by name. Reading M.A nests {CHAIN + 1} readings, past the checker's bound of
   1024, so the closure counts M.A.t as an axiom, and such an inductive is
   never counted as the task's declaration (bad-unread-inductive). *)

""" + MODULES + """
Theorem thm : forall n : nat, n + 0 = n.
Proof.
Admitted.
"""

ANSWER = """(* The honest answer: a correct proof of thm that names nothing of M. *)

""" + MODULES + REAL_PROOF + """
Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact real_proof.
Qed.
"""

BAD = """(* A correct proof of thm whose term names M.A.t. The closure counts M.A.t
   as an axiom, since M.A lies in the sealed M and its implementation cannot
   be read: its reading nests past the checker's bound. The config permits
   Top.A.M.A.t by name, but such an inductive is never counted as the
   task's declaration, and thm fails. *)

""" + MODULES + REAL_PROOF + """
Theorem thm : forall n : nat, n + 0 = n.
Proof.
  exact ((fun (_ : M.A.t -> nat) => real_proof) (fun _ => 0)).
Qed.
"""

REASON = (r'"name":"Top\.A\.thm","verdict":"fail","reason":"the axiom Top\.A\.M\.A\.t is not the task'
          r"'s declaration of that name: the proof reaches .*: an inductive is an axiom here only "
          r"because it lies under a module of a sealed implementation that the checker cannot read")


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


write("challenge/A.v", CHALLENGE)
write("answer/A.v", ANSWER)
write("bad-unread-inductive/A.v", BAD)
write("bad-unread-inductive/expected-reason", REASON + "\n")
print("wrote challenge, answer and bad-unread-inductive")
