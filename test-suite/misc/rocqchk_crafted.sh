#!/usr/bin/env bash
# rocqchk must end a crafted .vo file in a clean refusal: exit 1 and the line
#
#   Fatal Error: User error: Corrupted file "<file>": library <l>, segment <s>: <reason>. Try to rebuild it.
#
# where stock ends in an anomaly (exit 129), a Failure, a signal, an out-of-memory or bytes copied raw from the
# file, and an honest file must check as it does in stock. Each row of misc/rocqchk_crafted/cases.tsv is one case:
#
#   W1, W2    an opaque proof's index outside its table, a handle that names a table no library holds (O*, WK-*),
#             at -j 1 and in a worker at -j 2, through -o, -statement-report (W3, W4) and -compare, and through a
#             forged delta-resolver equivalence (O5-dual: the refusal names the user name and the canonical one)
#   W5, W6    a dependency cycle (D1-D3, D9) and a dependency named by the empty path (D7)
#   W7, W13   a missing segment (S1-S3, S8), with coqc's and rocq native-precompile's refusal (C1-C10)
#   W8        a negative segment position (S6), an unreadable position at or past EOF (S7-maxpos, S7-maxeof,
#             S7-atend), and a sparse hole whose read overflows the file offset (S7-hole)
#   W9        the table of segments: name lengths, the reader's errors (T1-T13)
#   W10       a summary that is not a record of 5 fields (P1-P3)
#   W11       escaped and bounded texts (P4-P6, N2, N3, WK-*, the long chains and names)
#   W12       Validate's refusal, its `Context:` dump kept as in stock (V1-V5)
#   W14       a worker's read of a table that the main process hashed: its seek or its read fails (W14-*, two
#             cases this script runs itself, before the rows)
#   H         controls: honest files and the refusals stock already makes with exit 1, as in stock
#
# routes rec (the client with its closure), norec, dep (the forged library a dependency), depval, admit, and chal
# (the forged files as the challenge of a -compare run), at -j 1, 2 and 16. For a REF row the judge reads the exit
# status, the whole refusal line with the tree's absolute path, the row's extras (no `Statement report` warning,
# no verdict file, the -j 2 worker's line and the main process's `Worker process PID exited with code 1`), and
# the refusal holds only 0x0A and 0x20-0x7E apart from the path; runner.py documents each check.
#
# This script makes the trees: the honest fixtures of rocqchk_crafted/src/ (in each ORDER; their .vo files hold the
# source positions that V4's Context dump prints, so an edit of a fixture keeps its byte layout), the 120-library
# ring, the long-named n1 and wk<n> libraries written here, the inputs of the reproducer, rebuilt by its own
# make_inputs.py and recdep.ml (rocqchk_crafted/repro/, from
# bet2469-preexisting-repro.tar.gz, sha256 ab4cc2d3446f25526690a15e67d1e86ad676b8c853c50bbd9e5942dd895eec0c,
# whose README.md has sha256 b51c6bd922da83e8aa1b1f9aa3659617d3a4a6e855d6f011d87968be5e1c8fdc), then each
# forged tree, a copy of an honest one whose .vo files rocqchk_crafted/edit.ml (values, through
# misc/rocqchk_forge_lib.ml) or rocqchk_crafted/vot.py (header and table of segments) rewrites.
# Missing/unmade trees and failed setup exit 2, not defect-sensitive exit 1. Native/sparse prerequisites may
# print `skipped <id>` only in the default non-release run. ROCQCHK_CRAFTED_NO_SKIP=1 or
# ROCQCHK_CRAFTED_STRICT_ENV=1 forbids these skips. Unset ROCQCHK_CRAFTED_PROFILE keeps all strict candidate
# predicates; `baseline-b` runs the same rows with runner.py's source-derived common oracle, and W14 drops
# only its changed-file diagnostic check. runner.py --select rejects empty/unknown profiles before setup.
#
# Outputs stay in misc/rocqchk_crafted.out, or ROCQCHK_CRAFTED_OUT when set (empty/unwritable is setup failure).
# Each executed case retains argv, cwd, raw output, exit and any verdict; W14 also retains its window.
# trees.log, runs.tsv, profile.txt and summary.json retain setup/behavior/regression classifications.
# The final `cases: <run> run, <ok> ok, <seconds> s` counts table rows only. Run from test-suite/, as the misc
# rule of test-suite/Makefile runs it. No candidate-only unit-test target is compiled here.

