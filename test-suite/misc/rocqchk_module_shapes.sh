#!/usr/bin/env bash
# rocqchk must accept every honest module that this build's `rocq compile`
# wrote.  misc/rocqchk-module-shapes/gen_shapes.py writes a deterministic
# corpus of honest Rocq module shapes (module types nested in module types and
# in functors, Include of a functor parameter and of a module type, functors
# of functors, with Module and with Definition, module aliases and aliases of
# aliases, a nested functor that includes its own parameter, under sealing and
# transparent ascription), each a well-typed library that compiles with
# -noinit.  For each shape this test runs `rocq compile`, then rocqchk twice:
# in grader mode (-o -bytecode-compiler yes -norec) and in default mode.  At
# this head every shape compiles and both modes accept it (exit 0 and the
# "Modules were successfully checked" line); the test names each shape that
# does not and exits non-zero.
#
# The f3a family is the only base-refused family: honest Rocq that the base
# release refuses at `rocq compile` and this head accepts, with its names in
# base-refused.list.  It is a plain module holding a nested module type (that
# Includes a module type), reached through one or two module aliases and sealed
# against a signature of the same shape.  The base refuses each
# ("Error: Signature components for field N.z do not match") because, checking
# the alias against its signature, Subtyping.check_subtypes renames the
# signature's names through the alias's whole delta resolver, down into the
# fields of the nested module type, while the implementation's nested module
# type keeps the names of its own resolver; so the field N.z of the two sides
# no longer match.  This head binds the path of each nested module type and
# nested functor to its own resolver (Subtyping.bind_path_exactly), so the
# whole-module resolver no longer renames the names below it, and accepts the
# shapes.  The f7a family (a nested functor whose body Includes its own
# parameter) is accepted by the base and this head alike.  So at the base the
# f3a family is the only set of shapes not accepted, and the summary there
# reports exactly its count; at this head every shape is accepted.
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

# first_error <log>: the first error-like line, trimmed; always exits 0 (the
# pipeline's status is cut's).
first_error() { grep -m1 -E 'Error|Anomaly|Fatal|Failure' "$1" | tr '\t' ' ' | cut -c1-200; }

t0=$SECONDS
total=0
accepted=0
not_accepted=()
while read -r nm; do
  [ -n "$nm" ] || continue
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
  else
    not_accepted+=("$nm -- $why")
  fi
done < "$corpus/shapes.list"

m=${#not_accepted[@]}
echo "module_shapes: $total shapes, $accepted accepted, $m not accepted"
echo "module_shapes: ran in $((SECONDS - t0))s"
if [ "$m" != 0 ]; then
  echo "module_shapes: the following shapes were not accepted:"
  for s in "${not_accepted[@]}"; do echo "  $s"; done
  exit 1
fi
