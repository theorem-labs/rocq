#!/usr/bin/env bash
# Print Assumptions follows functor applications through the libraries a
# file requires, as it does inside the file. Each row has an output test
# output/PrintAssumptionsFunctorWalk_<row>.v and one line in expected.tsv:
# the row and the axioms it must name. The output test's own text, which
# must hold the word Assumptions or Dependencies exactly once, in one Print
# Assumptions sentence, gives the constant it queries and the row's legs: a
# row whose sentence is followed by the End of an open module or functor is
# "inline", every other row is "library".
#
# A "library" row is compiled without its Print Assumptions sentence as the
# library T.L<row>, then queried from a second file twice: once plainly, and
# once with ROCQ_ASSUMPTIONS_SHARED_DIR set to a fresh directory, where the
# shared cache of Print Assumptions (vernac/assumptionsShared.ml) must start
# and walk the objects itself. An "inline" row queries inside an open module
# or functor, which no other file can do, so its own file is compiled, with
# its sentence.
#
# Every file the script compiles starts with Set Default Timeout 60.,
# Rocq's own bound on each command of the file (each sentence of a library
# or an inline row, the Require, the query), which stops no process: a
# command that reaches the limit fails its case with the limit's reason.
# In a copy of a file of the tree (each library, each inline row's copy,
# P4's copy) the bound and one space come before that file's first line,
# on the same line, so a line that a FAIL reason names in the copy is the
# same line of the file in the tree (on line 1, the characters that a reason
# names count from the start of the bound). The second file, which the
# script writes itself, holds the bound, the Require and the query on its
# lines 1, 2 and 3. The files in the tree hold no bound. Each query must
# exit 0 and name exactly the axioms of expected.tsv, compared as sets
# without the library prefix.
#
# Each case gives one line, the first of these whose condition holds:
#
#   FAIL <row> library: the compile reached the 60 s limit at <location>
#   FAIL <row> shared: the compile reached the 60 s limit at <location>
#       the compile of the library T.L<row> exits 1 with a line exactly
#       "Error: Timeout!", the error Rocq prints when the bound stops a
#       command; <location> is the line before it, where Rocq names the
#       command it stopped;
#   FAIL <row> library: compile failed: <first 300 bytes of its output>
#   FAIL <row> shared: compile failed
#       the compile of the library exits non-zero for any other reason
#       (its output on one line);
#   FAIL <row> <leg>: the query reached the 60 s limit at <location>
#       the compile of the file that holds the query (the second file, the
#       inline row's copy, P4's copy) exits 1 with a stderr line exactly
#       "Error: Timeout!"; <location>, the line before it, names the command
#       the bound stopped, which may be the Require or an earlier sentence;
#   FAIL <row> <leg>: exit <n>: <first stderr line>
#       it exits <n>, not 0, for any other reason;
#   FAIL <row> <leg>: unreadable
#       stdout is no answer of Print Assumptions (see names below);
#   FAIL <row> shared: the shared cache did not run (walked <n>): <...>
#       stderr holds a line that is not the shared cache's, or one that
#       turns the cache off, or the cache walked no object;
#   FAIL <row> <leg>: printed {<names>}, written {<names>}
#       the query names other axioms than expected.tsv;
#   ok <row> <leg>
#       the query names exactly the axioms of expected.tsv.
#
# P4 queries inside the functor whose parameter is one of the arguments,
# before the functor ends: it must name exactly one assumption, R.q or Y.p,
# and neither Za.a nor Zb.b.
#
# The rows, and which of them are inline, are pinned in this script, not
# read from the files, so that deleting a row's output test and its line of
# expected.tsv together fails instead of leaving the test with fewer cases.
# The pin gives the required cases: each row's legs and P4's one. A judged
# case that is not required, a required case not judged or a case judged
# twice fails, and so does an output test whose row is not pinned.

export PATH=$BIN:$PATH
export LC_ALL=C
# Only the shared leg sets this variable.
unset ROCQ_ASSUMPTIONS_SHARED_DIR

