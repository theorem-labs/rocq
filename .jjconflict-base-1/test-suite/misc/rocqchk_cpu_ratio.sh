#!/usr/bin/env bash
# The rules that misc/rocqchk_discharged_global_key.sh applies to each of its
# checks, on fixed numbers and on logs that rocqchk printed. This test runs
# no rocqchk. It calls
# - ratio_verdict, fast_backstop, trace_counts and decision_verdict of
#   misc/rocqchk_cpu_limit.bash;
# - decisions and checks of misc/rocqchk_discharged_decisions.bash, whose
#   arrays decision_rows, files, vm_again and vm_only it also reads: checks
#   prints, from the last three, the checks that
#   misc/rocqchk_discharged_global_key.sh runs, and row 24 compares them
#   with decision_rows.
#
# Each row below has a number. For each thing a row expects that does not
# hold, the test prints
#   FAILURE: row <n>: <what was expected and what came>
# and it exits with 1 if it printed any such line, with 0 otherwise.
#
# The shell does not stop at a command that fails (no set -e): each row
# reads the exit status of what it calls.
set -u

. misc/rocqchk_cpu_limit.bash
. misc/rocqchk_discharged_decisions.bash

d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

key_test=misc/rocqchk_discharged_global_key.sh
# A is the number of seconds that ratio_verdict and fast_backstop add to the
# limit. They read it from this shell. It is 1 except where a row sets it.
A=1
nl=$'\n'
status=0

# fail <row> <text>: prints the failure of the row; the test then fails.
fail() {
  echo "FAILURE: row $1: $2"
  status=1
}

# call <command> <argument>...: runs the command in a subshell, which has
# this shell's A, and sets st to its exit status, out to what it printed on
# stdout and err to what it printed on stderr. For the text of a failure,
# it sets what to the command and came to these three.
call() {
  local a
  what=$1
  for a in "${@:2}"; do what+=" ${a:-''}"; done
  if [ -z "${A+set}" ]; then
    what+=' with A unset'
  elif [ "$A" != 1 ]; then
    what+=" with A='$A'"
  fi
  if out=$("$@" 2> "$d/err"); then st=0; else st=$?; fi
  err=$(< "$d/err")
  came="status $st, stdout '${out//$nl/\\n}', stderr '${err//$nl/\\n}'"
}

# one_line <text> <phrase>: <text> is one line, and it starts with <phrase>.
one_line() {
  [[ -n $1 && $1 != *$nl* && $1 == "$2"* ]]
}

# prints <row> <status> <line> <command> <argument>...: the command returns
# <status> and prints on stdout the line <line> and nothing else.
prints() {
  local row=$1 want=$2 line=$3
  shift 3
  call "$@"
  if [ "$st" != "$want" ] || [ "$out" != "$line" ]; then
    fail "$row" "$what: expected status $want and the line '$line'; got $came"
  fi
}

# starts <row> <status> <phrase> <command> <argument>...: the command returns
# <status> and prints on stdout one line, which starts with <phrase>.
starts() {
  local row=$1 want=$2 phrase=$3
  shift 3
  call "$@"
  if [ "$st" != "$want" ] || ! one_line "$out" "$phrase"; then
    fail "$row" "$what: expected status $want and one line that starts '$phrase'; got $came"
  fi
}

# refuses <row> <phrase> <command> <argument>...: the command returns 1,
# prints nothing on stdout, and prints on stderr one line, which starts with
# <phrase>.
refuses() {
  local row=$1 phrase=$2
  shift 2
  call "$@"
  if [ "$st" != 1 ] || [ -n "$out" ] || ! one_line "$err" "$phrase"; then
    fail "$row" "$what: expected status 1, nothing on stdout and one line on stderr${phrase:+ that starts '$phrase'}; got $came"
  fi
}