TS=$(pwd)
H=$TS/misc/rocqchk_crafted
# This validation precedes BIN discovery, temporary directories, fixture compilation and checker execution.
PROFILE=$(python3 -B "$H/runner.py" --select) || exit 2
O=${ROCQCHK_CRAFTED_OUT-"$TS/misc/rocqchk_crafted.out"}
python3 -B "$H/runner.py" --init-output "$O" || exit 2
O=$(cd "$O" && pwd -P) || exit 2
LOG=$O/trees.log
setup_failure() {
  echo "rocqchk_crafted: SETUP FAILURE: $*" >&2
  exit 2
}
[ -f misc/rocqchk_forge_lib.ml ] || setup_failure "run it from test-suite/ with rocqchk_forge_lib.ml present"
: "${BIN:=$(dirname "$(command -v rocq)")/}"
BINDIR=$(cd "$BIN" && pwd) || setup_failure "no directory $BIN"
RQ=$BINDIR/rocq
RC=$BINDIR/rocqchk
[ -x "$RQ" ] && [ -x "$RC" ] || setup_failure "rocq or rocqchk is unavailable"
command -v ocaml > /dev/null || setup_failure "ocaml is unavailable"
start=$(date +%s)
W=$(mktemp -d) && W=$(cd "$W" && pwd -P) || setup_failure "mktemp -d failed"
SPARSE=
trap 'rm -rf "$W"; if [ -n "$SPARSE" ]; then rm -rf "$SPARSE"; fi' EXIT
TR=$W/trees
mkdir -p "$TR" || setup_failure "cannot create fixture directory"
# Huge sparse files must be on tmpfs, not the ordinary trees' overlay filesystem.
sparse_why=
if [ "$(stat -f -c %T /dev/shm 2>> "$LOG")" != tmpfs ]; then
  sparse_why="/dev/shm is not an available tmpfs"
elif ! SPARSE=$(mktemp -d /dev/shm/rocqchk-crafted.XXXXXX 2>> "$LOG"); then
  sparse_why="cannot create a private directory on /dev/shm"
fi

# status <tree> <text>: "honest", "ok: <verified lines>", "FAILED: <why>" or "skipped: <filesystem reason>"
status() {
  echo "$2" > "$TR/$1/forge.status"
  case $2 in FAILED*) echo "note: tree $1 was not made ($LOG)" ;; esac
}
made() { grep -q -e '^honest$' -e '^ok:' "$TR/$1/forge.status" 2> /dev/null; }
clean_aux() { find "$1" \( -name '*.glob' -o -name '.*.aux' -o -name '*.vos' -o -name '*.vok' \) -delete; }
# compiled <tree> <file.v>...: compile the files in that order in the tree, bound to T, and record its status
compiled() {
  local t=$1 f
  shift
  if ( cd "$TR/$t" && for f in "$@"; do "$RQ" c -q -native-compiler no -R . T "$f" || exit 1; done ) \
       >> "$LOG" 2>&1; then
    clean_aux "$TR/$t"
    status "$t" honest
  else
    status "$t" "FAILED: it does not compile"
  fi
}

# The honest fixtures. A missing/empty source that prevents a fixture from compiling is setup failure.
for fam in c5 c5s c5a c5as c5u c5d c3 chain diamond; do
  mkdir -p "$TR/$fam"
  cp "$H/src/$fam/"*.v "$TR/$fam/" 2>> "$LOG"
  mapfile -t order < "$H/src/$fam/ORDER"
  compiled "$fam" "${order[@]/%/.v}"
done
# ring: L000 requires L001, ..., L118 requires L119; the forger makes L119 require L000, a cycle of 120 libraries
# whose chain of names is longer than 1,024 bytes
mkdir -p "$TR/ring"
printf 'Definition l := Prop.\n' > "$TR/ring/L119.v"
for i in $(seq 118 -1 0); do
  printf 'Require T.L%03d.\nDefinition l := T.L%03d.l.\n' $((i + 1)) $((i + 1)) > "$TR/ring/$(printf 'L%03d' "$i").v"