here=misc/print-assumptions-functor-walk
# A Print Assumptions sentence, as this test reads, counts and removes it.
sentence='Print Assumptions [A-Za-z0-9_]*[.]'
# The limit of each command of every file the script compiles, in seconds,
# and the bound, the text that starts each such file (see the header).
limit=60
bound="Set Default Timeout $limit."
# [bounded <file>]: <file> after the bound and one space, on its line 1, so
# each line of <file> keeps its number (see the header).
bounded() { printf '%s ' "$bound"; cat "$1"; }
failed=0
judged=" "
# The pin: the rows, and of them the inline ones. P4 is no row but the one
# case P4/inline. A library row has the cases <row>/library and
# <row>/shared, an inline row the case <row>/inline.
pinned="T01 T02 T03 T04 T05 T06 T07 T08 T09 T10 T11 T12 T13 T14 T15"
pinned="$pinned P1 P2 P3 P5 P6 P7 P8 P9 P10 P11 P12 P13 P14 P15 P16 P20"
inline_rows="P10 P11 P12 P13"
required=" P4/inline "
for row in $pinned; do
  case " $inline_rows " in
    *" $row "*) required="$required$row/inline " ;;
    *) required="$required$row/library $row/shared " ;;
  esac
done

# [names <lib> <file>]: the sorted names of a Print Assumptions answer on
# stdout <file>, each without the prefix "T.<lib>." or "<lib>.", on one
# line, each followed by a space. The answer is exactly "Closed under the
# global context" (no names), or "Axioms:" followed by one or more "<name> :
# <type>" lines. Anything else is unreadable: names prints nothing and
# returns 1.
names() {
  if [ "$(cat "$2")" = "Closed under the global context" ]; then
    return 0
  fi
  if [ "$(head -n 1 "$2")" != "Axioms:" ] || [ "$(wc -l < "$2")" -lt 2 ] \
     || tail -n +2 "$2" | grep -q -v -E '^[^ ]+ : .+$'; then
    return 1
  fi
  tail -n +2 "$2" \
    | sed -e 's/^\([^ ]*\) : .*/\1/' -e "s/^T\.$1\.//" -e "s/^$1\.//" | sort \
    | tr '\n' ' '
}

# [judge <row> <leg> <status> <printed> <written>]: one ok or FAIL line, and
# the case recorded as judged. Callers pass query's status and output, or 1
# with a reason of their own (a library compile that reached the limit or
# failed, a shared cache that did not run): with status 0, <printed> is the
# names, compared with <written>; with status 1, it is the reason the case
# fails.
judge() {
  case "$judged" in
    *" $1/$2 "*) echo "FAIL $1 $2: judged twice"; failed=1; return ;;
  esac
  judged="$judged$1/$2 "
  if [ "$3" != 0 ]; then
    echo "FAIL $1 $2: $4"
    failed=1
  elif [ "$4" = "$5" ]; then
    echo "ok $1 $2"
  else
    echo "FAIL $1 $2: printed {$4}, written {$5}"
    failed=1
  fi
}

# [limited <rc> <file>]: when rocq exited 1 with a line exactly "Error:
# Timeout!" in <file>, the error Rocq prints when the bound stops a command,
# prints the line before it, where Rocq names the stopped command, and
# returns 0; else returns 1.
limited() {
  [ "$1" = 1 ] && grep -q -x -F 'Error: Timeout!' "$2" \
    && awk '$0 == "Error: Timeout!" { print prev; exit } { prev = $0 }' "$2"
}

# [query <dir> <file> <lib> <label> [env...]]: compiles <file> in <dir> with
# the given environment, stdout to <label>.out and stderr to <label>.err.
# When rocq exits 0 with an answer, it prints the answer's names (see names)
# and returns 0. Else it returns 1 and prints the reason: "the query reached
# the <limit> s limit at <location>" (see limited), "exit <n>: <first stderr
# line>" for any other failure of rocq, or "unreadable".
query() {
  local d=$1 file=$2 lib=$3 label=$4 rc at; shift 4
  (cd "$d" && env "$@" rocq c -q -Q . T "$file") > "$d/$label.out" 2> "$d/$label.err"
  rc=$?
  if at=$(limited "$rc" "$d/$label.err"); then
    echo "the query reached the $limit s limit at $at"
  elif [ "$rc" != 0 ]; then
    echo "exit $rc: $(head -n 1 "$d/$label.err")"
  elif names "$lib" "$d/$label.out"; then
    return 0
  else
    echo unreadable
  fi
  return 1
}