# counts <row> <status> <rewritten> <stockran> [<log>]: trace_counts [<log>]
# returns <status> and sets its caller's rewritten and stockran to these
# two; when <status> is 1, it also prints one line on stderr. This shell
# calls trace_counts itself, not a subshell, because it sets variables.
counts() {
  local row=$1 want=$2 rw=$3 sr=$4 rewritten=untouched stockran=untouched
  shift 4
  what="trace_counts${*:+ $*}"
  if trace_counts "$@" 2> "$d/err"; then st=0; else st=$?; fi
  err=$(< "$d/err")
  if [ "$st" != "$want" ] || [ "${rewritten-unset}" != "$rw" ] \
     || [ "${stockran-unset}" != "$sr" ] \
     || { [ "$want" = 1 ] && ! one_line "$err" ''; }; then
    fail "$row" "$what: expected status $want, rewritten '$rw' and stockran '$sr'$([ "$want" != 1 ] || echo ', and one line on stderr'); got status $st, rewritten '${rewritten-unset}', stockran '${stockran-unset}', stderr '${err//$nl/\\n}'"
  fi
}

# among <word> <element>...: <word> is one of the elements.
among() {
  local word=$1 e
  shift
  for e in "$@"; do [ "$e" != "$word" ] || return 0; done
  return 1
}

# Rows 1 to 9: ratio_verdict <fast> <stock> <R> passes if and only if
# fast <= R x stock + A, computed in whole hundredths of a second. Its line
# gives the ratio (rounded half up), both times and the limit.

# Under the limit by 0.01 s, at it, and over it by 0.01 s.
prints 1 0 "ratio 12.50 to the stock run's 2.00 s: 24.99 s against the limit 12 x 2.00 + 1 = 25.00 s" \
  ratio_verdict 24.99 2.00 12
starts 2 0 'ratio ' ratio_verdict 25.00 2.00 12
# At the limit: in floating point 12 x 0.29 + 1 is 4.4799999999999995, and
# 4.48 s would be over it.
starts 3 0 'ratio ' ratio_verdict 4.48 0.29 12
prints 4 1 "over the ratio limit: ratio 12.51 to the stock run's 2.00 s: 25.01 s against the limit 12 x 2.00 + 1 = 25.00 s" \
  ratio_verdict 25.01 2.00 12
starts 5 0 'ratio ' ratio_verdict 49.00 2.00 24
starts 5 1 'over the ratio limit: ' ratio_verdict 49.01 2.00 24
# A stock time of 0: the limit is A, and there is no ratio.
prints 6 0 "ratio n/a to the stock run's 0.00 s: 1.00 s against the limit 12 x 0.00 + 1 = 1.00 s" \
  ratio_verdict 1.00 0.00 12
prints 6 1 "over the ratio limit: ratio n/a to the stock run's 0.00 s: 1.01 s against the limit 12 x 0.00 + 1 = 1.00 s" \
  ratio_verdict 1.01 0.00 12
# The limit adds A as the caller set it, here 2 s.
A=2
prints 6 0 "ratio 2.00 to the stock run's 1.00 s: 2.00 s against the limit 12 x 1.00 + 2 = 14.00 s" \
  ratio_verdict 2.00 1.00 12
starts 6 1 'over the ratio limit: ' ratio_verdict 14.01 1.00 12
prints 6 0 70 fast_backstop 1.00 12
A=1
# A time that is not the figure timed_under writes, or no time: never a
# pass. (ratio_verdict 2.00 2.00 12 passes.)
for t in '' abc -1.00; do
  starts 7 1 'no CPU time:' ratio_verdict "$t" 2.00 12
  starts 7 1 'no CPU time:' ratio_verdict 2.00 "$t" 12
done
# One time missing: the two arguments are the other time and R.
starts 7 1 'no CPU time:' ratio_verdict 2.00 12
# A time of 8 digits before the point: no time, so that bash arithmetic
# cannot wrap (misc/rocqchk_cpu_limit.bash). Nor is 2^63 hundredths, which
# bash arithmetic would read as a negative time. A time of 7 digits is one.
starts 7 1 'no CPU time:' ratio_verdict 12345678.00 2.00 12
starts 7 1 'no CPU time:' ratio_verdict 2.00 12345678.00 12
starts 7 1 'no CPU time:' ratio_verdict 92233720368547758.08 1.00 12
prints 7 0 "ratio 1.00 to the stock run's 9999999.99 s: 9999999.99 s against the limit 1 x 9999999.99 + 1 = 10000000.99 s" \
  ratio_verdict 9999999.99 9999999.99 1