done
compiled ring $(for i in $(seq 119 -1 0); do printf 'L%03d.v ' "$i"; done)
# n1: an honest library whose name is 1,058 bytes, T.<210 a>.<210 b>.<210 c>.<210 d>.<210 e>.X (each component
# under the 255 bytes of a file name), and its client T.Y
d5=$(for c in a b c d e; do printf "$c%.0s" $(seq 210); printf /; done)
d5=${d5%/}
mkdir -p "$TR/n1/$d5"
printf 'Definition x := Prop.\n' > "$TR/n1/$d5/X.v"
ln="T.${d5//\//.}.X"
printf 'Require %s.\nDefinition y := %s.x.\n' "$ln" "$ln" > "$TR/n1/Y.v"
compiled n1 "$d5/X.v" Y.v
# wk<n>: X's opaque constant is named so that T.X.<name> is n bytes (n = 1023, 1024, 1025; the name is q, then
# alpha, two bytes of UTF-8, then a's), for the worker's line `while checking the opaque proof of <name>.`
for n in 1023 1024 1025; do
  lab=$'q\xce\xb1'$(printf 'a%.0s' $(seq $((n - 7))))
  mkdir -p "$TR/wk$n"
  printf 'Theorem %s : Type. Proof. exact Prop. Qed.\nDefinition s : Type := %s.\n' "$lab" "$lab" > "$TR/wk$n/X.v"
  compiled "wk$n" X.v
done
# The reproducer's inputs, rebuilt by its own make_inputs.py (which compiles repro/src/ and runs
# recdep.ml, both from test-suite/)
REP=$W/repro/out
reprows=(honest r1-emptytable r2-recdep r3-noopq r3-nosum r4-namelen-neg r5-sum-is-opq r5-sum-is-lib)
if python3 "$H/repro/make_inputs.py" "$RQ" "$REP" >> "$LOG" 2>&1; then
  for row in "${reprows[@]}"; do
    mkdir -p "$TR/rep-$row"
    cp "$REP/inputs/$row/"*.vo "$TR/rep-$row/"
    if [ "$row" = honest ]; then status rep-honest honest; else status "rep-$row" "ok: make_inputs.py row $row"; fi
  done
else
  for row in "${reprows[@]}"; do
    mkdir -p "$TR/rep-$row"
    status "rep-$row" "FAILED: make_inputs.py failed"
  done
fi

