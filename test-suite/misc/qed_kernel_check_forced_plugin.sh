#!/usr/bin/env bash
# A plugin can write Opaques.skip_qed_typecheck, the reference that
# -skip-qed-typecheck sets. In a Rocq configured with -qed-kernel-check forced,
# the kernel still checks the proof: an ill-typed Qed fails with the kernel's
# type error. In a Rocq configured with -qed-kernel-check optional, the
# control, the same file compiles and Print Assumptions reports the unchecked
# proof.
set -euo pipefail

export COQBIN=$BIN
export PATH=$COQBIN:$PATH

A=misc/qed_kernel_check_forced_plugin
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

fail() { echo "$*" >&2; exit 1; }

check=$(rocq -config | sed -n 's/^QED_KERNEL_CHECK=//p')
case $check in
  forced|optional) echo "QED_KERNEL_CHECK=$check" ;;
  *) fail "rocq -config prints no QED_KERNEL_CHECK line" ;;
esac

cp -r "$A/_CoqProject" "$A/src" "$d/"
( cd "$d" && rocq makefile -f _CoqProject -o Makefile && make src/skip_qed_reference_plugin.cmxs ) \
  > "$d/plugin.log" 2>&1 || { cat "$d/plugin.log" >&2; fail "the plugin did not build"; }

mkdir "$d/theories"
cat > "$d/theories/bad.v" <<'EOF'
Declare ML Module "coq-test-suite.skip_qed_reference".

Skip Qed Typecheck Reference.

Lemma bad : False.
Proof. exact_no_check I. Qed.
Print Assumptions bad.
EOF

compiled=yes
rocq c -q -I "$d/src" -R "$d/theories" Top "$d/theories/bad.v" > "$d/compile.out" 2>&1 || compiled=no
grep -qxF 'Opaques.skip_qed_typecheck := true' "$d/compile.out" ||
  { cat "$d/compile.out" >&2; fail "the plugin did not set the reference"; }

if [ "$check" = optional ]; then
  [ "$compiled" = yes ] ||
    { cat "$d/compile.out" >&2; fail "the ill-typed proof did not compile"; }
  grep -qxF 'bad has an opaque proof not checked by the kernel.' "$d/compile.out" ||
    { cat "$d/compile.out" >&2; fail "Print Assumptions does not report the unchecked proof"; }
  echo "plugin: compiled, the proof not checked by the kernel"
else
  [ "$compiled" = no ] ||
    { cat "$d/compile.out" >&2; fail "the ill-typed proof compiled"; }
  grep -qF 'while it is expected to have type' "$d/compile.out" ||
    { cat "$d/compile.out" >&2; fail "Qed did not fail with the kernel's type error"; }
  [ ! -e "$d/theories/bad.vo" ] || fail "a library was written"
  echo "plugin: Qed failed with the kernel's type error"
fi
