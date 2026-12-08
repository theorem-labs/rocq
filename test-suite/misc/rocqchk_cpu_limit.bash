# Shared helpers of the misc tests that time rocqchk, and rocq compile, under
# a CPU limit: rocqchk_discharged_global_key.sh and
# rocqchk_double_discharge.sh. Each sets T, rocqchk's limit in seconds, and
# sources it with
#
#   . misc/rocqchk_cpu_limit.bash
#
# The functions after cpu_limit_or_refusal hold the rules by which
# misc/rocqchk_discharged_global_key.sh judges each of its checks, against
# the check's row in misc/rocqchk_discharged_decisions.bash: ratio_verdict
# (rule 2, the ratio of the fast run's CPU time to the stock run's),
# fast_backstop (rule 4, the fast run's backstop), trace_counts (the counts
# of the trace lines in a run's log) and decision_verdict (rule 3, the
# decision). misc/rocqchk_cpu_ratio.sh runs them on fixed numbers and on
# captured logs, without rocqchk.
#
# This file is deliberately not named *.sh, nor is
# rocqchk_discharged_decisions.bash: the misc target runs every misc/*.sh as
# a test of its own (see the "misc:" rule in test-suite/Makefile). That rule
# runs the script from the test-suite directory with $BIN set, so rocqchk
# is spelled "$BIN"rocqchk.

# The time keyword reports the CPU time of what it times, also when the limit
# kills the command. It times a group that this shell runs, around the
# subshell that sets the limits: timed directly, that subshell printed no
# times when the limit killed the command.
TIMEFORMAT='%6U %6S'

