#!/usr/bin/env bash

# rocqchk -statement-report walks every declaration of the implementation of
# each sealed module that the closure reaches in a library outside the
# checker's own roots (here bound with -Q). StmtSealed.Sealed.goal_proof
# proves 0 = 1 from M.c and M.u, and only the kernel's check of M's signature
# reaches M's axiom ax: the report names it whether the library is checked,
# loaded with -norec, or admitted. A lemma of a reached sealed implementation
# that no term uses, and whose opaque body cannot be read, is an axiom, with
# the warning. A rewrite rule of a reached sealed implementation reaches what
# its right-hand side names. An application in an admitted library whose type
# holds a primitive that its implementation gives too hides nothing, and the
# report names no axiom for it. A symbol that only a seal's type names, whose
# rewrite rule fired in the check of that seal, is named as an axiom.
set -eu

D=misc/statement_report_sealed
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$D/Sealed.v" "$D/Rules.v" "$D/Prim.v" "$D/Sym.v" "$d/"

$coqc -Q "$d" StmtSealed "$d/Sealed.v"
$coqc -allow-rewrite-rules -Q "$d" StmtSealed "$d/Rules.v"
$coqc -Q "$d" StmtSealed "$d/Prim.v"
$coqc -allow-rewrite-rules -Q "$d" StmtSealed "$d/Sym.v"

# report <out> <requests> <rocqchk arguments>: a whole report, printed.
report () {
  local out=$1 requests=$2; shift 2
  "$BIN"rocqchk -silent -statement-report "$requests" -Q "$d" StmtSealed "$@" > "$out" 2>&1 \
    || { cat "$out"; echo "rocqchk exited non-zero: $*"; exit 1; }
  sed -n '/^STATEMENT REPORT$/,/^END STATEMENT REPORT$/p' "$out"
  grep -q '^END STATEMENT REPORT$' "$out" || { cat "$out"; echo "no whole report: $*"; exit 1; }
}

# expect <out> <line>: the report holds the line.
expect () {
  grep -qxF -- "$2" "$1" || { cat "$1"; echo "missing: $2"; exit 1; }
}

# One checked run for the three requests. W.secret is read, so it is no
# axiom; the rewrite rule of R reaches A.far.
printf '%s\n' 'goal StmtSealed.Sealed.goal_proof -' 'unread StmtSealed.Sealed.unread_model -' \
  'rule StmtSealed.Rules.rule_model -' > "$d/requests"
report "$d/checked" "$d/requests" StmtSealed.Sealed StmtSealed.Rules
expect "$d/checked" 'axiom goal StmtSealed.Sealed.M.ax'
expect "$d/checked" 'statement unread StmtSealed.Sealed.unread_model - not-requested 0 0'
if grep -q 'could not be read' "$d/checked"; then cat "$d/checked"; echo "a readable body was warned"; exit 1; fi
expect "$d/checked" 'axiom rule StmtSealed.Rules.R.s'
expect "$d/checked" 'axiom rule StmtSealed.Rules.A.far'

printf 'goal StmtSealed.Sealed.goal_proof -\n' > "$d/goal"
report "$d/norec" "$d/goal" -norec StmtSealed.Sealed
expect "$d/norec" 'axiom goal StmtSealed.Sealed.M.ax'
report "$d/admitted" "$d/goal" -admit StmtSealed.Sealed -norec StmtSealed.Rules
expect "$d/admitted" 'axiom goal StmtSealed.Sealed.M.ax'

# The read of W.secret fails (the test seam of check_closure.ml's
# test_unreadable_opaque), and it is an axiom.
printf 'unread StmtSealed.Sealed.unread_model -\n' > "$d/unread"
COQ_TEST_SUITE_STATEMENT_REPORT_UNREADABLE=StmtSealed.Sealed.W.secret \
  report "$d/unreadable" "$d/unread" StmtSealed.Sealed
expect "$d/unreadable" 'axiom unread StmtSealed.Sealed.W.secret'
grep -q 'Statement report: the opaque body of StmtSealed.Sealed.W.secret could not be read' "$d/unreadable" \
  || { cat "$d/unreadable"; echo "no warning for StmtSealed.Sealed.W.secret"; exit 1; }

# Prim.v's application whose type holds a primitive: admitted, since
# rocqchk's own check of it stops on that primitive; no axiom is named.
printf 'prim StmtSealed.Prim.s -\n' > "$d/prim"
report "$d/prim-admitted" "$d/prim" -admit StmtSealed.Prim
expect "$d/prim-admitted" 'statement prim StmtSealed.Prim.s - not-requested 0 0'

# Sym.v's symbol f, which only SR's declaration of u names: it is named.
printf 'sym StmtSealed.Sym.s -\n' > "$d/sym"
report "$d/sym-checked" "$d/sym" StmtSealed.Sym
expect "$d/sym-checked" 'axiom sym StmtSealed.Sym.f'
