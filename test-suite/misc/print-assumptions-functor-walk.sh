#!/usr/bin/env bash
# Print Assumptions follows functor applications through the libraries a
# file requires, as it does inside the file. For each output test
# output/PrintAssumptionsFunctorWalk_<row>.v listed in expected.tsv, this
# compiles the file without its Print Assumptions sentence as the library
# T.L<row>, then queries it from a second file twice: once plain and once with
# ROCQ_ASSUMPTIONS_SHARED_DIR set to a fresh directory. Each query must name
# exactly the axioms of expected.tsv, compared as sets without the library
# prefix.
#
# P4 queries inside the functor whose parameter is one of the arguments,
# before the functor ends: it must name exactly one assumption, R.q or Y.p,
# and neither Za.a nor Zb.b.

export PATH=$BIN:$PATH
export LC_ALL=C

here=misc/print-assumptions-functor-walk
required=0
passed=0

# [names <lib> <file>]: the sorted names under "Axioms:" in <file>, each
# without the prefix "T.<lib>." or "<lib>.", one per line; "unreadable" when
# the file holds neither "Axioms:" nor "Closed under the global context".
names() {
  if grep -q '^Axioms:$' "$2"; then
    sed -n '/^Axioms:$/,/^$/p' "$2" | sed -n 's/^\([^ ]*\) : .*/\1/p' \
      | sed -e "s/^T\.$1\.//" -e "s/^$1\.//" | sort
  elif grep -q '^Closed under the global context$' "$2"; then
    :
  else
    echo unreadable
  fi
}

# [judge <row> <leg> <printed> <written>]: one ok or FAIL line.
judge() {
  required=$((required + 1))
  if [ "$3" = "$4" ]; then
    passed=$((passed + 1))
    echo "ok $1 $2"
  else
    echo "FAIL $1 $2: printed {$3}, written {$4}"
  fi
}

while IFS=$'\t' read -r row query written; do
  case "$row" in ''|'#'*) continue ;; esac
  lib=L$row
  want=$(printf '%s\n' $written | grep -v '^-$' | sort | tr '\n' ' ')
  d=$(mktemp -d)
  sed 's/Print Assumptions [A-Za-z0-9_]*\.//' "output/PrintAssumptionsFunctorWalk_$row.v" > "$d/$lib.v"
  printf 'Require T.%s.\nPrint Assumptions T.%s.%s.\n' "$lib" "$lib" "$query" > "$d/Q.v"
  if ! (cd "$d" && rocq c -q -Q . T "$lib.v") > "$d/compile.out" 2>&1; then
    judge "$row" library "compile failed: $(head -c 300 "$d/compile.out")" "$want"
    judge "$row" shared "compile failed" "$want"
    rm -rf "$d"
    continue
  fi
  (cd "$d" && rocq c -q -Q . T Q.v) > "$d/plain.out" 2>&1
  judge "$row" library "$(names "$lib" "$d/plain.out" | tr '\n' ' ')" "$want"
  mkdir "$d/shared"
  (cd "$d" && ROCQ_ASSUMPTIONS_SHARED_DIR="$d/shared" rocq c -q -Q . T Q.v) > "$d/shared.out" 2>&1
  judge "$row" shared "$(names "$lib" "$d/shared.out" | tr '\n' ' ')" "$want"
  rm -rf "$d"
done < "$here/expected.tsv"

d=$(mktemp -d)
cp "$here/PrintAssumptionsFunctorWalk_P4.v" "$d/P4.v"
(cd "$d" && rocq c -q -Q . T P4.v) > "$d/P4.out" 2>&1
p4=$(names P4 "$d/P4.out" | tr '\n' ' ')
case "$p4" in
  'R.q '|'Y.p ') judge P4 inline "$p4" "$p4" ;;
  *) judge P4 inline "$p4" "exactly one of R.q, Y.p" ;;
esac
rm -rf "$d"

echo "cases required: 45"
echo "cases passed: $passed"
[ "$required" = 45 ] && [ "$passed" = 45 ]
