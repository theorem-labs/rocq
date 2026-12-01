#!/usr/bin/env bash

# rocqchk must not trust a serialized module's delta resolver to establish that
# incompatible declarations have the same canonical name.

set -e

D=misc/rocqchk-delta-alias

rm -f "$D"/good/*.vo "$D"/good/*.vok "$D"/good/*.vos "$D"/good/*.glob \
      "$D"/bad/*.vo "$D"/bad/*.vok "$D"/bad/*.vos "$D"/bad/*.glob \
      "$D"/out.log

for kind in constant inductive; do
  $coqc -noinit -R "$D/good" DeltaAlias "$D/good/Attack.v"
  $coqc -noinit -R "$D/bad" DeltaAlias "$D/bad/Attack.v"
  ocaml "$D/forge.ml" "$D/good/Attack.vo" "$D/bad/Attack.vo" "$kind"

  if "$BIN"rocqchk -R "$D/good" DeltaAlias DeltaAlias.Attack > "$D/out.log" 2>&1; then
    echo "rocqchk accepted a forged $kind delta alias and a closed proof of False"
    cat "$D/out.log"
    exit 1
  fi

  if [ "$kind" = constant ]; then
    # B.x -> A.x, the alias the Include wrote, where B.x's body is false and
    # A.x's is true: the alias check refuses the entry, naming it and the
    # library. A build without the fork's printer raises the anomaly
    # "Uncaught exception Modops.ModuleTypingError(_).", which holds
    # "ModuleTypingError" but not "Module typing error"
    # (rocqchk_forge_common.bash): the old loose check matched that anomaly
    # only through a "ModuleTypingError" alternative, so this requires the
    # whole refusal line, which only the fork's printer writes.
    want='Fatal Error: Error: Module typing error: the entry "DeltaAlias.Attack.B.x" -> "DeltaAlias.Attack.A.x" of library "DeltaAlias.Attack": signature components for field "x" do not match: the body of definitions differs.'
    if ! grep -Fxq -- "$want" "$D/out.log"; then
      echo "unexpected rocqchk failure for a forged $kind alias: no line $want"
      cat "$D/out.log"
      exit 1
    fi
  else
    # The alias B.inhabited -> A.inhabited keeps its label and its target is
    # declared, so rocqchk compares the two blocks only after the check of
    # B.inhabited's block (Mod_checking.check_structure_field: a comparison
    # converts the block's terms, which are typed only then), and that
    # check refuses first: the stored recursive-argument tree of the donor's
    # block names B.inhabited with the canonical part B.inhabited, where
    # the block is checked as B.inhabited with the canonical part
    # A.inhabited (CheckInductive.RecargLabel).
    want='Fatal Error: Error: the recursive-argument tree of "DeltaAlias.Attack.B.inhabited" (canonical part "DeltaAlias.Attack.A.inhabited") in library "DeltaAlias.Attack" names "DeltaAlias.Attack.B.inhabited" with the canonical part "DeltaAlias.Attack.B.inhabited", where the environment gives "DeltaAlias.Attack.A.inhabited".'
    if ! grep -Fxq -- "$want" "$D/out.log"; then
      echo "unexpected rocqchk failure for a forged $kind alias: no line $want"
      cat "$D/out.log"
      exit 1
    fi
  fi
done
