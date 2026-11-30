# Shared helpers of the misc tests that run rocqchk on forged .vo files:
# rocqchk_sigalias.sh, rocqchk_alias_label.sh, rocqchk_nested_resolver.sh,
# rocqchk_inline_hint.sh, rocqchk_alias_rewrite_rule.sh,
# rocqchk_primitive_type.sh, rocqchk_register_type.sh,
# rocqchk_repeated_label.sh, rocqchk_section_lets.sh,
# rocqchk_discharged_warnings.sh, rocqchk_register_ind_canonical.sh,
# rocqchk_register_ind_label.sh, rocqchk_name_parts.sh,
# rocqchk_resolver_entries.sh, rocqchk_report_names.sh, and of three tests
# that forge nothing: rocqchk_discharged_binnum_stats.sh, which sources it
# for [mode_args] alone, rocqchk_discharged_native_cast.sh, which uses
# [mode_args], [compile_files], [trace_line] and [refused_as_grader], and
# rocqchk_module_shapes.sh, which uses only [mode_args_libs]. Each sources
# it with
#
#   . misc/rocqchk_forge_common.bash
#
# This file is deliberately not named *.sh: the misc target runs every
# misc/*.sh as a test of its own (see the "misc:" rule in test-suite/Makefile).
# That rule exports $coqc and $BIN and runs the script from the test-suite
# directory; it does not export a rocqchk command, so rocqchk is spelled
# "$BIN"rocqchk. The forgers share misc/rocqchk_forge_lib.ml the same way.

# The refusal the forgeries expect. Upstream's rocqchk prints a module typing
# error as "Module typing error" (rocq-prover/rocq#22373); this fork's prints it
# as "Error: Module typing error: ..." (checker/moduleRefusal.ml, through
# Coqchk_main.explain_exn), which the substring "Module typing error" matches.
# Upstream's printer (7084bb54f9) is not an ancestor of 9d6526bb, so a build
# without the fork's printer does not print that wording: it reports
# Anomaly "Uncaught exception Modops.ModuleTypingError(_)." instead. So such an
# anomaly, or any "Uncaught exception" that names Modops.ModuleTypingError, is a
# regression this pattern no longer accepts.
typing_error="Module typing error"

# must_accept <log> <message> <rocqchk argument>...: rocqchk, with its output
# in <log>, must accept the files. If it refuses them, print <message> and
# <log>, and exit 1.
must_accept() {
  local log=$1 message=$2
  shift 2
  if ! "$BIN"rocqchk "$@" > "$log" 2>&1; then
    echo "$message"
    cat "$log"
    exit 1
  fi
}

# must_refuse <log> <error> <accepted> <unexpected> <rocqchk argument>...:
# rocqchk, with its output in <log>, must refuse the files with an error
# that the extended regular expression <error> matches. If it accepts them,
# print <accepted>; if it refuses them with another error, print
# <unexpected>; then print <log>, and exit 1.
must_refuse() {
  local log=$1 error=$2 accepted=$3 unexpected=$4
  shift 4
  if "$BIN"rocqchk "$@" > "$log" 2>&1; then
    echo "$accepted"
    cat "$log"
    exit 1
  fi
  if ! grep -Eq "$error" "$log"; then
    echo "$unexpected"
    cat "$log"
    exit 1
  fi
}

# mode_args <mode> <dir> <root> [<client>]: set the array mode_argv to the
# rocqchk arguments that check <root>.Lib, and <root>.<client> if it is
# given, in <dir>, bound to <root>, as a grader runs rocqchk (mode grader)
# or with the default options (mode default), and each with the VM the
# other way (grader-novm, default-vm).
mode_args() {
  local libs=("$3.Lib")
  if [ -n "${4-}" ]; then libs+=("$3.$4"); fi
  mode_args_libs "$1" "$2" "$3" "${libs[@]}"
}

# mode_args_libs <mode> <dir> <root> <library>...: mode_args for the
# libraries named in full (<root>.C3m). In the grader modes each library
# gets its own -norec: -norec takes one library, and a library named after
# it without one is checked with its dependencies.
mode_args_libs() {
  local mode=$1 dir=$2 root=$3 lib norec=()
  shift 3
  for lib in "$@"; do norec+=(-norec "$lib"); done
  case $mode in
    grader) mode_argv=(-o -bytecode-compiler yes -R "$dir" "$root" "${norec[@]}") ;;
    grader-novm) mode_argv=(-o -bytecode-compiler no -R "$dir" "$root" "${norec[@]}") ;;
    default) mode_argv=(-R "$dir" "$root" "$@") ;;
    default-vm) mode_argv=(-bytecode-compiler yes -R "$dir" "$root" "$@") ;;
  esac
}

