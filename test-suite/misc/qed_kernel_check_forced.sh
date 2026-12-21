#!/usr/bin/env bash
# A Rocq configured with -qed-kernel-check forced refuses every way to turn
# off the kernel's check of a Qed proof: the -skip-qed-typecheck option before
# it reads any file, -set "Skip Qed Typecheck", and each form of "Set Skip Qed
# Typecheck." written right before the Qed of an ill-typed proof. "Unset Skip
# Qed Typecheck." and -unset still compile, and the flag stays declared. In a
# Rocq configured with -qed-kernel-check optional, the same files and command
# lines compile, the ill-typed proof included: that is each case's control.
set -euo pipefail

export PATH="$BIN:$PATH"
workdir=$(mktemp -d)
trap 'rm -rf "$workdir"' EXIT

fail() { echo "$*" >&2; exit 1; }

check=$(rocq -config | sed -n 's/^QED_KERNEL_CHECK=//p')
case $check in
  forced|optional) echo "QED_KERNEL_CHECK=$check" ;;
  *) fail "rocq -config prints no QED_KERNEL_CHECK line" ;;
esac

# Rocq may print a long error on the line after "Error:", so the flag's
# refusal is matched without that prefix.
flag_refused='Skip Qed Typecheck cannot be turned on: this Rocq was configured with -qed-kernel-check forced.'
option_refused='Error: option -skip-qed-typecheck is not available: this Rocq was configured with -qed-kernel-check forced.'
unchecked='bad has an opaque proof not checked by the kernel.'

# case directory, extra rocq c arguments, line right before the ill-typed Qed
compile() {
  local dir="$workdir/$1" args=$2 before_qed=$3
  mkdir -p "$dir"
  printf '%s\n' 'Lemma good : True.' 'Proof. exact I. Qed.' '' \
    'Lemma bad : False.' 'Proof.' '  exact_no_check I.' "$before_qed" 'Qed.' \
    'Print Assumptions bad.' > "$dir/bad.v"
  # $args is split on purpose; the quoted flag name is passed as one word.
  eval "rocq c -q $args -R \"\$dir\" Top \"\$dir/bad.v\"" > "$dir/compile.out" 2>&1
}

# case directory, the text of the error a -qed-kernel-check forced build
# gives, then the arguments of compile
refused() {
  local case=$1 error=$2 dir="$workdir/$1"
  shift 2
  if [ "$check" = optional ]; then
    compile "$case" "$@" ||
      { cat "$dir/compile.out" >&2; fail "$case: the ill-typed proof did not compile"; }
    grep -qxF "$unchecked" "$dir/compile.out" ||
      { cat "$dir/compile.out" >&2; fail "$case: Print Assumptions does not report the unchecked proof"; }
    echo "$case: compiled, the proof not checked by the kernel"
  else
    if compile "$case" "$@"; then
      cat "$dir/compile.out" >&2; fail "$case: the ill-typed proof compiled"
    fi
    grep -qF "$error" "$dir/compile.out" ||
      { cat "$dir/compile.out" >&2; fail "$case: not refused by the configured switch"; }
    [ ! -e "$dir/bad.vo" ] || fail "$case: a library was written"
    echo "$case: refused"
  fi
}

refused set "$flag_refused" '' '  Set Skip Qed Typecheck.'
refused local "$flag_refused" '' '  Local Set Skip Qed Typecheck.'
refused export "$flag_refused" '' '  #[export] Set Skip Qed Typecheck.'
refused global "$flag_refused" '' '  Global Set Skip Qed Typecheck.'
refused set_option "$flag_refused" '-set "Skip Qed Typecheck"' ''
refused set_option_yes "$flag_refused" '-set "Skip Qed Typecheck=yes"' ''
refused option "$option_refused" '-skip-qed-typecheck' ''

# The option is refused before the file is read: its error is all the output.
if [ "$check" = forced ] && [ "$(cat "$workdir/option/compile.out")" != "$option_refused" ]; then
  cat "$workdir/option/compile.out" >&2; fail "option: rocq c printed more than the refusal"
fi

# case directory, extra rocq c arguments, line right before a well-typed Qed.
# -w +unknown-option makes an undeclared flag an error, so these also show
# that the flag stays declared.
compiles() {
  local case=$1 args=$2 before_qed=$3 dir="$workdir/$1"
  mkdir -p "$dir"
  printf '%s\n' 'Lemma good : True.' 'Proof.' '  exact I.' "$before_qed" 'Qed.' > "$dir/good.v"
  eval "rocq c -q -w +unknown-option $args -R \"\$dir\" Top \"\$dir/good.v\"" > "$dir/compile.out" 2>&1 ||
    { cat "$dir/compile.out" >&2; fail "$case: the file did not compile"; }
  [ -e "$dir/good.vo" ] || fail "$case: no library was written"
  echo "$case: compiled"
}

compiles unset '' '  Unset Skip Qed Typecheck.'
compiles unset_option '-unset "Skip Qed Typecheck"' ''
compiles set_option_no '-set "Skip Qed Typecheck=no"' ''