# Two times, and an R or an A that gives no limit: never a pass.
# (ratio_verdict 2.00 1.00 12 passes with A=1.)
for r in '' abc 0; do
  starts 8 1 'no limit:' ratio_verdict 2.00 1.00 "$r"
done
starts 8 1 'no limit:' ratio_verdict 2.00 1.00
unset A
starts 8 1 'no limit:' ratio_verdict 2.00 1.00 12
A=
starts 8 1 'no limit:' ratio_verdict 2.00 1.00 12
A=1
# An R of 5 significant digits, or an A of 7 digits: no limit. An R of 4
# significant digits is one, and so is an A of 6 digits.
starts 8 1 'no limit:' ratio_verdict 2.00 1.00 10000
A=1000000
starts 8 1 'no limit:' ratio_verdict 2.00 1.00 12
A=1
prints 8 0 "ratio 2.00 to the stock run's 1.00 s: 2.00 s against the limit 9999 x 1.00 + 1 = 10000.00 s" \
  ratio_verdict 2.00 1.00 9999
A=999999
prints 8 0 "ratio 2.00 to the stock run's 1.00 s: 2.00 s against the limit 12 x 1.00 + 999999 = 1000011.00 s" \
  ratio_verdict 2.00 1.00 12
A=1
starts 9 1 'no CPU time:' ratio_verdict

# Rows 10 to 14: fast_backstop <stock> <R> prints the fast run's CPU limit,
# max(60, ceil(5 x (R x stock + A))) s.

prints 10 0 60 fast_backstop 0.00 12
prints 10 0 60 fast_backstop 0.91 12
prints 10 0 61 fast_backstop 0.92 12
prints 10 0 125 fast_backstop 2.00 12
prints 11 0 86 fast_backstop 1.34 12
prints 11 0 87 fast_backstop 1.36 12
# 5 x (12 x 1.35 + 1) is 86: in floating point it is 86.000000000000014,
# whose ceiling is 87.
prints 12 0 86 fast_backstop 1.35 12
prints 13 0 245 fast_backstop 2.00 24
# No limit from a stock time, an R or an A that is none; with one argument,
# that argument is R (the stock time is missing) or the stock time (R is).
refuses 14 '' fast_backstop '' 12
refuses 14 '' fast_backstop abc 12
refuses 14 '' fast_backstop 12
refuses 14 '' fast_backstop 2.00 ''
refuses 14 '' fast_backstop 2.00 abc
refuses 14 '' fast_backstop 2.00 0
refuses 14 '' fast_backstop 2.00
unset A
refuses 14 '' fast_backstop 2.00 12
A=1
# A stock time of 8 digits before the point, and one of 2^64 + 2
# hundredths, which bash arithmetic would read as 2.
refuses 14 'no CPU time:' fast_backstop 12345678.00 12
refuses 14 'no CPU time:' fast_backstop 184467440737095516.18 12
# An R of 5 significant digits, or an A of 7 digits, as in row 8.
refuses 14 'no limit:' fast_backstop 2.00 10000
A=1000000
refuses 14 'no limit:' fast_backstop 2.00 12
A=1