# forged <tree> <base tree> <command>...: copy the base tree to <tree> and run the command here (test-suite/),
# @D@ being the tree; the tree is made when the command exits 0 and prints a `verified` line.
E=$H/edit.ml
V=$H/vot.py
forged() {
  local t=$1 base=$2 rc x args=() out=$W/forge.out
  shift 2
  rm -rf "${TR:?}/$t"
  mkdir -p "$TR/$t"
  if ! made "$base"; then
    status "$t" "FAILED: its base tree $base was not made"
    return
  fi
  cp -a "$TR/$base/." "$TR/$t/" && rm -f "$TR/$t/forge.status"
  for x in "$@"; do args+=("${x//@D@/$TR/$t}"); done
  "${args[@]}" > "$out" 2>&1
  rc=$?
  { printf '=== %s: %s\n' "$t" "${args[*]}"; cat "$out"; printf '=== exit %s\n' "$rc"; } >> "$LOG"
  if [ "$rc" = 0 ] && grep -q -a '^verified' "$out"; then
    status "$t" "ok: $(grep -a '^verified' "$out" | tr -d '\000' | tr '\n' ' ' | head -c 1500)"
  else
    status "$t" "FAILED: the forger failed"
  fi
}
# redigested <tree> <base tree> <edit>...: forged, the edit.ml command <edit> on X.vo, then Client.vo redigested
# against the new X.vo (the sh -c string joins the edit's words with single spaces)
redigested() {
  local t=$1 b=$2
  shift 2
  forged "$t" "$b" sh -c "ocaml '$E' $* && ocaml '$E' redigest @D@/Client.vo @D@/X.vo T.X"
}
# sparse <tree> <segment> <position>: copy only the small honest c5 tree, edit its position, then extend X.vo.
# Position and file length change no library payload, so Client.vo needs no new digest.
sparse() {
  local t=$1 s=$2 pos=$3 rc out=$W/forge.out
  mkdir -p "$TR/$t"
  if ! made c5 || [ ! -f "$TR/c5/X.vo" ] || [ ! -f "$TR/c5/Client.vo" ]; then
    status "$t" "FAILED: its base tree c5 was not made"
    return
  fi
  if [ -n "$sparse_why" ]; then
    status "$t" "skipped: $sparse_why"
    return
  fi
  if ! mkdir "$SPARSE/$t" || ! cp -a "$TR/c5/." "$SPARSE/$t/"; then
    status "$t" "FAILED: cannot copy its base tree c5"
    return
  fi
  rmdir "$TR/$t" && ln -s "$SPARSE/$t" "$TR/$t" || {
    mkdir -p "$TR/$t"
    status "$t" "FAILED: cannot link its sparse tree"
    return
  }
  python3 "$V" sparse "$TR/$t/X.vo" "$s" "$pos" 9223372036854775806 > "$out" 2>&1
  rc=$?
  { printf '=== %s: sparse %s %s\n' "$t" "$s" "$pos"; cat "$out"; printf '=== exit %s\n' "$rc"; } >> "$LOG"
  if [ "$rc" = 0 ] && grep -q -a '^verified sparse:' "$out"; then
    status "$t" "ok: $(cat "$out")"
  elif [ "$rc" = 3 ]; then
    status "$t" "skipped: filesystem refused sparse extension"
  else
    status "$t" "FAILED: the forger failed"
  fi
}
# W1: an opaque index outside its table (c3: three proofs, its table cut to 2, q2's index 2 = the length)
forged o2 c3 ocaml "$E" table @D@/X.vo @D@/X.vo cut 2
forged o3 c5 ocaml "$E" handle @D@/X.vo @D@/X.vo q index 1001
forged o4 c5 ocaml "$E" handle @D@/X.vo @D@/X.vo q index -1
forged o4max c5 ocaml "$E" handle @D@/X.vo @D@/X.vo q index max
forged o4min c5 ocaml "$E" handle @D@/X.vo @D@/X.vo q index min
forged o4p c5 ocaml "$E" handle @D@/X.vo @D@/X.vo q index 2
forged o7 c5 ocaml "$E" table @D@/X.vo @D@/X.vo cut 0
forged o6 c5s ocaml "$E" table @D@/X.vo @D@/X.vo cut 0
forged o10 c5 ocaml "$E" table @D@/X.vo @D@/X.vo none 0
forged o7u c5u ocaml "$E" table @D@/X.vo @D@/X.vo cut 0
for n in 1023 1024 1025; do forged "wk$n-cut" "wk$n" ocaml "$E" table @D@/X.vo @D@/X.vo cut 0; done
# nonempty tables on the report, compare and -o routes (Client redigested: the admitted X's library changed)
redigested o3r c5 handle @D@/X.vo @D@/X.vo q index 1001
redigested o4r c5 handle @D@/X.vo @D@/X.vo q index -1
redigested o6neg c5s mhandle @D@/X.vo @D@/X.vo M q index -1
redigested o6eq c5s mhandle @D@/X.vo @D@/X.vo M q index 1
redigested o6far c5s mhandle @D@/X.vo @D@/X.vo M q index 1001
# W2: a handle that names a library no loaded library holds (Client redigested for the admitted report rows)
redigested o5 c5 handle @D@/X.vo @D@/X.vo q dp T.Nope
forged o5long c5 ocaml "$E" handle @D@/X.vo @D@/X.vo q dp "T.{ctl:1048576}"
redigested o5a c5a handle @D@/X.vo @D@/X.vo q dp T.Nope
redigested o5as c5as mhandle @D@/X.vo @D@/X.vo M q dp T.Nope
redigested o5s c5s mhandle @D@/X.vo @D@/X.vo M q dp T.Nope
# W2 through a handle whose library is not a library name (a 16-byte NUL string, tag 252, not a list): Validate
# refuses it on a validated route, so only the dependency route (X a dependency of the checked Client, -o reading
# its sealed M.q) reaches the is_dirpath guards (without them, LibraryOrdered.compare's List.rev segfaults)
redigested o5n c5s mhandle @D@/X.vo @D@/X.vo M q dpraw 16
# W2 through a forged delta-resolver equivalence (c5d): the admitted Holder's root resolver gives q the canonical
# name T.Target.q and q's handle names T.Nope. Holder's one mention of q, s := q, then names that pair too, as
# Typeops.check_constant requires once the resolver says so: edit.ml equiv is told the mention set (s) and refuses
# unless it renames exactly that. Client is compiled again against that Holder.vo (a redigested client would lose
# the pair), so that its `use` names the pair the compiler reads through the resolver (cterm prints it).
# First, two negative controls of equiv on c5d's honest files, wired as every forger check is (a `verified` line in
# the tree's forge command, so that a control that does not refuse leaves o5d unmade and the O5-dual rows are setup
# failures): equiv must refuse Target.vo, whose terms name no T.Target.q to rename (zero mentions), and Holder.vo
# when t is claimed as the mention (s is the one it would rename): exit non-zero, its `equiv: refused` line, and no
# file written.
# coqc runs in a subshell in the tree: edit.ml's #use is relative to test-suite/.
equiv_refused() { # <file> <claimed mentions> <control>
  local f=$1 mentions=$2 control=$3 dst=$W/o5d-control-$3.vo log
  if log=$(ocaml "$E" equiv "$f" "$dst" q T.Target "$mentions" 2>&1); then
    printf '%s\nequiv accepted the %s control\n' "$log" "$control"
    return 1
  fi
  printf '%s\n' "$log"
  case $log in
    *"equiv: refused, nothing written: "*) ;;
    *) echo "equiv failed the $control control without its refusal"; return 1 ;;
  esac
  if [ -e "$dst" ]; then
    echo "equiv wrote $dst in the $control control"
    return 1
  fi
  echo "verified equiv refuses the $control control: ${f##*/} with the mentions $mentions claimed"
}
o5d_forge() { # <tree>
  local d=$1
  equiv_refused "$d/Target.vo" s zero-mentions && equiv_refused "$d/Holder.vo" t unexpected-mention \
    && ocaml "$E" handle "$d/Holder.vo" "$d/Holder.vo" q dp T.Nope \
    && ocaml "$E" equiv "$d/Holder.vo" "$d/Holder.vo" q T.Target s \
    && (cd "$d" && "$RQ" c -q -native-compiler no -R . T Client.v && rm -f Client.glob .Client.aux Client.vos Client.vok) \
    && ocaml "$E" cterm "$d/Client.vo" use
}
forged o5d c5d o5d_forge @D@
# W5, W6: the dependency walk
forged d1 c5 ocaml "$E" deps @D@/X.vo @D@/X.vo add T.X @D@/X.vo
forged d3 chain ocaml "$E" deps @D@/C.vo @D@/C.vo add T.A @D@/A.vo
forged d7 c5 ocaml "$E" deps @D@/X.vo @D@/X.vo name ""
forged d9 ring ocaml "$E" deps @D@/L119.vo @D@/L119.vo add T.L000 @D@/L000.vo
forged d7lib c5 ocaml "$E" cdeps @D@/X.vo @D@/X.vo name ""
# W7, W8: the segment lookup and position
forged s2 c5 python3 "$V" rename @D@/X.vo library librarz
forged s2c c5 python3 "$V" rename @D@/X.vo summary summarz
forged s5 c5 python3 "$V" rename @D@/X.vo vmlibrary vmlibrarz
for s in summary library opaques; do
  forged "s6-$s" c5 python3 "$V" position @D@/X.vo "$s" -1
  forged "s6b-$s" c5 python3 "$V" position @D@/X.vo "$s" -2
  forged "s6c-$s" c5 python3 "$V" position @D@/X.vo "$s" -9223372036854775808
  forged "s7-$s" c5 python3 "$V" position @D@/X.vo "$s" end+1000
  # a position past the end of the file and past the largest offset lseek takes (Linux: EINVAL)
  forged "s7max-$s" c5 python3 "$V" position @D@/X.vo "$s" 9223372036854775807
  forged "s9z-$s" c5 python3 "$V" position @D@/X.vo "$s" 0
  forged "s9l-$s" c5 python3 "$V" position @D@/X.vo "$s" end-1
