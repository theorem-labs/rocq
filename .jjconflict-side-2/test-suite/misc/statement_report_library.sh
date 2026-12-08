#!/usr/bin/env bash

# rocqchk -statement-report walks whole only the sealed modules of the answer.
# The sealed modules of a library that the checker read from its own library
# roots (Corelib's theories/ and user-contrib) are not walked whole: the
# report follows only the terms it reaches there. This test gives rocqchk a
# library root of its own (-coqlib): theories/ is the real one, and
# user-contrib holds LibS.Seal, whose sealed MA hides the axiom ax that its
# signature's check rests on; LibL, a link to a directory outside user-contrib
# that holds the same file; and LibF, a directory of user-contrib whose
# Seal.vo is a link to the same file compiled outside it. The answer, bound
# with -Q, proves 0 = 1 through its own sealed MA, which names Ans.Ans.MA.ax;
# through LibS.Seal.MA by the library's own names, which names no axiom;
# through N := LibS.Seal.MA, an alias the answer writes, which walks the
# library's MA and names its ax; and through LibL.Seal.MA and LibF.Seal.MA,
# each the answer's, so that its ax is named: the real path of LibL's
# directory, and so of its file, lies outside user-contrib, and LibF's
# directory lies under it while its real file does not. The libraries compile
# with no native step: LibF's .coq-native would lie with its real file,
# outside the directory the answer loads it from.
set -eu

D=misc/statement_report_library
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

lib=$("$BIN"rocqchk -where)
mkdir -p "$d/coqlib/user-contrib/LibS" "$d/coqlib/user-contrib/LibF" "$d/outside/LibL" \
  "$d/outside/LibF" "$d/ans"
ln -s "$lib/theories" "$d/coqlib/theories"
ln -s "$d/outside/LibL" "$d/coqlib/user-contrib/LibL"
# The runtime library is found beside the library root (boot/env.ml,
# guess_coqcorelib): give the new root the real one.
if [ -d "$lib/plugins" ]; then ln -s "$lib/plugins" "$d/coqlib/plugins"
else ln -s "$(cd "$lib/../rocq-runtime" && pwd)" "$d/rocq-runtime"; fi
cp "$D/Seal.v" "$d/coqlib/user-contrib/LibS/"
cp "$D/Seal.v" "$d/outside/LibL/"
cp "$D/Seal.v" "$d/outside/LibF/"
cp "$D/Ans.v" "$d/ans/"
$coqc -native-compiler no -Q "$d/coqlib/user-contrib/LibS" LibS "$d/coqlib/user-contrib/LibS/Seal.v"
$coqc -native-compiler no -Q "$d/coqlib/user-contrib/LibL" LibL "$d/coqlib/user-contrib/LibL/Seal.v"
$coqc -native-compiler no -Q "$d/outside/LibF" LibF "$d/outside/LibF/Seal.v"
ln -s "$d/outside/LibF/Seal.vo" "$d/coqlib/user-contrib/LibF/Seal.vo"
$coqc -native-compiler no -Q "$d/coqlib/user-contrib/LibS" LibS -Q "$d/coqlib/user-contrib/LibL" LibL \
  -Q "$d/coqlib/user-contrib/LibF" LibF -Q "$d/ans" Ans "$d/ans/Ans.v"

printf '%s\n' 'own Ans.Ans.own_proof -' 'lib Ans.Ans.lib_proof -' 'alias Ans.Ans.alias_proof -' \
  'link Ans.Ans.link_proof -' 'file Ans.Ans.file_proof -' > "$d/requests"
"$BIN"rocqchk -coqlib "$d/coqlib" -silent -statement-report "$d/requests" -Q "$d/ans" Ans Ans.Ans \
  > "$d/out" 2>&1 || { cat "$d/out"; echo "rocqchk exited non-zero"; exit 1; }
sed -n '/^STATEMENT REPORT$/,/^END STATEMENT REPORT$/p' "$d/out"
grep -q '^END STATEMENT REPORT$' "$d/out" || { cat "$d/out"; echo "no whole report"; exit 1; }

expect () {
  grep -qxF -- "$1" "$d/out" || { echo "missing: $1"; exit 1; }
}
expect 'axiom own Ans.Ans.MA.ax'
expect 'statement lib Ans.Ans.lib_proof - not-requested 0 1'
expect 'axiom alias LibS.Seal.MA.ax'
expect 'axiom link LibL.Seal.MA.ax'
expect 'axiom file LibF.Seal.MA.ax'
if grep -q '^axiom lib ' "$d/out"; then
  echo "a sealed module of a library of the checker's own roots was walked whole"; exit 1
fi
