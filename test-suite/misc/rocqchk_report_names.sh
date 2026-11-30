#!/usr/bin/env bash
# rocqchk's reports must name each object by a name whose canonical part
# the check validated, an object that only a sealed module's
# implementation holds included: the statement report
# (-statement-report; checker/check_closure.ml, print), the comparator's
# axiom list (the "axioms" of a theorem in the -compare-out verdict file;
# checker/check_compare.ml) and the Axioms section of the -o summary
# (checker/check_stat.ml, pr_axioms). The library is
# misc/rocqchk-report-names/Lib.v, the fixture: the axiom p, which
# the config permits; the module type S with the field thm; and the module
# M : S, whose implementation alone declares the axiom ax and proves thm
# by proj2 (conj p ax), so that thm's proof names p, then ax.
#
# The rows:
#   R3-honest  Lib.vo as rocq compile writes it: accepted. The statement
#              report of Top.Lib.M.thm prints "axiom thm Top.Lib.M.ax" and
#              "axiom thm Top.Lib.p", the verdict file's axioms list is
#              ["Top.Lib.M.ax","Top.Lib.p"], and the Axioms section lists
#              Top.Lib.M.ax, by the module that declares it, and Top.Lib.p.
#              The same at P.
#   R3-forged  Lib.vo with the leaf ax of thm's proof, which comes after
#              the honest leaf p, given the user part Top.Lib.p, and its
#              canonical part Top.Lib.M.ax kept, by
#              misc/rocqchk-report-names/forge.ml (nth_leaf_namer of
#              misc/rocqchk_forge_lib.ml), which prints the leaf's name
#              before and after; the script checks it. At R: refused, with
#              the message of IllFormedConstant, the library and
#              both name parts quoted as
#              CheckNames.quote quotes them. At P, HConstr.of_constr made
#              the forged leaf the earlier leaf p (eq_leaf compared the user
#              part and the universe instance only), so the check typed it
#              as p and accepted the library, and the statement report and
#              the axioms list named p, not ax.
#
# Each case runs once with j1 (-j 1) and once with j2 (-j 2 -worker-budget
# 20), in an empty directory, as the A8 runs of misc/rocqchk_name_parts.sh
# run the comparator, with -statement-report added:
#   rocqchk -o -bytecode-compiler yes <j> -Q <dir> Top -statement-report
#     <requests> -compare <config> -challenge <challenge> -compare-out
#     <verdict file> -norec Top.Lib
# so that one run makes the three reports. The challenge is
# misc/rocqchk-report-names/challenge/Lib.v (no ax, thm Admitted). A run
# is read by refused_as_grader (misc/rocqchk_forge_common.bash), and
# through nothing else. The forged leaf is in an opaque proof, so with j2 a
# worker checks it and the refusal must be a worker's (G4); with j1 the run
# reads by G3. For every run the script prints one line
#   CASE <id> grader <j1|j2> observed=<accepted|refused|not-refused>
#     exit=<n> verdict=<present|absent> first-fatal=<text> last-fatal=<text>
# (a fatal block's text is its lines without the "Fatal Error: " prefix,
# joined by a space; - when the run has none), then the lines of its
# statement report ("report:"), its verdict file ("verdict:"), that file's
# axioms list ("axioms:") and the run's Axioms section ("summary:"), each
# - when the run printed or wrote none. It ends with one RESULT line per
# case and worker mode, which checks that the case ran once and gave the
# table's "At R" outcome (reading, row and message, and an accepted case's
# three reports), and one AT-P line per case and worker mode, which
# compares the run with the table's "Today at P" column, for the record
# only. At P the script reports R3-forged as a mismatch and exits 1. It
# exits 1 when a RESULT line is a mismatch or when a case's setup (compile,
# config or forge) failed. With ROCQCHK_FIXTURES_OUT set, the forged .vo is
# copied, with the honest source, the config and the requests, to
# $ROCQCHK_FIXTURES_OUT/R3-forged/, and the challenge to
# $ROCQCHK_FIXTURES_OUT/R3-forged/challenge/ (keep_fixture).

. misc/rocqchk_forge_common.bash
. misc/rocqchk_summary_common.bash

