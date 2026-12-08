#!/usr/bin/env bash
# rocqchk must refuse, where it interns a library and with a fatal diagnostic
# naming the library and the segment, every .vo segment (summary, library,
# opaques) whose marshalled value holds a cycle, an invalid reference, more
# or fewer objects than its header declares, or an item no library holds (a
# block tag, a code or infix pointer, a custom block or an empty float
# array), on every load route and -j mode, and also, where the library is
# not validated, a header whose data length or word size is not what its
# items need. Every honest .vo keeps its verdict.
#
# The inventory below is the list of the ids this test judges, each with its
# path tags. A tag names the rule category that the id tests, not a call
# path that each run of the id takes.
#
#   W1: the validated scan of Analyze.Make's parse, reached through
#       Analyze.parse_channel_with_counts and parse_bytes_with_counts.
#   W2: the unvalidated (Dep) scan and snapshot decode: marshal_in_at's
#       Marshal branch, and diff.ml's differential program, which runs that
#       pipeline directly.
#   W3: the scan of Hashed tables in intern_opaques, the challenge's included.
#   W4: the snapshot, compare and decode of read_opaque_table.
#   W5: fatal propagation of a refusal (worker exit, statement report, -compare).
#   W6: the header and length rules.
#   W7: the kept stock texts and the debug lines.
#   W8: the counters and stack safety.
#   W9: the honest verdicts and the stock outcomes that rocqchk keeps.
#   W10: the U items: the item rules (tags, pointers, custom blocks, float
#        arrays) and the Marshal header counts of U4.
#
# The runner, the case table, the judges and the fixtures' forgers are in
# misc/rocqchk_cyclic/ (run.py, cases.py, judges.py, forge.ml, vobytes.py,
# diff.ml, the honest .v sources and the -compare config). The test prints
# one line per id, in this order:
#
#   ok <id>
#   FAIL <id> (path <W>): <reason>
#
# a reason being fixed for each kind of failure (no exit code, signal, time,
# pid or path in it), and exits 1 when an id failed. An id the run could not
# reach (a fixture or forge failed) is "FAIL <id> (path <W>): not run".
#
# A third column "tag-above-limit" holds an id only where the runtime's
# Obj.last_non_constant_constructor_tag is below its tag: U1-tag-244 and
# U1-tag-245 exist on OCaml 5 (limit 243), not on OCaml 4.14 (limit 245).
#
# ROCQCHK_CYCLIC_DETAILS=1 prints each failed id's runs on stderr after the
# id lines; ROCQCHK_CYCLIC_KEEP=1 keeps the work directory (its path on
# stderr). The misc rule of test-suite/Makefile runs this from test-suite/
# with $BIN and $coqc exported.
#
# Unset ROCQCHK_CYCLIC_PROFILE keeps the complete strict run.
# ROCQCHK_CYCLIC_PROFILE=behavior-s1-s15 selects the 31 S1-S15 rows before
# fixture builds or checker runs; it excludes DIFF compilation and all T
# windows. Empty and unknown values are usage errors, not default runs.
# run.py owns this selection and writes $W/selected-inventory.tsv.
#
# ROCQCHK_CYCLIC_CAPTURE_DIR saves cyclic-placements.json, per-Spec native
# outcomes/judgments, reference runs and fixture/readback files before $W
# is removed. Unset writes no external bundle. Empty values, symlink
# paths and nonempty, non-directory or unwritable destinations refuse
# with exit 2 before builds; a new directory needs an existing writable
# parent. --select and the runner share the directory validation.
#
# ROCQCHK_RECORD_WRAP optionally names an absolute executable recorder;
# ROCQCHK_RECORD_DIR names its fresh absolute output directory. The runner
# records each checker Spec/reference with stdout-then-stderr replay on both
# sides of comparisons, and declares a BEHAVIOR/<id> key only for S1-S15.
# With the wrapper unset, execution and output collection are unchanged.

