# The checks of misc/rocqchk_discharged_global_key.sh and their decision
# inventory. For each of its 32 checks, which checks prints, decision_rows
# holds one element
#
#   <file> <-|vm> <rewritten> <stock> <R_f>
#
# where vm is the check of T.<file> with -bytecode-compiler yes and - its
# check without option. <rewritten> is how many opaque bodies of the file
# the fast path's check accepts with the binding, and <stock> how many the
# stock check checks: the lines "rocqchk: the rewritten check accepted" and
# "rocqchk: the stock check ran for" that rocqchk prints for them with
# ROCQCHK_DISCHARGED_TRACE=1 (checker/checkDischarged.ml: check). <R_f> is
# the check's ratio limit: its fast run may take at most R_f times the CPU
# time of its stock run, plus A (misc/rocqchk_cpu_limit.bash:
# ratio_verdict).
#
# The counts were the same on six GitHub runners, with OCaml 4.14.2
# flambda and with OCaml 5, and on a dev and a release build. Those of Big,
# Hyps, OneKey, ValueCost, ValueCost12, ShapeHeads and CastSets are the
# numbers of lemmas that the test gives these files (BL, HL, CL, CL12, GL
# and SL). Each R_f is at least 5 times the largest ratio of fast to stock
# that a valid run was measured at. R_f is 24 for ShapeHeads, whose fast
# path spends a whole budget of work on each of its 3,300 lemmas, by design
# (valid up to 4.70 on a GitHub runner); 14 for Hyps (valid up to 2.68 on
# one builds-bet pod); and 12 elsewhere (valid at most 2.20).
#
# misc/rocqchk_discharged_global_key.sh compiles each of files, runs the
# checks that checks prints in that order, and reads the row of each with
# decisions; misc/rocqchk_cpu_ratio.sh tests decisions and compares
# decision_rows with checks. This file is not named *.sh, for the reason
# that misc/rocqchk_cpu_limit.bash gives.

# The files, each checked without option except those of vm_only; then
# those of vm_again are checked again with the VM on (-bytecode-compiler
# yes), and those of vm_only with it only.
files=(LetArg PlusArg LemmaType HypType BodyRead IndData
       LetInBlock LetInValue LetInBody LetInIndData Mask
       LetPair StrategyLevel FunValue PolyBody RewriteRules Order FunValueLet
       LetHyp LetStmt LetHypBody VMDeadBranch VMLetKey Big
       Hyps OneKey ValueCost ValueCost12 ShapeHeads CastSets)
vm_again=(Mask VMDeadBranch)
vm_only=(VMLetKey CastSets)

# checks: prints the checks of misc/rocqchk_discharged_global_key.sh, one
# per line, in the order that it runs them: "<file> -" for each of files
# that is not in vm_only, then "<file> vm" for each of vm_again and then
# of vm_only, with - and vm as in decision_rows.
checks() {
  local f
  for f in "${files[@]}"; do
    case " ${vm_only[*]} " in
      *" $f "*) ;;
      *) echo "$f -" ;;
    esac
  done
  for f in "${vm_again[@]}" "${vm_only[@]}"; do echo "$f vm"; done
}

# The rows, one for each check, in the order of checks.
decision_rows=(
  'LetArg - 1 1 12'
  'PlusArg - 1 0 12'
  'LemmaType - 1 1 12'
  'HypType - 1 0 12'
  'BodyRead - 1 0 12'
  'IndData - 1 0 12'
  'LetInBlock - 1 0 12'
  'LetInValue - 1 0 12'
  'LetInBody - 1 0 12'
  'LetInIndData - 1 0 12'
  'Mask - 1 0 12'
  'LetPair - 1 0 12'
  'StrategyLevel - 1 0 12'
  'FunValue - 1 0 12'
  'PolyBody - 1 0 12'
  'RewriteRules - 0 1 12'
  'Order - 1 0 12'
  'FunValueLet - 1 0 12'
  'LetHyp - 1 0 12'
  'LetStmt - 1 0 12'
  'LetHypBody - 1 0 12'
  'VMDeadBranch - 1 0 12'
  'Big - 0 800 12'
  'Hyps - 2 0 14'
  'OneKey - 0 2 12'
  'ValueCost - 0 24000 12'
  'ValueCost12 - 0 24000 12'
  'ShapeHeads - 0 3300 24'
  'Mask vm 1 0 12'
  'VMDeadBranch vm 0 1 12'
  'VMLetKey vm 0 1 12'
  'CastSets vm 0 24 12'
)

# decisions <file> [vm]: prints "<rewritten> <stock> <R_f>", the row of the
# check of T.<file>, with -bytecode-compiler yes where vm is given and
# without option otherwise: the rest of the first element of decision_rows
# that starts "<file> vm " where vm is given, "<file> - " otherwise. It
# returns that row only if <rewritten> and <stock> are whole numbers with
# at most 9 digits and <R_f> is a whole number from 1 to 9999 written with
# no leading 0, within the bounds of decision_verdict and of R in
# ratio_limit (misc/rocqchk_cpu_limit.bash). Where the arguments are not
# of the form above, decision_rows has no such check, or its row is
# outside these bounds, it prints nothing on stdout and on stderr a line
# that starts "no decision row for", and returns 1. For a row outside
# these bounds, the line starts "no decision row for <file> [vm]:" and
# names the element and the form its row must have.
decisions() {
  local key row form='^[0-9]{1,9} [0-9]{1,9} [1-9][0-9]{0,3}$'
  if [ $# -lt 1 ] || [ $# -gt 2 ] || { [ $# -eq 2 ] && [ "$2" != vm ]; }; then
    echo "no decision row for '$*': the arguments are a file and, for its check with -bytecode-compiler yes, vm." >&2
    return 1
  fi
  key="$1 ${2:--}"
  for row in "${decision_rows[@]}"; do
    if [[ $row == "$key "* ]]; then
      if ! [[ ${row#"$key "} =~ $form ]]; then
        echo "no decision row for $*: its element of decision_rows (misc/rocqchk_discharged_decisions.bash) is '$row', where '<rewritten> <stock> <R_f>' must be of the form '$form'." >&2
        return 1
      fi
      echo "${row#"$key "}"
      return 0
    fi
  done
  echo "no decision row for $* in decision_rows (misc/rocqchk_discharged_decisions.bash)." >&2
  return 1
}