src=misc/rocqchk-report-names
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
mkdir -p "$d/log" "$d/cwd"

# The case table: id, the reading at the head ("At R": accepted or
# refused), the row of a j2 run (a j1 run reads by G1 or G3), and the
# reading at P ("Today at P"): accepted, with the reports that R3-honest
# gives at R (same), or with p, not ax, in the statement report and the
# axioms list (p-not-ax).
case_table='
# id         At R      row  Today at P
R3-honest    accepted  G1   same
R3-forged    refused   G4   p-not-ax
'

declare -A at_r row at_p expect_text expect_forged want_report want_axioms want_summary p_report p_axioms
declare -A setup_failed forged_bad ran obs_reading obs_row obs_first obs_report obs_axioms obs_summary
ids=()
while read -r id a r p; do
  { [ -z "$id" ] || [ "${id:0:1}" = "#" ]; } && continue
  if [ -n "${at_r[$id]-}" ]; then
    echo "FAILURE: the case table lists $id twice"
    exit 1
  fi
  ids+=("$id")
  at_r[$id]=$a row[$id]=$r at_p[$id]=$p
done <<< "$case_table"

lib=Top.Lib
req=thm
# The statement report's axiom lines, the verdict file's axioms list and
# the names of the Axioms section, as R3-honest must give them at R and at
# P; the first two as R3-forged gave them at P.
want_report[R3-honest]="axiom $req $lib.M.ax"$'\n'"axiom $req $lib.p"
want_axioms[R3-honest]="[\"$lib.M.ax\",\"$lib.p\"]"
want_summary[R3-honest]="$lib.M.ax"$'\n'"$lib.p"
p_report[R3-forged]="axiom $req $lib.p"
p_axioms[R3-forged]="[\"$lib.p\"]"
# The name the forgery must print after "-> ", and the message.
expect_forged[R3-forged]="user=\"$lib.p\" canonical=\"$lib.M.ax\""
expect R3-forged "$(ill Constant $lib.p $lib.M.ax $lib.p $lib)"

# {1 Compiling, the config and the forgery}

# compile_files (misc/rocqchk_forge_common.bash) runs this command per file.
compile_cmd=("${BIN}rocq" c -native-compiler no)

# The answer (the honest library) and the challenge compiled, the requests
# of the statement report and the comparator's config, which names thm,
# permits p, tolerates the flag that Corelib.Init.Logic.eq carries and
# pins the Prelude and the challenge file by their sha256.
setup() {
  local t pre pre_sum ch_sum
  for t in answer:Lib.v challenge:challenge/Lib.v; do
    mkdir -p "$d/${t%%:*}"
    cp "$src/${t#*:}" "$d/${t%%:*}/Lib.v" && compile_files "$d/${t%%:*}" Top Lib.v || return 1
  done
  pre=$(prelude_vo) || { echo "no Prelude.vo under $("$BIN"rocq -where)"; return 1; }
  pre_sum=$("$BIN"rocqchk -sha256 "$pre") && ch_sum=$("$BIN"rocqchk -sha256 "$d/challenge/Lib.vo") \
    && [ -n "$pre_sum" ] && [ -n "$ch_sum" ] || { echo "rocqchk -sha256 failed"; return 1; }
  printf '%s\n' '# <statement-name> <model-constant> [<trusted-constant>|-]' "$req $lib.M.thm -" > "$d/requests"
  cat > "$d/config.json" <<EOF
{"theorems": [{"name": "$lib.M.thm"}],
 "permitted_axioms": ["$lib.p"],
 "tolerated_flags": [{"kind": "indices-not-mattering", "object": "Corelib.Init.Logic.eq"}],
 "rewrite_rules": false,
 "prechecked": [{"library": "Corelib.Init.Prelude", "sha256": "$pre_sum"}],
 "challenge_files": [{"path": "Lib.vo", "sha256": "$ch_sum"}]}
EOF
}
if ! setup; then
  for id in "${ids[@]}"; do fail_setup "$id" "the sources, the requests or the config failed"; done
fi

