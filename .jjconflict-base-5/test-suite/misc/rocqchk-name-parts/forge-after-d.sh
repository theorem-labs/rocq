# Copy of BET-1602's generator forge-after-d.sh, from
# gs://theorem-build-io/results/BET-1602/base-finding-hconstr/forge-after-d.sh, sha256
# af379a640a968a0daceda42bbe1c1503ac77d1db08630981d277f208689927bc, the
# sha256 that BET-1602's README gives it. Every line after the next one is
# that file, byte for byte; misc/rocqchk_name_parts.sh checks the sha256
# and runs its steps (case A3f), not this file.
# end of the copy's header
#!/usr/bin/env bash
# BET-1602, base finding (HConstr leaf sharing). A scratch probe, not a test:
# it is not part of test-suite/ and pins nothing.
#
# The fixture: one section, c := n and d := n (the same section variable),
# and A3m : c = c /\ d = d proved by conj (@eq_refl nat c) (@eq_refl nat d).
# In A3m's stored proof the constants labelled c and d come, in a
# depth-first, left-to-right walk, as c c d d c d (c = c, d = d, then the
# two eq_refl). The forgery (forge.ml "user", as rocqchk_section_lets.sh's)
# gives one c the user name of d and keeps its canonical name c:
#   - after-d:  c number 3 (the c of @eq_refl nat c), after the d of d = d:
#               the case of the finding;
#   - before-d: c number 2 (the second c of c = c), before any d: the
#               control, which rocqchk refuses with IllFormedConstant.
# Each file, and the honest one, is checked by rocqchk as a grader runs it
# (-o -bytecode-compiler yes -norec) and with the default options, with
# ROCQCHK_COOK_CROSS_CHECK=1, as the test suite runs rocqchk.
#
# Run by scripts/fixjob.sh as SH (from the source root, BIN = the install's
# bin/). Prints one VERDICT line per check, and copies the fixture's files
# to the Job's out/ (kept by the Job under results/).
set -u
out=/w/out
cd test-suite || { echo "no test-suite directory"; exit 1; }
export ROCQCHK_COOK_CROSS_CHECK=1
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

cat > "$d/forge.ml" <<'EOF'
#use "./misc/rocqchk_forge_lib.ml";;

(* user GOOD NAME N FROM TO OUT: GOOD where, in its stored proof of NAME, the
   Nth constant labelled FROM (N from 1, in a depth-first, left-to-right walk
   of the proof) gets the user name of the constant labelled TO that the
   proof names; its canonical name stays FROM's. Also prints the labels of
   the proof's constants in that walk. *)

let cb_of file name = constant_of (root_struc (library_value file)) name

let opaque_index what cb =
  let body = field cb 2 in
  expect ~size:1 (what ^ "'s body (OpaqueDef)") 2 body;
  let o = field body 0 in
  expect ~size:4 (what ^ "'s opaque handle") 0 o;
  to_int (field o 3)

let entry_term what tbl i =
  if i < 0 || i >= size tbl then fail "%s: no entry %d in a table of %d" what i (size tbl);
  let e = field tbl i in
  if Obj.is_int e then fail "%s: entry %d of the table is empty" what i;
  field (field (field e 0) 0) 0

let user good name nth from to_ out =
  let i = opaque_index name (cb_of good name) in
  rewrite_vo ~src:good ~dst:out
    [ ("opaques", fun tbl ->
          let t = entry_term name tbl i in
          let label p = kn_label (cst_user (field p 0)) in
          let target = ref None and walk = ref [] in
          ignore (map_constr (fun p ->
              walk := label p :: !walk;
              if Option.is_none !target && String.equal (label p) to_ then
                target := Some (cst_user (field p 0));
              None) t);
          say "the constants of the proof of %s, in the walk: %s" name
            (String.concat " " (List.rev !walk));
          let to_kn = match !target with
            | Some kn -> kn
            | None -> fail "the proof of %s names no %s" name to_
          in
          let seen = ref 0 in
          let t' = map_constr (fun p ->
              if String.equal (label p) from then begin
                incr seen;
                if !seen = nth then
                  Some (block 0 [| dual to_kn (cst_user (field p 0)); field p 1 |])
                else None
              end
              else None) t
          in
          if nth < 1 || !seen < nth then
            fail "the proof of %s names %s %d times, and has no %s number %d" name from !seen from nth;
          say "forging: in the proof of %s (entry %d), %s number %d of %d has the user name %s"
            name i from nth !seen (kn_to_string to_kn);
          let tbl' = Obj.dup tbl in
          Obj.set_field tbl' i (upd 0 (upd 0 (set 0 t')) (field tbl i));
          tbl') ]

let () =
  match List.tl (Array.to_list Sys.argv) with
  | [ "user"; good; name; nth; from; to_; out ] -> user good name (int_of_string nth) from to_ out
  | _ -> prerr_endline "usage: ocaml forge.ml user GOOD.vo NAME N FROM TO OUT.vo"; exit 2
EOF

mkdir -p "$d/good"
cat > "$d/good/C3m.v" <<'EOF'
Section S.
Variable n : nat.
Definition c : nat := n.
Definition d : nat := n.
Lemma A3m : c = c /\ d = d. Proof. exact (conj (@eq_refl nat c) (@eq_refl nat d)). Qed.
End S.
EOF
if ! "$BIN"rocq c -native-compiler no -R "$d/good" T "$d/good/C3m.v" > "$d/compile.log" 2>&1; then
  echo "compile failed:"; cat "$d/compile.log"; exit 1
fi

forge() { # forge <variant> <N>
  mkdir -p "$d/$1"
  echo "forge $1: ocaml forge.ml user good/C3m.vo A3m $2 c d $1/C3m.vo"
  if ! ocaml "$d/forge.ml" user "$d/good/C3m.vo" A3m "$2" c d "$d/$1/C3m.vo" > "$d/forge-$1.log" 2>&1; then
    echo "forge $1 failed:"; cat "$d/forge-$1.log"; exit 1
  fi
  grep -E '^(the constants|forging)' "$d/forge-$1.log"
}
forge after-d 3
forge before-d 2

check() { # check <variant> <mode>
  local argv
  case $2 in
    grader) argv=(-o -bytecode-compiler yes -R "$d/$1" T -norec T.C3m) ;;
    default) argv=(-R "$d/$1" T T.C3m) ;;
  esac
  "$BIN"rocqchk "${argv[@]}" > "$d/chk-$1-$2.log" 2>&1
  local rc=$?
  if [ "$rc" = 0 ]; then
    echo "VERDICT $1 $2: accepted (rc 0): rocqchk ${argv[*]}"
  else
    echo "VERDICT $1 $2: refused (rc $rc), $(grep -m1 -E 'Type error|Error|Anomaly' "$d/chk-$1-$2.log"): rocqchk ${argv[*]}"
  fi
}
for v in good after-d before-d; do
  for m in grader default; do check "$v" "$m"; done
done

cp "$d/good/C3m.v" "$out/hconstr-C3m.v"
cp "$d/forge.ml" "$out/hconstr-forge.ml"
cp "$d/good/C3m.vo" "$out/hconstr-good-C3m.vo"
for v in after-d before-d; do
  cp "$d/$v/C3m.vo" "$out/hconstr-$v-C3m.vo"
  cp "$d/forge-$v.log" "$out/hconstr-forge-$v.log"
done
for f in "$d"/chk-*.log; do cp "$f" "$out/hconstr-$(basename "$f")"; done
exit 0
