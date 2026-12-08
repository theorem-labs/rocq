#!/usr/bin/env bash

# rocqchk -statement-report ends on a library that holds a module whose
# reading cannot end, and counts what lies in it as an axiom. Such a library
# is one coqc does not write: forge.ml of misc/rocqchk-walk-stop and of
# misc/rocqchk-functor-loop writes each shape into a copy of an honest
# library, which rocqchk reads admitted, since it does not check it:
#   alias-cycle             Self := Self
#   alias-two-cycle         Ping := Pong and Pong := Ping
#   implementation-cycle    Up := Down and Down := Up.C
#   functor-implementation  NotF, which is not a functor, gets a functor's
#                           expression: more parameters than its type has
#   with-functor            RW applies a 'with' constraint
#   expression-arguments    Gexpr's expression binds two parameters, and its
#                           type has one
#   path-chain              Chain.M := Chain and Chain.G (X : S) := X.M.G
#                           X.M: the reading of RC := Chain.G Chain grows by
#                           one M at each step
#   argument-chain          G := G A: the reading of RG := G A grows by one
#                           argument at each step
#   functor-loop            F's body holds Grow := F Loc, so R := F A reads
#                           Grow as F applied to two arguments
#   grow-pair               Gg's body holds Grow := Fg A, and Fg's holds Grow
#                           := Gg X: the walk of the sealed RGrow : TG := Fg
#                           A reads a module one deeper at each step, each
#                           reading short
#   missing-chain           each Pk's G names a missing module, and Pk :=
#                           P(k-1).F with F := G: a reading that finds nothing
#                           and is read again doubles at each of 30 steps
# The copy's T also defines d, so that the sealed Self, Ping, Up.C and NotF
# have a field with a body in their signature. For each shape a statement
# reaches a field of the forged module: d for those four, which only the
# rule that an unread sealed module's objects are axioms makes an axiom; d
# for grow-pair, which only the rule that an object whose seals walk an
# implementation whose walk cannot end is an axiom makes one; and an axiom
# or a parameter for the others. The report must end within 120 s, with no
# stack overflow and no anomaly, and name that field.
# misc/rocqchk-walk-grow/Grow.v holds the modules of the last two shapes.
set -eu

d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

# The honest libraries, with a statement for each shape. G0 and G get a
# sealed field with a body, so that RG and R.Grow have a field to state.
sq='Module Type SQ. Parameter q : unit. End SQ.'
mkdir "$d/stops" "$d/loop" "$d/grow"
awk -v sq="$sq" '
  $0 == "Module Type T. Parameter p : unit. End T." {
    print "Module Type T. Parameter p : unit. Definition d : unit := tt. End T."; n++; next }
  $0 == "Module Defines. Definition p := tt. End Defines." {
    print "Module Defines. Definition p := tt. Definition d := tt. End Defines."; n++; next }
  $0 == "Module G0 (X : S) (Y : S). End G0." {
    print sq; print "Module G0 (X : S) (Y : S) : SQ. Definition q := tt. End G0."; n++; next }
  { print }
  END { exit n != 3 }' misc/rocqchk-walk-stop/Stops.v > "$d/stops/Stops.v"
cat >> "$d/stops/Stops.v" <<'EOF'

Definition s_alias_cycle := Self.d.
Definition s_alias_two_cycle := Ping.d.
Definition s_implementation_cycle := Up.C.d.
Definition s_functor_implementation := NotF.d.
Definition s_with_functor := RW.ax.
Definition s_expression_arguments := RE.ax.
Definition s_path_chain := RC.ax.
Definition s_argument_chain := RG.q.
EOF
awk -v sq="$sq" '
  $0 == "Module G (X : S). End G." {
    print sq; print "Module G (X : S) : SQ. Definition q := tt. End G."; n++; next }
  { print }
  END { exit n != 1 }' misc/rocqchk-functor-loop/Loop.v > "$d/loop/Loop.v"
printf '\nDefinition s_functor_loop := R.Grow.q.\n' >> "$d/loop/Loop.v"
cp misc/rocqchk-walk-grow/Grow.v "$d/grow/Grow.v"
printf '\nDefinition s_grow_pair := RGrow.d.\nDefinition s_missing_chain := P30.x.\n' >> "$d/grow/Grow.v"
$coqc -noinit -Q "$d/stops" Forged "$d/stops/Stops.v"
$coqc -noinit -Q "$d/grow" Forged "$d/grow/Grow.v"
$coqc -noinit -Q "$d/loop" Forged "$d/loop/Loop.v"

# forged <name> <library> <statement> <field> <forge.ml> [<forge argument>...]:
# a copy of the library forged by forge.ml, and the report of the statement,
# which must name the field as an axiom.
forged() {
  local name=$1 lib=$2 stmt=$3 field=$4 c=$d/$1
  shift 4
  mkdir "$c"
  cp "$d/$(echo "$lib" | tr 'A-Z' 'a-z')/$lib.vo" "$c/"
  ocaml "$@" "$c/$lib.vo" > "$c/forge.out" 2>&1 || { cat "$c/forge.out"; echo "$name: forge.ml failed"; exit 1; }
  printf '%s %s\n' "$name" "Forged.$lib.$stmt" > "$c/req"
  timeout 120 "$BIN"rocqchk -silent -statement-report "$c/req" -Q "$c" Forged -admit "Forged.$lib" \
    > "$c/out" 2>&1 || { cat "$c/out"; echo "$name: rocqchk exited non-zero or ran past 120 s"; exit 1; }
  if grep -qi 'stack overflow\|anomaly' "$c/out"; then cat "$c/out"; echo "$name: no clean end"; exit 1; fi
  grep -q '^END STATEMENT REPORT$' "$c/out" || { cat "$c/out"; echo "$name: no whole report"; exit 1; }
  grep -qxF "axiom $name Forged.$lib.$field" "$c/out" \
    || { cat "$c/out"; echo "$name: the report does not name Forged.$lib.$field"; exit 1; }
  echo "ok $name"
}

S=misc/rocqchk-walk-stop/forge.ml
forged alias-cycle Stops s_alias_cycle Self.d "$S" alias-cycle
forged alias-two-cycle Stops s_alias_two_cycle Ping.d "$S" alias-two-cycle
forged implementation-cycle Stops s_implementation_cycle Up.C.d "$S" implementation-cycle
forged functor-implementation Stops s_functor_implementation NotF.d "$S" functor-implementation
forged with-functor Stops s_with_functor RW.ax "$S" with-functor
forged expression-arguments Stops s_expression_arguments RE.ax "$S" expression-arguments
forged path-chain Stops s_path_chain RC.ax "$S" path-chain
forged argument-chain Stops s_argument_chain RG.q "$S" argument-chain
forged functor-loop Loop s_functor_loop R.Grow.q misc/rocqchk-functor-loop/forge.ml
W=misc/rocqchk-walk-grow/forge.ml
forged grow-pair Grow s_grow_pair RGrow.d "$W" grow-pair
forged missing-chain Grow s_missing_chain P30.x "$W" missing-chain