# R3-forged: forge.ml user, in thm's proof in M's implementation, gives the
# first ax the user part of the first p, before it; its forging line must
# contain the case's names (expect_forged).
if [ -z "${setup_failed[R3-forged]-}" ]; then
  mkdir -p "$d/forged"
  if ! ocaml "$src/forge.ml" user "$d/answer/Lib.vo" "$d/forged/Lib.vo" S:M/thm opaque ax 1 p > "$d/forge.log" 2>&1; then
    sed "s/^/  forge R3-forged: /" "$d/forge.log"
    fail_setup R3-forged "forge.ml user $d/answer/Lib.vo $d/forged/Lib.vo S:M/thm opaque ax 1 p failed"
  else
    grep '^forging ' "$d/forge.log" | sed "s/^/  forge R3-forged: /"
    want="-> ${expect_forged[R3-forged]}"
    if ! grep -q '^forging ' "$d/forge.log" || grep '^forging ' "$d/forge.log" | grep -vqF -- "$want"; then
      forged_bad[R3-forged]="a forging line does not contain: $want"
      echo "FORGED NAMES DIFFER R3-forged: ${forged_bad[R3-forged]}"
    fi
    if ! { keep_fixture R3-forged "$d/forged/Lib.vo" "$d/answer/Lib.v" "$d/config.json" "$d/requests" \
             && keep_fixture R3-forged/challenge "$d/challenge/Lib.v" "$d/challenge/Lib.vo"; }; then
      fail_setup R3-forged "keep_fixture failed"
    fi
  fi
fi

# {1 Running}

# report_of <log>: the lines of the statement report in <log>, between its
# markers; none when <log> holds no end marker, since a report without it
# is no report (checker/coqchk_main.ml, print_statement_report).
report_of() {
  grep -qx 'END STATEMENT REPORT' "$1" || return 0
  sed -n '/^STATEMENT REPORT$/,/^END STATEMENT REPORT$/p' "$1" | sed '1d;$d'
}

# show <label> <lines>: print each line as "  <label>: <line>", or
# "  <label>: -" when there is none.
show() {
  if [ -z "$2" ]; then echo "  $1: -"; else printf '%s\n' "$2" | sed "s/^/  $1: /"; fi
}

# record <id> <j1|j2> <log> <exit> <verdict-file>: read the run, print its
# line and what it reported, and keep its reading.
record() {
  local id=$1 j=$2 log=$3 rc=$4 vf=$5 key="$1 $2" report verdict=
  record_run CASE "$id" grader "$j" "$log" "$rc" "$vf"
  report=$(report_of "$log")
  show report "$report"
  if [ -f "$vf" ]; then verdict=$(cat "$vf"); fi
  show verdict "$verdict"
  obs_report[$key]=$(printf '%s\n' "$report" | grep '^axiom ')
  obs_axioms[$key]=-
  if [ -n "$verdict" ]; then obs_axioms[$key]=$(grep -o '"axioms":\[[^]]*\]' "$vf" | sed 's/^"axioms"://'); fi
  show axioms "${obs_axioms[$key]#-}"
  show summary "$(section Axioms "$log")"
  obs_summary[$key]=$(axiom_names "$log")
  record_obs "$key"
}
# run <id> <dir>: the case's runs on the library Top.Lib of <dir>, with j1
# and j2, each with its own verdict file.
run() {
  local id=$1 dir=$2 j log vf
  if [ -n "${setup_failed[$id]-}" ]; then
    echo "CASE $id - - observed=not-run setup failed: ${setup_failed[$id]}"
    return
  fi
  for j in j1 j2; do
    jargs_of "$j"
    log="$d/log/$id.$j.log" vf="$d/log/$id.$j.json"
    (cd "$d/cwd" && "$BIN"rocqchk -o -bytecode-compiler yes "${jargs[@]}" -Q "$dir" Top \
       -statement-report "$d/requests" -compare "$d/config.json" -challenge "$d/challenge" \
       -compare-out "$vf" -norec Top.Lib) > "$log" 2>&1
    record "$id" "$j" "$log" $? "$vf"
  done
}

run R3-honest "$d/answer"
run R3-forged "$d/forged"

# {1 The check: each case ran once in each worker mode and gave the table's outcome}