done
# One private tmpfs directory holds all sparse trees; never copy or inspect X.vo in full after extension.
for s in summary library opaques; do
  sparse "s7eof-$s" "$s" 9223372036854775807
  sparse "s7end-$s" "$s" 9223372036854775806
  sparse "s7hole-$s" "$s" end-100
  for offset in 65535 65536 65537 200000; do sparse "s7hole$offset-$s" "$s" "end-$offset"; done
done
forged t7neg2 rep-honest python3 "$V" sumpos @D@/X.vo -2
# W9: the table of segments (the reproducer's honest X.vo and ClX.vo)
forged t2 rep-honest python3 "$V" namelen @D@/X.vo 0 0x80000000
forged t3 rep-honest python3 "$V" namelen @D@/X.vo 0 0x7FFFFFFF
forged t4 rep-honest python3 "$V" namelen-left @D@/X.vo 0 1
forged t5 rep-honest python3 "$V" namelen-left @D@/X.vo 0 0
forged t12 rep-honest python3 "$V" namelen @D@/X.vo 0 0x40000000
forged t6neg rep-honest python3 "$V" count @D@/X.vo 0xFFFFFFFF
forged t6max rep-honest python3 "$V" count @D@/X.vo 0x7FFFFFFF
forged t6zero rep-honest python3 "$V" count @D@/X.vo 0
forged t7neg rep-honest python3 "$V" sumpos @D@/X.vo -1
forged t7past rep-honest python3 "$V" sumpos @D@/X.vo end+100
forged t7hdr rep-honest python3 "$V" sumpos @D@/X.vo 4
forged t7zero rep-honest python3 "$V" sumpos @D@/X.vo 0
forged t7entry rep-honest python3 "$V" sumpos-entry @D@/X.vo 1 4
forged t8pos rep-honest sh -c "python3 '$V' cut @D@/X.vo \$(python3 '$V' table @D@/X.vo | tail -n 1 | cut -f2) pos"
forged t8len rep-honest sh -c "python3 '$V' cut @D@/X.vo \$(python3 '$V' table @D@/X.vo | tail -n 1 | cut -f2) len"
forged t8dig rep-honest sh -c "python3 '$V' cut @D@/X.vo \$(python3 '$V' table @D@/X.vo | tail -n 1 | cut -f2) digest"
forged t8f0 rep-honest python3 "$V" truncate @D@/X.vo 0
forged t8f4 rep-honest python3 "$V" truncate @D@/X.vo 4
forged t8f15 rep-honest python3 "$V" truncate @D@/X.vo 15
forged t10 rep-honest python3 "$V" magic @D@/X.vo 0x12345678
forged t11 rep-honest python3 "$V" version @D@/X.vo 0x12345678
forged t13 rep-honest sh -c "rm @D@/X.vo && mkdir @D@/X.vo && test -d @D@/X.vo && echo 'verified isdir: X.vo is a directory'"
# W10, W11: the summary's version field and representation, and the printed texts
forged p3 rep-honest ocaml "$E" ocaml @D@/X.vo @D@/X.vo imm
forged p3si rep-honest ocaml "$E" sumimm @D@/X.vo @D@/X.vo
forged n1lab n1 sh -c "f=\$(find @D@ -name X.vo) && ocaml '$E' label \"\$f\" \"\$f\" x lit:1x"
forged n1comp n1 sh -c "f=\$(find @D@ -name X.vo) && ocaml '$E' compname \"\$f\" \"\$f\" T.Z"
forged p3b rep-honest ocaml "$E" ocaml @D@/X.vo @D@/X.vo block
forged p3tag rep-honest ocaml "$E" sumtag @D@/X.vo @D@/X.vo 1
forged p3s4 rep-honest ocaml "$E" sumsize @D@/X.vo @D@/X.vo 4
forged p3s6 rep-honest ocaml "$E" sumsize @D@/X.vo @D@/X.vo 6
forged p4 rep-honest ocaml "$E" ocaml @D@/X.vo @D@/X.vo ctl:1048576
forged p4c rep-honest ocaml "$E" ocaml @D@/X.vo @D@/X.vo ctl:40
forged p5 rep-honest ocaml "$E" ocaml @D@/X.vo @D@/X.vo lit:4.14.1
for s in 63 64 65; do forged "p5-$s" rep-honest ocaml "$E" ocaml @D@/X.vo @D@/X.vo "ascii:$s"; done
forged p5empty rep-honest ocaml "$E" ocaml @D@/X.vo @D@/X.vo lit:
forged p6label c5 ocaml "$E" label @D@/X.vo @D@/X.vo s ctl:1048576
for s in 1023 1024 1025; do forged "p6l-$s" c5 ocaml "$E" label @D@/X.vo @D@/X.vo s "ctl:$s"; done
forged p6comp c5 ocaml "$E" compname @D@/X.vo @D@/X.vo "T.{ctl:1048576}"
forged p6clash c5 ocaml "$E" mdname @D@/X.vo @D@/X.vo "T.{ascii:1048576}"
forged p6notfound c5 ocaml "$E" deps @D@/X.vo @D@/X.vo name "T.{ascii:1048576}"
forged p6unmapped c5 ocaml "$E" deps @D@/X.vo @D@/X.vo name "{ascii:1048576}.Y"
forged p6nfu c5 ocaml "$E" deps @D@/X.vo @D@/X.vo name $'T.{lit:\xce\xb1\xce\xb2\xce\xb3}'
forged p6bad8 c5 ocaml "$E" label @D@/X.vo @D@/X.vo s bad8:1048576
# W12: Validate (the reproducer's row 5 shapes are read validated from rep-r5-*)
forged v2 c5 python3 "$V" wrongtype @D@/X.vo opaques library
forged v3 c5 python3 "$V" wrongtype @D@/X.vo library summary
forged v4 c5 python3 "$V" wrongtype @D@/X.vo summary library
# the coqc client, beside each tree a coqc row reads
for t in s2 s2c s5 rep-r3-noopq rep-r3-nosum t2 c5 o7; do cp "$H/src/use/Use.v" "$TR/$t/"; done

