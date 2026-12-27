#!/usr/bin/env bash
# Surface the portable ldshiftexp cases from the test-suite Makefile logs.
# Run from the repository root; judge inspects a test-suite tree holding its logs and prerequisite/*.v.
# Usage: ldshiftexp-cases.sh list | judge <cases|existing> DIR |
#        ldshiftexp-cases.sh run <cases|existing> [DIR]
set -u

ids=(
  ARITH-one ARITH-neg-1-5 ARITH-max-norm ARITH-min-norm
  ARITH-max-subn ARITH-min-subn ARITH-neg-min-subn ARITH-pzero
  ARITH-nzero ARITH-pinf ARITH-ninf ARITH-nan
  STUCK-float STUCK-shift STUCK-both
)
for mode in vmcast vmcompute rocqchk; do
  for shift in 0 2100 2102 max63; do
    ids+=("GC-$mode-even-$shift")
  done
done
for mode in vmcast vmcompute rocqchk; do
  for shift in 2101 1; do
    ids+=("GC-ctrl-$mode-odd-$shift")
  done
done

v=primitive/float/ldshiftexp.v.log
chk=primitive/float/ldshiftexp.chk.log
gc=misc/bug_checkldshiftexp_gc.log
ldexp_v=primitive/float/ldexp.v.log
ldexp_chk=primitive/float/ldexp.chk.log
specs_v=primitive/float/specs.v.log
specs_chk=primitive/float/specs.chk.log
bad=0
logs_required=0
logs_passed=0

fail() {
  echo "FAIL $*"
  bad=1
}

check_log() {
  local relative=$1 kind=$2 file="$directory/$1" log_bad=0
  logs_required=$((logs_required + 1))
  if [ ! -f "$file" ]; then
    fail "log-missing $relative"
    return
  fi
  if [ "$kind" = chk ]; then
    if ! grep -qxF -e 'Modules were successfully checked' -- "$file"; then
      fail "no-chk-success $relative"
      log_bad=1
    fi
  elif ! grep -qxF -e '==========> SUCCESS <==========' -- "$file"; then
    fail "no-success $relative"
    log_bad=1
  fi
  if grep -qxF -e '==========> FAILURE <==========' -- "$file"; then
    fail "failure-marker $relative"
    log_bad=1
  fi
  if grep -qF -e 'Error!' -- "$file"; then
    fail "error-line $relative"
    log_bad=1
  fi
  if [ "$log_bad" -eq 0 ]; then
    logs_passed=$((logs_passed + 1))
    echo "log ok $relative"
  fi
}

check_prerequisites() {
  local source count=0
  for source in "$directory"/prerequisite/*.v; do
    [ -f "$source" ] || continue
    count=$((count + 1))
    check_log "prerequisite/${source##*/}.log" v
  done
  [ "$count" -gt 0 ] || fail prerequisite-none
}

check_cases() {
  local id own other own_count other_count file line known
  cases_passed=0
  for id in "${ids[@]}"; do
    case "$id" in
      GC-*) own=$gc; other=$v ;;
      *) own=$v; other=$gc ;;
    esac
    own_count=0
    other_count=0
    if [ -f "$directory/$own" ] && [ -r "$directory/$own" ]; then
      own_count=$(grep -cxF -e "CASE $id ok" -- "$directory/$own")
      own_count=${own_count:-0}
    fi
    if [ -f "$directory/$other" ] && [ -r "$directory/$other" ]; then
      other_count=$(grep -cxF -e "CASE $id ok" -- "$directory/$other")
      other_count=${other_count:-0}
    fi
    if [ "$own_count" -eq 1 ] && [ "$other_count" -eq 0 ]; then
      cases_passed=$((cases_passed + 1))
      echo "ok $id"
    elif [ $((own_count + other_count)) -eq 0 ]; then
      fail "$id missing"
    elif [ $((own_count + other_count)) -gt 1 ]; then
      fail "$id duplicate"
    else
      fail "$id wrong-log"
    fi
  done

  # Compare the whole line, not words or a substring of the manifest.
  for file in "$directory/$v" "$directory/$gc"; do
    [ -f "$file" ] || continue
    while IFS= read -r line || [ -n "$line" ]; do
      case "$line" in
        CASE\ *)
          known=0
          for id in "${ids[@]}"; do
            if [ "$line" = "CASE $id ok" ]; then
              known=1
              break
            fi
          done
          [ "$known" -eq 1 ] || fail "unknown-case $line"
          ;;
      esac
    done < "$file"
  done
}

compiler_info() {
  local config line
  ocamlfind ocamlopt -version || return $?
  config=$(ocamlfind ocamlopt -config) || return $?
  while IFS= read -r line; do
    case "$line" in
      version:*|flambda:*|naked_pointers:*) printf '%s\n' "$line" ;;
    esac
  done <<< "$config"
}

usage() {
  echo "usage: $0 list | judge <cases|existing> DIR | run <cases|existing> [DIR]" >&2
  exit 2
}

command=${1:-}
kind=${2:-}
case "$command" in
  list)
    [ "$#" -eq 1 ] || usage
    printf '%s\n' "${ids[@]}"
    exit 0
    ;;
  judge)
    [ "$#" -eq 3 ] || usage
    directory=$3
    ;;
  run)
    [ "$#" -ge 2 ] && [ "$#" -le 3 ] || usage
    directory=${3:-test-suite}
    ;;
  *) usage ;;
esac
case "$kind" in
  cases)
    remove_logs=("$v" "$chk" "$gc")
    targets=("$v" "$gc")
    ;;
  existing)
    remove_logs=("$ldexp_v" "$ldexp_chk" "$specs_v" "$specs_chk")
    targets=("$ldexp_v" "$specs_v")
    ;;
  *) usage ;;
esac

if [ "$command" = run ]; then
  if ! compiler_info; then
    fail compiler-info
    exit 1
  fi
  # A successful make can leave failed test logs, and cached logs can be stale.
  # Remove both the targets and their checker/prerequisite logs before making.
  if ! (cd -- "$directory" && rm -f -- "${remove_logs[@]}" prerequisite/*.v.log); then
    fail log-cleanup
    exit 1
  fi
  "${MAKE:-make}" -C "$directory" "${targets[@]}"
  make_status=$?
  [ "$make_status" -eq 0 ] || fail "make exit $make_status"
fi

if [ "$kind" = cases ]; then
  check_log "$v" v
  check_log "$gc" v
  check_log "$chk" chk
else
  check_log "$ldexp_v" v
  check_log "$ldexp_chk" chk
  check_log "$specs_v" v
  check_log "$specs_chk" chk
fi
check_prerequisites
if [ "$kind" = cases ]; then
  check_cases
fi

echo "logs required: $logs_required"
echo "logs passed: $logs_passed"
if [ "$kind" = cases ]; then
  echo "cases required: ${#ids[@]}"
  echo "cases passed: $cases_passed"
  echo 'cases skipped: 0'
fi
[ "$bad" -eq 0 ] && [ "$logs_passed" -eq "$logs_required" ] && {
  [ "$kind" != cases ] || [ "$cases_passed" -eq "${#ids[@]}" ]
}