# Rows 15 to 20: trace_counts <log> counts the trace lines of the two forms
# that rocqchk prints, with ROCQCHK_DISCHARGED_TRACE=1, one for each opaque
# body that rocqchk checks (checker/checkDischarged.ml: trace_on and check;
# checker/mod_checking.ml: check_constant_declaration sends every opaque
# body to CheckDischarged.check).
#
# The fixtures F1 and F2 are lines of the logs that rocqchk printed for
# T.Hyps, a file of misc/rocqchk_discharged_global_key.sh, captured with
# the suite's ROCQCHK_COOK_CROSS_CHECK=1. The stock run is
#   env ROCQ_VM_BINNUM_STATS=1 ROCQCHK_DISCHARGED_TRACE=1 OCAMLRUNPARAM= \
#     rocqchk -silent -j 1 -R <dir> T -norec T.Hyps
# under timed_under, which writes stdout and stderr to one log; the fast run
# is the same without ROCQ_VM_BINNUM_STATS=1.
# - F1: the whole fast-run log.
# - F2: the two trace lines of the stock run and one line of each form
#   (routine, near-miss) that ROCQ_VM_BINNUM_STATS=1 prints at exit.
# - F3: F1 and one line of the leaf-gate form, which no check of that test
#   prints: the form is the one that check prints in
#   checker/checkDischarged.ml.
# - F4: a refusal, with no trace line: the error of rocqchk -j 1 on an
#   ill-typed proof, as misc/rocqchk_parallel.out holds it.
# - F5: lines that resemble the two trace forms but lack the anchored
#   prefix or the trailing space that trace_counts matches.
cat > "$d/F1.log" <<'EOF'
rocqchk: the rewritten check accepted T.Hyps.L1
rocqchk: the rewritten check accepted T.Hyps.L2
EOF
cat > "$d/F2.log" <<'EOF'
rocqchk: the stock check ran for T.Hyps.L1
rocqchk: the stock check ran for T.Hyps.L2
binnum[164149] routine Pos.compare_cont: calls=0 hits=0 refusals=0 words=0 entry-calls=0 entry-refusals=0 entry-words=0 site-calls=0 site-refusals=0 site-words=0 args-chain=0 args-packed=0 args-tail=0 packed-results=0
binnum[164149] near-miss T.Hyps.heavy: Z.of_nat: another inductive type in the place of nat
EOF
{
  cat "$d/F1.log"
  echo 'rocqchk: the stock check ran for T.Hyps.L3 (the leaf gate)'
} > "$d/F3.log"
echo 'Fatal Error: Type error: ActualType' > "$d/F4.log"
cat > "$d/F5.log" <<'EOF'
x rocqchk: the stock check ran for T.X
x rocqchk: the rewritten check accepted T.X
rocqchk: the rewritten check accepted
rocqchk: the stock check ran for
Anomaly: the rewritten body differs
the stock check ran for T.Y
EOF
: > "$d/empty.log"

counts 15 0 2 0 "$d/F1.log"
counts 16 0 0 2 "$d/F2.log"
counts 17 0 2 1 "$d/F3.log"
counts 18 0 0 0 "$d/F4.log"
counts 18 0 0 0 "$d/F5.log"
counts 19 0 0 0 "$d/empty.log"
# No log: both counts are the empty string, which is no number.
counts 20 1 '' '' "$d/none.log"
counts 20 1 '' ''

# Rows 21 to 24: decisions <file> [vm] prints "<rewritten> <stock> <R_f>" of
# one check of misc/rocqchk_discharged_global_key.sh, from the element
# "<file> <-|vm> <rewritten> <stock> <R_f>" of decision_rows: vm is the
# check with -bytecode-compiler yes, - the check without option.
# <rewritten> and <stock> are whole numbers with at most 9 digits, the
# counts that decision_verdict takes, and <R_f> one from 1 to 9999, the R
# that ratio_limit takes (misc/rocqchk_cpu_limit.bash); decisions refuses a
# row that is not of that form.

