#!/usr/bin/env bash
# Print Assumptions follows functor applications through the libraries a
# file requires, as it does inside the file. For each output test
# output/PrintAssumptionsFunctorWalk_<row>.v, expected.tsv holds exactly one
# line: the row, the constant its query names, the axioms it must name, and
# its legs. A "library" row is compiled without its Print Assumptions
# sentence as the library T.L<row>, then queried from a second file twice:
# once plainly, with no ROCQ_ASSUMPTIONS_SHARED_DIR, and once with that
# variable set to a fresh directory, where the shared cache must start and
# walk the objects itself. An "inline" row queries inside an open functor,
# which no other file can name, so it is compiled as it is. Each query must
# exit 0 and name exactly the axioms of expected.tsv, compared as sets
# without the library prefix.
#
# P4 queries inside the functor whose parameter is one of the arguments,
# before the functor ends: it must name exactly one assumption, R.q or Y.p,
# and neither Za.a nor Zb.b.
#
# The cases judged must be exactly the legs that expected.tsv gives each
# output test, and P4's one; a missing, extra or repeated case fails.

export PATH=$BIN:$PATH
export LC_ALL=C

here=misc/print-assumptions-functor-walk
failed=0
judged=" "

# [names <lib> <file>]: the sorted names of a Print Assumptions answer on
# stdout <file>, each without the prefix "T.<lib>." or "<lib>.", one per
# line. The answer is exactly "Closed under the global context" (no names),
# or "Axioms:" followed by one or more "<name> : <type>" lines. Anything else
# prints "unreadable".
names() {
  if [ "$(cat "$2")" = "Closed under the global context" ]; then
    return
  fi
  if [ "$(head -n 1 "$2")" = "Axioms:" ] && [ "$(wc -l < "$2")" -ge 2 ] \
     && tail -n +2 "$2" | grep -q -v -E '^[^ ]+ : .+$'; then
    echo unreadable
  elif [ "$(head -n 1 "$2")" = "Axioms:" ] && [ "$(wc -l < "$2")" -ge 2 ]; then
    tail -n +2 "$2" | sed 's/^\([^ ]*\) : .*/\1/' \
      | sed -e "s/^T\.$1\.//" -e "s/^$1\.//" | sort
  else
    echo unreadable
  fi
}

# [judge <row> <leg> <printed> <written>]: one ok or FAIL line, and the case
# recorded as judged.
judge() {
  case "$judged" in
    *" $1/$2 "*) echo "FAIL $1 $2: judged twice"; failed=1; return ;;
  esac
  judged="$judged$1/$2 "
  if [ "$3" = "$4" ]; then
    echo "ok $1 $2"
  else
    echo "FAIL $1 $2: printed {$3}, written {$4}"
    failed=1
  fi
}

# [query <dir> <label> <env...>]: runs Q.v in <dir> with the given
# environment; stdout to <label>.out, stderr to <label>.err; prints the
# answer's names, or "exit <n>: <first stderr line>" when rocq fails.
query() {
  local d=$1 label=$2; shift 2
  (cd "$d" && env "$@" rocq c -q -Q . T Q.v) > "$d/$label.out" 2> "$d/$label.err"
  local rc=$?
  if [ "$rc" != 0 ]; then
    echo "exit $rc: $(head -n 1 "$d/$label.err")"
  else
    names "$lib" "$d/$label.out" | tr '\n' ' '
  fi
}

# The rows: one per output test, each exactly once in expected.tsv.
rows=$(cd output && ls PrintAssumptionsFunctorWalk_*.v | sed 's/^PrintAssumptionsFunctorWalk_\(.*\)\.v$/\1/' | sort)
listed=$(grep -v -E '^(#|$)' "$here/expected.tsv" | cut -f1 | sort)
if [ "$rows" != "$listed" ]; then
  echo "FAIL expected.tsv: its rows {$(echo $listed)} are not the output tests' rows {$(echo $rows)}"
  failed=1
fi
required=" P4/inline "
while IFS=$'\t' read -r row query written legs; do
  case "$row" in ''|'#'*) continue ;; esac
  case "$legs" in
    library) required="$required$row/library $row/shared " ;;
    inline) required="$required$row/inline " ;;
    *) echo "FAIL expected.tsv: row $row has legs '$legs', neither library nor inline"; failed=1 ;;
  esac
