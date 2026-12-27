#!/usr/bin/env bash
# rocqchk -o cannot see an unsafe flag inside a sealed module of a library it
# admits, because an admitted library is never walked. The summary must then
# name that library as admitted, so that its unsafe-flag sections reading
# <none> are not taken for "nothing unsafe here". When the same library is
# checked instead, the hidden fixpoint is listed and the library is not named
# as admitted.
set -eu
export PATH="$BIN:$PATH"

. misc/rocqchk_summary_common.bash

. misc/rocqchk_names/lib.sh --release-capture-only

d=$(mktemp -d)
trap rocqchk_capture_cleanup EXIT

# Under set -e a failed checker must be retained before its status exits.
summary_check() {
  local id=$1 rc=0
  shift
  rocqchk_capture_invoke "$id" rocqchk "$@" > "$d/$id.log" 2>&1 || rc=$?
  rocqchk_capture_record "$id" 'checker target assertion' "$rc" "$d/$id.log" - "$PWD" rocqchk "$@"
  return "$rc"
}

cat > "$d/Lib.v" <<'EOF'
Module Type T. Parameter tgt : 1 = 2. End T.
Module Seal : T.
  #[bypass_check(guard)] Fixpoint loop (n : nat) : False := loop n.
  Lemma tgt : 1 = 2. Proof. exfalso; exact (loop 0). Qed.
End Seal.
EOF
echo 'Require Lib. Definition use : 1 = 2 := Lib.Seal.tgt.' > "$d/Use.v"
rocq c -native-compiler no -R "$d" "" "$d/Lib.v"
rocq c -native-compiler no -R "$d" "" "$d/Use.v"

summary_check admitted -o -silent -R "$d" "" -admit Lib Use
section 'Constants/Inductives relying on unsafe (co)fixpoints' "$d/admitted.log" \
  | grep -q 'unsafe (co)fixpoints: <none>'
section 'Libraries admitted without checking' "$d/admitted.log" | grep -qx '    Lib'

summary_check checked -o -silent -R "$d" "" Use
section 'Constants/Inductives relying on unsafe (co)fixpoints' "$d/checked.log" \
  | grep -qx '    Lib.Seal.loop'
if grep -q 'Libraries admitted without checking' "$d/checked.log"; then
  echo "no library is admitted, yet the summary names some"; exit 1
fi

# A global -indices-matter must not clear what is stored with an admitted
# library: -norec admits Corelib.Init.Logic without checking it again, so eq,
# which relies on indices not mattering there, must still be listed.
summary_check indices -o -silent -indices-matter -norec Corelib.Init.Prelude
section 'Inductives relying on indices not mattering' "$d/indices.log" \
  | grep -qx '    Corelib.Init.Logic.eq'