# decision_rows, or no row where the file that sets it was not read.
[ -n "${decision_rows[*]+set}" ] || decision_rows=()
if [ ${#decision_rows[@]} -eq 0 ]; then
  fail 21 "expected decision_rows to hold one element for each check of $key_test; it is unset or empty"
fi
row_form='^([A-Za-z0-9_]+) (-|vm) ([0-9]{1,9} [0-9]{1,9} [1-9][0-9]{0,3})$'
for row in "${decision_rows[@]}"; do
  if ! [[ $row =~ $row_form ]]; then
    fail 21 "expected each element of decision_rows in the form '<file> <-|vm> <rewritten> <stock> <R_f>', with counts of at most 9 digits and an R_f from 1 to 9999; got '$row'"
    continue
  fi
  f=${BASH_REMATCH[1]} its=${BASH_REMATCH[3]}
  if [ "${BASH_REMATCH[2]}" = vm ]; then
    prints 21 0 "$its" decisions "$f" vm
  else
    prints 21 0 "$its" decisions "$f"
  fi
done
# The two checks of one file have a row each.
prints 21 0 '1 0 12' decisions VMDeadBranch
prints 21 0 '0 1 12' decisions VMDeadBranch vm
prints 21 0 '2 0 14' decisions Hyps
prints 21 0 '0 3300 24' decisions ShapeHeads
# No such check.
refuses 22 'no decision row for Nope' decisions Nope
refuses 22 'no decision row for Hyps vm' decisions Hyps vm
# No file, or a second argument that is not vm: the - of an element is no
# argument of decisions.
refuses 23 'no decision row for' decisions
refuses 23 'no decision row for' decisions ''
refuses 23 'no decision row for' decisions Mask bogus
refuses 23 'no decision row for' decisions LetArg -
refuses 23 'no decision row for' decisions Mask vm extra
# with_row <payload> <file>: decisions <file>, with the element
# "<file> - <payload>" added at the end of decision_rows. refuses and
# prints run it in the subshell of call, so that decision_rows here keeps
# its elements.
with_row() {
  decision_rows+=("$2 - $1")
  decisions "$2"
}
# A row that is not of the form: an R_f of 0 or of 5 digits, a count of 10
# digits, two or four numbers, a count that is no number. Counts of 9
# digits and an R_f of 4 digits are of the form.
n_rows=${#decision_rows[@]}
for p in '1 1 0' '1 1 10000' '1000000000 0 12' '0 1000000000 12' '1 1' '1 1 12 3' 'a 1 12'; do
  refuses 23 'no decision row for Malformed:' with_row "$p" Malformed
done
prints 23 0 '999999999 999999999 9999' with_row '999999999 999999999 9999' Malformed
if [ ${#decision_rows[@]} -ne "$n_rows" ]; then
  fail 23 "expected decision_rows to keep its $n_rows elements after with_row; it has ${#decision_rows[@]}"
fi

# Row 24: each of the arrays files, vm_again and vm_only holds a name, and
# checks prints from them the checks that $key_test runs, in its order, 32
# lines, each once: "<file> -" for each of files that is not in vm_only,
# then "<file> vm" for each of vm_again and of vm_only. decision_rows has
# one element for each of these lines, whose key (its first two fields) is
# the line, and no other: as many elements as checks prints lines.
inventory() {
  local key row i listed=() keys=()
  # The arrays, or none where the file that sets them was not read.
  [ -n "${files[*]+set}" ] || files=()
  [ -n "${vm_again[*]+set}" ] || vm_again=()
  [ -n "${vm_only[*]+set}" ] || vm_only=()
  if [ ${#files[@]} -eq 0 ] || [ ${#vm_again[@]} -eq 0 ] || [ ${#vm_only[@]} -eq 0 ]; then
    fail 24 "expected a name in each of files, vm_again and vm_only; they hold ${#files[@]}, ${#vm_again[@]} and ${#vm_only[@]} names"
  fi
  mapfile -t listed < <(checks)
  if [ ${#listed[@]} -ne 32 ]; then
    fail 24 "expected checks to print the 32 checks of $key_test; it printed ${#listed[@]} lines"
  fi
  if [ ${#listed[@]} -ne ${#decision_rows[@]} ]; then
    fail 24 "expected checks to print as many lines as decision_rows has elements, ${#decision_rows[@]}; it printed ${#listed[@]} lines"
  fi
  for ((i = 0; i < ${#listed[@]}; i++)); do
    if among "${listed[i]}" "${listed[@]:0:i}"; then
      fail 24 "expected checks to print each check once; it printed '${listed[i]}' again"
    fi
  done
  for row in "${decision_rows[@]}"; do keys+=("${row% * * *}"); done
  for key in "${listed[@]}"; do
    among "$key" "${keys[@]}" \
      || fail 24 "expected an element of decision_rows for the check '$key' that checks prints; there is none"
  done
  for ((i = 0; i < ${#keys[@]}; i++)); do
    key=${keys[i]}
    among "$key" "${listed[@]}" \
      || fail 24 "expected each element of decision_rows to be a check that checks prints; '$key' is none"
    if among "$key" "${keys[@]:0:i}"; then
      fail 24 "expected one element of decision_rows for '$key'; there is another"
    fi
  done
}
inventory

# Row 25: the valid runs measured with the largest ratio of the fast run to
# the stock run, ShapeHeads (15.70 s and 3.34 s, R 24) and Hyps on two
# machines (R 14), pass, and their backstops are five times their limits.
starts 25 0 'ratio ' ratio_verdict 15.70 3.34 24
starts 25 0 'ratio ' ratio_verdict 19.52 11.70 14
starts 25 0 'ratio ' ratio_verdict 27.81 10.38 14
prints 25 0 406 fast_backstop 3.34 24
prints 25 0 824 fast_backstop 11.70 14
prints 25 0 732 fast_backstop 10.38 14

# Rows 26 to 33: decision_verdict <mode> <rewritten> <stockran>
# <row rewritten> <row stock> compares the counts of a run's log with the
# check's row. A fast run must have the row's two counts; a stock run no
# rewritten line, and as many stock lines as the row's two counts added.

prints 26 0 'rewritten 2, stock 0' decision_verdict fast 2 0 2 0
# One rewritten line under the row, and one over it.
prints 27 1 'decided otherwise: rewritten 1, stock 0; its row: rewritten 2, stock 0' \
  decision_verdict fast 1 0 2 0
starts 27 1 'decided otherwise:' decision_verdict fast 3 0 2 0
# One stock line under the row, at it, and one over it.
starts 28 1 'decided otherwise:' decision_verdict fast 0 799 0 800
prints 28 0 'rewritten 0, stock 800' decision_verdict fast 0 800 0 800
starts 28 1 'decided otherwise:' decision_verdict fast 0 801 0 800
# The row's number of lines, one of them of the other kind.
starts 29 1 'decided otherwise:' decision_verdict fast 1 799 0 800
prints 30 0 'rewritten 0, stock 800' decision_verdict stock 0 800 0 800
prints 30 0 'rewritten 0, stock 2' decision_verdict stock 0 2 1 1
# A rewritten line in the stock run; the row's sum less one, and plus one.
prints 31 1 'the stock run did not take the stock check: rewritten 1, stock 799; expected rewritten 0, stock 800' \
  decision_verdict stock 1 799 0 800
starts 31 1 'the stock run did not take the stock check:' decision_verdict stock 0 799 0 800
starts 31 1 'the stock run did not take the stock check:' decision_verdict stock 0 801 0 800
# A rewritten line in the stock run, with as many stock lines as the row's
# sum: the stock run must still take the stock check for every body.
starts 31 1 'the stock run did not take the stock check:' decision_verdict stock 1 800 0 800
# A count that is no number, in each place: never a pass.
# (decision_verdict fast 2 0 2 0 passes.)
for c in '' abc -1; do
  starts 32 1 'no decision:' decision_verdict fast "$c" 0 2 0
  starts 32 1 'no decision:' decision_verdict fast 2 "$c" 2 0
  starts 32 1 'no decision:' decision_verdict fast 2 0 "$c" 0
  starts 32 1 'no decision:' decision_verdict fast 2 0 2 "$c"
done
# A count of 10 digits, in each place: never a pass. Nor is 2^64 + 2, which
# bash arithmetic would read as 2. A count of 9 digits is one.
starts 32 1 'no decision:' decision_verdict fast 1000000000 0 2 0
starts 32 1 'no decision:' decision_verdict fast 2 1000000000 2 0
starts 32 1 'no decision:' decision_verdict fast 2 0 1000000000 0
starts 32 1 'no decision:' decision_verdict fast 2 0 2 1000000000
starts 32 1 'no decision:' decision_verdict fast 18446744073709551618 0 2 0
prints 32 0 'rewritten 999999999, stock 0' decision_verdict fast 999999999 0 999999999 0
starts 32 1 'no decision:' decision_verdict fast 2 0 2
starts 32 1 'no decision:' decision_verdict
starts 32 1 'no decision:' decision_verdict vm 2 0 2 0
# The row of a check whose decisions failed: it printed no count.
starts 33 1 'no decision:' decision_verdict fast 2 0 '' ''

exit $status