# W14: a worker's read of a table that the main process hashed (CheckLibrary.read_opaque_table). At -j 2 the main
# process hashes c5's X table when it interns X, and a worker reads it again. Each process that reads it stops
# first (ROCQCHK_OPAQUE_AT, the window of misc/rocqchk_lazyopaque.sh) until the window's `go` is there, for at most
# a minute. While a worker waits there, X.vo is replaced:
#   seek  by a FIFO with a writer held open: the worker's open succeeds and its seek fails (ESPIPE);
#   read  by a directory: the worker's open and seek succeed and its read fails (EISDIR).
# No `go` is made, so the worker goes on after its minute, fails, and must exit with code 1.
# X.vo is restored before `go`, including when the main process also stops at the window. The result must name
# a stopped non-main worker, with exit status 1 and no anomaly. No successful main-reread trace is required.
# Strict mode also checks the contextual single-snapshot refusal. The two cases run side by side.
w14_result() {
  local id=$1 outcome=$2 x r=""
  shift 2
  for x in "$@"; do r="${r:+$r; }$x"; done
  printf '%s\n' "$outcome" > "$O/$id.result"
  printf '%s\n' "$r" > "$O/$id.reason"
  if [ "$outcome" = ok ]; then
    echo "ok $id"
  elif [ "$outcome" = setup ] && { [ "$PROFILE" = baseline-b ] \
    || [ "${ROCQCHK_CRAFTED_NO_SKIP-}" = 1 ] || [ "${ROCQCHK_CRAFTED_STRICT_ENV-}" = 1 ]; }; then
    echo "SETUP $id: $r"
  else
    echo "FAIL $id (path W14): $r"
  fi
}

