#!/usr/bin/env bash
# rocqchk must accept every honest module that this build's `rocq compile`
# wrote.  misc/rocqchk-module-shapes/gen_shapes.py writes a deterministic
# corpus of honest Rocq module shapes (its header lists the families and what
# each exercises), each a well-typed library that compiles with -noinit.  For
# each shape this test runs `rocq compile`, then rocqchk twice: in grader mode
# (-o -bytecode-compiler yes -norec) and in default mode.  At this head every
# shape compiles and both modes accept it (exit 0 and the "Modules were
# successfully checked" line); the test names each shape that does not and
# exits non-zero.
#
# Two fixes of this change are guarded here, one family each: family f1 guards
# the transport of the nested resolver, and the f3 alias shapes guard the
# binding of the nested path (Subtyping.bind_path_exactly).  The f3 alias
# shapes (one or two aliasing steps) are the base-refused set, named in
# base-refused.list: honest Rocq the base release refuses at `rocq compile`
# and this head accepts.  So at the base those shapes are exactly the ones not
# accepted and the summary reports their count; at this head every shape is
# accepted.
set -eu
: "${BIN:=$(dirname "$(command -v rocq)")/}"
export PATH="$BIN:$PATH"

. misc/rocqchk_forge_common.bash

src=misc/rocqchk-module-shapes
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
corpus=$d/corpus

python3 "$src/gen_shapes.py" "$corpus" > "$d/gen.log" 2>&1 \
  || { echo "module_shapes: the shape generator failed"; cat "$d/gen.log"; exit 1; }

# $coqc is "eval <rocq c ...>"; compile each shape with -noinit so the corpus
# is self-contained and rocqchk's default (recursive) mode checks the shape
# alone, not the standard library.
# shellcheck disable=SC2206
compile_cmd=($coqc)
success="Modules were successfully checked"

# base-refused.list names the honest shapes the base release refuses at
# `rocq compile` and this head accepts (gen_shapes.py's f3 alias shapes).  At
# the base those are exactly the shapes not accepted; this head accepts them.
declare -A base_refused=()
while read -r nm; do base_refused["$nm"]=1; done < "$corpus/base-refused.list"

# first_error <log>: the first error-like line, trimmed; always exits 0 (the
# pipeline's status is cut's).
first_error() { grep -m1 -E 'Error|Anomaly|Fatal|Failure' "$1" | tr '\t' ' ' | cut -c1-200; }

t0=$SECONDS
total=0
accepted=0
not_accepted=()
br_accepted=0
while read -r nm; do
  total=$((total + 1))
  why=
  if ! "${compile_cmd[@]}" -noinit -R "$corpus" Shapes "$corpus/$nm.v" \
        > "$corpus/$nm.compile.log" 2>&1; then
    why="rocq compile: $(first_error "$corpus/$nm.compile.log")"
  else
    for mode in grader default; do
      mode_args_libs "$mode" "$corpus" Shapes "Shapes.$nm"
      log=$corpus/$nm.$mode.log
      if ! "$BIN"rocqchk "${mode_argv[@]}" > "$log" 2>&1; then
        why="rocqchk $mode (exit): $(first_error "$log")"
        break
      fi
      if ! grep -qF "$success" "$log"; then
        why="rocqchk $mode (no success line)"
        break
      fi
    done
  fi
  if [ -z "$why" ]; then
    accepted=$((accepted + 1))
    [ -n "${base_refused[$nm]:-}" ] && br_accepted=$((br_accepted + 1))
  else
    tag=
    [ -n "${base_refused[$nm]:-}" ] && tag=" [base-refused]"
    not_accepted+=("$nm$tag -- $why")
  fi
done < "$corpus/shapes.list"

m=${#not_accepted[@]}
echo "module_shapes: $total shapes, $accepted accepted, $m not accepted"
echo "module_shapes: ${#base_refused[@]} base-refused, $br_accepted of them accepted"
echo "module_shapes: ran in $((SECONDS - t0))s"
if [ "$m" != 0 ]; then
  echo "module_shapes: the following shapes were not accepted:"
  for s in "${not_accepted[@]}"; do echo "  $s"; done
  exit 1
fi