inventory() {
  cat <<'EOF'
S1-sum-rec	W1
S2-sum-depval	W1
S3-sum-dep	W2
S3b-sum-admit	W2
S4-sum-chal	W2
S5-lib-rec-c4	W1
S5-lib-rec-c2	W1
S6-lib-depval-c4	W1
S6-lib-depval-c2	W1
S7-lib-dep-c4	W2
S7-lib-dep-c2	W2
S7b-lib-admit-c4	W2
S7b-lib-admit-c2	W2
S8b-lib-chaldep-c4	W2
S8-lib-chal-c4	W2
S8-lib-chal-c2	W2
S9-opaq-rec-j1-o	W1
S9-opaq-rec-j1-sr	W1
S9-opaq-rec-j1-cmp	W1
S10-opaq-rec-j2	W3
S11-opaq-depval-j1	W1
S11-opaq-depval-j2	W3
S12-opaq-dep-j1-sr	W2, W5
S12-opaq-dep-j1-cmp	W2, W5
S12-opaq-dep-j1-o	W2, W5
S13-opaq-dep-j2-sr	W3, W5
S13-opaq-dep-j2-cmp	W3, W5
S13-opaq-dep-j2-o	W3, W5
S14-opaq-chal-j1	W2
S15-opaq-chal-j2	W3
S15-opaq-chal-j4	W3
S16-vm	W9
B1-parsed	W7
B2-hashed-rec	W3, W4
B3-hashed-dep	W3, W4
B4-chal-unused	W3
M1-len-past-rec	W9, W3
M1-len-zero-rec	W9, W3
M1-len-neg-rec	W9, W3
M1-len-past-dep	W9, W3
M1-len-zero-dep	W9, W3
M1-len-neg-dep	W9, W3
M1b-digest-dep	W9
M1b-nodigest-dep	W9
M2-empty-rec	W7
M2-empty-dep	W7
M2-short1-dep	W7
M2-short7-dep	W7
M2-short19-dep	W7
M2-short-rec	W7
M2-magic-rec	W7
M2-magic-dep	W7
M2-datalen-dep	W6
M2-past-dep	W6
M2-nobj-rec	W6
M2-nobj-dep	W6
M2-nobj1-dep	W6
M2-arity32-rec	W6
M2-arity32-dep	W6
M2-arity64-rec	W6
M2-arity64-dep	W6
M2-str-rec	W6
M2-str-dep	W6
M2-code-rec	W1
M2-code-dep	W7
M2-chal-frame-j2	W3
M2-chal-schema-j2	W3
M2b-whsize1-dep-j1	W6
M2b-whsize1-dep-j2	W6
M2b-whsize-huge-dep-j1	W6
M2b-whsize-huge-dep-j2	W6
M3-ref0-rec	W1, W2
M3-ref0-dep	W1, W2
M3-refbig-rec	W1, W2
M3-refbig-dep	W1, W2
M3-noobj-dep	W1, W2
M4-schema-rec	W9
M4-schema-dep	W9
M5-deep-rec	W8
M5-deep-dep	W8
M6-self-rec	W1, W2
M6-self-dep	W1, W2
M7-two-rec	W1, W2
M7-two-dep	W1, W2
M8-schema-cycle-rec	W1
U1-tag-246	W10, W3
U1-tag-247	W10, W3
U1-tag-248s1	W10, W3
U1-tag-248s2	W10, W3
U1-tag-249	W10, W3
U1-tag-250s2	W10, W3
U1-tag-251	W10, W3
U1-tag-252	W10, W3
U1-tag-253	W10, W3
U1-tag-254	W10, W3
U1-tag-255	W10, W3
U1-fwd-int	W10, W3
U1-fwd-block	W10, W3
U1-fwd-double	W10, W3
U1-fwd-fwd-double	W10, W3
U1-tag-limit	W10
U1-fwd0	W10
U1-tag-244	W10, W3	tag-above-limit
U1-tag-245	W10, W3	tag-above-limit
U2-codeptr	W10, W3
U2-infix	W10, W3
U3-custom-_i	W10, W3
U3-custom-_j	W10, W3
U3-custom-_n	W10, W3
U3-custom-_j-old	W10, W3
U3-custom-_bigarr02	W10, W3
U3-custom-_zz	W10, W3
U4-wsize-below	W10, W3
U4-wsize-major	W10, W3
U4-wsize-max	W10, W3
U4-nobj-below	W10, W3
U4-wsize-zero	W10, W3
U4-datalen-above	W10, W3
U5-dblarr8-big	W10, W3
U5-dblarr8-little	W10, W3
U5-dblarr32-big	W10, W3
U5-dblarr32-little	W10, W3
U5-dblarr64-big	W10, W3
U5-dblarr64-little	W10, W3
T1a-swap	W4
T1b-captured	W4
T2a-worker	W5
T2b-sr	W5
T2b-cmp	W5
T2a-io-dir	W4, W5
T2b-io-dir-sr	W4, W5
T2b-io-dir-cmp	W4, W5
T2b-io-open-sr	W4, W5
T2b-io-short-cmp	W4, W5
C6-N	W8, W9
C6-2N	W8, W9
C6-4N	W8, W9
C6-linear	W8, W9
DIFF-corpus	W2
EOF
}

