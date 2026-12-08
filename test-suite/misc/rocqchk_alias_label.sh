#!/usr/bin/env bash

# rocqchk must not accept a serialized delta resolver entry that makes a
# constant an alias of a constant with another label. A functor application
# rebuilds a substituted name's canonical part with the user name's label
# (Mod_subst.subst_con0_flat). So in F (P : S), an alias of F.k to P.X.d,
# with F.k := P.X.d, names A.X.k in G := F A, and F's lemma : k = false,
# proved from P.X.f, becomes a proof of A.X.k = false, although A.X.k is
# true. See misc/rocqchk_sigalias.sh for aliases between declared-only
# fields.

set -e

. misc/rocqchk_forge_common.bash
. misc/rocqchk_names/lib.sh --release-capture-only

D=misc/rocqchk-alias-label

# The EQ helpers exit on a failed assertion and do not expose the checker's
# status. In capture mode only, a transparent launcher saves that status;
# the EXIT trap retains the pending call even when a helper exits.
alias_capture_record() {
  local rc
  IFS= read -r rc < "$rocqchk_capture_dir/checker.exit" \
    || rocqchk_capture_error "checker did not save its exit status"
  case $rc in
    ''|*[!0-9]*) rocqchk_capture_error "invalid checker exit status: $rc" ;;
  esac
  rocqchk_capture_record "$alias_capture_pending" 'checker target assertion' "$rc" \
    "$D/out.log" - "$PWD" "$alias_capture_checker" "${mode_argv[@]}"
  alias_capture_pending=
}

alias_capture_cleanup() {
  local rc=$?
  if [ -n "$alias_capture_pending" ]; then alias_capture_record; fi
  rocqchk_capture_tree "$D"
  rocqchk_capture_finish "$rc"
}

if [ -n "$rocqchk_capture_dir" ]; then
  alias_capture_checker="${BIN}rocqchk"
  alias_capture_pending=
  mkdir "$rocqchk_capture_dir/bin" || rocqchk_capture_error "cannot create checker launcher directory"
  cat > "$rocqchk_capture_dir/bin/rocqchk" <<'EOF' || rocqchk_capture_error "cannot write checker launcher"
#!/usr/bin/env bash
rc=0
if [ -n "${ROCQCHK_RECORD_WRAP:-}" ]; then
  "$ROCQCHK_RECORD_WRAP" --name "$ROCQCHK_CAPTURE_NAME" \
    --key "$ROCQCHK_CAPTURE_KEY" -- "$ROCQCHK_CAPTURE_CHECKER" "$@" || rc=$?
else
  "$ROCQCHK_CAPTURE_CHECKER" "$@" || rc=$?
fi
printf '%s\n' "$rc" > "$ROCQCHK_CAPTURE_STATUS" || exit 2
exit "$rc"
EOF
  chmod +x "$rocqchk_capture_dir/bin/rocqchk" || rocqchk_capture_error "cannot enable checker launcher"
  trap alias_capture_cleanup EXIT
fi

alias_check() {
  local id=$1
  shift
  if [ -n "$rocqchk_capture_dir" ]; then
    alias_capture_pending=$id
    rm -f "$rocqchk_capture_dir/checker.exit"
    local capture_name="rocqchk_alias_label-${id//\//_}"
    ROCQCHK_CAPTURE_CHECKER="$alias_capture_checker" \
      ROCQCHK_CAPTURE_STATUS="$rocqchk_capture_dir/checker.exit" \
      ROCQCHK_CAPTURE_NAME="$capture_name" \
      ROCQCHK_CAPTURE_KEY="SUPPORT/rocqchk_alias_label/$id" \
      BIN="$rocqchk_capture_dir/bin/" "$@"
    alias_capture_record
  else
    "$@"
  fi
}

rm -f "$D"/*/*.vo "$D"/*/*.vok "$D"/*/*.vos "$D"/*/*.glob "$D"/out.log
rm -rf "$D"/forged

for dir in honest donor; do
  for f in Lib Client; do
    $coqc -noinit -R "$D/$dir" LabelAlias "$D/$dir/$f.v"
  done
done

# LabelAlias.Lib and LabelAlias.Client, as a grader runs rocqchk and with the
# default options.
for mode in grader default; do
  mode_args $mode "$D/honest" LabelAlias Client
  alias_check "honest/$mode" must_accept "$D/out.log" "rocqchk ($mode) refused the honest libraries" "${mode_argv[@]}"
done

F="$D/forged"
mkdir "$F"
ocaml "$D/forge.ml" label "$D/honest/Lib.vo" "$F/Lib.vo"
# The client as coqc compiled it against donor/Lib.v, recording the forged
# Lib.vo as its dependency.
ocaml "$D/forge.ml" client "$D/donor/Client.vo" "$F/Lib.vo" LabelAlias.Lib "$F/Client.vo"

for mode in grader default; do
  mode_args $mode "$F" LabelAlias Client
  alias_check "forged/$mode" must_refuse "$D/out.log" "$typing_error" \
    "rocqchk ($mode) accepted a forged alias that changes its label and a closed proof of False" \
    "unexpected rocqchk ($mode) failure for a forged alias that changes its label" "${mode_argv[@]}"
done