w14() {
  local id=$1 kind=$2 t="$W/w14-$2" win="$W/w14-$2.win" out="$O/$1.out"
  local rc pid deadline m workers=() main="" why=() setup=() flat x command=()
  : > "$out"
  echo not-run > "$O/$id.exit"
  echo not-run > "$O/$id.window"
  printf '%s\n' "$TS" > "$O/$id.cwd"
  if ! mkdir "$win" || ! made c5 || ! cp -a "$TR/c5" "$t" 2>> "$LOG" \
    || ! cp "$t/X.vo" "$t/X.intact" 2>> "$LOG"; then
    w14_result "$id" setup "its window or tree c5 was not made"
    return
  fi
  command=(env -u OCAMLRUNPARAM -u ROCQCHK_INTERN_AT -u ROCQCHK_CHECK_AT -u ROCQCHK_COOK_CROSS_CHECK
    -u ROCQCHK_INDMERGE_CROSS_CHECK ROCQCHK_OPAQUE_AT="before:T.X:$win"
    "$RC" -o -bytecode-compiler yes -j 2 -Q "$t" T -norec T.X)
  printf '%s\0' "${command[@]}" > "$O/$id.argv"
  "${command[@]}" > "$out" 2>&1 &
  pid=$!
  # marks: the processes that stopped at the window, workers (not $pid) and the main process ($pid)
  marks() {
    workers=()
    for m in "$win"/before-*; do
      [ -e "$m" ] || continue
      if [ "${m##*/before-}" = "$pid" ]; then main=$pid; else workers+=("${m##*/before-}"); fi
    done
  }
  # replace: X.vo becomes the FIFO, its writer held on fd 7, or the directory
  replace() {
    rm -f "$t/X.vo" || return 1
    if [ "$kind" = seek ]; then mkfifo "$t/X.vo" && exec 7<> "$t/X.vo"; else mkdir "$t/X.vo"; fi
  }
  deadline=$(($(date +%s) + 60))
  while marks; [ ${#workers[@]} = 0 ] && [ -z "$main" ] && [ "$(date +%s)" -lt "$deadline" ] \
    && kill -0 "$pid" 2> /dev/null; do sleep 0.05; done
  # X.vo is replaced only while a worker, and no other process, waits at the window.
  if [ ${#workers[@]} = 0 ]; then
    setup+=("no worker stopped before its read of X's table")
  elif [ -n "$main" ]; then
    setup+=("the main process read X's table before the worker did")
  elif replace; then
    deadline=$(($(date +%s) + 60 + 90)) # the worker's minute at the window (CheckLibrary.test_at), and a margin
    while marks; [ -z "$main" ] && [ "$(date +%s)" -lt "$deadline" ] && kill -0 "$pid" 2> /dev/null; do
      sleep 0.05
    done
  else
    setup+=("X.vo could not be replaced")
  fi
  # X.vo is put back before `go`, so the main process's read succeeds. The FIFO's writer is closed before the wait,
  # so a read that reached the FIFO meets its end instead of waiting for bytes.
  rm -rf "$t/X.vo" && mv "$t/X.intact" "$t/X.vo" || setup+=("X.vo could not be put back")
  touch "$win/go" || setup+=("the window could not be released after restoration")
  exec 7>&-
  wait "$pid"
  rc=$?
  marks
  echo "$rc" > "$O/$id.exit"
  echo "main process $pid; stopped at the window: main ${main:-no}, workers ${workers[*]:-none}" > "$O/$id.window"
  case $rc in 126|127) setup+=("its command could not be executed") ;; esac
  [ "$rc" = 1 ] || why+=("its exit status is not 1")
  flat=$(tr -s ' \n' ' ' < "$out") || setup+=("its output could not be read")
  if [ "$PROFILE" = strict ]; then
    case $flat in
      *"Corrupted file \"$t/X.vo\": library T.X, segment opaques: its opaque proofs changed while it was being checked. Try to rebuild it."*) ;;
      *) why+=("no line is the worker's changed-file refusal") ;;
    esac
  fi
  x=""
  for m in "${workers[@]}"; do
    case $flat in *"Worker process $m exited with code 1 "*) x=$m ;; esac
  done
  [ -n "$x" ] || why+=("no worker that stopped at the window is reported as a worker that exited with code 1")
  if grep -q Anomaly "$out"; then
    x=$(grep -o 'Sys_error "[^"]*"' "$out" | head -n 1)
    why+=("its output holds an anomaly${x:+ ($x)}")
  fi
  if [ ${#setup[@]} != 0 ]; then
    w14_result "$id" setup "${setup[@]}"
  elif [ ${#why[@]} = 0 ]; then
    w14_result "$id" ok
  else
    w14_result "$id" fail "${why[@]}"
  fi
}
w14 W14-worker-seek-error-j2 seek > "$W/w14-seek.line" &
w14seek=$!
w14 W14-worker-read-error-j2 read > "$W/w14-read.line" &
w14read=$!
wait "$w14seek" "$w14read"
for x in seek read; do
  cat "$W/w14-$x.line"
done

# The rows. The build's OCaml version is in the version-mismatch message; rocq native-precompile needs OCaml's
# native compiler, with which a build has native dynlink.
ocamlv=$( (set -o pipefail; "$RQ" --print-version 2>> "$LOG" | cut -d' ' -f2)) \
  || setup_failure "cannot read the build's OCaml version"
coqlib=$("$RQ" -where 2>> "$LOG") || setup_failure "cannot locate the build's library"
config=$("$RQ" -config 2>> "$LOG") || setup_failure "cannot read the build's native compiler configuration"
if printf '%s\n' "$config" | grep -qx 'HASNATDYNLINK=true'; then native=yes; else native=no; fi
maxint=$( (set -o pipefail; printf 'print_int max_int;;\n' | ocaml -stdin)) \
  || setup_failure "cannot read the build's max_int"
[[ "$maxint" =~ ^[0-9]+$ ]] || setup_failure "the build's max_int is not an integer"
python3 "$H/runner.py" --cases "$H/cases.tsv" --trees "$TR" --work "$W/cases" --out "$O" --repro "$REP" \
  --rc "$RC" --rq "$RQ" --coqlib "$coqlib" --ocaml-version "$ocamlv" --native "$native" --start "$start" \
  --max-int "$maxint"
rc=$?
case $rc in 0|1|2) ;; *) setup_failure "runner did not produce a classified result" ;; esac
exit "$rc"