selected_inventory() {
  if [ -s "$W/selected-inventory.tsv" ]; then
    cat "$W/selected-inventory.tsv"
  else
    inventory
  fi
}

# Every id as not run, when the runner printed nothing: no python3, a
# failed unit test of the judges (misc/rocqchk_cyclic/test_judges.py, run
# before the runner), or a runner that stopped before its judges.
not_run() {
  selected_inventory | while IFS=$'\t' read -r id paths _; do
    echo "FAIL $id (path $paths): not run"
  done
}

cleanup() {
  if [ -n "${ROCQCHK_CYCLIC_KEEP:-}" ]; then
    echo "rocqchk_cyclic: work directory $W" >&2
  elif [ "${ROCQCHK_CYCLIC_CAPTURE_DIR+x}" = x ] && [ -f "$W/steps.log" ] &&
       [ ! -f "$ROCQCHK_CYCLIC_CAPTURE_DIR/cyclic-placements.json" ]; then
    echo "rocqchk_cyclic: capture incomplete; work directory $W" >&2
  else
    rm -rf "$W"
  fi
}

W=$(mktemp -d) || { not_run; exit 1; }
inventory > "$W/inventory.tsv"
rc=1
if ! command -v python3 > /dev/null; then
  echo "rocqchk_cyclic: no python3" >&2
  if [ "${ROCQCHK_CYCLIC_CAPTURE_DIR+x}" = x ]; then
    echo "rocqchk_cyclic: cannot validate ROCQCHK_CYCLIC_CAPTURE_DIR without python3" >&2
    cleanup
    exit 2
  fi
else
  python3 -B misc/rocqchk_cyclic/run.py --select "$W/inventory.tsv" > "$W/selected-inventory.tsv"
  rc=$?
  if [ "$rc" -ne 0 ]; then
    if [ "$rc" -ne 2 ]; then
      not_run
    fi
    cleanup
    exit "$rc"
  fi
  : "${BIN:=$(dirname "$(command -v rocq)")/}"
  : "${coqc:=${BIN}rocq c -q}"
  export BIN coqc
  if ! python3 -B misc/rocqchk_cyclic/test_judges.py >&2; then
    echo "rocqchk_cyclic: the unit test of the judges failed" >&2
    if [ "${ROCQCHK_CYCLIC_CAPTURE_DIR+x}" = x ] || [ -n "${ROCQCHK_CYCLIC_KEEP:-}" ]; then
      python3 -B misc/rocqchk_cyclic/run.py --not-run "$W" "$W/inventory.tsv"
      capture_rc=$?
      if [ "$capture_rc" -ne 0 ]; then
        rc=$capture_rc
      fi
    fi
  else
    python3 misc/rocqchk_cyclic/run.py "$W" "$W/inventory.tsv" > "$W/lines"
    rc=$?
  fi
fi
if [ -s "$W/lines" ]; then
  cat "$W/lines"
else
  not_run
  rc=1
fi
cleanup
exit $rc
