#!/usr/bin/env bash
# rocqchk first tries an opaque proof made inside sections with some
# applications of section constants bound (checker/checkDischarged.ml), and
# when that try does not accept, or writes anything, it checks the proof again
# without them. The try must leave nothing of itself in what rocqchk prints.
#
# With ROCQ_VM_BINNUM_STATS=1 the bytecode machine counts the calls of its
# arithmetic routines (kernel/vmbinnum.ml, rocq_binnum.c) and each process
# prints the counts on stderr when it exits ("binnum[<pid>] routine Nat.eqb:
# calls=..."). A try whose conversions run the VM and that is then abandoned
# makes the stock check run the same code again, so the count printed is
# larger than the one rocqchk without the try prints.
#
# Each file below has Variable n and one lemma N : True whose proof holds a VM
# cast that runs Nat.eqb 2000 2000 once (@eq_refl bool true <: Nat.eqb 2000
# 2000 = true):
# - K: a chain, k0 := n and k2 := k0 + k0, and N's proof holds
#   let _ : k2 = k2 := eq_refl, so rocqchk tries N; after the VM cast the
#   proof holds a native cast whose two types differ, (I <<: (fun _ : nat =>
#   True) (1 + 1)), which prints "Native compiler is disabled, falling back
#   to VM conversion test." inside the try and so abandons it;
# - NK: the same proof without the chain or the let-in, so no try runs;
# - KA: K without the native cast, so the try runs the VM cast once and
#   accepts N, and no stock check runs it again.
# rocqchk -j 1, as a grader runs it, must print the same Nat.eqb call count
# for K as for NK and KA, as rocqchk without the try does (one call each).
set -eu
unset ROCQ_VM_BINNUM ROCQ_VMZNATIVE_DUMP ROCQ_VM_INLINE

. misc/rocqchk_forge_common.bash

d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

gen() { # <K|NK|KA>
  local pre='' let='' warn='let _ := (I <<: (fun _ : nat => True) (1 + 1)) in '
  if [ "$1" != NK ]; then
    pre='Definition k0 : nat := n.
Definition k2 : nat := k0 + k0.'
    let='let _ : k2 = k2 := eq_refl in '
  fi
  [ "$1" = KA ] && warn=''
  cat <<EOF
Section S.
Variable n : nat.
$pre
Lemma N : True.
Proof using n. exact (${let}let _ := (@eq_refl bool true <: Nat.eqb 2000 2000 = true) in ${warn}I). Qed.
End S.
EOF
}

# calls <log>: the Nat.eqb call count that the run's processes printed, summed
calls() {
  awk '/^binnum\[[0-9]+\] routine Nat\.eqb: / { for (i = 1; i <= NF; i++) if ($i ~ /^calls=/) { sub(/calls=/, "", $i); s += $i } }
       END { print s + 0 }' "$1"
}

status=0
for v in K NK KA; do
  mkdir -p "$d/$v"
  gen "$v" > "$d/$v/Lib.v"
  if ! "$BIN"rocq c -native-compiler no -R "$d/$v" "$v" "$d/$v/Lib.v" > "$d/$v/compile.log" 2>&1; then
    echo "FAILURE: compile failed: $v:"
    cat "$d/$v/compile.log"
    exit 1
  fi
  mode_args grader "$d/$v" "$v"
  if ! ROCQ_VM_BINNUM_STATS=1 "$BIN"rocqchk -j 1 "${mode_argv[@]}" > "$d/$v.log" 2>&1; then
    echo "FAILURE: rocqchk refused $v: rocqchk -j 1 ${mode_argv[*]}"
    cat "$d/$v.log"
    exit 1
  fi
done
k=$(calls "$d/K.log"); nk=$(calls "$d/NK.log"); ka=$(calls "$d/KA.log")
if [ "$k" != "$nk" ] || [ "$ka" != "$nk" ] || [ "$nk" != 1 ]; then
  echo "FAILURE: with ROCQ_VM_BINNUM_STATS=1, rocqchk counted $k calls of Nat.eqb in K (try abandoned), $ka in KA (try accepted) and $nk in NK (no try), where the three must be equal and each must be 1:"
  grep -h 'routine Nat.eqb' "$d/K.log" "$d/KA.log" "$d/NK.log" | sed 's/^/    /'
  status=1
else
  echo "  the Nat.eqb call count is $nk in K, KA and NK"
fi
exit $status