# accepts <case> <rocqchk argument>... and refuses <case> <rocqchk
# argument>...: must_accept, and must_refuse with a module typing error, with
# the output in $D/<case>/out.log. The messages name the case and the
# arguments, and those of refuses the forgery, as the script sets $forgery
# ("a forged delta resolver").
accepts() {
  local d=$1
  shift
  must_accept "$D/$d/out.log" "rocqchk refused honest files ($d): rocqchk $*" "$@"
}

refuses() {
  local d=$1
  shift
  must_refuse "$D/$d/out.log" "$typing_error" \
    "rocqchk accepted $forgery and a closed proof of False ($d): rocqchk $*" \
    "unexpected rocqchk failure for $forgery ($d): rocqchk $*" "$@"
}

# keep_fixture <case> <file>...: when ROCQCHK_FIXTURES_OUT is set, copy the
# files (a forged .vo and the honest sources it was made from) to
# $ROCQCHK_FIXTURES_OUT/<case>/. Returns non-zero when a copy fails.
keep_fixture() {
  local case=$1
  shift
  [ -n "${ROCQCHK_FIXTURES_OUT-}" ] || return 0
  mkdir -p "$ROCQCHK_FIXTURES_OUT/$case" && cp -- "$@" "$ROCQCHK_FIXTURES_OUT/$case/"
}

# How a grader reads a rocqchk run: refused_as_grader <log> <exit>
# <verdict-file> <mode> sets grader_row and grader_reading by the table
# below, and returns 0 exactly when the reading is "refused". <log> holds
# the run's standard output and standard error, <exit> is its exit code,
# <verdict-file> the -compare-out file (- for a run without one, which
# counts as absent), and <mode> j1 for a run of one process or j2 for one
# with -j N (workers). It also sets grader_blocks (the text of each fatal
# block, in order), and grader_first_fatal and grader_last_fatal (the
# first and the last of them, - when there is none).
#
# The table (matching grading-tools'
# reader of a run, c6d925ed: _coqchk.py _no_summary_report, _coqchk_jobs.py
# _fatal_block, _first_worker_verdict, _OPAQUE_PROOF_BLOCK):
#
#   G5b  any exit, any verdict file: the log cannot be read (absent,
#        unreadable, or not text: it holds a NUL byte): not refused, and the
#        case fails, whatever it expects.
#   G1   exit 0: accepted, with or without a verdict file.
#   G2   non-zero exit, verdict file present (empty included): not refused.
#   G4   non-zero exit, no verdict file, -j N: the first block that starts
#        "Error: " or "Type error: " and ends "while checking the opaque
#        proof of <c>." (a worker's refusal), and a "Worker process <pid>
#        exited with code <n>" block after it: refused.
#   G4b  the same with no such Worker process block after it (the main
#        process killed after the worker printed): refused, as grading-tools
#        reads a worker's refusal whatever follows it.
#   G5   -j N, no G4 block, and the last block is a Worker process line
#        (exited, killed or stopped): not refused.
#   G6   non-zero exit, no verdict file, no fatal block (killed, or no
#        output): not refused.
#   G3   non-zero exit, no verdict file, no G4 block: the last block starts
#        "Error: " or "Type error: ": refused.
#   G5   otherwise (the last block starts "Anomaly", "User error: ",
#        "Failure: ", "Error related to", "Error:" or "Type error:" with no
#        space, a name, ...): not refused.
#
# A fatal block is read as grading-tools reads it: it starts at a line that
# starts "Fatal Error: " and takes the lines after it that start with as
# many spaces as that prefix has (13), and it ends, before the next such
# line, once its last two lines, stripped and joined by a space (an empty
# one included), end with "while checking the opaque proof of <c>." (the
# sentence a worker's refusal ends on). Its text is its non-empty lines,
# stripped and joined by a space, without the prefix. Lines break at \n
# only. The one departure from grading-tools is the one the table makes:
# grading-tools also reads 'User error: Corrupted file "' as a refusal, the
# table does not.
fatal_blocks_awk='
function strip(s) { sub(/^[ \t\r\f\v]+/, "", s); sub(/[ \t\r\f\v]+$/, "", s); return s }
function opaque(s) {
  return s ~ /^while checking the opaque proof of [^ \t\r\n]+\.$/ ||
    s ~ / while checking the opaque proof of [^ \t\r\n]+\.$/
}
function joined(from, to, all,   i, s, t, n) {
  s = ""; n = 0
  for (i = from; i <= to; i++) {
    t = strip(line[i])
    if (all || t != "") { s = (n ? s " " t : t); n++ }
  }
  return s
}
{ line[NR] = $0 }
END {
  cont = "             "
  for (i = 1; i <= NR; i++) {
    if (substr(line[i], 1, 13) != "Fatal Error: ") continue
    e = i + 1
    while (e <= NR && substr(line[e], 1, 13) == cont && !opaque(joined(e - 2 > i ? e - 2 : i, e - 1, 1))) e++
    print substr(joined(i, e - 1, 0), 14)
  }
}'