# timed_under <limit> <program> <log> <times> [<ulimit argument>...] --
# <argument>...: runs <program> <argument>... with its output in <log>,
# with no core file, the CPU limit of <limit> s (ulimit -t) and, if any
# are given, ulimit <ulimit argument>..., and sets rc to its exit code and
# cpu to the CPU time (user + sys, in seconds) that bash wrote to <times>.
# If bash wrote none, prints the failure with <times> and <log>, and
# returns 1.
timed_under() {
  local limit=$1 program=$2 log=$3 times=$4 usage
  shift 4
  local limits=()
  while [ "$1" != -- ]; do limits+=("$1"); shift; done
  shift
  rc=0
  { time { (
      ulimit -c 0
      if [ ${#limits[@]} -gt 0 ]; then ulimit "${limits[@]}"; fi
      ulimit -t "$limit"
      exec "$program" "$@" > "$log" 2>&1
    ) ; } ; } 2> "$times" || rc=$?
  # bash may report the signal before the times: the times are the last line.
  usage=$(grep -E '^[0-9]+\.[0-9]+ [0-9]+\.[0-9]+$' "$times" | tail -n 1)
  if [ -z "$usage" ]; then
    echo "FAILURE: no CPU time for $program $* (exit code $rc):"
    cat "$times" "$log"
    return 1
  fi
  cpu=$(awk -v t="$usage" 'BEGIN { split(t, a, " "); printf "%.2f", a[1] + a[2] }')
}

# timed_rocqchk <log> <times> [<ulimit argument>...] -- <rocqchk argument>...:
# timed_under with the limit T, on rocqchk.
timed_rocqchk() {
  timed_under "$T" "$BIN"rocqchk "$@"
}

# cpu_limit_or_refusal <name> <log>: after timed_rocqchk <log> ... exited
# with a non-zero code, prints which case it is for rocqchk on <name>: it
# reached the CPU limit (killed by SIGXCPU, exit 152, or SIGKILL, exit 137,
# after at least T - 1 s of CPU), or it refused (any other exit code, or
# exit 152 or 137 after less than T - 1 s of CPU; <log> is printed).
cpu_limit_or_refusal() {
  local name=$1 log=$2
  if { [ "$rc" = 152 ] || [ "$rc" = 137 ]; } \
     && awk -v c="$cpu" -v t="$T" 'BEGIN { exit !(c >= t - 1) }'; then
    echo "FAILURE (CPU limit): rocqchk reached the CPU limit of $T s on $name: $cpu s of CPU, exit code $rc."
  else
    echo "FAILURE (refusal): rocqchk exited with code $rc after $cpu s of CPU on $name:"
    cat "$log"
  fi
}

# The rules of misc/rocqchk_discharged_global_key.sh. A time here is what
# timed_under sets cpu to, seconds with two decimals, with at most 7 digits
# before the point. R is a whole number above 0 with at most 4 significant
# digits, A a whole number of seconds with at most 6 digits, and a count of
# decision_verdict a whole number with at most 9 digits. These functions
# compute times in whole hundredths of a second, in bash arithmetic, and
# read each digit string with 10#, so that 08 is eight and not an octal
# number. Bash arithmetic has 64 bits and wraps, with no error, past
# 2^63 - 1, about 9.2 x 10^18: a time of 2^63 hundredths reads as a
# negative one. The bounds keep every result far below that. R x stock is
# below 10^4 x 10^9 = 10^13 hundredths, and so is the limit R x stock + A.
# The largest product, 5 x the limit in fast_backstop, is below 10^14, and
# the sum of two counts is below 2 x 10^9. The bounds are far above what
# the test meets: a run's CPU limit is at most 5 x (24 x 600 + 1) = 72005 s,
# R at most 24, A 1 s, and a count at most 24000. Each function refuses an
# input that is no time, count or limit, one past a bound included, with a
# line that says so, and never reads it as a default.

# ratio_limit <stock> <R>: the limit of rule 2, for ratio_verdict and
# fast_backstop, which make s, r, a and limit local. Sets s to the stock
# run's CPU time <stock> and limit to R x <stock> + A, both in hundredths of
# a second, r to R and a to A. Where <stock> is no time, it prints on stdout
# a line that starts "no CPU time: ", and where R or A is not a number as
# above, one that starts "no limit: ", and returns 1.
ratio_limit() {
  if ! [[ ${1-} =~ ^([0-9]{1,7})\.([0-9]{2})$ ]]; then
    echo "no CPU time: the stock run's time is '${1-}', not seconds with two decimals and at most 7 digits before the point."
    return 1
  fi
  s=$((10#${BASH_REMATCH[1]} * 100 + 10#${BASH_REMATCH[2]}))
  if ! [[ ${2-} =~ ^0*[1-9][0-9]{0,3}$ && ${A-} =~ ^[0-9]{1,6}$ ]]; then
    echo "no limit: R is '${2-}' and A is '${A-}', where R must be a whole number above 0 with at most 4 significant digits and A a whole number of seconds with at most 6 digits."
    return 1
  fi
  r=$((10#$2)) a=$((10#$A))
  limit=$((r * s + 100 * a))
}

# ratio_verdict <fast> <stock> <R>: rule 2, the ratio. Passes if and only if
# the fast run's CPU time <fast> is at most R x <stock> + A, where A is a
# whole number of seconds that the caller sets. Prints one line with the
# ratio of <fast> to <stock> (in hundredths, rounded half up; n/a where
# <stock> is 0.00), both times and the limit, after "over the ratio limit: "
# where it fails. Returns 1 where it fails, and also where <fast> or <stock>
# is no time (the line starts "no CPU time: ") or where R or A is not a
# number as above (the line starts "no limit: ").
ratio_verdict() {
  local f s r a limit ratio line
  if ! [[ ${1-} =~ ^([0-9]{1,7})\.([0-9]{2})$ ]]; then
    echo "no CPU time: the fast run's time is '${1-}', not seconds with two decimals and at most 7 digits before the point."
    return 1
  fi
  f=$((10#${BASH_REMATCH[1]} * 100 + 10#${BASH_REMATCH[2]}))
  ratio_limit "${2-}" "${3-}" || return 1
  if [ "$s" -eq 0 ]; then
    ratio=n/a
  else
    ratio=$(( (200 * f + s) / (2 * s) ))
    printf -v ratio '%d.%02d' $((ratio / 100)) $((ratio % 100))
  fi
  printf -v line "ratio %s to the stock run's %d.%02d s: %d.%02d s against the limit %d x %d.%02d + %d = %d.%02d s" \
    "$ratio" $((s / 100)) $((s % 100)) $((f / 100)) $((f % 100)) \
    "$r" $((s / 100)) $((s % 100)) "$a" $((limit / 100)) $((limit % 100))
  if [ "$f" -gt "$limit" ]; then
    echo "over the ratio limit: $line"
    return 1
  fi
  echo "$line"
}

# fast_backstop <stock> <R>: rule 4, the fast run's backstop. Prints the
# fast run's CPU limit in whole seconds, max(60, ceil(5 x (R x <stock> +
# A))): five times the limit of ratio_verdict, with A from the caller.
# Where <stock> is no time, or R or A is not a number as above, it prints
# nothing on stdout and the reason on stderr, and returns 1.
fast_backstop() {
  local s r a limit b
  ratio_limit "${1-}" "${2-}" >&2 || return 1
  # limit is R x stock + A in hundredths of a second: 5 x limit, plus 99,
  # divided by 100, is the ceiling of 5 x (R x stock + A) in seconds.
  b=$(( (5 * limit + 99) / 100 ))
  echo $((b > 60 ? b : 60))
}

# trace_counts <log>: sets rewritten and stockran, which the caller may make
# local, to the numbers of lines of <log> that start "rocqchk: the rewritten
# check accepted " and "rocqchk: the stock check ran for ": the trace that
# rocqchk prints with ROCQCHK_DISCHARGED_TRACE=1, one line for each opaque
# body that rocqchk checks (checker/checkDischarged.ml: trace_on and check;
# checker/mod_checking.ml: check_constant_declaration sends every opaque
# body to CheckDischarged.check). A log with no such line gives 0 and 0.
# Where <log> is no readable file, or awk fails on it, sets both to the
# empty string, prints the reason on stderr and returns 1.
trace_counts() {
  local log=${1-} counts
  rewritten= stockran=
  if [ ! -f "$log" ] || [ ! -r "$log" ]; then
    echo "no trace counts: the log '$log' is no readable file." >&2
    return 1
  fi
  if ! counts=$(awk '
      /^rocqchk: the rewritten check accepted / { r++ }
      /^rocqchk: the stock check ran for / { s++ }
      END { print r + 0, s + 0 }' "$log"); then
    echo "no trace counts: awk failed on the log $log." >&2
    return 1
  fi
  rewritten=${counts% *} stockran=${counts#* }
}

# decision_verdict <mode> <rewritten> <stockran> <row rewritten> <row stock>:
# rule 3, the decision, on the counts that trace_counts found in the log of
# a run of the check and on the check's row. The fast run (mode fast)
# passes if its two counts are the row's; the stock run (mode stock) if it
# has no rewritten line and as many stock lines as the row's two counts
# added. Prints "rewritten <n>, stock <m>" with the run's counts, and where
# the run fails, returning 1, that line after "decided otherwise: " (fast)
# or "the stock run did not take the stock check: " (stock), followed by
# the counts it expected. Where the mode is neither fast nor stock or a
# count is no whole number with at most 9 digits, it prints a line that
# starts "no decision: " and returns 1.
decision_verdict() {
  local count='^[0-9]{1,9}$' rw sr row_rw row_sr
  if [ $# -ne 5 ] || { [ "$1" != fast ] && [ "$1" != stock ]; } \
     || ! [[ $2 =~ $count && $3 =~ $count && $4 =~ $count && $5 =~ $count ]]; then
    echo "no decision: expected fast or stock, then the run's counts of rewritten and stock lines and the row's, each a whole number with at most 9 digits; got $# arguments${*:+: ${*@Q}}."
    return 1
  fi
  rw=$((10#$2)) sr=$((10#$3)) row_rw=$((10#$4)) row_sr=$((10#$5))
  if [ "$1" = fast ]; then
    if [ "$rw" -eq "$row_rw" ] && [ "$sr" -eq "$row_sr" ]; then
      echo "rewritten $rw, stock $sr"
      return 0
    fi
    echo "decided otherwise: rewritten $rw, stock $sr; its row: rewritten $row_rw, stock $row_sr"
    return 1
  fi
  if [ "$rw" -eq 0 ] && [ "$sr" -eq $((row_rw + row_sr)) ]; then
    echo "rewritten $rw, stock $sr"
    return 0
  fi
  echo "the stock run did not take the stock check: rewritten $rw, stock $sr; expected rewritten 0, stock $((row_rw + row_sr))"
  return 1
}