done < "$here/expected.tsv"

while IFS=$'\t' read -r row query written legs; do
  case "$row" in ''|'#'*) continue ;; esac
  want=$(printf '%s\n' $written | grep -v '^-$' | sort | tr '\n' ' ')
  d=$(mktemp -d)
  if [ "$legs" = inline ]; then
    lib=$row
    cp "output/PrintAssumptionsFunctorWalk_$row.v" "$d/$row.v"
    if (cd "$d" && env -u ROCQ_ASSUMPTIONS_SHARED_DIR rocq c -q -Q . T "$row.v") > "$d/inline.out" 2> "$d/inline.err"; then
      judge "$row" inline "$(names "$lib" "$d/inline.out" | tr '\n' ' ')" "$want"
    else
      judge "$row" inline "exit $?: $(head -n 1 "$d/inline.err")" "$want"
    fi
    rm -rf "$d"
    continue
  fi
  lib=L$row
  sed 's/Print Assumptions [A-Za-z0-9_]*\.//' "output/PrintAssumptionsFunctorWalk_$row.v" > "$d/$lib.v"
  printf 'Require T.%s.\nPrint Assumptions T.%s.%s.\n' "$lib" "$lib" "$query" > "$d/Q.v"
  if ! (cd "$d" && env -u ROCQ_ASSUMPTIONS_SHARED_DIR rocq c -q -Q . T "$lib.v") > "$d/compile.out" 2>&1; then
    judge "$row" library "compile failed: $(head -c 300 "$d/compile.out")" "$want"
    judge "$row" shared "compile failed" "$want"
    rm -rf "$d"
    continue
  fi
  judge "$row" library "$(query "$d" plain -u ROCQ_ASSUMPTIONS_SHARED_DIR)" "$want"
  mkdir "$d/shared"
  printed=$(query "$d" shared ROCQ_ASSUMPTIONS_SHARED_DIR="$d/shared" ROCQ_DEBUG_ASSUMPTIONS_SHARED=1)
  # The shared cache must have run: no line on stderr but its own, none that
  # turns it off, and a walk of at least one object in the fresh directory.
  other=$(grep -v '^\[assumptions-shared\] ' "$d/shared.err")
  walked=$(grep -o 'walked [0-9]*' "$d/shared.err" | awk '{ s += $2 } END { print s + 0 }')
  if [ -n "$other" ] || grep -q -E '^\[assumptions-shared\] off|sharing off' "$d/shared.err" \
     || [ "$walked" -eq 0 ]; then
    printed="the shared cache did not run (walked $walked): $(head -n 1 "$d/shared.err")"
  fi
  judge "$row" shared "$printed" "$want"
  rm -rf "$d"
done < "$here/expected.tsv"

d=$(mktemp -d)
cp "$here/PrintAssumptionsFunctorWalk_P4.v" "$d/P4.v"
if (cd "$d" && env -u ROCQ_ASSUMPTIONS_SHARED_DIR rocq c -q -Q . T P4.v) > "$d/P4.out" 2> "$d/P4.err"; then
  p4=$(names P4 "$d/P4.out" | tr '\n' ' ')
else
  p4="exit $?: $(head -n 1 "$d/P4.err")"
fi
case "$p4" in
  'R.q '|'Y.p ') p4_want=$p4 ;;
  *) p4_want="exactly one of R.q, Y.p" ;;
esac
judge P4 inline "$p4" "$p4_want"
rm -rf "$d"

for key in $required; do
  case "$judged" in
    *" $key "*) ;;
    *) echo "FAIL ${key%/*} ${key#*/}: not judged"; failed=1 ;;
  esac
done
for key in $judged; do
  case "$required" in
    *" $key "*) ;;
    *) echo "FAIL ${key%/*} ${key#*/}: not a case of the output tests"; failed=1 ;;
  esac
done
echo "cases required: $(echo $required | wc -w)"
echo "cases judged: $(echo $judged | wc -w)"
[ "$failed" = 0 ]