refused_as_grader() {
  local log=$1 rc=$2 verdict=$3 mode=$4 n i worker=
  local opaque_re='(^| )while checking the opaque proof of [^ '$'\t\r\n'']+\.$'
  local worker_re='^Worker process [^[:space:]]+ (exited with code [0-9]+|was killed by [^[:space:]]+|was stopped by [^[:space:]]+)'
  grader_blocks=() grader_first_fatal=- grader_last_fatal=-
  if [ ! -f "$log" ] || [ ! -r "$log" ] || ! tr -d '\000' < "$log" | cmp -s - "$log"; then
    grader_row=G5b grader_reading=not-refused
    return 1
  fi
  mapfile -t grader_blocks < <(LC_ALL=C awk "$fatal_blocks_awk" "$log")
  n=${#grader_blocks[@]}
  if [ "$n" -gt 0 ]; then
    grader_first_fatal=${grader_blocks[0]} grader_last_fatal=${grader_blocks[n - 1]}
  fi
  if [ "$rc" = 0 ]; then
    grader_row=G1 grader_reading=accepted
    return 1
  fi
  if [ "$verdict" != - ] && [ -e "$verdict" ]; then
    grader_row=G2 grader_reading=not-refused
    return 1
  fi
  if [ "$mode" = j2 ]; then
    for ((i = 0; i < n; i++)); do
      if [[ ${grader_blocks[i]} == "Error: "* || ${grader_blocks[i]} == "Type error: "* ]] \
         && [[ ${grader_blocks[i]} =~ $opaque_re ]]; then
        worker=$i
        break
      fi
    done
    if [ -n "$worker" ]; then
      grader_row=G4b grader_reading=refused
      for ((i = worker + 1; i < n; i++)); do
        if [[ ${grader_blocks[i]} =~ ^Worker\ process\ [^[:space:]]+\ exited\ with\ code\ [0-9]+ ]]; then
          grader_row=G4
        fi
      done
      return 0
    fi
    if [ "$n" -gt 0 ] && [[ ${grader_blocks[n - 1]} =~ $worker_re ]]; then
      grader_row=G5 grader_reading=not-refused
      return 1
    fi
  fi
  if [ "$n" = 0 ]; then
    grader_row=G6 grader_reading=not-refused
    return 1
  fi
  if [[ $grader_last_fatal == "Error: "* || $grader_last_fatal == "Type error: "* ]]; then
    grader_row=G3 grader_reading=refused
    return 0
  fi
  grader_row=G5 grader_reading=not-refused
  return 1
}

# fail_setup <id> <reason>: record and print a case's setup failure in the
# caller's associative array setup_failed.
fail_setup() {
  setup_failed[$1]=$2
  echo "SETUP FAILED $1: $2"
}

# jargs_of <j1|j2>: set the array jargs to rocqchk's worker arguments.
jargs_of() {
  if [ "$1" = j2 ]; then jargs=(-j 2 -worker-budget 20); else jargs=(-j 1); fi
}

# record_run <what> <id> <mode> <j1|j2> <log> <exit> <verdict-file>
# [<extra>]: read a run with refused_as_grader, print its summary line
# (with <extra> appended when non-empty), its row and block count, each
# fatal block when there are more than two, and the last 5 lines of the
# log on G6.
record_run() {
  local what=$1 id=$2 mode=$3 j=$4 log=$5 rc=$6 vf=$7 extra=${8-} v=absent b
  refused_as_grader "$log" "$rc" "$vf" "$j"
  if [ "$vf" != - ] && [ -e "$vf" ]; then v=present; fi
  echo "$what $id $mode $j observed=$grader_reading exit=$rc verdict=$v first-fatal=$grader_first_fatal last-fatal=$grader_last_fatal$extra"
  echo "  row=$grader_row blocks=${#grader_blocks[@]}"
  if [ "${#grader_blocks[@]}" -gt 2 ]; then
    for b in "${grader_blocks[@]}"; do echo "  block: $b"; done
  fi
  if [ "$grader_row" = G6 ] && [ -f "$log" ]; then tail -n 5 "$log" | sed 's/^/  log: /'; fi
}

# record_obs <key>: record the reading from the last refused_as_grader
# call in the caller's associative arrays ran, obs_reading, obs_row and
# obs_first.
record_obs() {
  local key=$1
  ran[$key]=$((${ran[$key]-0} + 1))
  obs_reading[$key]=$grader_reading obs_row[$key]=$grader_row obs_first[$key]=$grader_first_fatal
}

# expect <id> <substring>...: the case's first fatal block must hold each
# substring.
expect() {
  local id=$1 p
  shift
  for p in "$@"; do expect_text[$id]+="$p"$'\n'; done
}

# ill <Constant|Inductive> <user> <canonical> <environment's canonical>
# <library>: the message of IllFormedConstant or IllFormedInductive at the
# head.
ill() {
  printf 'Type error: IllFormed%s: the occurrence "%s" has the canonical part "%s", the environment gives "%s", in library "%s".' "$@"
}

# recarg_text <inductive> <label> <label's canonical> <environment's
# canonical> <library> [<inductive's canonical>]: RecargLabel's message at
# the head. The inductive's canonical part defaults to its user part.
recarg_text() {
  printf 'Error: the recursive-argument tree of "%s" (canonical part "%s") in library "%s" names "%s" with the canonical part "%s", where the environment gives "%s".' \
    "$1" "${6:-$1}" "$5" "$2" "$3" "$4"
}

# trace_line <rewritten|stock|gate|native> <constant>: print the line that
# rocqchk with ROCQCHK_DISCHARGED_TRACE set prints for <constant> when the
# check of its opaque proof took that path: the rewritten check accepted it
# (rewritten), or the stock check ran, without the leaf gate or a native
# cast (stock), after the leaf gate (gate), or for a native cast (native).
# checker/checkDischarged.mli states the four forms.
trace_line() {
  case $1 in
    rewritten) echo "rocqchk: the rewritten check accepted $2" ;;
    stock) echo "rocqchk: the stock check ran for $2" ;;
    gate) echo "rocqchk: the stock check ran for $2 (the leaf gate)" ;;
    native) echo "rocqchk: the stock check ran for $2 (a native cast)" ;;
  esac
}