# [library_legs <row> <constant> <want>]: the plain and the shared leg of a
# library row.
library_legs() {
  local row=$1 constant=$2 want=$3 lib=L$1 d rc at why why_shared printed status other walked
  d=$(mktemp -d)
  bounded "output/PrintAssumptionsFunctorWalk_$row.v" | sed "s/$sentence//" > "$d/$lib.v"
  printf '%s\nRequire T.%s.\nPrint Assumptions T.%s.%s.\n' \
    "$bound" "$lib" "$lib" "$constant" > "$d/Q.v"
  (cd "$d" && rocq c -q -Q . T "$lib.v") > "$d/compile.out" 2>&1
  rc=$?
  if [ "$rc" != 0 ]; then
    if at=$(limited "$rc" "$d/compile.out"); then
      why="the compile reached the $limit s limit at $at"
      why_shared=$why
    else
      why="compile failed: $(head -c 300 "$d/compile.out" | tr '\n' ' ')"
      why_shared="compile failed"
    fi
    judge "$row" library 1 "$why" "$want"
    judge "$row" shared 1 "$why_shared" "$want"
    rm -rf "$d"
    return
  fi
  printed=$(query "$d" Q.v "$lib" plain)
  judge "$row" library $? "$printed" "$want"
  mkdir "$d/shared"
  printed=$(query "$d" Q.v "$lib" shared ROCQ_ASSUMPTIONS_SHARED_DIR="$d/shared" ROCQ_DEBUG_ASSUMPTIONS_SHARED=1)
  status=$?
  # A query that answered must show that the shared cache ran: no line on
  # stderr but its own, none that turns it off, and a walk of at least one
  # object in the fresh directory. A query that did not keeps its reason.
  if [ "$status" = 0 ]; then
    other=$(grep -v '^\[assumptions-shared\] ' "$d/shared.err")
    walked=$(grep -o 'walked [0-9]*' "$d/shared.err" | awk '{ s += $2 } END { print s + 0 }')
    if [ -n "$other" ] || grep -q -E '^\[assumptions-shared\] off|sharing off' "$d/shared.err" \
       || [ "$walked" -eq 0 ]; then
      printed="the shared cache did not run (walked $walked): $(head -n 1 "$d/shared.err")"
      status=1
    fi
  fi
  judge "$row" shared "$status" "$printed" "$want"
  rm -rf "$d"
}

# [inline_leg <row> <want>]: an inline row, compiled as it is after the
# bound.
inline_leg() {
  local row=$1 want=$2 d printed
  d=$(mktemp -d)
  bounded "output/PrintAssumptionsFunctorWalk_$row.v" > "$d/$row.v"
  printed=$(query "$d" "$row.v" "$row" inline)
  judge "$row" inline $? "$printed" "$want"
  rm -rf "$d"
}

while IFS=$'\t' read -r row written; do
  case "$row" in ''|'#'*) continue ;; esac
  want=$(printf '%s\n' $written | grep -v '^-$' | sort | tr '\n' ' ')
  v=output/PrintAssumptionsFunctorWalk_$row.v
  constant=$(grep -o "$sentence" "$v" | sed 's/^Print Assumptions //; s/\.$//')
  # The word Assumptions or Dependencies exactly once, so that no query of
  # the walk in another form, on another line or the same one, goes unjudged.
  if [ "$(grep -o -w -E 'Assumptions|Dependencies' "$v" | wc -l)" != 1 ] \
     || [ "$(printf '%s\n' "$constant" | grep -c .)" != 1 ]; then
    echo "FAIL $row: $v must hold the word Assumptions or Dependencies" \
      "exactly once, in one Print Assumptions sentence"
    failed=1
  elif awk -v s="$sentence" '$0 ~ s { found = 1; next } found && NF { print; exit }' "$v" \
       | grep -q '^ *End '; then
    inline_leg "$row" "$want"
  else
    library_legs "$row" "$constant" "$want"
  fi
done < "$here/expected.tsv"

# An output test whose row is not pinned fails, even with no line in
# expected.tsv to run it.
outputs=$(cd output && ls PrintAssumptionsFunctorWalk_*.v \
  | sed 's/^PrintAssumptionsFunctorWalk_\(.*\)\.v$/\1/')
for row in $outputs; do
  case " $pinned " in
    *" $row "*) ;;
    *) echo "FAIL $row: an output test of no pinned row"; failed=1 ;;
  esac
done

# P4, compiled as it is after the bound.
d=$(mktemp -d)
bounded "$here/PrintAssumptionsFunctorWalk_P4.v" > "$d/P4.v"
p4=$(query "$d" P4.v P4 P4)
p4_status=$?
case "$p4" in
  'R.q '|'Y.p ') p4_want=$p4 ;;
  *) p4_want="exactly one of R.q, Y.p" ;;
esac
judge P4 inline "$p4_status" "$p4" "$p4_want"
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
    *) echo "FAIL ${key%/*} ${key#*/}: not a case of the matrix"; failed=1 ;;
  esac
done
echo "cases required: $(echo $required | wc -w)"
echo "cases judged: $(echo $judged | wc -w)"
[ "$failed" = 0 ]