# report_diff <key> <axiom lines> <axioms list> [<summary names>]: set
# report_why to each report of the run <key> that is not the one given.
report_diff() {
  local key=$1
  report_why=()
  [ "${obs_report[$key]}" = "$2" ] || report_why+=("the statement report's axiom lines are not: ${2//$'\n'/ | }")
  [ "${obs_axioms[$key]}" = "$3" ] || report_why+=("the axioms list is not $3")
  if [ $# -gt 3 ] && [ "${obs_summary[$key]}" != "$4" ]; then
    report_why+=("the names of the Axioms section are not: ${4//$'\n'/ | }")
  fi
}

mismatches=0
results=0
# check <id> <j>
check() {
  local id=$1 j=$2 key="$1 $2" want=${at_r[$1]} why=() wrow p
  results=$((results + 1))
  if [ -n "${setup_failed[$id]-}" ]; then
    why+=("setup failed: ${setup_failed[$id]}")
  elif [ "${ran[$key]-0}" != 1 ]; then
    why+=("ran ${ran[$key]-0} times, not once")
  else
    [ -z "${forged_bad[$id]-}" ] || why+=("${forged_bad[$id]}")
    [ "${obs_reading[$key]}" = "$want" ] || why+=("read $want expected, ${obs_reading[$key]} observed")
    if [ "$j" = j2 ]; then wrow=${row[$id]}
    elif [ "$want" = refused ]; then wrow=G3
    else wrow=G1
    fi
    [ "${obs_row[$key]}" = "$wrow" ] || why+=("row $wrow expected, ${obs_row[$key]} observed")
    if [ "$want" = refused ]; then
      while IFS= read -r p; do
        [ -z "$p" ] || [[ ${obs_first[$key]} == *"$p"* ]] || why+=("the first fatal block lacks: $p")
      done <<< "${expect_text[$id]}"
    else
      report_diff "$key" "${want_report[$id]}" "${want_axioms[$id]}" "${want_summary[$id]}"
      why+=("${report_why[@]}")
    fi
  fi
  if [ ${#why[@]} = 0 ]; then
    echo "RESULT $id grader $j ok"
  else
    mismatches=$((mismatches + 1))
    local IFS=';'
    echo "RESULT $id grader $j MISMATCH: ${why[*]}"
  fi
}

# at_p_check <id> <j>: the run against the table's "Today at P" column.
p_differ=0
at_p_check() {
  local id=$1 j=$2 key="$1 $2" want=${at_p[$1]}
  report_why=()
  if [ "${ran[$key]-0}" != 1 ]; then
    report_why=("ran ${ran[$key]-0} times, not once")
  elif [ "${obs_reading[$key]}" != accepted ]; then
    report_why=("read accepted expected, ${obs_reading[$key]} observed (${obs_first[$key]})")
  else
    case $want in
      same) report_diff "$key" "${want_report[$id]}" "${want_axioms[$id]}" "${want_summary[$id]}" ;;
      p-not-ax) report_diff "$key" "${p_report[$id]}" "${p_axioms[$id]}" ;;
    esac
  fi
  if [ ${#report_why[@]} = 0 ]; then
    echo "AT-P $id grader $j ok ($want)"
  else
    p_differ=$((p_differ + 1))
    local IFS=';'
    echo "AT-P $id grader $j differs from $want: ${report_why[*]}"
  fi
}

echo "=== results (the table's At R column)"
for id in "${ids[@]}"; do
  for j in j1 j2; do check "$id" "$j"; done
done
for k in "${!ran[@]}"; do
  [ -n "${at_r[${k%% *}]-}" ] || { echo "FAILURE: a run of $k, which the case table does not list"; mismatches=$((mismatches + 1)); }
done
echo "=== the table's Today at P column (for the record)"
for id in "${ids[@]}"; do
  for j in j1 j2; do at_p_check "$id" "$j"; done
done
echo "report_names: ${#ids[@]} cases, $results results, $mismatches mismatches, $p_differ runs differ from the Today at P column, ${#setup_failed[@]} setups failed"
if [ "$mismatches" != 0 ] || [ "${#setup_failed[@]}" != 0 ]; then
  exit 1
fi