# trace_path <log> <constant>: the paths that the trace names for
# <constant>, joined by commas: rewritten, stock, gate (the leaf gate) or
# native (a native cast), the four forms of the trace line (trace_line);
# or "-" when it names none of them, as for a missing <log>.
trace_path() {
  local p=() k
  for k in rewritten stock gate native; do
    grep -Fxq "$(trace_line "$k" "$2")" "$1" && p+=("$k")
  done
  if [ ${#p[@]} = 0 ]; then echo -; else (IFS=,; echo "${p[*]}"); fi
}

# family <fam> <root> <file>...: copy the sources $src/<fam>/<file> to
# $d/<fam>/good and compile them; fam_ok[<fam>] says whether it did.
declare -A fam_ok
family() {
  local fam=$1 root=$2 f
  shift 2
  mkdir -p "$d/$fam/good"
  for f in "$@"; do cp "$src/$fam/$f" "$d/$fam/good/" || { fam_ok[$fam]=; return; }; done
  if compile_files "$d/$fam/good" "$root" "$@"; then fam_ok[$fam]=1; else fam_ok[$fam]=; fi
}

# compile_files <dir> <root> <file.v>...: compile each file of <dir> in order,
# bound to <root>, with the command compile_cmd (the array the sourcing
# script sets, e.g. ("${BIN}rocq" c -native-compiler no)) and the arguments
# coqc_flags (none by default); on a failure, print the log and return 1.
coqc_flags=()
compile_files() {
  local dir=$1 root=$2 f
  shift 2
  for f in "$@"; do
    if ! "${compile_cmd[@]}" "${coqc_flags[@]}" -R "$dir" "$root" "$dir/$f" >> "$dir/compile.log" 2>&1; then
      echo "compile of $dir/$f failed:"
      cat "$dir/compile.log"
      return 1
    fi
  done
}

# prelude_vo: print the path of Corelib's compiled Prelude.
prelude_vo() {
  local w p
  w=$("$BIN"rocq -where)
  for p in "$w/theories/Corelib/Init/Prelude.vo" "$w/theories/Init/Prelude.vo"; do
    [ -f "$p" ] && { echo "$p"; return 0; }
  done
  return 1
}
