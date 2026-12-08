"""Release-evidence validator tests of BET-2522 (plan v31, task P1), written before the validator exists.

Run from test-suite/ as

    python3 -m unittest -v misc.rocqchk_release.test_check

The tests hold k1's inventories, behaviour oracle, support runs, source maps and mutants; k2's content,
carriage, review, parent-reader and consumer evidence; k3's publication and production observations; and
k4's register-delivery boundary. They prove predicate behavior, not a current release result.

Fixtures are authentic captures or identified public excerpts/projections, listed with their own bytes/hash,
complete private source hash and extraction/omission provenance in fixtures/MANIFEST.tsv. Full originals
stay in the private immutable evidence artifacts. Inventory extractions identify F, B, O, kit v7 or plan v31.
Clearly labelled inert count/protocol states are constructed in tests, never stored as captured output and
never counted as release evidence (BET-2522 decisions 7c5a11dd and 8ba11391). No checker observation is
invented. A captured <name>.log is stored as <name>.log.txt because the misc harness removes *.log.
NO_REAL_CAPTURE preserves the older k1 missing-source convention; its remaining conversions are separate
from these k2/k3/k4 predicate regressions. P3 and later checks still require the complete private records.

The interface of check.py that these tests fix (one owner function per rule):

  manifest(name) -> list of keys, in manifest order
  validate_inventory(name, observed_keys) -> list of findings ([] = exact identity set); a finding names each
      missing, duplicate and unexpected key
      names: cyclic-literal (139 ids), cyclic-strict (136), behavior-cyclic (31), behavior (137),
      case-table-245 (622 run names), case-table-243 (654), lazy-full (283), lazy-common (106),
      unit-marshalScan (10), diff (1), python-judges (14), honest-fixtures (15), compare (532), forge (9),
      support-records (268), support:<script>, support-scripts (5), support-fixed-log (27), support-checker (241),
      kernel-bug-pairs (3), consumer:<check> (35, 1, 18, 8), consumer-misc-logs (9), vo_relevance-files (4),
      source-paths (44)
      keys: cyclic ids and run names as F prints them; lazyopaque rows "group/selection/mutation/jJ/debug";
      support records "script/id"
  behavior_verdict(population, outcome) -> (status, reason)
      population: "S1-S15", "o-honest", "o-object", "o-schema", "p", "t", "u" (the Common behavior oracle rows)
      outcome: {"exit": int or None, "signal": str or None, "timed_out": bool, "output": str,
                "compare_out": str or None}
      status: "pass" or "fail"; reason names the outcome class seen: "exit 0", "fatal object refusal",
      "timeout", "signal", "stack overflow", "out of memory", "anomaly", "validation failed",
      "passing compare verdict", "incomplete"
  collect_profile(job_dir) -> {"status": "pass"|"fail"|"setup", "reason": str, "rows": {id: "ok"|"fail"|"not run"},
      "defect_rows": [ids failing a behaviour assertion]}; a setup failure is "setup", never "fail"
  read_record(path, kind) -> dict; RecordError(Exception) with .reason, raised before any counting; the reason
      names the state: missing, empty, unreadable, tool failure, malformed, unknown version, silence, skipped,
      partial or contradictory (duplicate keys or identities)
      kind "tool": a record.py schema-v1 directory (record.json, argv.json, stdout.txt, stderr.txt, status.txt) of a
      tool that must exit 0 with output; streams are found by name beside record.json
      kind "log": a text log; a "skip <what>" record line in it is a skipped record
  parse_cyclic_log(text) -> [(id, "ok"|"FAIL", paths or None, reason or None)] in log order
  cyclic_log_verdict(text) -> (accepted, findings); each FAIL line of the log is retained verbatim as a finding
  parse_judges_methods(text) -> names of the C6LinearRule methods the log names (verbose unittest output)
  parse_unit_log(text) -> [(case id, "succeeded"|"failed")]; unit_summary_verdict(text, make_exit) -> (accepted,
      reason)
  parse_lazy_rows(text) -> lazyopaque target keys the log holds; lazy_log_verdict(text) -> (accepted, reason)
  parse_forge_rows(text) -> {row: {assertion: (exit, error or None)}}, assertions "reverted-chk Control",
      "reverted-chk Forge", "control", "base-chk"; forge_verdict(rows) -> (accepted, findings)
  parse_compare_log(text) -> {"ok": n, "skipped": n, "held": n}; compare_verdict(text) -> (accepted, reason)
  vo_relevance_files(stdout) -> the relative names of the FILE lines ("Init/Prelude.vo", ...)
  vo_relevance_verdict(x1_dir) -> (status, findings); x1_dir holds the X1 records run/ and compile/
  consumer_log_findings(check_name, text) -> findings
  validate_support_runs(bundle_path) -> findings
  r1_stdout_problems(text, role) -> problems of an R1 runner stdout (role "baseline" N=950, "candidate" N=1485)
  HARNESS_PATHS; path_evidence(audited_map_path) -> {path: evidence}; validate_path_map(population, evidence)
  INHERITED_RESOLUTION {path: "EQ"|"ADAPT"}; validate_inherited_resolution(b_blobs, c_blobs) -> findings
  validate_hunk_map(hunk_map_path, source_paths) -> findings; validate_port_hunks(hunk_map_path,
      audited_map_path) -> findings
  MUTANT_BINDINGS {mutant: {"red": [ids], "kind": "runtime"|"compile"}};
      mutant_red_verdict(mutant, job_dir, head) -> (status, reason), status the first that holds of "binding"
      (records of another head, or of another mutant's patch under inputs/), "setup" (the mutant not applied
      cleanly or not built), "missing-case" (a required red id not run), "not-red" (a required red id passes),
      else "red"
  validate_support_runs takes the k1 bundle and judges its support section at B and at C.
  CLI: check.py k1 --bundle FILE; check.py mutate --check K --case NAME --bundle FILE --out DIR;
      check.py r1 --records DIR --role baseline|candidate --head SHA [--plant STATE] [--without PATH]
  CLI also accepts check.py k2|k3|k4 --bundle FILE. `mutate` exits NONZERO for a detected planted fault,
      names that fault on stdout/stderr, and retains the validator's raw exit in out/status.txt (plan 750,
      759-766; corrected by the parent). An accepted mutant exits 0; an unknown case exits 2.
      Semantic mutation names are RECORD_STATE_ROWS and the rule-specific core_controls arguments below;
      every name plants one fault, and no unknown name may fall back to a different mutation.
  The semantic owners below take (facts, expected) ordinary normalized dictionaries and return findings
      ([] = accepted): validate_baseline_content, validate_dependencies, validate_provenance,
      validate_flat_parents, validate_switch_exclusion, validate_parent_carriage,
      validate_audit_and_resolution, validate_cross_family_review, validate_ledger_comparison,
      validate_published_identity, validate_pointer_boundary, validate_adoption_handoff,
      validate_original_issue_reconciliation, validate_current_image, validate_regrade,
      validate_proposed_k11, validate_parent_reader_runs, validate_delivery_rows.
  validate_evidence_facts(check_name, facts, expected) -> findings; the production dispatcher calls the
      same semantic owners AFTER the required raw-reader boundary. It accepts no path or evidence-file
      format. Inert facts in these tests are never serialized as CLI bundles.
  plant_fault(check_name, case, facts) -> a changed deep copy; leaves facts untouched, plants exactly the
      named semantic fault, raises ValueError naming an unknown case. The real mutator shares this helper
      after raw reading; raw-file faults remain the shared reader's responsibility.
      Expected bindings come from the independent caller, never the observed facts.
  native_carriage_verdict(text, exit, member, target) -> (classification, findings), classification
      "positive", "non-positive", "diagnostic" or "operational"; exit 3 is never positive.
  parse_own_lines(text) -> native --verify object, retaining every audit member/witness and target identity.
  validate_baseline_carriage(roster, reports, audit) -> findings; reports {parent: {"text": str, "exit": int}}.
      It checks the published-B binding, pinned tool, full witness lists/hashes and frozen verdicts/exits.
  inherited_witness_verdict(b_member, c_member, disposition, context) -> (accepted, findings).
      context binds parent/B/C/H/source/tool; disposition binds those identities, full witnesses and
      reviewed source. The test's explicitly inert review is not captured approval.
  provenance_note_findings(notch, subject, anchor) -> findings; only Kind::Note with anchored evidence counts.
  fold_requirements(notch, subject) -> current ordered requirement set, folding the complete subject history.
  audit_verdict(text, exit, argv) -> (accepted, findings); skipped reconciliation is never a pass.
  review_result_findings(result, head, session) -> findings (structured Dispatch result, not prose headers).
  optional_member_boundary(pr, before_cut, after_cut) -> "include"|"exclude"; unreadable state raises RecordError.
  reader_labels() -> labels semantically read by pinned v60 k1-k5 (including loop/conditional reads).
  parent_record_labels(text) -> labels outside fenced output in BET-790 records, preserving repeats.
  read_record(path, "reader") -> authenticated reader transport metadata; unlike kind "tool", exits
      0 through 3 are retained for the semantic reader predicate. Empty/missing/malformed/partial records
      and stream/hash contradictions still fail before this function returns.
  parent_reader_verdict(name, facts, expected_head, carry=None) -> (status, findings), status
      "pass", "carried" or "fail". facts includes observed head/argv/exit/stdout/reader_sha256, not a path.
  validate_parent_reader_runs(facts, expected) -> findings; exact k1-k5 roster and independent bindings.
  consumer_keys(proposed_roster, existing_roster) -> {"proposed": [key], "existing": [key]}.
      A key is node/function + "[" + the frozen source-roster case id + "]", not an invented pytest
      collection. Ten existing cases have non-printable parameter ids in the static roster; actual JUnit
      evidence must bind those descriptors to its collected ids, rather than claiming the literal "?" ran.
  scanner_observation_findings(record, expected) -> findings; the consumer-owned scanner_observed v1
      object has EXACTLY schema_version, case_id, producer_sha, consumer_sha, harness_sha256,
      binary_sha256, observations. Version is integer 1, never bool. The two commits are 40 lower hex;
      harness/binary digests are 64 lower hex. The exact binary map comes from the independent case-group
      expectation, with {} allowed only for a group requiring none. No aliases or top-level stage.
      Absence is exactly {"$absent": true}: one key and a Boolean true value, never string/false/integer
      aliases or extra keys. JSON null remains a nullable attribute, not a missing key. Observation value
      types are preserved recursively (True, 1 and 1.0 are not interchangeable).
  validate_consumer_observations(facts, expected, stage) -> findings; stage
      "baseline"|"repair" belongs to the outer execution record only. Normalized rows
      hold case_id/group/status and, for each proposed case, its canonical scanner_observed object.
      This owner calls scanner_observation_findings before counting or comparing BEFORE/AFTER values.
      Actual sibling JUnit properties, collected IDs and completed executions remain mandatory P3 inputs.
  published_identity_findings(commit, tag, tag_refs, branch_ref, expected) -> findings;
      expected {"A", "tree", "parents", "branch", "tag"}, ordered parents and annotated unsigned tag required.
  current_image_findings(entry_path, A, H) -> findings; the public projection preserves the observed
      digest/status/built_from.rocq values and the source hash, never an invented current image.
  proposed_k11_findings(reader_facts, expected) -> findings; plain --closed/--results-file PASS/0 only,
      never --pending. Reader transport is authenticated upstream, then this predicate checks its facts.
  validate_publication_transition(before, after, expected) -> findings. k3 consumes these normalized
      publication/readback records. It checks preserved identities, actual API request fields, allowed
      writes, confirmation/readback receipts and closing/post-close ordering; it generates no action,
      command or instruction string. The named publication tests cover the plan's full state table.
      Reconciliation facts embed reconciliation.comment (the parsed Dispatch API response),
      body_sha256, comment_sha256 and semantic_check (comment_id/body_sha256/verdict); not a second notice.
  delivery_snapshot(text, row_bindings) -> [{row_id, defect_cell_id, fix_cell_id, primary, cells}],
      cells maps the canonical seven column names to their exact untrimmed contents.
  delivery_row_findings(rows, protected_rows, include_optional) -> findings; counts and identities,
      markers and protected cells only. validate_delivery_rows calls this same owner before the reader rule.
  delivery_control_ids(include_optional) -> complete frozen control-ID set (8N+22).
  delivery_children_findings(bytes, include_optional) -> findings; exact ordered LF-terminated file.
  delivery_body_read_findings(stdout, children, pr_lists) -> findings; pr_lists maps child to gh pr-list JSON.
  delivery_reader_verdict(stdout, exit) -> (accepted, reason), requiring explicit final PASS/0.
  delivery_identity_findings(reader_sha256, delivery_sha256, document) -> findings;
      document {"issue": "BET-783", "artifact": "spec", "version": int, "snapshot_sha256": str}.
  normal_child_primary_findings(rows, child) -> findings; a delivery association never replaces a primary.
  Additional validate_inventory names: k2-items, k3-items, parent-reports-baseline/candidate,
      verify-baseline/candidate, baseline-positive/non-positive, parent-record-labels,
      scanner-proposed/existing. Normalized items are [{id, ...}]; carriage.candidate holds reports
      [{member, ...}] and verify_audits [{id: "candidate/verify", ...}]. These are core values, not a
      second accepted CLI schema. The CLI accepts only complete authenticated evidence bundles.
"""
import collections
import copy
import csv
import gzip
import hashlib
import importlib.util
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"
TEST_SUITE = HERE.parent.parent
CHECK_PY = HERE / "check.py"
HUNK_MAP = HERE / "hunk-map.json"
AUDITED_MAP = "audited-reaching-map/audited-reaching-map.json"

B = "a21277fb70e55ae59fa6df524377bce8befcedb1"
BT = "f8fd3e66140972109d3083500d2733966f8e3bb1"
O = "07e45e36f6e9966faa88bcc16fa5a1bd7bc34b72"
F = "f89a66dc2071a95fcac37358103271d32f099b9d"
MUTANT_BASE = "40866649c939a9eba4027031ee2aba353107e5c3"
N_AT_B = 950
N_AT_H = 1485

# Plan v31 line 170: category counts of the primary tag-245 inventory (139 literal rows less U1-tag-244/245).
CATEGORY_COUNTS = {"S": 32, "B": 4, "M": 49, "U": 37, "T": 10, "C6": 4, "DIFF": 1}
# Plan v31 line 175, verbatim; slash alternatives expand with the shared prefix.
BEHAVIOR_31 = ("S1-sum-rec; S2-sum-depval; S3-sum-dep; S3b-sum-admit; S4-sum-chal; S5-lib-rec-c4/c2; "
               "S6-lib-depval-c4/c2; S7-lib-dep-c4/c2; S7b-lib-admit-c4/c2; S8b-lib-chaldep-c4; S8-lib-chal-c4/c2; "
               "S9-opaq-rec-j1-o/sr/cmp; S10-opaq-rec-j2; S11-opaq-depval-j1/j2; S12-opaq-dep-j1-sr/cmp/o; "
               "S13-opaq-dep-j2-sr/cmp/o; S14-opaq-chal-j1; S15-opaq-chal-j2/j4")
# Plan v31 line 177.
LAZY_GROUPS = {"a": 7, "b": 1, "c": 3, "d": 3, "e": 3, "f": 3, "g": 3, "h": 8, "i": 2, "j": 3, "l": 45, "m": 8,
               "n": 8, "o": 84, "p": 8, "q": 32, "r": 8, "s": 4, "t": 6, "u": 8, "v": 4, "w": 32}
LAZY_COMMON = ("o", "p", "t", "u")
# Plan v31 lines 187-195 (Common behavior oracle): population -> count.
ORACLE_POPULATIONS = {"S1-S15": 31, "o-honest": 56, "o-object": 20, "o-schema": 8, "p": 8, "t": 6, "u": 8}
# Plan v31 lines 452-468 and 500-503.
SUPPORT_SCRIPTS = {"rocqchk_name_parts": 235, "rocqchk_private_include": 24, "rocqchk_alias_label": 4,
                   "rocqchk_name_library": 2, "rocqchk_admitted_summary": 3}
KERNEL_BUGS = ("bug_22383", "bug_22947", "bug_22947_quality")
CONSUMER_UNITS = {"checkWorkers_test": 35, "validate_tags_test": 1, "checkDischarged_capture_test": 18,
                  "name_slots_test": 8}
# Plan v31 line 215: the nine named misc consumer logs.
CONSUMER_MISC_LOGS = ("misc/votour.log", "misc/rocqchk_parallel.log", "misc/rocqchk_release.log",
                      "misc/rocqchk_cook.log", "misc/rocqchk_reorder.log", "misc/rocqchk_releasetable.log",
                      "misc/statement_report_unreadable.log", "misc/statement_report_incomplete.log",
                      "misc/norec-validation-order.log")
VO_RELEVANCE_FILES = ("Init/Prelude.vo", "Init/Datatypes.vo", "Init/Logic.vo", "Init/Nat.vo")
# Plan v31 support-run table rows (lines 506-524), in table order.
SUPPORT_CONTROLS = ("support-log-missing", "support-log-empty", "support-fail-under-make-zero",
                    "support-success-row-missing", "support-report-failed", "support-count-short",
                    "support-duplicate-case", "support-substituted-case", "support-fixed-log-as-run",
                    "support-bug-pair-missing", "support-consumer-short", "support-consumer-extra",
                    "support-consumer-log-missing", "support-votour-refusal", "support-ext-count",
                    "support-ext-refuse", "support-ext-error", "support-ext-setup")
# Plan v31 line 351 and 474-476: harness paths beyond the 64 audited paths.
HARNESS_PATHS = ("test-suite/misc/rocqchk_admitted_summary.sh", "test-suite/misc/rocqchk_alias_label.sh",
                 "test-suite/misc/rocqchk_name_library.sh", "test-suite/misc/rocqchk_name_parts.sh",
                 "test-suite/misc/rocqchk_names/lib.sh", "test-suite/misc/rocqchk_private_include.sh",
                 "test-suite/misc/rocqchk_release/check.py", "test-suite/misc/rocqchk_release/fixtures/",
                 "test-suite/misc/rocqchk_release/test_check.py", "test-suite/misc/rocqchk_release_contract.sh")
ADAPT_PATHS = ("checker/checkLibrary.ml", "checker/checkWorkers.ml", "checker/coqchk_main.ml",
               "checker/mod_checking.ml")

# Plan v31 lines 512-545, verbatim per row. A row's identities share its red set.
_U1 = "U1-tag-246/247/248s1/248s2/249/250s2/251/252/253/254/255, U1-fwd-int, U1-fwd-block"
_U2 = "U2-codeptr, U2-infix"
_U3 = "U3-custom-_i/_j/_n/_j-old"
_U4 = "U4-wsize-below/major/max/zero, U4-nobj-below, U4-datalen-above"
_U5 = "U5-dblarr8-big/little, U5-dblarr32-big/little, U5-dblarr64-big/little"
PLAN_MUTANT_ROWS = (
    (("mu-w1-summary",), "S1-sum-rec, S2-sum-depval, M6-self-rec, M7-two-rec, M8-schema-cycle-rec"),
    (("mu-w1-library",), "S5-lib-rec-c4/c2, S6-lib-depval-c4/c2"),
    (("mu-w1-opaques",), "S9-opaq-rec-j1-o/sr/cmp, S11-opaq-depval-j1"),
    (("mu-w2-summary",), "S3-sum-dep, S3b-sum-admit, S4-sum-chal, M6-self-dep, M7-two-dep"),
    (("mu-w2-library",), "S7-lib-dep-c4/c2, S7b-lib-admit-c4/c2, S8-lib-chal-c4/c2"),
    (("mu-w2-opaques",), "S12-opaq-dep-j1-sr/cmp/o, S14-opaq-chal-j1"),
    (("mu-w2-challenge",),
     "S4-sum-chal, S8-lib-chal-c4/c2, S8b-lib-chaldep-c4, S14-opaq-chal-j1, S15-opaq-chal-j2/j4"),
    (("mu-w3-hash-only",),
     "S10-opaq-rec-j2, S11-opaq-depval-j2, S13-opaq-dep-j2-sr/cmp/o, S15-opaq-chal-j2/j4, M2-chal-frame-j2"),
    (("mu-w4-two-pass",), "T1b-captured"),
    (("mu-w4-no-digest",), "T1a-swap"),
    (("mu-w5-closure",), "T2b-sr, T2b-cmp"),
    (("mu-w5-report",), "T2b-sr"),
    (("mu-w5-worker-exit",), "T2a-worker"),
    (("mu-w6-datalen",), "M2-datalen-dep"),
    (("mu-w6-nobj",), "M2-nobj-rec, M2-nobj-dep, M2-nobj1-dep"),
    (("mu-w6-whsize",), "M2b-whsize1-dep-j1/j2, M2b-whsize-huge-dep-j1/j2"),
    (("mu-w6-arity",), "M2-arity32-rec/dep, M2-arity64-rec/dep, M2-str-rec/dep"),
    (("mu-w8-grey-black",),
     BEHAVIOR_31.replace("; ", ", ") + ", M6-self-rec/dep, M7-two-rec/dep, M8-schema-cycle-rec"),
    (("mu-w8-recursive",), "M5-deep-rec, M5-deep-dep"),
    (("mu-w8-hashtbl",), "C6-linear"),
    (("mu-w10-fwd-build",), "UT8"),
    (("mu-w10-u1-rec", "mu-w10-u1-dep"), _U1 + ", U1-fwd0"),
    (("mu-w10-u1-depval", "mu-w10-u1-chal"), _U1),
    (("mu-w10-u2-rec", "mu-w10-u2-depval", "mu-w10-u2-dep", "mu-w10-u2-chal"), _U2),
    (("mu-w10-u3-rec", "mu-w10-u3-depval"), _U3),
    (("mu-w10-u3-dep", "mu-w10-u3-chal"), _U3 + ", U3-custom-_bigarr02, U3-custom-_zz"),
    (("mu-w10-u4-dep", "mu-w10-u4-chal"), _U4),
    (("mu-w10-u5-rec", "mu-w10-u5-depval", "mu-w10-u5-dep", "mu-w10-u5-chal"), _U5),
    (("mu-w3-u1-scan",), _U1),
    (("mu-w3-u2-scan",), _U2),
    (("mu-w3-u3-scan",), "U3-custom-_i/_j/_n/_j-old/_bigarr02/_zz"),
    (("mu-w3-u4-scan",), _U4),
    (("mu-w3-u5-scan",), _U5),
    (("mu-port-stock-signature",), "EXT/compile, UT10"),
    (("mu-port-votour-cycles",), "VOTOUR/cyclic-summary"),
)
COMPILE_MUTANTS = ("mu-port-stock-signature",)
PORT_MUTANTS = ("mu-port-stock-signature", "mu-port-votour-cycles")
# Red keys that are not cyclic ids of F's inventory: UT cases, the external compile, the votour display smoke.
NON_CYCLIC_RED = ("UT8", "UT10", "EXT/compile", "VOTOUR/cyclic-summary")

# Classes with no real capture anywhere yet: key -> (fixture path the parent adds once captured, class). A records
# directory of a candidate run or a mutant also holds head.txt, the full SHA of the head it ran for.
NO_REAL_CAPTURE = {
    "r1-records-B": ("records/r1-B/", "R1 runner Job records of the baseline run at B (950 required keys)"),
    "r1-records-B-all-pass": ("records/r1-B-all-pass/", "R1 Job records at B in which every key passes"),
    "r1-records-H": ("records/r1-H/", "R1 runner Job records of the candidate C run for H (1485 required keys)"),
    "r1-records-H-fail": ("records/r1-H-fail/", "R1 candidate Job records at H in which one required key fails"),
    "k1-bundle": ("bundles/k1/k1.json",
                  "k1 bundle collected from the B and C Jobs, its support section holding the five script logs "
                  "with retention records, the report command, the three kernel-bug pairs, the consumer logs and "
                  "the votour guided smoke"),
    "lazy-common-rows": ("records/lazy-common/", "per-target records of the 106 lazyopaque o/p/t/u rows"),
    "lazy-full-rows": ("records/lazy-full/", "per-target records of the 283 lazyopaque rows"),
    "judges-verbose": ("records/test_judges-v.log.txt",
                       "verbose test_judges.py output naming the 14 C6LinearRule methods"),
    "honest-fixtures": ("records/honest-fixtures/", "compile records of the 15 honest .v fixtures"),
    "compare-532": ("records/compare-532.log.txt", "compare.sh log with 532 held runs under COMPARE_STRICT=1"),
    "type-error-raw": ("records/type-error/",
                       "raw rocqchk output of the controlled Type error outcome (lazyopaque g, o illtyped)"),
    "failed-forge": ("records/failed-forge/", "a failed forge/readback record of a profile run"),
    "reference-failure": ("records/reference-failure/", "a failed reference run of a profile"),
    "c-name-status": ("records/c-name-status.txt", "git diff --no-renames --name-status B C at the candidate cut"),
    "c-conflicts": ("records/c-conflicts.txt", "the conflicted paths of C's composition"),
    "c-inherited-ls-tree": ("records/c-inherited-ls-tree.txt", "C's blob ids of the 24 inherited conflict paths"),
}

# Plan 685-710, 772-871, 988-1022. These are identities, not captured result records.
V60_SHA256 = "98a7121b83d9223acba841f36b2231df82f809d0dceaadba7417a78538d19e5f"
K7_SHA256 = "7b1ceca0fd68502f0dcd6c0f6d9993b3fcfc10509f174cdd08a19a76427704a9"
DELIVERY_SHA256 = "1328f78dd0b63df3a4aaf59ff8d668ba730abe551d4203a04332f6d3140c6bf3"
REGISTER_SHA256 = "c757b6d9b63e5c611cecf440d537381ae91f6818c8a0f6e8cc12bf308c8d90fb"
TABLE_ID = "ab088bc7-cdca-4a74-adff-341eea9c70ce"
DELIVERY_MARKER = "Release delivery dispatch://BET-2522"
DELIVERY_ROWS = (
    ("3b680668-ef87-4b09-8b5f-ef922c2e7088", "a482dba7-0674-479a-a80b-200a10326e37",
     "0bbffb90-14df-4b6c-ac83-0c2d529d68bf", "BET-2469"),
    ("be050065-bdfb-4cde-b5fe-a28b36145f41", "3a65e93a-d86b-4306-9781-78a0ce900742",
     "5f9720d5-8034-474f-90e3-56f4a2a36e3e", "BET-2469"),
    ("162f53af-ac3b-4d10-ad1c-ea0fccaaef67", "3158436d-a585-434b-9905-c8a195f40688",
     "e75570ff-9eab-4cd4-92fb-58fcb38ad7ef", "BET-2483"))
PARENT_LABELS = (
    "R1 setup", "R1 check", "R1 before", "R1 after", "R1 grade",
    "R2 statements", "R2 specification", "R2 implementation", "R2 approval",
    "R3 review", "R3 grading decision", "R3 open blocking findings", "R4 map", "R4 without",
    "R5 cases", "R5 missing file", "R5 empty", "R5 silence", "R5 partial", "R5 skipped",
    "R5 negative control", "R7 row", "R7 new defects", "R11")
V60_LABELS = PARENT_LABELS[:20] + ("R1 carried",)
COMMON_FAILURE_ROWS = ("missing-file", "empty-output", "silent-zero", "skipped-one", "skipped-all", "short-count")
CONSUMER_BASE = "ed21d78baba285a7770229b1fab704dce92d250a"
# Consumer-owned v1: BET-2533 comments 62829456-5b48-43b9-b781-863c280a370e (seven keys)
# and 3d3dd642-875d-400c-8a94-18f81f0f9e4e (the exact Boolean-valued absence object).
SCANNER_OBS_KEYS = ("schema_version", "case_id", "producer_sha", "consumer_sha", "harness_sha256",
                    "binary_sha256", "observations")
K2_FAILURE_ROWS = COMMON_FAILURE_ROWS + (
    "comparison-missing", "comparison-blocking", "review-same-family", "review-model-missing",
    "review-wrong-head", "port-not-carried", "adapted-disposition-missing", "indmerge-present",
    "original-fix-direct-parent", "parent-missing", "parent-reordered", "unknown-carriage-shape",
    "audit-unreadable", "parent-report-missing-baseline", "parent-report-missing-candidate",
    "parent-report-extra", "parent-report-duplicate", "parent-substituted", "rehearsal-target-substituted",
    "hidden-new-lost-hunk-same-exit3", "disposition-review-other-head", "disposition-review-other-diagnostic",
    "d2-comment-restored", "positive-without-baseline-positive-candidate")
K3_FAILURE_ROWS = COMMON_FAILURE_ROWS + (
    "commit-unverified", "tag-wrong-target", "pointer-written-by-child", "handoff-missing",
    "reconciliation-missing", "reconciliation-port-labelled-pr26", "image-not-current",
    "image-wrong-ancestry", "assessment-missing", "affected-lane-answer-missing",
    "member-tip-deleted", "digest-deleted")
K4_GLOBAL_CONTROLS = (
    "incomplete-roster", "normal-child-delivery-only", "reader-digest", "input-digest", "document-identity",
    "duplicate-row", "unexpected-row", "children-omits-delivery-child", "children-extra-key",
    "children-duplicate-key", "children-empty", "reader-fail-complete-roster", "reader-read-error",
    "body-read-no-pr-yet", "body-read-via-r7-comment", "body-read-line-missing") + COMMON_FAILURE_ROWS
K4_ROW_CONTROLS = ("remove-marker", "plain-link", "wrong-column", "primary-removed", "primary-substituted",
                   "changed-kind", "changed-owner", "changed-fixed")


def delivery_controls(include_optional):
    rows = DELIVERY_ROWS if include_optional else DELIVERY_ROWS[:2]
    return K4_GLOBAL_CONTROLS + tuple("%s-%s" % (case, row[0]) for row in rows for case in K4_ROW_CONTROLS)


NO_REAL_CAPTURE.update({
    "current-image": ("records/current-image/entry.yaml", "public projection of the authoritative current image"),
    "review-result-public": ("representative/D/D1-result.json", "approved public excerpt of a real Dispatch result"),
    "register-public": ("register/spec-v1240-rows.md", "approved public excerpts of v1240's three selected rows"),
    "x2-live-output": ("preedit/x2-corrected/reader/stdout.txt", "approved public excerpt of corrected X2"),
    "x3-pending-output": ("preedit/x3/stdout.txt", "approved public excerpt of X3's pending k11 output"),
    "k7-positive-output": ("delivery-reader/selected-delivery-positive/stdout.txt",
                           "approved public excerpt of the real k7 PASS output on inert inputs"),
    "k7-failure-output": ("delivery-reader/delivery-child-record-still-required/stdout.txt",
                          "approved public excerpt of the real k7 FAIL output on inert inputs"),
})
for _names, _red in PLAN_MUTANT_ROWS:
    for _name in _names:
        NO_REAL_CAPTURE["mutant-" + _name] = ("records/mutants/%s/" % _name,
                                              "isolated candidate Job record of source mutant %s at C" % _name)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def manifest_rows():
    with open(FIXTURES / "MANIFEST.tsv", newline="") as stream:
        return {row["path"]: row for row in csv.DictReader(stream, delimiter="\t")}


def expand_slashes(text, sep=", "):
    """Plan id lists: 'S9-opaq-rec-j1-o/sr/cmp' is S9-opaq-rec-j1-o, S9-opaq-rec-j1-sr, S9-opaq-rec-j1-cmp. The
    non-cyclic red keys (EXT/compile, VOTOUR/cyclic-summary, UT cases) are single keys."""
    out = []
    for group in (g.strip() for g in text.split(sep)):
        if group in NON_CYCLIC_RED:
            out.append(group)
            continue
        first, *alts = group.split("/")
        prefix = first[:first.rindex("-") + 1]
        out.append(first)
        out.extend(prefix + alt for alt in alts)
    return out


def category(cyclic_id):
    if cyclic_id == "DIFF-corpus":
        return "DIFF"
    if cyclic_id.startswith("C6-"):
        return "C6"
    return cyclic_id[0]


class ReleaseCheckTests(unittest.TestCase):
    maxDiff = None

    # ------------------------------------------------------------------ fixtures, captures and the validator

    def fixture_bytes(self, rel):
        """The bytes of a fixture, checked against its MANIFEST row. A captured object that is itself compressed
        (x1-records.tar.gz) matches its row as stored; a fixture stored gzip-compressed for size, as <name>.gz,
        has a row naming its uncompressed bytes."""
        rows = manifest_rows()
        self.assertIn(rel, rows, "fixture %s is not listed in fixtures/MANIFEST.tsv" % rel)
        data = (FIXTURES / rel).read_bytes()
        if rel.endswith(".gz") and sha256(data) != rows[rel]["sha256"]:
            data = gzip.decompress(data)
        self.assertEqual(len(data), int(rows[rel]["bytes"]), "fixture %s: byte length differs from MANIFEST" % rel)
        self.assertEqual(sha256(data), rows[rel]["sha256"], "fixture %s: sha256 differs from MANIFEST" % rel)
        return data

    def fixture_text(self, rel):
        return self.fixture_bytes(rel).decode("utf-8")

    def fixture_json(self, rel):
        return json.loads(self.fixture_text(rel))

    def fixture_tsv(self, rel):
        return list(csv.DictReader(io.StringIO(self.fixture_text(rel)), delimiter="\t"))

    def require_capture(self, key):
        """The fixture path of a capture class; fails 'no real capture: <class>' while the parent has not added it."""
        rel, cls = NO_REAL_CAPTURE[key]
        rows = manifest_rows()
        present = rel in rows if not rel.endswith("/") else any(p.startswith(rel) for p in rows)
        if not present:
            self.fail("no real capture: %s (fixture %s)" % (cls, rel))
        for p in rows:
            if p == rel or (rel.endswith("/") and p.startswith(rel)):
                self.fixture_bytes(p)
        return FIXTURES / rel

    def tmpdir(self):
        path = Path(tempfile.mkdtemp(prefix="rocqchk-release-test."))
        self.addCleanup(shutil.rmtree, path, True)
        return path

    def place(self, root, mapping):
        """Copy verified fixtures into root: mapping {fixture path: path under root}."""
        root = Path(root)
        for rel, dest in mapping.items():
            target = root / dest
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(self.fixture_bytes(rel))
        return root

    def check(self):
        self.assertTrue(CHECK_PY.is_file(), "P1 red-first: the release evidence validator check.py is absent")
        spec = importlib.util.spec_from_file_location("rocqchk_release_check", CHECK_PY)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def run_check(self, *args):
        self.assertTrue(CHECK_PY.is_file(), "P1 red-first: the release evidence validator check.py is absent")
        return subprocess.run([sys.executable, str(CHECK_PY)] + [str(a) for a in args], cwd=str(TEST_SUITE),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=1800)

    # ------------------------------------------------------------------ frozen inventories

    def f_inventory(self):
        """F's literal inventory: [(id, paths, third column or '')], 139 rows."""
        rows = []
        for line in self.fixture_text("derived/f-cyclic-inventory.tsv").splitlines():
            cols = line.split("\t")
            rows.append((cols[0], cols[1], cols[2] if len(cols) > 2 else ""))
        return rows

    def primary_ids(self):
        return [i for i, _, flag in self.f_inventory() if flag != "tag-above-limit"]

    def case_table(self, limit):
        return [r for r in self.fixture_tsv("derived/f-case-table.tsv") if r["limit"] == str(limit)]

    def lazy_rows(self):
        return self.fixture_tsv("derived/f-lazyopaque-targets.tsv")

    @staticmethod
    def lazy_key(row):
        return "%s/%s/%s/j%s/%s" % (row["group"], row["selection"], row["mutation"], row["j"], row["debug"])

    def audited_map(self):
        return self.fixture_json(AUDITED_MAP)

    def source_paths(self):
        return [line.split("\t")[1] for line in self.fixture_text("derived/o-f-name-status.txt").splitlines()]

    def ls_tree(self, rel):
        out = {}
        for line in self.fixture_text(rel).splitlines():
            meta, path = line.split("\t")
            out[path] = meta.split()[2]
        return out

    def plan_mutants(self):
        out = {}
        for names, red in PLAN_MUTANT_ROWS:
            for name in names:
                out[name] = expand_slashes(red)
        return out

    # ------------------------------------------------------------------ outcomes of real captures

    def raw_outcome(self, case):
        """A raw rocqchk call of the F refusal capture: its recorded exit and both raw streams, bound to the
        capture's roster row."""
        base = "raw-refusal/captures/%s/" % case
        record = self.fixture_json(base + "invocation.json")
        stdout, stderr = self.fixture_bytes(base + "stdout.bin"), self.fixture_bytes(base + "stderr.bin")
        roster = {r["capture"]: r for r in self.fixture_tsv("raw-refusal/collection/capture-roster.tsv")}[case]
        self.assertEqual((int(roster["exit"]), roster["stdout_sha256"], roster["stderr_sha256"]),
                         (record["exit"], sha256(stdout), sha256(stderr)))
        return {"exit": record["exit"], "signal": None, "timed_out": False,
                "output": stdout.decode("utf-8") + stderr.decode("utf-8"), "compare_out": None}

    def o_outcome(self, case):
        """A case of O's baseline Job (OCaml 4.14.2, the primary runtime): exit, signal ('timeout' marks the 60 s
        limit), raw output, -compare-out."""
        self.assertIn("compiled with OCaml 4.14.2", self.fixture_text("gcs/BET-2469/baseline-O/version.txt"))
        base = "gcs/BET-2469/baseline-O/cases/%s." % case
        record = self.fixture_json(base + "json")
        timed_out = record["signal"] == "timeout"
        return {"exit": record["exit"], "signal": None if timed_out else record["signal"], "timed_out": timed_out,
                "output": self.fixture_text(base + "out"), "compare_out": record.get("compare_out")}

    def assert_verdict(self, check, population, outcome, status, cls):
        got_status, reason = check.behavior_verdict(population, outcome)
        self.assertEqual(got_status, status, reason)
        self.assertIn(cls, reason.lower())

    # ------------------------------------------------------------------ job directories of real records

    def nmh4r_job(self, root):
        return self.place(Path(root) / "bet2522-fixtures-nmh4r", {
            "gcs/BET-2522/nmh4r/collection/worker.log.txt": "collection/worker.log",
            "gcs/BET-2522/nmh4r/collection/failure.json": "collection/failure.json",
            "gcs/BET-2522/nmh4r/entry-exit.txt": "entry-exit.txt"})

    def f_plant_job(self, root, job):
        base = "gcs/BET-2469/r1-F/%s/" % job
        mapping = {base + "logs/misc/rocqchk_cyclic.log.txt": "logs/misc/rocqchk_cyclic.log",
                   base + "steps.txt": "steps.txt"}
        if job == "bet2469-r1-7psnt":
            mapping[base + "stages.txt"] = "stages.txt"
        return self.place(Path(root) / job, mapping)

    def jdz4p_job(self, root):
        return self.place(Path(root) / "bet2469-r1-jdz4p", {
            "representative/R/R1-cyclic.log.txt": "logs/misc/rocqchk_cyclic.log",
            "gcs/BET-2469/r1-F/bet2469-r1-jdz4p/plant.txt": "plant.txt",
            "gcs/BET-2469/r1-F/bet2469-r1-jdz4p/steps.txt": "steps.txt"})

    def failed_x1_job(self, root):
        mapping = {}
        for d in ("bet2522-preedit-x1-xmbnj-final-record", "bet2522-preedit-x1-xmbnj-logs"):
            for name in ("argv.json", "record.json", "status.txt", "stderr.txt", "stdout.txt"):
                mapping["capture-records/%s/%s" % (d, name)] = "%s/%s" % (d, name)
        return self.place(Path(root) / "bet2522-preedit-x1-xmbnj", mapping)

    def mutant_job(self, root):
        base = "gcs/BET-2469/r1-mutant/bet2469-r1-9fcpl/"
        return self.place(Path(root) / "bet2469-r1-9fcpl", {
            base + "apply.log.txt": "apply.log", base + "stages.txt": "stages.txt", base + "done.txt": "done.txt",
            base + "steps.txt": "steps.txt", base + "r1-block.txt": "r1-block.txt",
            base + "logs/misc/rocqchk_cyclic.log.txt": "logs/misc/rocqchk_cyclic.log",
            "representative/R/R3-log.log.txt": "logs/unit-tests/checker/marshalScan_test.ml.log",
            "representative/R/R3-patch.patch": "inputs/mu-w1-opaques.patch"})

    def x1_dir(self, root):
        """The X1 replacement records (x1/run, x1/compile, ...) extracted unchanged from the retained archive, which
        the Job's checked, read-back success record names."""
        data = self.fixture_bytes("gcs/BET-2522/x1r/x1-records.tar.gz")
        success = self.fixture_json("gcs/BET-2522/x1r/x1-success.json")
        self.assertEqual((success["status"], success["shape_verdict"], success["uploads"]["records"]["sha256"]),
                         ("success", "expected shape", sha256(data)))
        root = Path(root)
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
            for member in archive.getmembers():
                if member.isfile() and member.name.startswith("x1/"):
                    target = root / member.name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive.extractfile(member).read())
        return root / "x1"

    @staticmethod
    def rewrite_stream(run_dir, name, data):
        """Plant one change in a record.py stream and bind it in record.json, as record.py writes it."""
        run_dir = Path(run_dir)
        (run_dir / name).write_bytes(data)
        record = json.loads((run_dir / "record.json").read_text())
        record["files"][name]["bytes"] = len(data)
        record["files"][name]["sha256"] = sha256(data)
        (run_dir / "record.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")

    def set_exit(self, run_dir, code):
        self.rewrite_stream(run_dir, "status.txt", b"%d\n" % code)
        record = json.loads((Path(run_dir) / "record.json").read_text())
        record["exit"] = code
        (Path(run_dir) / "record.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")

    # ================================================================== inventories (plan lines 158-178, 197)

    def test_inventory_identity_set(self):
        inventory = self.f_inventory()
        ids = [i for i, _, _ in inventory]
        self.assertEqual(len(inventory), 139)
        self.assertEqual(len(set(ids)), 139, "duplicate literal ids in F's inventory")
        self.assertEqual([i for i, _, flag in inventory if flag], ["U1-tag-244", "U1-tag-245"])
        self.assertEqual({flag for _, _, flag in inventory}, {"", "tag-above-limit"})
        primary = self.primary_ids()
        self.assertEqual(collections.Counter(category(i) for i in primary), CATEGORY_COUNTS)
        behavior_cyclic = [i for i in primary if category(i) == "S" and i != "S16-vm"]
        self.assertEqual(behavior_cyclic, expand_slashes(BEHAVIOR_31, "; "))
        self.assertEqual(len(behavior_cyclic), 31)
        strict = [i for i in primary if i != "DIFF-corpus"]
        self.assertEqual(len(strict), 136)

        # cases.py's placements and names: 622 entries with one DIFF at tag 245, 653 primary runs at tag 243.
        table = {}
        for limit, entries, aggregate in ((245, 622, primary), (243, 654, ids)):
            rows = self.case_table(limit)
            names = [r["name"] for r in rows]
            self.assertEqual(len(rows), entries)
            self.assertEqual(len(set(names)), entries, "duplicate run names in F's case table")
            self.assertEqual([r["id"] for r in rows].count("DIFF-corpus"), 1)
            self.assertEqual(sum(1 for r in rows if r["id"] != "DIFF-corpus"), entries - 1)
            for r in rows:
                self.assertEqual(r["name"], r["id"] + ("" if r["placement"] == "-" else r["placement"]))
            # C6-linear is derived from the three C6 runs; every other id has runs.
            self.assertEqual(set(r["id"] for r in rows), set(aggregate) - {"C6-linear"})
            table[limit] = names

        lazy = self.lazy_rows()
        lazy_keys = [self.lazy_key(r) for r in lazy]
        self.assertEqual(len(lazy), 283)
        self.assertEqual(len(set(lazy_keys)), 283, "duplicate lazyopaque loop-coordinate keys")
        self.assertEqual(collections.Counter(r["group"] for r in lazy), LAZY_GROUPS)
        self.assertNotIn("k", {r["group"] for r in lazy})
        lazy_common = [self.lazy_key(r) for r in lazy if r["group"] in LAZY_COMMON]
        self.assertEqual(len(lazy_common), 106)
        self.assertEqual(collections.Counter(r["group"] for r in lazy if r["group"] in LAZY_COMMON),
                         {"o": 84, "p": 8, "t": 6, "u": 8})
        self.assertEqual(sum(ORACLE_POPULATIONS.values()), 31 + 106)

        check = self.check()
        # Each substitute is a key the manifest does not hold; tag 243's own runs (U1-tag-244/245) for tag 245.
        tag243_only = [n for n in table[243] if n not in set(table[245])]
        self.assertEqual({n.split(".")[0] for n in tag243_only}, {"U1-tag-244", "U1-tag-245"})
        manifests = (("cyclic-literal", ids, "U1-tag-246x"),
                     ("cyclic-strict", strict, "U1-tag-244"),
                     ("behavior-cyclic", behavior_cyclic, "S16-vm"),
                     ("behavior", behavior_cyclic + lazy_common, lazy_keys[0]),
                     ("case-table-245", table[245], tag243_only[0]),
                     ("case-table-243", table[243], "S1-sum-rec.j9"),
                     ("lazy-full", lazy_keys, "a/-/-/j1/d"),
                     ("lazy-common", lazy_common, lazy_keys[0]))
        for name, expected, foreign in manifests:
            with self.subTest(manifest=name):
                self.assertNotIn(foreign, expected)
                self.assertEqual(list(check.manifest(name)), expected)
                self.assertEqual(check.validate_inventory(name, list(expected)), [])
                missing = check.validate_inventory(name, expected[1:])
                self.assertTrue(any(expected[0] in f for f in missing), missing)
                duplicate = check.validate_inventory(name, expected + [expected[0]])
                self.assertTrue(any(expected[0] in f and "duplicate" in f.lower() for f in duplicate), duplicate)
                # Substitution keeps the total and still fails, naming both identities.
                substituted = check.validate_inventory(name, expected[:-1] + [foreign])
                self.assertTrue(any(expected[-1] in f for f in substituted), substituted)
                self.assertTrue(any(foreign in f for f in substituted), substituted)

    # ================================================================== common behaviour oracle (plan 180-200)

    def test_behavior_cycle_routes(self):
        check = self.check()
        # F's real refusals: serial, -j 2 main intern scan, dependency route, statement-report routes. The scan-on
        # call adds checker-scan trace lines, which the common oracle ignores.
        for case in ("S1-sum-rec.scan-off", "S1-sum-rec.scan-on", "S9-opaq-rec-j1-o.scan-off",
                     "S10-opaq-rec-j2.scan-off", "S13-opaq-dep-j2-o.scan-off", "S13-opaq-dep-j2-sr.scan-off",
                     "T2b-sr.scan-off"):
            with self.subTest(capture=case):
                self.assert_verdict(check, "S1-S15", self.raw_outcome(case), "pass", "fatal object refusal")
        # O's real outcomes on the same kind of cyclic input: none is the bounded fatal refusal.
        for case, cls in (("C2-rec-o-j1", "stack overflow"), ("C4-rec-o-j1", "timeout"),
                          ("S15-c5cyc-chal-cmp-j2", "passing compare verdict"), ("H-c4-depval-o-j1", "exit 0"),
                          ("M2o-block32-dep-o-j1", "signal"), ("M2o-datalen-big-dep-o-j1", "out of memory")):
            with self.subTest(capture=case):
                self.assert_verdict(check, "S1-S15", self.o_outcome(case), "fail", cls)

    def test_behavior_honest_controls(self):
        check = self.check()
        for case in ("H-c4-depval-o-j1", "H-c5-dep-cmp-j1"):
            with self.subTest(capture=case):
                self.assert_verdict(check, "o-honest", self.o_outcome(case), "pass", "exit 0")
        with self.subTest(capture="S1-sum-rec.scan-off"):
            self.assert_verdict(check, "o-honest", self.raw_outcome("S1-sum-rec.scan-off"), "fail",
                                "fatal object refusal")
        for case, cls in (("C4-rec-o-j1", "timeout"), ("M2o-block32-dep-o-j1", "signal"),
                          ("C2-rec-o-j1", "stack overflow")):
            with self.subTest(capture=case):
                self.assert_verdict(check, "o-honest", self.o_outcome(case), "fail", cls)
        # One planted fault: the honest run's CONTEXT SUMMARY cut off, exit still 0 - not a complete result.
        with self.subTest(capture="H-c4-depval-o-j1 without its context summary"):
            outcome = self.o_outcome("H-c4-depval-o-j1")
            self.assertIn("CONTEXT SUMMARY", outcome["output"])
            outcome["output"] = outcome["output"].split("CONTEXT SUMMARY")[0]
            self.assert_verdict(check, "o-honest", outcome, "fail", "incomplete")

    def test_behavior_object_controls(self):
        check = self.check()
        with self.subTest(capture="M2o-empty-recnorec-o-j1"):
            self.assert_verdict(check, "o-object", self.o_outcome("M2o-empty-recnorec-o-j1"), "pass",
                                "fatal object refusal")
        with self.subTest(capture="S9-opaq-rec-j1-o.scan-off"):
            self.assert_verdict(check, "o-object", self.raw_outcome("S9-opaq-rec-j1-o.scan-off"), "pass",
                                "fatal object refusal")
        for case, cls in (("M4-wrongtype-recnorec-o-j1", "validation failed"), ("M2o-block32-dep-o-j1", "signal"),
                          ("M3-shared8-zero-recnorec-o-j1", "anomaly"), ("H-c4-depval-o-j1", "exit 0")):
            with self.subTest(capture=case):
                self.assert_verdict(check, "o-object", self.o_outcome(case), "fail", cls)

    def test_behavior_schema_controls(self):
        check = self.check()
        with self.subTest(capture="M4-wrongtype-recnorec-o-j1"):
            self.assert_verdict(check, "o-schema", self.o_outcome("M4-wrongtype-recnorec-o-j1"), "pass",
                                "validation failed")
        # Old schema/type-error controls stay distinct from malformed-Marshal refusals, anomalies and crashes.
        for case, cls in (("M3-shared8-zero-recnorec-o-j1", "anomaly"), ("C2-rec-o-j1", "stack overflow"),
                          ("M2o-empty-recnorec-o-j1", "fatal object refusal")):
            with self.subTest(capture=case):
                self.assert_verdict(check, "o-schema", self.o_outcome(case), "fail", cls)
        with self.subTest(capture="S1-sum-rec.scan-off"):
            self.assert_verdict(check, "o-schema", self.raw_outcome("S1-sum-rec.scan-off"), "fail",
                                "fatal object refusal")
        with self.subTest(capture="type error"):
            run = self.require_capture("type-error-raw")
            record = json.loads((run / "record.json").read_text())
            outcome = {"exit": record["exit"], "signal": None, "timed_out": False,
                       "output": (run / "stdout.txt").read_text() + (run / "stderr.txt").read_text(),
                       "compare_out": None}
            self.assert_verdict(check, "o-schema", outcome, "pass", "type error")

    def test_behavior_segment_bound(self):
        check = self.check()
        for outcome, name in ((self.raw_outcome("S13-opaq-dep-j2-o.scan-off"), "S13-opaq-dep-j2-o.scan-off"),
                              (self.o_outcome("M2o-empty-recnorec-o-j1"), "M2o-empty-recnorec-o-j1")):
            with self.subTest(capture=name):
                self.assert_verdict(check, "p", outcome, "pass", "fatal object refusal")
        # Stock's unvalidated read of a value past its segment: SIGSEGV or worse, never acceptance.
        for case, cls in (("M2o-block32-dep-o-j1", "signal"), ("M3-shared8-zero-recnorec-o-j1", "anomaly"),
                          ("H-c4-depval-o-j1", "exit 0")):
            with self.subTest(capture=case):
                self.assert_verdict(check, "p", self.o_outcome(case), "fail", cls)

    def test_behavior_huge_header(self):
        check = self.check()
        with self.subTest(capture="S9-opaq-rec-j1-o.scan-off"):
            self.assert_verdict(check, "t", self.raw_outcome("S9-opaq-rec-j1-o.scan-off"), "pass",
                                "fatal object refusal")
        # A huge declared data length: stock's allocation failure (exit 129, Out of memory) is the defect.
        for case, cls in (("M2o-datalen-big-dep-o-j1", "out of memory"), ("C4-rec-o-j1", "timeout"),
                          ("C2-rec-o-j1", "stack overflow")):
            with self.subTest(capture=case):
                self.assert_verdict(check, "t", self.o_outcome(case), "fail", cls)

    def test_behavior_unsafe_bytes(self):
        check = self.check()
        with self.subTest(capture="S13-opaq-dep-j2-o.scan-off"):
            self.assert_verdict(check, "u", self.raw_outcome("S13-opaq-dep-j2-o.scan-off"), "pass",
                                "fatal object refusal")
        for case, cls in (("M2o-block32-dep-o-j1", "signal"), ("M3-shared8-zero-recnorec-o-j1", "anomaly"),
                          ("H-c4-depval-o-j1", "exit 0")):
            with self.subTest(capture=case):
                self.assert_verdict(check, "u", self.o_outcome(case), "fail", cls)

    def test_setup_failure_is_not_a_defect(self):
        root = self.tmpdir()
        # What each BET-2469 plant run at F did, from its own plant record: the committed C4.v fixture source lost.
        for job, applied in (("bet2469-r1-7psnt", "applied: deleted test-suite/misc/rocqchk_cyclic/src/C4.v"),
                             ("bet2469-r1-phtqf", "applied: truncated test-suite/misc/rocqchk_cyclic/src/C4.v to 0 bytes"),
                             ("bet2469-r1-zq7hv", "applied: removed the case-table runs of S5-lib-rec-c4 from")):
            self.assertTrue(self.fixture_text("gcs/BET-2469/r1-F/%s/plant.txt" % job).startswith(applied), job)
        jobs = (("missing-module", self.nmh4r_job(root), "vo_segments"),
                ("fixture-deleted", self.f_plant_job(root, "bet2469-r1-7psnt"), "not run"),
                ("fixture-empty", self.f_plant_job(root, "bet2469-r1-phtqf"), "not run"),
                ("failed-job", self.failed_x1_job(root), "BackoffLimitExceeded"))
        check = self.check()
        for row, job, cause in jobs:
            with self.subTest(row=row):
                profile = check.collect_profile(job)
                self.assertEqual(profile["status"], "setup", profile["reason"])
                self.assertIn(cause, profile["reason"])
                self.assertEqual(profile["defect_rows"], [])
                self.assertNotIn("fail", set(profile["rows"].values()))
        # One case-table run removed (BET-2469 plant=skipped at F): FAIL with that row key, still no defect proof.
        with self.subTest(row="skipped-one"):
            profile = check.collect_profile(self.f_plant_job(root, "bet2469-r1-zq7hv"))
            self.assertNotEqual(profile["status"], "pass")
            self.assertEqual(profile["defect_rows"], [])
            self.assertEqual([k for k, v in profile["rows"].items() if v != "ok"], ["S5-lib-rec-c4"])
            self.assertEqual(profile["rows"]["S5-lib-rec-c4"], "not run")
        for row, cause in (("failed-forge", "forge"), ("reference-failure", "reference")):
            with self.subTest(row=row):
                profile = check.collect_profile(self.require_capture(row))
                self.assertEqual(profile["status"], "setup", profile["reason"])
                self.assertIn(cause, profile["reason"].lower())
                self.assertEqual(profile["defect_rows"], [])
                self.assertNotIn("fail", set(profile["rows"].values()))

    # ================================================================== support runs (plan 417-527)

    def test_support_roster_inventory(self):
        cases = self.fixture_tsv("audited-reaching-map/misc-support-cases.tsv")
        roster = self.fixture_json("audited-reaching-map/misc-support-roster.json")
        self.assertEqual(len(cases), 268)
        self.assertEqual(collections.Counter(r["script"] for r in cases), SUPPORT_SCRIPTS)
        kinds = collections.Counter(r["kind"] for r in cases)
        self.assertEqual(kinds, {"fixed-log policy assertion": 27, "checker target assertion": 233,
                                 "honest checker setup/control": 8})
        keys = ["%s/%s" % (r["script"], r["id"]) for r in cases]
        self.assertEqual(len(set(keys)), 268)
        self.assertEqual(roster["B"], B)
        self.assertEqual((roster["script_results_per_revision"], roster["assertion_records_per_revision"],
                          roster["fixed_log_assertions"],
                          roster["known_checker_invocations_excluding_name_parts_honest_twins"]), (5, 268, 27, 241))
        self.assertEqual(roster["by_script"], SUPPORT_SCRIPTS)
        self.assertEqual([(r["script"], r["id"], r["kind"]) for r in roster["rows"]],
                         [(r["script"], r["id"], r["kind"]) for r in cases])
        self.assertEqual(tuple(b["name"] for b in roster["bug_regressions"]), KERNEL_BUGS)
        fixed = [k for k, r in zip(keys, cases) if r["kind"] == "fixed-log policy assertion"]
        checker = [k for k, r in zip(keys, cases) if r["kind"] != "fixed-log policy assertion"]

        check = self.check()
        manifests = [("support-records", keys), ("support-fixed-log", fixed), ("support-checker", checker),
                     ("support-scripts", list(SUPPORT_SCRIPTS)), ("kernel-bug-pairs", list(KERNEL_BUGS)),
                     ("consumer-misc-logs", list(CONSUMER_MISC_LOGS)),
                     ("vo_relevance-files", list(VO_RELEVANCE_FILES))]
        manifests += [("support:" + s, [k for k in keys if k.startswith(s + "/")]) for s in SUPPORT_SCRIPTS]
        for name, expected in manifests:
            with self.subTest(manifest=name):
                self.assertEqual(list(check.manifest(name)), expected)
        for unit, count in CONSUMER_UNITS.items():
            with self.subTest(manifest="consumer:" + unit):
                names = list(check.manifest("consumer:" + unit))
                self.assertEqual(len(names), count)
                self.assertEqual(len(set(names)), count)
        # 76 named consumer keys at H (plan line 966): 9 logs, 35+1+18+8 unit cases, votour smoke, 4 FILE lines.
        self.assertEqual(len(CONSUMER_MISC_LOGS) + sum(CONSUMER_UNITS.values()) + 1 + len(VO_RELEVANCE_FILES), 76)
        for row, observed, named in (
                ("exact", list(keys), ()),
                ("missing", keys[:-1], (keys[-1],)),
                ("duplicate", keys + [keys[0]], (keys[0],)),
                ("substituted", keys[:-1] + ["rocqchk_name_parts/unknown"], (keys[-1], "rocqchk_name_parts/unknown"))):
            with self.subTest(row=row):
                findings = check.validate_inventory("support-records", observed)
                self.assertEqual(findings == [], not named, findings)
                for key in named:
                    self.assertTrue(any(key in f for f in findings), findings)

    def test_support_runs(self):
        root = self.tmpdir()
        check = self.check()

        def x1_copy(name):
            return self.x1_dir(root / name)

        def stdout_lines(x1):
            return (x1 / "run" / "stdout.txt").read_bytes().splitlines(keepends=True)

        def ext(row):
            """vo_relevance rows on the real X1 record and one planted fault each."""
            if row == "pass":
                status, findings = check.vo_relevance_verdict(x1_copy("pass"))
                self.assertEqual((status, list(findings)), ("pass", []))
                return
            if row == "support-ext-count":
                for label, edit in (("three", lambda ls: ls[:-1]), ("five", lambda ls: ls + ls[-1:])):
                    x1 = x1_copy("count-" + label)
                    lines = stdout_lines(x1)
                    self.assertTrue(lines[-1].startswith(b"FILE\t"))
                    self.rewrite_stream(x1 / "run", "stdout.txt", b"".join(edit(lines)))
                    status, findings = check.vo_relevance_verdict(x1)
                    self.assertEqual(status, "fail", label)
                    self.assertTrue(any("FILE" in f for f in findings), findings)
            elif row == "support-ext-refuse":
                for name, old, new in (("Datatypes.vo", b"\t15\t0\tok", b"\t15\t1\tok"),
                                       ("Logic.vo", b"\t8\t0\tok", b"\t8\t0\tREFUSE")):
                    x1 = x1_copy("refuse-" + name)
                    lines = stdout_lines(x1)
                    hits = [n for n, l in enumerate(lines) if l.startswith(b"FILE\t") and name.encode() in l]
                    self.assertEqual(len(hits), 1)
                    self.assertIn(old, lines[hits[0]])
                    lines[hits[0]] = lines[hits[0]].replace(old, new)
                    self.rewrite_stream(x1 / "run", "stdout.txt", b"".join(lines))
                    status, findings = check.vo_relevance_verdict(x1)
                    self.assertEqual(status, "fail", name)
                    self.assertTrue(any(name in f for f in findings), findings)
            elif row == "support-ext-error":
                x1 = x1_copy("error-exit")
                self.set_exit(x1 / "run", 2)
                self.assertEqual(check.vo_relevance_verdict(x1)[0], "fail")
                # A real stdout line of another tool (F's rocqchk banner) is neither PACKET nor FILE.
                x1 = x1_copy("error-line")
                banner = self.fixture_bytes("raw-refusal/captures/S1-sum-rec.scan-off/stdout.bin")
                self.rewrite_stream(x1 / "run", "stdout.txt", b"".join(stdout_lines(x1)) + banner)
                self.assertEqual(check.vo_relevance_verdict(x1)[0], "fail")
            elif row == "support-ext-setup":
                x1 = x1_copy("setup")
                self.set_exit(x1 / "compile", 2)
                status, findings = check.vo_relevance_verdict(x1)
                self.assertEqual(status, "setup", findings)

        for row in ("pass",) + SUPPORT_CONTROLS:
            with self.subTest(row=row):
                if row == "pass" or row.startswith("support-ext-"):
                    ext(row)
                if row == "support-consumer-log-missing":
                    # CI TEST/timing lines of the consumer units are no framework summary.
                    text = self.fixture_text("representative/C/C2-named-suite-lines.txt")
                    self.assertIn("unit-tests/checker/checkWorkers_test.ml.log", text)
                    findings = check.consumer_log_findings("checkWorkers_test", text)
                    self.assertTrue(any("checkWorkers_test" in f for f in findings), findings)
                bundle = self.require_capture("k1-bundle")
                if row == "pass":
                    self.assertEqual(check.validate_support_runs(bundle), [])
                else:
                    out = root / ("mutate-" + row)
                    proc = self.run_check("mutate", "--check", "k1", "--case", row, "--bundle", bundle, "--out", out)
                    self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    self.assertIn(row, proc.stdout + proc.stderr)
                    self.assertIn(row, (out / "stdout.txt").read_text())

    # ================================================================== R1 runner (plan 940-966)

    def test_r1_runner_states(self):
        root = self.tmpdir()
        check = self.check()

        def records(*jobs):
            d = root / ("records-%d" % len(list(root.iterdir())))
            d.mkdir()
            for job in jobs:
                job(d)
            return d

        def r1(records_dir, role, head, *extra):
            return self.run_check("r1", "--records", records_dir, "--role", role, "--head", head, *extra)

        def count_lines(stdout):
            return [l for l in stdout.splitlines() if l.startswith("cases required: ")]

        with self.subTest(state="b-defect"):
            d = self.require_capture("r1-records-B")
            proc = r1(d, "baseline", B)
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            lines = proc.stdout.splitlines()
            self.assertEqual(lines[0], "baseline %s tree %s" % (B, BT))
            self.assertEqual(count_lines(proc.stdout), ["cases required: %d" % N_AT_B])
            self.assertTrue(any(l.startswith("FAIL ") for l in lines))
            self.assertTrue(lines[-1].startswith("cases passed: "))
            self.assertEqual(check.r1_stdout_problems(proc.stdout, "baseline"), [])

        with self.subTest(state="h-pass"):
            d = self.require_capture("r1-records-H")
            head = (d / "head.txt").read_text().strip()
            proc = r1(d, "candidate", head)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            lines = proc.stdout.splitlines()
            self.assertEqual(lines[0], "head %s" % head)
            self.assertTrue(lines[1].startswith("candidate ") and " tree " in lines[1] and " parents " in lines[1])
            self.assertEqual(lines[2], "cases required: %d" % N_AT_H)
            self.assertEqual(len(lines), 3 + N_AT_H + 1)
            self.assertTrue(all(l.startswith("ok ") for l in lines[3:-1]))
            self.assertEqual(lines[-1], "cases passed: %d" % N_AT_H)
            self.assertEqual(check.r1_stdout_problems(proc.stdout, "candidate"), [])

        with self.subTest(state="h-fail"):
            d = self.require_capture("r1-records-H-fail")
            head = (d / "head.txt").read_text().strip()
            proc = r1(d, "candidate", head)
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            self.assertEqual(count_lines(proc.stdout), ["cases required: %d" % N_AT_H])
            self.assertTrue(any(l.startswith("FAIL ") for l in proc.stdout.splitlines()))

        # A missing module, a deleted fixture and a failed Job: exit 2, never 1, whatever else the records lack.
        with self.subTest(state="setup"):
            for job in (self.nmh4r_job, lambda d: self.f_plant_job(d, "bet2469-r1-7psnt"), self.failed_x1_job):
                proc = r1(records(job), "baseline", B)
                self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)

        # Real records of another commit (F): a binding mismatch, exit 2, naming the commit.
        with self.subTest(state="binding"):
            d = records(self.jdz4p_job)
            for role, head in (("baseline", B), ("candidate", F)):
                proc = r1(d, role, head)
                self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
                self.assertIn(F, proc.stdout + proc.stderr)

        with self.subTest(state="b-all-pass"):
            d = self.require_capture("r1-records-B-all-pass")
            proc = r1(d, "baseline", B)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(count_lines(proc.stdout), ["cases required: %d" % N_AT_B])

        for state in ("missing-file", "empty", "silence", "partial", "skipped"):
            with self.subTest(state="plant-" + state):
                d = self.require_capture("r1-records-H")
                head = (d / "head.txt").read_text().strip()
                proc = r1(d, "candidate", head, "--plant", state)
                self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                self.assertEqual(count_lines(proc.stdout), ["cases required: %d" % N_AT_H])
                self.assertTrue(any(l.startswith("FAIL ") and state in l for l in proc.stdout.splitlines()))

        with self.subTest(state="without"):
            d = self.require_capture("r1-records-H")
            head = (d / "head.txt").read_text().strip()
            proc = r1(d, "candidate", head, "--without", "checker/marshalScan.ml")
            self.assertNotEqual(proc.returncode, 0)
            self.assertTrue(any(l.startswith("FAIL ") and "checker/marshalScan.ml" in l
                                for l in proc.stdout.splitlines()))

        # The runner's own stdout test on real runner stdout: kit v7's r1 blocks (151 cases, an R4 map line).
        with self.subTest(state="stdout-form"):
            for job in ("r1-F/bet2469-r1-7psnt", "r1-mutant/bet2469-r1-9fcpl"):
                text = self.fixture_text("gcs/BET-2469/%s/r1-block.txt" % job)
                self.assertEqual(count_lines(text), ["cases required: 151"])
                for role in ("baseline", "candidate"):
                    problems = check.r1_stdout_problems(text, role)
                    self.assertTrue(any("151" in p for p in problems), problems)
                    self.assertTrue(any("R4 map" in p for p in problems), problems)
            text = self.fixture_text("gcs/BET-2469/r1-mutant/bet2469-r1-9fcpl/r1-block.txt")
            doubled = text.replace("cases required: 151\n", "cases required: 151\ncases required: 151\n", 1)
            problems = check.r1_stdout_problems(doubled, "baseline")
            self.assertTrue(any("count line" in p.lower() for p in problems), problems)
            # check.py r1 prints the same stdout on a second run of the same records.
            d = records(self.nmh4r_job)
            first, second = r1(d, "baseline", B), r1(d, "baseline", B)
            self.assertEqual(first.stdout, second.stdout)

    # ================================================================== record states (plan 740-771)

    K1_FAILURE_ROWS = ("missing-file", "empty-output", "silent-zero", "skipped-one", "skipped-all", "short-count",
                       "unmapped-path", "duplicate-case", "substituted-case", "failed-unit-with-zero-make-exit",
                       "missing-unit-summary", "wrong-source", "wrong-tests", "wrong-runtime",
                       "setup-failure") + SUPPORT_CONTROLS
    # Every row invokes the same bundle validator, through its retained mutation command (plan 759-766).
    RECORD_STATE_ROWS = {"k1": K1_FAILURE_ROWS, "k2": K2_FAILURE_ROWS,
                         "k3": K3_FAILURE_ROWS, "k4": delivery_controls(False)}
    # check -> [(manifest name, N, source)], source a real-capture reader below or a NO_REAL_CAPTURE key.
    COUNT_ROWS = {"k1": [
        ("behavior", 137, "lazy-common-rows"), ("cyclic-strict", 136, "strict-ids"),
        ("unit-marshalScan", 10, "unit-ids"), ("diff", 1, "diff-ids"), ("python-judges", 14, "judges-verbose"),
        ("honest-fixtures", 15, "honest-fixtures"), ("lazy-full", 283, "lazy-full-rows"),
        ("compare", 532, "compare-532"), ("forge", 9, "forge-ids"), ("support-records", 268, "k1-bundle"),
        ("support:rocqchk_name_parts", 235, "k1-bundle"), ("support:rocqchk_private_include", 24, "k1-bundle"),
        ("support:rocqchk_alias_label", 4, "k1-bundle"), ("support:rocqchk_name_library", 2, "k1-bundle"),
        ("support:rocqchk_admitted_summary", 3, "k1-bundle"), ("support-scripts", 5, "k1-bundle"),
        ("support-fixed-log", 27, "k1-bundle"), ("support-checker", 241, "k1-bundle"),
        ("kernel-bug-pairs", 3, "k1-bundle"), ("consumer:checkWorkers_test", 35, "k1-bundle"),
        ("consumer:validate_tags_test", 1, "k1-bundle"), ("consumer:checkDischarged_capture_test", 18, "k1-bundle"),
        ("consumer:name_slots_test", 8, "k1-bundle"), ("vo_relevance-files", 4, "x1-files")],
        "k2": [("k2-items", 9, "k2-items"),
               ("parent-reports-baseline", 37, "baseline-report-ids"),
               ("parent-reports-candidate", 37, "candidate-report-ids"),
               ("verify-baseline", 1, "baseline-verify-id"), ("verify-candidate", 1, "candidate-verify-id"),
               ("baseline-positive", 28, "baseline-positive"),
               ("baseline-non-positive", 9, "baseline-non-positive")],
        "k3": [("k3-items", 7, "k3-items")]}
    # Shared-reader row -> words its RecordError reason holds (lower case, '-' and '_' read as spaces).
    SHARED_READER_ROWS = {"no-data": ("missing",), "empty": ("empty",), "unreadable": ("unreadable",),
                          "tool-failure": ("tool", "fail"), "malformed-json": ("malformed",),
                          "unknown-version": ("unknown", "version"), "silence": ("silence",),
                          "skipped": ("skipped",), "partial": ("partial",),
                          "contradictory-metadata": ("contradictory",)}

    def observed_from_capture(self, check, source):
        """The keys a real capture supplies for a count row, read by check.py's own parser."""
        if source in ("strict-ids", "diff-ids"):
            rows = check.parse_cyclic_log(self.fixture_text("representative/R/R1-cyclic-diagnostics.log.txt"))
            ids = [r[0] for r in rows]
            if source == "strict-ids":
                return [i for i in ids if i != "DIFF-corpus"]
            return [i for i in ids if i == "DIFF-corpus"]
        if source == "unit-ids":
            return [cid for cid, _ in
                    check.parse_unit_log(self.fixture_text("representative/R/R1-marshalScan.log.txt"))]
        if source == "forge-ids":
            return list(check.parse_forge_rows(self.fixture_text("representative/C/C1-forge-rows.txt")))
        if source == "x1-files":
            x1 = self.x1_dir(self.tmpdir())
            return list(check.vo_relevance_files((x1 / "run" / "stdout.txt").read_text()))
        if source in ("k2-items", "k3-items"):
            facts = self.inert_facts(source[:2])
            return [row["id"] for row in facts["items"]]
        if source == "baseline-report-ids":
            return [p["parent"] for p in self.baseline_roster()["parents"]]
        if source in ("baseline-positive", "baseline-non-positive"):
            cls = source[len("baseline-"):]
            return [p["parent"] for p in self.baseline_roster()["parents"] if p["class"] == cls]
        if source == "baseline-verify-id":
            self.assertEqual(self.own_lines()["commit"], B)
            return ["baseline/verify"]
        if source in ("candidate-report-ids", "candidate-verify-id"):
            facts = self.inert_facts("k2")
            if source == "candidate-report-ids":
                return [r["member"] for r in facts["carriage"]["candidate"]["reports"]]
            return [r["id"] for r in facts["carriage"]["candidate"]["verify_audits"]]
        self.require_capture(source)
        self.fail("the capture %s has arrived without its key reader in observed_from_capture" % source)

    def test_record_states(self):
        root = self.tmpdir()
        check = self.check()

        for name, rows in self.RECORD_STATE_ROWS.items():
            if name != "k1":
                raw_cases = set(COMMON_FAILURE_ROWS) - {"short-count"}
                for row in rows:
                    if row in raw_cases:
                        with self.subTest(check=name, row=row):
                            self.raw_required_record_state(check, row)
                if name == "k2":
                    self.consumer_record_errors(check)
                self.core_controls(name, [row for row in rows if row not in raw_cases])
                with self.subTest(check=name, row="unknown-core-case"):
                    with self.assertRaisesRegex(ValueError, "no-such-case"):
                        check.plant_fault(name, "no-such-case", self.inert_facts(name))
                # Authentic reader metadata lacks the required bundle identity B. The real CLI must
                # reject it at the raw-reader boundary, not accept a second normalized-facts format.
                with self.subTest(check=name, row="authentic-raw-reader-boundary"):
                    raw = self.capture_run("preedit/x5-k2", self.tmpdir() / "reader")
                    proc = self.run_check(name, "--bundle", raw / "record.json")
                    self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
                    self.assertEqual(proc.stdout.splitlines()[-1], "READ ERROR missing B", proc.stdout + proc.stderr)
                    proc = self.run_check("mutate", "--check", name, "--case", "no-such-case",
                                          "--bundle", raw / "record.json", "--out", root / (name + "-unknown"))
                    self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
                    self.assertIn("unknown", (proc.stdout + proc.stderr).lower())
                    self.assertIn("no-such-case", proc.stdout + proc.stderr)
                continue
            for row in rows:
                with self.subTest(check=name, row=row):
                    bundle = self.require_capture("k1-bundle")
                    out = root / ("%s-%s" % (name, row))
                    proc = self.run_check("mutate", "--check", name, "--case", row, "--bundle", bundle, "--out", out)
                    self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    reason = "port-labelled-original-pr" if row == "reconciliation-port-labelled-pr26" else row
                    self.assertIn(reason, proc.stdout + proc.stderr)
                    for f in ("argv.json", "stdout.txt", "stderr.txt", "status.txt", "record.json"):
                        self.assertTrue((out / f).is_file(), f)
                    self.assertNotEqual((out / "status.txt").read_text().strip(), "0")
                    retained = (out / "stdout.txt").read_text() + (out / "stderr.txt").read_text()
                    self.assertIn(reason, retained)
            with self.subTest(check=name, row="unknown-case"):
                bundle = self.require_capture("k1-bundle")
                proc = self.run_check("mutate", "--check", name, "--case", "no-such-case", "--bundle", bundle,
                                      "--out", root / (name + "-unknown"))
                self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)

        for name, rows in self.COUNT_ROWS.items():
            for manifest, n, source in rows:
                with self.subTest(check=name, count=manifest, n=n):
                    if source == "judges-verbose":
                        # The retained cyclic logs hold only the compact "Ran 14 tests" form: no method names.
                        compact = self.fixture_text("representative/R/R1-cyclic.log.txt")
                        self.assertIn("Ran 14 tests", compact)
                        self.assertEqual(list(check.parse_judges_methods(compact)), [])
                    observed = self.observed_from_capture(check, source)
                    self.assertEqual(len(observed), n)
                    self.assertEqual(check.validate_inventory(manifest, observed), [])
                    short = check.validate_inventory(manifest, observed[:-1])
                    self.assertTrue(any(observed[-1] in f for f in short), short)
                    duplicate = check.validate_inventory(manifest, observed + [observed[0]])
                    self.assertTrue(any(observed[0] in f and "duplicate" in f.lower() for f in duplicate), duplicate)
                    extra = check.validate_inventory(manifest, observed + ["unexpected-row-key"])
                    self.assertTrue(any("unexpected-row-key" in f for f in extra), extra)

        # The shared reader on the real X1 vo_relevance run record, one planted state per row.
        x1 = self.x1_dir(root / "reader")
        record = check.read_record(x1 / "run", "tool")
        self.assertEqual((record["exit"], record["schema_version"]), (0, 1))
        for row, words in self.SHARED_READER_ROWS.items():
            with self.subTest(reader=row):
                run = root / ("reader-" + row)
                shutil.copytree(x1 / "run", run)
                raw = (run / "record.json").read_bytes()
                path, kind = run, "tool"
                if row == "no-data":
                    path = run / "absent"
                elif row == "empty":
                    (run / "record.json").write_bytes(b"")
                elif row == "unreadable":
                    (run / "record.json").write_bytes(b"\xff" + raw)
                elif row == "tool-failure":
                    self.set_exit(run, 1)
                elif row == "malformed-json":
                    (run / "record.json").write_bytes(raw[:-2])
                elif row == "unknown-version":
                    (run / "record.json").write_bytes(raw.replace(b'"schema_version": 1', b'"schema_version": 2'))
                elif row == "silence":
                    self.rewrite_stream(run, "stdout.txt", b"")
                elif row == "skipped":
                    # compare.sh's real skip record ("skip forgeries (no ...)") in a required log.
                    path = self.place(run, {"representative/C/C3-compare.log.txt": "compare.log"}) / "compare.log"
                    kind = "log"
                elif row == "partial":
                    (run / "stderr.txt").unlink()
                elif row == "contradictory-metadata":
                    (run / "record.json").write_bytes(raw.replace(b'"exit": 0,', b'"exit": 0,\n  "exit": 1,', 1))
                if row in ("empty", "unreadable", "tool-failure", "malformed-json", "unknown-version", "silence",
                           "contradictory-metadata"):
                    self.assertNotEqual((run / "record.json").read_bytes(), raw, "the plant of %s took no effect" % row)
                with self.assertRaises(check.RecordError) as raised:
                    check.read_record(path, kind)
                reason = raised.exception.reason.lower().replace("-", " ").replace("_", " ")
                for word in words:
                    self.assertIn(word, reason)

    # ================================================================== representative parser fixtures (plan 576-579)

    def test_unit_summary_verdict(self):
        check = self.check()
        good = self.fixture_text("representative/R/R1-marshalScan.log.txt")
        self.assertEqual(check.parse_unit_log(good), [("UT%d" % n, "succeeded") for n in range(1, 11)])
        self.assertEqual(check.unit_summary_verdict(good, 0)[0], True)
        bad = self.fixture_text("representative/R/R3-log.log.txt")
        accepted, reason = check.unit_summary_verdict(bad, 0)
        self.assertFalse(accepted)
        self.assertIn("UT4", reason)
        self.assertIn("9 successes and 1 failures", reason)
        self.assertIn(("UT4", "failed"), check.parse_unit_log(bad))
        for rel in ("representative/R/R1-unit.txt", "representative/R/R4-utest-lines.txt"):
            with self.subTest(fixture=rel):
                accepted, reason = check.unit_summary_verdict(self.fixture_text(rel), 0)
                self.assertFalse(accepted, reason)
                self.assertIn("summary", reason.lower())
        with self.subTest(row="missing-unit-summary"):
            cut = "".join(l for l in good.splitlines(keepends=True) if not l.startswith("*** Ran"))
            accepted, reason = check.unit_summary_verdict(cut, 0)
            self.assertFalse(accepted)
            self.assertIn("summary", reason.lower())
        with self.subTest(row="missing-case-line"):
            cut = "".join(l for l in good.splitlines(keepends=True) if not l.startswith("TEST SUCCEEDED: UT7 "))
            accepted, reason = check.unit_summary_verdict(cut, 0)
            self.assertFalse(accepted)
            self.assertIn("UT7", reason)

    def test_cyclic_result_failures(self):
        check = self.check()
        primary = self.primary_ids()
        paths = {i: p for i, p, _ in self.f_inventory()}
        logs = {"R1-cyclic.log (without=W2)": "representative/R/R1-cyclic.log.txt",
                "R1-cyclic-diagnostics.log (silence)": "representative/R/R1-cyclic-diagnostics.log.txt",
                "7psnt (missing-file)": "gcs/BET-2469/r1-F/bet2469-r1-7psnt/logs/misc/rocqchk_cyclic.log.txt",
                "zq7hv (skipped)": "gcs/BET-2469/r1-F/bet2469-r1-zq7hv/logs/misc/rocqchk_cyclic.log.txt",
                "9fcpl (mu-w1-opaques)": "gcs/BET-2469/r1-mutant/bet2469-r1-9fcpl/logs/misc/rocqchk_cyclic.log.txt"}
        for label, rel in logs.items():
            with self.subTest(log=label):
                text = self.fixture_text(rel)
                fail_lines = [l for l in text.splitlines() if l.startswith("FAIL ")]
                rows = check.parse_cyclic_log(text)
                self.assertEqual([r[0] for r in rows if r[1] == "FAIL"], [l.split(" ")[1] for l in fail_lines])
                for cid, status, row_paths, reason in rows:
                    if status == "FAIL":
                        self.assertEqual(row_paths, paths[cid])
                accepted, findings = check.cyclic_log_verdict(text)
                self.assertFalse(accepted)
                for line in fail_lines:
                    self.assertIn(line, findings)
        # The removed case-table runs of BET-2469's without=W2 run are exactly its FAIL ids, each "not run".
        plant = self.fixture_text("gcs/BET-2469/r1-F/bet2469-r1-jdz4p/plant.txt")
        removed = plant.split("removed the case-table runs of ")[1].split(" from ")[0].split(", ")
        rows = check.parse_cyclic_log(self.fixture_text("representative/R/R1-cyclic.log.txt"))
        self.assertEqual([r[0] for r in rows], primary)
        self.assertEqual([r[0] for r in rows if r[1] == "FAIL"], removed)
        self.assertEqual({r[3] for r in rows if r[1] == "FAIL"}, {"not run"})
        # Under plant=silence (rocqchk replaced by `exit 0`, per that run's plant record) every id of the tag-245
        # inventory is still printed and the refusals all fail: rows that look like behaviour failures, none a
        # result of the checker.
        self.assertTrue(self.fixture_text("gcs/BET-2469/r1-F/bet2469-r1-2bk79/plant.txt").startswith(
            "applied: replaced _build/install/default/bin/rocqchk with `exit 0`"))
        rows = check.parse_cyclic_log(self.fixture_text("representative/R/R1-cyclic-diagnostics.log.txt"))
        self.assertEqual([r[0] for r in rows], primary)
        self.assertEqual(sum(1 for r in rows if r[1] == "FAIL"), 122)
        rows = check.parse_cyclic_log(
            self.fixture_text("gcs/BET-2469/r1-mutant/bet2469-r1-9fcpl/logs/misc/rocqchk_cyclic.log.txt"))
        self.assertEqual([r[0] for r in rows if r[1] == "FAIL"], self.plan_mutants()["mu-w1-opaques"])

    def test_profile_summary_is_not_row_evidence(self):
        check = self.check()
        lazy_keys = [self.lazy_key(r) for r in self.lazy_rows()]
        for rel, cause in (("representative/R/R1-lazyopaque.log.txt", "row"),
                           ("representative/R/R2-lazyopaque.log.txt", "Segmentation fault")):
            with self.subTest(log=rel):
                text = self.fixture_text(rel)
                self.assertIn("==========> SUCCESS <==========", text)
                self.assertEqual(list(check.parse_lazy_rows(text)), [])
                accepted, reason = check.lazy_log_verdict(text)
                self.assertFalse(accepted)
                self.assertIn(cause, reason)
                findings = check.validate_inventory("lazy-full", list(check.parse_lazy_rows(text)))
                for key in lazy_keys:
                    self.assertTrue(any(key in f for f in findings), key)

    def test_forge_row_identity(self):
        check = self.check()
        names = ["parray-630", "rocq-22760", "rocq-fdelta-sealed", "rocq-fdelta-sealedac", "rocq-private-functor",
                 "rocq-private-include", "rocqchk-alias-label", "rocqchk-register-type", "rocqchk-repeated-label"]
        assertions = ["reverted-chk Control", "reverted-chk Forge", "control", "base-chk"]
        text = self.fixture_text("representative/C/C1-forge-rows.txt")
        rows = check.parse_forge_rows(text)
        self.assertEqual(list(rows), names)
        self.assertEqual(sum(len(v) for v in rows.values()), 36)
        for name in names:
            self.assertEqual(list(rows[name]), assertions)
            for a in assertions[:3]:
                self.assertEqual(rows[name][a][0], 0)
            self.assertEqual(rows[name]["base-chk"][0], 1 if name == "rocqchk-repeated-label" else 129)
        accepted, findings = check.forge_verdict(rows)
        self.assertTrue(accepted, findings)
        self.assertEqual(list(findings), [])
        # Echoed shell FAIL lines of the forge script are not result failures; the base-chk lines alone are an
        # incomplete row set.
        lines = check.parse_forge_rows(self.fixture_text("representative/C/C1-forge-lines.txt"))
        self.assertEqual(list(lines), names)
        accepted, findings = check.forge_verdict(lines)
        self.assertFalse(accepted)
        for name in names:
            self.assertTrue(any(name in f and "reverted-chk Control" in f for f in findings), findings)
        for echoed in ("cannot copy the source tree", "unfix.patch does not apply", "does not build",
                       "no forge directory"):
            self.assertFalse(any(echoed in f for f in findings), findings)
        with self.subTest(row="tested forge accepted"):
            planted = text.replace("forge parray-630: base-chk exit=129 error=ArrayTooLong",
                                   "forge parray-630: base-chk exit=0", 1)
            self.assertNotEqual(planted, text)
            accepted, findings = check.forge_verdict(check.parse_forge_rows(planted))
            self.assertFalse(accepted)
            self.assertTrue(any("parray-630" in f and "base-chk" in f for f in findings), findings)
        with self.subTest(row="assertion missing"):
            planted = "".join(l for l in text.splitlines(keepends=True)
                              if "forge rocqchk-register-type: control exit=" not in l)
            accepted, findings = check.forge_verdict(check.parse_forge_rows(planted))
            self.assertFalse(accepted)
            self.assertTrue(any("rocqchk-register-type" in f and "control" in f for f in findings), findings)

    def test_compare_count_contract(self):
        check = self.check()
        text = self.fixture_text("representative/C/C3-compare.log.txt")
        self.assertEqual(check.parse_compare_log(text), {"ok": 122, "skipped": 7, "held": 129})
        accepted, reason = check.compare_verdict(text)
        self.assertFalse(accepted)
        self.assertIn("122 ok, 7 skipped, 129 held", reason)
        self.assertIn("532", reason)
        # One planted fault: the summary line claims the strict count; the per-case lines, the "skip forgeries"
        # record among them, stay the real run's. A summary alone is never the count.
        planted = text.replace("compare.sh: 122 ok, 7 skipped, 129 held", "compare.sh: 532 ok, 0 skipped, 532 held")
        self.assertNotEqual(planted, text)
        accepted, reason = check.compare_verdict(planted)
        self.assertFalse(accepted, reason)

    # ================================================================== source-path and inherited maps (plan 331-416)

    def test_known_source_path_inventory(self):
        lines = self.fixture_text("derived/o-f-name-status.txt").splitlines()
        self.assertEqual(len(lines), 44)
        self.assertEqual(collections.Counter(l.split("\t")[0] for l in lines), {"A": 30, "M": 14})
        paths = self.source_paths()
        self.assertEqual(len(set(paths)), 44)
        audited = self.audited_map()
        self.assertEqual(sorted(r["path"] for r in audited["rows"] if r["source_delta"]), sorted(paths))
        self.assertTrue(HUNK_MAP.is_file(), "the hunk map %s is absent: P2 writes it" % HUNK_MAP)
        hunk_map = json.loads(HUNK_MAP.read_text())
        self.assertEqual(sorted(hunk_map), sorted(paths), "hunk-map keys differ from the 44 O..F paths")
        check = self.check()
        self.assertEqual(list(check.manifest("source-paths")), paths)
        self.assertEqual(check.validate_hunk_map(HUNK_MAP, paths), [])
        substituted = paths[:-1] + ["checker/values.ml"]
        findings = check.validate_hunk_map(HUNK_MAP, substituted)
        self.assertTrue(any("checker/values.ml" in f for f in findings), findings)
        self.assertTrue(any(paths[-1] in f for f in findings), findings)

    def test_candidate_path_inventory(self):
        audited = self.audited_map()
        audited_paths = [r["path"] for r in audited["rows"]]
        self.assertEqual(len(audited_paths), 64)
        check = self.check()
        self.assertEqual(sorted(check.HARNESS_PATHS), sorted(HARNESS_PATHS))
        evidence = check.path_evidence(FIXTURES / AUDITED_MAP)
        population = sorted(set(audited_paths) | set(HARNESS_PATHS))
        for path in population:
            self.assertTrue(evidence.get(path), "no evidence for %s" % path)
        self.assertEqual(check.validate_path_map(population, evidence), [])
        with self.subTest(row="unmapped-path"):
            findings = check.validate_path_map(population + ["checker/values.ml"], evidence)
            self.assertTrue(any("unmapped" in f and "checker/values.ml" in f for f in findings), findings)
        with self.subTest(row="empty-mapping"):
            emptied = dict(evidence, **{"checker/scanPool.ml": ""})
            findings = check.validate_path_map(population, emptied)
            self.assertTrue(any("checker/scanPool.ml" in f for f in findings), findings)
        with self.subTest(row="candidate paths"):
            self.require_capture("c-name-status")
        with self.subTest(row="candidate conflicts"):
            self.require_capture("c-conflicts")

    def test_inherited_resolution_bytes(self):
        rows = self.fixture_tsv("derived/inherited-conflicts.tsv")
        kinds = {r["path"]: r["kind"] for r in rows}
        self.assertEqual(len(kinds), 24)
        self.assertEqual(sorted(p for p, k in kinds.items() if k == "ADAPT"), list(ADAPT_PATHS))
        self.assertEqual(collections.Counter(kinds.values()), {"EQ": 20, "ADAPT": 4})
        audited = self.audited_map()
        self.assertEqual(sorted(r["path"] for r in audited["rows"] if r["inherited_conflict"]), sorted(kinds))
        b_blobs = self.ls_tree("derived/b-inherited-ls-tree.txt")
        o_blobs = self.ls_tree("derived/o-inherited-ls-tree.txt")
        self.assertEqual(sorted(b_blobs), sorted(kinds))
        check = self.check()
        self.assertEqual(dict(check.INHERITED_RESOLUTION), kinds)
        with self.subTest(row="EQ path changed"):
            path = "kernel/inferCumulativity.ml"
            self.assertNotEqual(o_blobs[path], b_blobs[path])
            findings = check.validate_inherited_resolution(b_blobs, dict(b_blobs, **{path: o_blobs[path]}))
            self.assertTrue(any(path in f and b_blobs[path] in f and o_blobs[path] in f for f in findings), findings)
        with self.subTest(row="EQ path missing"):
            missing = {p: v for p, v in b_blobs.items() if p != "dev/doc/critical-bugs.md"}
            findings = check.validate_inherited_resolution(b_blobs, missing)
            self.assertTrue(any("dev/doc/critical-bugs.md" in f for f in findings), findings)
        with self.subTest(row="ADAPT path is the hunk map's"):
            path = "checker/checkLibrary.ml"
            self.assertNotEqual(o_blobs[path], b_blobs[path])
            findings = check.validate_inherited_resolution(b_blobs, dict(b_blobs, **{path: o_blobs[path]}))
            self.assertFalse(any(path in f for f in findings), findings)
        with self.subTest(row="C blobs"):
            c_blobs = self.ls_tree(str(self.require_capture("c-inherited-ls-tree").relative_to(FIXTURES)))
            self.assertEqual(check.validate_inherited_resolution(b_blobs, c_blobs), [])

    def test_port_hunk_correspondence(self):
        audited = self.audited_map()
        rows = audited["rows"]
        self.assertEqual((audited["B"], audited["F"]), (B, F))
        self.assertEqual((audited["source_path_count"], audited["conflict_path_count"],
                          audited["distinct_path_count"]), (44, 24, 64))
        paths = [r["path"] for r in rows]
        self.assertEqual(len(rows), 64)
        self.assertEqual(len(set(paths)), 64)
        source = {r["path"] for r in rows if r["source_delta"]}
        inherited = {r["path"] for r in rows if r["inherited_conflict"]}
        self.assertEqual(source, set(self.source_paths()))
        self.assertEqual(len(inherited), 24)
        self.assertEqual(sorted(source & inherited), list(ADAPT_PATHS))
        self.assertEqual(source | inherited, set(paths))
        for r in rows:
            for field in ("evidence_and_entry", "call_chain", "expected_behavior_and_retained_record"):
                self.assertTrue(r[field].strip(), "%s: empty %s" % (r["path"], field))
        self.assertFalse(set(HARNESS_PATHS) & set(paths))
        self.assertTrue(HUNK_MAP.is_file(), "the hunk map %s is absent: P2 writes it" % HUNK_MAP)
        check = self.check()
        self.assertEqual(check.validate_port_hunks(HUNK_MAP, FIXTURES / AUDITED_MAP), [])

    # ================================================================== source mutants (plan 508-547)

    def test_mutant_inventory(self):
        kit = self.fixture_tsv("derived/kit-v7-mutants.tsv")
        kit_names = [r["mutant"] for r in kit]
        self.assertEqual(len(kit_names), 44)
        self.assertEqual(len(set(kit_names)), 44)
        plan = self.plan_mutants()
        self.assertEqual(len(plan), 46)
        self.assertEqual(set(plan), set(kit_names) | set(PORT_MUTANTS))
        literal = {i for i, _, _ in self.f_inventory()}
        for name, red in plan.items():
            self.assertEqual(len(red), len(set(red)), name)
            for cid in red:
                self.assertTrue(cid in literal or cid in NON_CYCLIC_RED, "%s: %s is not an F id" % (name, cid))
        self.assertEqual(plan["mu-w8-grey-black"][:31], expand_slashes(BEHAVIOR_31, "; "))
        self.assertEqual(len(plan["mu-w10-u1-rec"]), 14)
        self.assertEqual(len(plan["mu-w10-u1-depval"]), 13)
        self.assertEqual(len(plan["mu-w10-u3-chal"]), 6)
        check = self.check()
        bindings = check.MUTANT_BINDINGS
        self.assertEqual(sorted(bindings), sorted(plan))
        for name, red in plan.items():
            with self.subTest(mutant=name):
                self.assertEqual(sorted(bindings[name]["red"]), sorted(red))
                self.assertEqual(bindings[name]["kind"], "compile" if name in COMPILE_MUTANTS else "runtime")

    def test_mutant_red_cases(self):
        root = self.tmpdir()
        check = self.check()
        # Real shape: BET-2469's mu-w1-opaques Job applied cleanly, built, and failed exactly its red set.
        job = self.mutant_job(root / "red")
        self.assertIn("Applied patch checker/marshalScan.ml cleanly.", (job / "apply.log").read_text())
        self.assertEqual(sha256((job / "inputs" / "mu-w1-opaques.patch").read_bytes()),
                         {r["mutant"]: r["sha256"] for r in self.fixture_tsv("derived/kit-v7-mutants.tsv")}[
                             "mu-w1-opaques"])
        status, reason = check.mutant_red_verdict("mu-w1-opaques", job, MUTANT_BASE)
        self.assertEqual(status, "red", reason)
        with self.subTest(row="another head"):
            self.assertEqual(check.mutant_red_verdict("mu-w1-opaques", job, B)[0], "binding")
        with self.subTest(row="another mutant's records"):
            self.assertEqual(check.mutant_red_verdict("mu-w1-summary", job, MUTANT_BASE)[0], "binding")
        cyclic = self.fixture_text("gcs/BET-2469/r1-mutant/bet2469-r1-9fcpl/logs/misc/rocqchk_cyclic.log.txt")
        # One planted line: a required red id reported "not run" (the runner's text for an unreached id).
        with self.subTest(row="missing-case"):
            failed = "FAIL S9-opaq-rec-j1-o (path W1): not refused with the loader's diagnostic for T.C5, segment opaques"
            self.assertIn(failed, cyclic)
            job = self.mutant_job(root / "missing-case")
            (job / "logs/misc/rocqchk_cyclic.log").write_text(
                cyclic.replace(failed, "FAIL S9-opaq-rec-j1-o (path W1): not run"))
            status, reason = check.mutant_red_verdict("mu-w1-opaques", job, MUTANT_BASE)
            self.assertEqual(status, "missing-case", reason)
            self.assertIn("S9-opaq-rec-j1-o", reason)
        # One real file swapped: the cyclic log of BET-2469's plant=skipped run at F, where S9/S11 pass.
        with self.subTest(row="not-red"):
            job = self.mutant_job(root / "not-red")
            (job / "logs/misc/rocqchk_cyclic.log").write_bytes(
                self.fixture_bytes("gcs/BET-2469/r1-F/bet2469-r1-zq7hv/logs/misc/rocqchk_cyclic.log.txt"))
            status, reason = check.mutant_red_verdict("mu-w1-opaques", job, MUTANT_BASE)
            self.assertEqual(status, "not-red", reason)
        # A run that applied no mutant and lost its fixture (BET-2469 plant=missing-file at F): setup, not red.
        with self.subTest(row="setup"):
            status, reason = check.mutant_red_verdict("mu-w1-opaques", self.f_plant_job(root, "bet2469-r1-7psnt"), F)
            self.assertEqual(status, "setup", reason)
        for names, _ in PLAN_MUTANT_ROWS:
            for name in names:
                with self.subTest(mutant=name):
                    d = self.require_capture("mutant-" + name)
                    head = (d / "head.txt").read_text().strip()
                    status, reason = check.mutant_red_verdict(name, d, head)
                    self.assertEqual(status, "red", reason)

    # ================================================================== k2 content and carriage (220-290, 685-699)

    def named_findings(self, findings, *needles):
        self.assertTrue(findings, "a planted fault was accepted")
        for needle in needles:
            self.assertTrue(any(needle in str(f) for f in findings), (needle, findings))

    def expected_bindings(self, include_optional=False):
        """Independent, fixed unit-test expectations; never read from the facts under test."""
        parents = self.fixture_text("baseline-carriage/parents.txt").splitlines()
        return {"B": B, "F": F, "H": "1" * 40, "C": "2" * 40, "M": "3" * 40, "A": "4" * 40,
                "C_tree": "5" * 40, "I": "sha256:" + "6" * 64,
                "B_parents": parents, "C_parents": parents + ["1" * 40] + (["e" * 40] if include_optional else []),
                "source_paths": self.source_paths(), "include_optional": include_optional,
                "ledger_owner_session": "inert-ledger-owner", "tree_session": "inert-tree-session",
                "implementer_family": "anthropic", "consumer_head": "8" * 40,
                "consumer_binary_sha256": "9" * 64, "reader_sha256": V60_SHA256,
                "delivery_reader_sha256": K7_SHA256, "delivery_input_sha256": DELIVERY_SHA256,
                "protected_snapshot_sha256": REGISTER_SHA256,
                "port_pr": {"number": 999, "head": "1" * 40, "branch": "legion/BET-2522"},
                "release_branch": "release/9.2/2099-01-01-speed-8.1.99",
                "release_tag": "bet/rocq-9.2-speed-8.1.99",
                "review_link": "dispatch://BET-2522/comment/00000000-0000-4000-8000-000000000001",
                "required_dependencies": [
                    "bet-895/member/compare-bet1269-bet1291-bet1356-bet60-bet1505-bet895-bet1602-merge9",
                    "9.2/record-timeouts", "9.2/upstream-22408", "bet-895/member/private-include-2",
                    "9.2/flat/refused-include-parameter-name", "bet-895/pin/bet1893-7dde1ee1",
                    "bet-895/pin/bet1892-94eb6a87", "bet-1269/member/crafted-vo-fixes"]}

    def inert_facts(self, name, include_optional=False):
        """In-memory core inputs only: never a measured bundle or a CLI-readable evidence format."""
        h, c, m, a, tree, image = "1" * 40, "2" * 40, "3" * 40, "4" * 40, "5" * 40, "sha256:" + "6" * 64
        parents = self.fixture_text("baseline-carriage/parents.txt").splitlines()
        data = {"description": "INERT typed core input; not release evidence",
                "B": B, "H": h, "C": c, "C_tree": tree, "C_parents": parents + [h],
                "F": F, "M": m, "A": a, "I": image, "include_optional": False,
                "items": [{"id": "%s/%d" % (name, i)} for i in range(1, {"k2": 10, "k3": 8, "k4": 3}[name])]}
        review = {"head": h, "candidate": c, "tree": tree, "parents": parents + [h], "verdict": "pass",
                  "author_family": "openai", "served_model": "openai/gpt-6.1-sol-flex",
                  "implementer_family": "anthropic", "open_blockers": 0, "session": "inert-reviewer"}
        baseline = self.baseline_roster()
        audit = self.own_lines()
        paired = []
        for row, member in zip(baseline["parents"], audit["audit"]["members"]):
            paired.append({"member": row["parent"], "target": c, "target_tree": tree,
                           "ordered_parents": parents + [h], "verdict": row["carries"]["verdict"],
                           "exit": row["carries"]["exit"], "fork_point": member["fork_point"],
                           "witnesses": {k: member[k] for k in ("lost", "held_by_words")},
                           "disposition": dict(review, parent=row["parent"], baseline=B,
                                               kind="inherited-content", witnesses=copy.deepcopy(member))})
        audited_paths = {row["path"]: row for row in self.audited_map()["rows"]}
        data.update(
            baseline_content={"B": B, "source_paths": self.source_paths(),
                              "blob_census": self.ls_tree("baseline-content/source-ls-tree.txt"),
                              "direct_read": True, "original": F, "comparison_base": O},
            dependencies={"subject": "legion/BET-2522", "requirements": [
                "bet-895/member/compare-bet1269-bet1291-bet1356-bet60-bet1505-bet895-bet1602-merge9",
                "9.2/record-timeouts", "9.2/upstream-22408", "bet-895/member/private-include-2",
                "9.2/flat/refused-include-parameter-name", "bet-895/pin/bet1893-7dde1ee1",
                "bet-895/pin/bet1892-94eb6a87", "bet-1269/member/crafted-vo-fixes"]},
            provenance={"subject": "legion/BET-2522", "kind": "note", "anchor": h, "original": F,
                        "source_paths": self.source_paths(),
                        "hunk_map": {p: {"original": F, "comparison_base": O, "target": p,
                                        "disposition": "ported", "evidence": audited_paths[p]}
                                     for p in self.source_paths()},
                        "sole_active_member": h, "exclusions": [F], "review": review},
            flat_parents={"baseline": parents, "candidate": parents + [h], "new_ports": [h]},
            switch_exclusion={"files": {"kernel/indmerge.ml": None, "kernel/indmerge.mli": None},
                              "restored_calls": []},
            carriage={"tool": baseline["tool"], "baseline": {"target": B, "roster": baseline,
                      "reports": self.baseline_reports(), "audit": audit},
                      "candidate": {"target": c, "reports": paired,
                                    "verify_audits": [{"id": "candidate/verify", "target": c}]},
                      "new_ports": [{"member": h, "target": c, "verdict": "carried-exact", "exit": 0}],
                      "original_probe": {"member": F, "target": c, "verdict": "conflicted", "exit": 1}},
            audit={"exit": 0, "problems": [], "unexplained": [], "false_parent_lines": [],
                   "github_reconciliation": "complete", "resolution_guard": {"unconflicted_edits": []}},
            cross_family_review=review,
            comparison=dict(review, owner_session="inert-ledger-owner", consumer_head="8" * 40,
                            consumer_binary_sha256="9" * 64, decisions=["scanner object reread changed"]),
            parent_readers=[{"name": "k%d" % n, "head": h, "reader_sha256": V60_SHA256,
                             "exit": 0, "verdict": "PASS", "owner_session": "inert-ledger-owner"}
                            for n in range(1, 6)])
        forge = self.fixture_text("baseline-content/B/test-suite/misc/rocqchk-private-include/forge.ml")
        data["no_restored_defect"] = {"forge_baseline": forge, "forge_candidate": forge,
                                      "indmerge_files": {"kernel/indmerge.ml": None, "kernel/indmerge.mli": None}}
        before, after = self.publication_records(published=True, production=True)
        data["publication"] = {"before": before, "after": after}
        data["published_identity"] = {"commit": a, "tree": tree, "parents": parents + [h],
                                      "verification": {"verified": True}, "branch_target": a,
                                      "tag_target": a, "tag_type": "tag", "tag_signature": "unsigned"}
        data["pointer"] = {"child_writes": [], "later_writes": [{"owner": "BET-2240", "target": a}]}
        fields = {"A": a, "H": h, "C": c, "tag": "bet/inert-unit-release", "diff": "inert diff receipt",
                  "carriage": "inert paired report receipt", "provenance": "inert notch receipt"}
        data["handoff"] = dict(fields, issue="BET-2240", mentions=["BET-2240:architect", "BET-790:architect"])
        claims = [{"subject": F, "relation": "is_commit_of", "object": "sjawhar/rocq#26"},
                  {"subject": h, "relation": "is_commit_of", "object": "sjawhar/rocq#999"},
                  {"subject": h, "relation": "ports", "object": F}]
        block = {"schema_version": 1, "F": F, "H": h, "A": a, "I": image, "claims": claims,
                 "links": [[F, h], [h, a], [a, image]], "separate_original_acceptance_required": True}
        body = ("INERT notice parser input, not a published notice. F is PR26's tip; H ports F.\n"
                "BET-2469's original-member ancestry rule requires its own explicit accepted reconciliation.\n"
                "```rocq-release-provenance\n" + json.dumps(block, sort_keys=True) + "\n```\n")
        comment = {"comment": {"id": "inert-comment", "issue_key": "BET-2469", "body": body,
                               "mentions": ["BET-2469:architect", "BET-790:architect"]}}
        data["reconciliation"] = {"comment": comment, "body_sha256": sha256(body.encode()),
            "comment_sha256": sha256(json.dumps(comment, sort_keys=True).encode()),
            "original_pr": self.fixture_json("representative/G/G4-pr26.json"),
            "port_pr": {"number": 999, "headRefOid": h, "headRefName": "legion/BET-2522",
                        "url": "https://github.com/sjawhar/rocq/pull/999"},
            "semantic_check": {"comment_id": "inert-comment", "body_sha256": sha256(body.encode()),
                               "verdict": "pass"}}
        data["image"] = {"status": "current", "digest": image, "built_from": {"rocq": a},
                         "authoritative_branch": "main", "ancestry": [[a, a], [h, a]]}
        data["regrade"] = {"assessment": "explicit wrong-grade assessment", "affected": False,
                           "source": "inert assessment source", "limits": "inert assessment limits"}
        data["proposed_k11"] = {"reader_sha256": V60_SHA256, "children": ["BET-2522"], "closed": ["BET-2522"],
                                "member_tip": h, "digest": image, "pending": False, "exit": 0,
                                "verdict": "PASS", "stdout": "PASS\n",
                                "argv": ["bet790_reads.py", "k11", "--children", "children.txt", "--closed",
                                         "BET-2522", "--results-file", "BET-2522=proposed.json"]}
        if name == "k4":
            rows = self.register_rows(self.check())
            data["delivery"] = {"rows": rows[:2], "protected_rows": rows, "table_id": TABLE_ID,
                "document": {"issue": "BET-783", "artifact": "spec", "version": 1240,
                             "snapshot_sha256": REGISTER_SHA256},
                "reader_sha256": K7_SHA256, "delivery_input_sha256": DELIVERY_SHA256,
                "children": ["BET-2469", "BET-2522"], "children_bytes": "BET-2469\nBET-2522\n",
                "sessions_source": "BET-790 record.architect.session", "session": "inert-tree-session",
                "reader_result": {"exit": 0, "verdict": "PASS"},
                "body_reads": [{"child": child, "repo": "sjawhar/rocq", "headRefName": "legion/" + child,
                                "number": number} for child, number in (("BET-2469", 26), ("BET-2522", 999))]}
            if include_optional:
                # Explicit inert membership/row state, NOT an assertion that BET-59 made the optional edit.
                optional = "e" * 40
                data["include_optional"] = True
                data["C_parents"].append(optional)
                data["delivery"]["rows"] = copy.deepcopy(rows)
                data["delivery"]["rows"][2]["cells"]["Fix"] += " " + DELIVERY_MARKER
                data["delivery"]["children"] = ["BET-2469", "BET-2483", "BET-2522"]
                data["delivery"]["children_bytes"] = "BET-2469\nBET-2483\nBET-2522\n"
                data["delivery"]["body_reads"].insert(1, {"child": "BET-2483", "repo": "sjawhar/rocq",
                                                         "headRefName": "legion/BET-2483", "number": 27})
        return data


    def core_controls(self, name, cases, facts=None, expected=None, owner=None):
        """The real pure plant helper and owners; no inert state ever crosses the raw-file boundary."""
        check = self.check()
        facts = self.inert_facts(name) if facts is None else facts
        expected = self.expected_bindings() if expected is None else expected
        original = copy.deepcopy(facts)
        for case in cases:
            with self.subTest(row=case):
                altered = check.plant_fault(name, case, facts)
                self.assertEqual(facts, original, "plant_fault modified its input")
                self.assertNotEqual(altered, facts, "plant_fault planted no fault")
                findings = (getattr(check, owner)(altered, expected) if owner else
                            check.validate_evidence_facts(name, altered, expected))
                reason = "port-labelled-original-pr" if case == "reconciliation-port-labelled-pr26" else case
                self.named_findings(findings, reason)

    def core_rule(self, name, owner, cases=()):
        check = self.check()
        facts, expected = self.inert_facts(name), self.expected_bindings()
        with self.subTest(row="in-memory-core-input"):
            self.assertEqual(getattr(check, owner)(facts, expected), [])
        self.core_controls(name, cases, facts=facts, expected=expected, owner=owner)

    def raw_required_record_state(self, check, state):
        """Plant raw-reader faults only in authentic captures; never an inert complete bundle."""
        run = self.capture_run("preedit/x5-k2", self.tmpdir() / "reader")
        self.assertEqual(check.read_record(run, "tool")["exit"], 0)
        path, kind, reason = run, "tool", "missing"
        if state == "missing-file":
            (run / "record.json").unlink()
        elif state == "silent-zero":
            self.rewrite_stream(run, "stdout.txt", b"")
            reason = "silence"
        else:
            text = self.fixture_bytes("representative/R/R1-marshalScan.log.txt")
            path, kind = run / "required.log", "log"
            if state == "empty-output":
                path.write_bytes(b"")
                reason = "empty"
            else:
                captured = self.fixture_bytes("representative/C/C3-compare.log.txt")
                skip = next(line for line in captured.splitlines(keepends=True) if line.startswith(b"skip "))
                path.write_bytes(text + skip if state == "skipped-one" else skip)
                reason = "skipped"
        with self.assertRaises(check.RecordError) as raised:
            check.read_record(path, kind)
        self.assertIn(reason, raised.exception.reason.lower())

    def baseline_roster(self):
        return self.fixture_json("baseline-carriage/baseline-carriage-roster.json")

    def own_lines(self):
        return self.fixture_json("baseline-carriage/K5-members-verify-named.json.gz")

    def baseline_reports(self):
        return {p["parent"]: {"text": self.fixture_text("baseline-carriage/" + p["carries"]["report"]),
                              "exit": p["carries"]["exit"]} for p in self.baseline_roster()["parents"]}

    def native_carries(self, name):
        return (self.fixture_text("representative/K/" + name + ".json"),
                int(self.fixture_text("representative/K/" + name + ".exit")))

    def test_baseline_content_inventory(self):
        census = self.ls_tree("baseline-content/source-ls-tree.txt")
        self.assertEqual(len(self.source_paths()), 44)
        self.assertEqual(len(census), 14)
        for path in census:
            data = self.fixture_bytes("baseline-content/B/" + path)
            self.assertEqual(hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest(), census[path], path)
        self.assertEqual(len(set(self.source_paths()) - set(census)), 30)
        self.core_rule("k2", "validate_baseline_content", ("content-path-missing", "content-hunk-missing"))

    def test_dependency_set(self):
        check = self.check()
        historical = self.fixture_json("representative/K/K7-recorded-requirements.json")
        subject = "9.2/flat/print-assumptions-functor-reentry"
        self.assertEqual(list(check.fold_requirements(historical, subject)),
                         ["origin:sjawhar/rocq:9.2/print-assumptions-shared-cache"])
        self.assertEqual(list(check.fold_requirements(historical, "legion/BET-2522")), [])
        self.core_rule("k2", "validate_dependencies",
                         ("dependency-missing", "dependency-old-release", "dependency-pr26-history"))

    def test_provenance_notch(self):
        check = self.check()
        subject, anchor = "bet-1269/member/crafted-vo-fixes", "aef865c8cfd84c53d3ae6f5998a9d083ff8f027e"
        good = self.fixture_json("representative/K/K6-notch.json")
        self.assertEqual(good["matched"], 5)
        self.assertEqual(check.provenance_note_findings(good, subject, anchor), [])
        for row, data, subj, head in (
                ("event-only", self.fixture_json("representative/K/K6e-notch-events.json"), subject, anchor),
                ("empty", self.fixture_json("representative/K/K6-notch-first.json"), subject, anchor),
                ("wrong-subject", good, "legion/BET-2522", anchor), ("wrong-anchor", good, subject, F)):
            with self.subTest(row=row):
                self.named_findings(check.provenance_note_findings(data, subj, head), "note")
        self.core_rule("k2", "validate_provenance", ("provenance-hunk-missing", "provenance-wrong-subject"))

    def test_flat_parent_inventory(self):
        parents = [p["sha"] for p in self.fixture_json("representative/G/G1-commit.json")["parents"]]
        self.assertEqual(parents, self.fixture_text("baseline-carriage/parents.txt").splitlines())
        self.assertEqual(len(parents), 37)
        self.assertNotIn(F, parents)
        self.core_rule("k2", "validate_flat_parents",
                         ("original-fix-direct-parent", "parent-missing", "parent-reordered",
                          "old-release-direct-parent", "new-port-missing"))

    def test_switch_exclusion(self):
        self.core_rule("k2", "validate_switch_exclusion",
                         ("indmerge-present", "indmerge-interface-present", "indmerge-call-restored"))

    def test_carriage_dispositions(self):
        roster = self.baseline_roster()
        self.assertEqual(roster["target"]["commit"], B)
        self.assertEqual(roster["counts"], {"reports": 37, "positive": 28, "non_positive": 9,
                                           "lost": 17438, "held_by_words": 1395, "carried_forward": 17})
        self.core_rule("k2", "validate_parent_carriage",
                         ("port-not-carried", "adapted-disposition-missing", "unknown-carriage-shape"))

    def test_audit_and_resolution_guard(self):
        self.core_rule("k2", "validate_audit_and_resolution",
                         ("audit-unreadable", "audit-problems", "resolution-unconflicted-edit", "false-parent-lines"))

    def test_cross_family_review_identity(self):
        self.core_rule("k2", "validate_cross_family_review",
                         ("review-same-family", "review-model-missing", "review-wrong-head",
                          "review-wrong-candidate-tree", "review-wrong-parents", "review-blocking"))

    def test_ledger_comparison_identity(self):
        self.core_rule("k2", "validate_ledger_comparison",
                         ("comparison-missing", "comparison-blocking", "comparison-wrong-owner",
                          "comparison-wrong-head", "comparison-wrong-consumer-binary"))

    def test_parent_report_operational_failure(self):
        check = self.check()
        parent = self.baseline_roster()["parents"][-1]["parent"]
        for name, member in (("K1-carries-aef", parent), ("K1-carries-aef-retry", parent),
                             ("K4-carries-f89", F)):
            with self.subTest(row=name):
                text, code = self.native_carries(name)
                cls, findings = check.native_carriage_verdict(text, code, member, B)
                self.assertEqual(cls, "operational", findings)
                self.assertTrue(findings)
        text, code = self.native_carries("K2-carries-c8b")
        for row, altered, status in (("silent", "", code), ("usage", text, 2), ("crash", text, -11),
                                     ("parse", text[:-4], code)):
            with self.subTest(row=row):
                cls, findings = check.native_carriage_verdict(altered, status,
                    "c8bc272b6516aa17eb8606b63ae1ecdcbe64cf93", B)
                self.assertEqual(cls, "operational", findings)
                self.assertTrue(findings)
        self.core_controls("k2", ("parent-report-unreadable", "parent-report-misbound"))

    def test_parent_carriage_roster(self):
        check = self.check()
        roster, reports, audit = self.baseline_roster(), self.baseline_reports(), self.own_lines()
        self.assertEqual(check.validate_baseline_carriage(roster, reports, audit), [])
        for field, value in (("exit", 0), ("verdict", "carried-exact")):
            with self.subTest(row="frozen-baseline-" + field):
                altered = copy.deepcopy(roster)
                parent = altered["parents"][0]["parent"]
                altered["parents"][0]["carries"][field] = value
                self.named_findings(check.validate_baseline_carriage(altered, reports, audit), parent, field)
        self.core_controls("k2", ("parent-report-missing-baseline", "parent-report-missing-candidate",
                                   "parent-report-extra", "parent-report-duplicate", "parent-substituted",
                                   "rehearsal-target-substituted"))

    def test_parent_positive_stays_positive(self):
        self.core_rule("k2", "validate_parent_carriage", ("positive-without-baseline-positive-candidate",))

    def test_inherited_disposition_binding(self):
        self.core_rule("k2", "validate_parent_carriage",
                         ("disposition-review-other-head", "disposition-review-other-diagnostic",
                          "inherited-disposition-missing", "inherited-disposition-wrong-baseline"))

    def test_inherited_witnesses_unchanged(self):
        check = self.check()
        parent = "41c0230962e76ac0a36f998c1c023fc959ba2544"
        member = next(m for m in self.own_lines()["audit"]["members"] if m["commit"] == parent)
        self.assertEqual((member["reading"], member["lost"], len(member["held_by_words"])), ("carried", [], 1))
        self.assertEqual(member["held_by_words"][0]["path"], "kernel/inferCumulativity.ml")
        self.assertEqual(member["held_by_words"][0]["line"], 182)
        self.assertEqual(member["held_by_words"][0]["release_lines"], [
            {"line": 193, "text": "    {univs; quals; orig_qarray=qs; orig_uarray=us; infer_mode=true; extracted_mode=false;"},
            {"line": 194, "text": "     nested=false}"}])
        text, code = self.native_carries("K3-carries-41c")
        self.assertEqual(code, 3)
        self.assertEqual(check.native_carriage_verdict(text, code, parent, B), ("non-positive", []))
        witnesses = {k: member[k] for k in ("lost", "held_by_words")}
        # An explicitly inert review of the REAL K5/K3 pair. No actual approval or candidate pass is claimed.
        context = {"parent": parent, "B": B, "C": B, "H": parent, "source": B,
                   "tool": self.baseline_roster()["tool"]}
        disposition = dict(context, verdict="pass", kind="inherited-content", witnesses=copy.deepcopy(witnesses),
                           review={"head": parent, "target": B, "source": B, "verdict": "pass",
                                   "witnesses": copy.deepcopy(witnesses)})
        accepted, findings = check.inherited_witness_verdict(member, copy.deepcopy(member), disposition, context)
        self.assertTrue(accepted, findings)
        self.assertEqual(findings, [])
        for row in ("hidden-new-lost-hunk-same-exit3", "disposition-review-other-head",
                    "disposition-review-other-diagnostic"):
            with self.subTest(row=row):
                c, d = copy.deepcopy(member), copy.deepcopy(disposition)
                if row == "hidden-new-lost-hunk-same-exit3":
                    c["lost"].append(next(m["lost"][0] for m in self.own_lines()["audit"]["members"] if m["lost"]))
                elif row == "disposition-review-other-head":
                    d["review"]["head"] = F
                else:
                    d["review"]["witnesses"]["held_by_words"] = []
                accepted, findings = check.inherited_witness_verdict(member, c, d, context)
                self.assertFalse(accepted)
                self.named_findings(findings, parent)
        self.core_controls("k2", ("hidden-new-lost-hunk-same-exit3",))

    def test_adapted_parent_disposition(self):
        self.core_rule("k2", "validate_parent_carriage",
                         ("adapted-disposition-missing", "adapted-disposition-wrong-hunks"))

    def test_new_loss_fails(self):
        self.core_rule("k2", "validate_parent_carriage",
                         ("hidden-new-lost-hunk-same-exit3", "accepted-resolution-changed-unreviewed"))

    def test_new_port_positive(self):
        self.core_rule("k2", "validate_parent_carriage", ("port-not-carried", "optional-port-not-carried"))

    def test_no_restored_defect(self):
        before = self.fixture_bytes("baseline-content/B/test-suite/misc/rocqchk-private-include/forge.ml")
        self.assertIn(b"The library segment is re-marshaled after these edits", before)
        self.core_rule("k2", "validate_parent_carriage",
                         ("d2-comment-restored", "indmerge-present", "indmerge-interface-present"))

    # ================================================================== real native parsers (556-585)

    def test_native_carriage_verdicts(self):
        check = self.check()
        for name, member, code, expected in (
                ("K1-carries-aef-final", "aef865c8cfd84c53d3ae6f5998a9d083ff8f027e", 3, "non-positive"),
                ("K3-carries-41c", "41c0230962e76ac0a36f998c1c023fc959ba2544", 3, "non-positive"),
                ("K2-carries-c8b", "c8bc272b6516aa17eb8606b63ae1ecdcbe64cf93", 0, "positive"),
                ("K4-carries-f89-final", F, 1, "diagnostic")):
            with self.subTest(row=name):
                text, exit_code = self.native_carries(name)
                self.assertEqual(exit_code, code)
                self.assertEqual(check.native_carriage_verdict(text, code, member, B), (expected, []))
                self.assertEqual(check.native_carriage_verdict(text, code, member, F)[0], "operational")
                self.assertEqual(check.native_carriage_verdict(text, code, O, B)[0], "operational")

    def test_native_own_lines_witnesses(self):
        check = self.check()
        text = self.fixture_text("baseline-carriage/K5-members-verify-named.json.gz")
        parsed = check.parse_own_lines(text)
        self.assertEqual(parsed, json.loads(text), "a native witness or identity was dropped")
        self.assertEqual((parsed["commit"], parsed["parent_count"]), (B, 37))
        self.assertEqual(len(parsed["audit"]["members"]), 37)
        self.assertEqual(len(parsed["audit"]["missing"]), 6)
        self.assertEqual(len(parsed["audit"]["unresolved"]), 1)
        self.assertEqual(parsed["false_parent_lines"], [])
        self.assertEqual(int(self.fixture_text("representative/K/K5-members-verify-named.exit")), 1)
        self.assertEqual(sum(len(m["lost"]) for m in parsed["audit"]["members"]), 17438)
        self.assertEqual(sum(len(m["held_by_words"]) for m in parsed["audit"]["members"]), 1395)
        reports = self.baseline_reports()
        self.assertEqual(check.validate_baseline_carriage(self.baseline_roster(), reports, parsed), [])
        altered = copy.deepcopy(parsed)
        altered["audit"]["members"][0]["lost"].pop()
        self.named_findings(check.validate_baseline_carriage(self.baseline_roster(), reports, altered),
                            altered["audit"]["members"][0]["commit"], "witness")

    def test_audit_operational_failure(self):
        check = self.check()
        text = self.fixture_text("representative/K/K8-audit.json")
        code = int(self.fixture_text("representative/K/K8-audit.exit"))
        self.assertEqual(code, 3)
        accepted, findings = check.audit_verdict(text, code, ["knives", "audit", "rocq", "--no-github", "--json"])
        self.assertFalse(accepted)
        self.assertTrue(findings)
        self.assertFalse(check.audit_verdict(text, 0, ["knives", "audit", "rocq", "--json"])[0])

    def test_review_result_identity(self):
        check = self.check()
        result = self.review_result_fixture()
        self.assertEqual(result["commit_sha"], F)
        self.assertEqual(check.review_result_findings(result, F, result["session"]), [])
        self.named_findings(check.review_result_findings(result, B, result["session"]), "head")
        self.named_findings(check.review_result_findings(result, F, "another-session"), "session")
        altered = copy.deepcopy(result)
        altered["verdict"] = "fail"
        self.named_findings(check.review_result_findings(altered, F, result["session"]), "verdict")

    def test_optional_member_boundary(self):
        check = self.check()
        merged = self.fixture_json("representative/G/G4-pr26.json")
        opened = self.fixture_json("representative/G/G4-pr27.json")
        self.assertEqual((merged["state"], merged["headRefOid"]), ("MERGED", F))
        self.assertEqual((opened["state"], opened["mergedAt"]), ("OPEN", None))
        self.assertEqual(check.optional_member_boundary(merged, "2026-12-08T03:00:00Z",
                                                        "2026-12-08T03:00:01Z"), "include")
        self.assertEqual(check.optional_member_boundary(opened, "2026-12-08T03:00:00Z",
                                                        "2026-12-08T03:00:01Z"), "exclude")
        self.assertEqual(check.optional_member_boundary(merged, "2026-12-06T00:00:00Z",
                                                        "2026-12-08T03:00:01Z"), "exclude")
        with self.assertRaises(check.RecordError):
            check.optional_member_boundary({}, "2026-12-08T03:00:00Z", "2026-12-08T03:00:01Z")

    # ================================================================== parent readers (872-1022)

    def review_result_fixture(self):
        self.require_capture("review-result-public")
        return self.fixture_json(NO_REAL_CAPTURE["review-result-public"][0])

    def capture_run(self, rel, dest):
        prefix = rel.rstrip("/") + "/"
        return self.place(dest, {p: p[len(prefix):] for p in manifest_rows() if p.startswith(prefix)})

    def reader_facts(self, check, run):
        """Authenticate actual sidecars, then normalize observed data without writing a head receipt."""
        record = check.read_record(run, "reader")
        argv = record["argv"]
        head = argv[argv.index("--head") + 1] if "--head" in argv else None
        if "--pr" in argv:
            self.assertEqual(argv[argv.index("--pr") + 1], "26")
            # Independent captured GitHub PR metadata, not the caller's expected-head argument.
            head = self.fixture_json("representative/G/G4-pr26.json")["headRefOid"]
        readers = [value for path, value in record["inputs"].items() if Path(path).name == "bet790_reads.py"]
        self.assertEqual(readers, [V60_SHA256])
        return {"head": head, "argv": argv, "exit": record["exit"],
                "stdout": (run / "stdout.txt").read_text(), "stderr": (run / "stderr.txt").read_text(),
                "reader_sha256": readers[0]}

    def test_parent_records_inventory(self):
        check = self.check()
        self.assertEqual(set(check.reader_labels()), set(V60_LABELS))
        self.assertEqual(len(list(check.reader_labels())), len(V60_LABELS))
        template = "## BET-790 records\n" + "".join(label + ": retained evidence\n" for label in PARENT_LABELS)
        labels = list(check.parent_record_labels(template))
        self.assertEqual(labels, list(PARENT_LABELS))
        self.assertEqual(check.validate_inventory("parent-record-labels", labels), [])
        for row, observed, needle in (("missing", labels[:-1], "R11"),
                                      ("extra", labels + ["R6 invented"], "R6 invented"),
                                      ("repeated", labels + ["R1 check"], "R1 check")):
            with self.subTest(row=row):
                self.named_findings(check.validate_inventory("parent-record-labels", observed), needle)
        self.assertEqual(list(check.parent_record_labels(template + "```\nR1 check: raw stdout\n```\n")), labels)
        roster = self.fixture_json("preedit/x4/roster.json")
        observed = self.fixture_json("preedit/x4/observed.json") + self.fixture_json("preedit/x4-resume/observed.json")
        observed = [r for r in observed if r["fixture_count"] == 1]
        ids = [r["id"] for r in observed]
        self.assertEqual((len(ids), len(set(ids))), (149, 149))
        self.assertEqual(set(ids), set(roster["expected_ids"]))
        for row in observed:
            with self.subTest(row=row["id"]):
                source = "x4-resume" if "/x4-resume/" in row["record"] else "x4"
                prefix = "preedit/%s/%s/" % (source, row["id"])
                record = self.fixture_json(prefix + "record.json")
                output = self.fixture_text(prefix + "stdout.txt")
                self.assertEqual(record["exit"], 1)
                self.assertEqual(output.splitlines()[-1], row["last_line"])
                self.assertIn(row["expected_cause"], row["last_line"])
                self.assertEqual(sha256(output.encode()), record["files"]["stdout.txt"]["sha256"])
                argv = self.fixture_json(prefix + "argv.json")
                self.assertIn("--body-file", argv)
                self.assertIn("--head", argv)
                self.assertEqual([h for p, h in record["inputs"].items() if p.endswith("/bet790_reads.py")],
                                 [V60_SHA256])
                reader_index = next(i for i, arg in enumerate(argv) if Path(arg).name == "bet790_reads.py")
                name = argv[reader_index + 1]
                run = self.capture_run(prefix, self.tmpdir() / row["id"])
                status, findings = check.parent_reader_verdict(name, self.reader_facts(check, run), F)
                self.assertEqual(status, "fail")
                self.named_findings(findings, row["expected_cause"])

    def test_parent_reader_records(self):
        check, root = self.check(), self.tmpdir()
        observed = {}
        for name in ("k1", "k2", "k3", "k4", "k5"):
            with self.subTest(row="X5-" + name):
                run = self.capture_run("preedit/x5-" + name, root / name)
                facts = self.reader_facts(check, run)
                observed[name] = facts
                self.assertEqual(facts["exit"], 3 if name == "k1" else 0)
                status, findings = check.parent_reader_verdict(name, facts, F)
                if name == "k1":
                    self.assertTrue(facts["stdout"].splitlines()[-1].startswith("CARRIED "))
                    self.assertEqual(status, "fail", "CARRIED/3 without a valid later carry cannot pass")
                    self.named_findings(findings, "carry")
                    continue
                self.assertEqual((status, findings), ("pass", []))
                original = copy.deepcopy(facts)
                for row in ("FAIL/1", "READ ERROR/2", "missing-record", "empty-output", "zero-without-PASS",
                            "another-head"):
                    with self.subTest(reader=name, row=row):
                        altered = check.plant_fault("parent-reader", row, facts)
                        self.assertEqual(facts, original)
                        self.assertNotEqual(altered, facts)
                        status, findings = check.parent_reader_verdict(name, altered, F)
                        self.assertEqual(status, "fail")
                        reason = {"FAIL/1": "FAIL", "READ ERROR/2": "READ ERROR",
                                  "missing-record": "missing", "empty-output": "empty",
                                  "zero-without-PASS": "PASS", "another-head": "head"}[row]
                        self.named_findings(findings, reason)
        with self.subTest(row="k1-PASS/0-at-H"):
            facts = {"head": "1" * 40, "exit": 0, "stdout": "PASS\n", "reader_sha256": V60_SHA256,
                     "argv": ["bet790_reads.py", "k1", "--head", "1" * 40, "--rerun", "--last-round"]}
            self.assertEqual(check.parent_reader_verdict("k1", facts, self.expected_bindings()["H"]), ("pass", []))
            self.assertEqual(check.parent_reader_verdict("k1", facts, F)[0], "fail")
        with self.subTest(row="k1-valid-later-CARRIED/3"):
            carry = {"from": "59383824a0b0705dcbb9b0afc863e76a252c7d7a", "to": F,
                     "paths": ["checker/checkLibrary.ml", "test-suite/misc/rocqchk_cyclic.sh",
                               "test-suite/misc/rocqchk_lazyopaque.sh"],
                     "change_kinds": ["comments-only"], "verdict": "carried",
                     "reader_sha256": V60_SHA256, "description": "INERT normalized later-carry core input"}
            self.assertEqual(check.parent_reader_verdict("k1", observed["k1"], F, carry=carry), ("carried", []))
            altered = dict(carry, to=B)
            status, findings = check.parent_reader_verdict("k1", observed["k1"], F, carry=altered)
            self.assertEqual(status, "fail")
            self.named_findings(findings, "carry")
        self.core_rule("k2", "validate_parent_reader_runs",
                       ("parent-reader-missing", "parent-reader-wrong-head", "parent-reader-wrong-owner-session"))

    # ================================================================== consumer observations (606-667)

    def consumer_rosters(self):
        return (self.fixture_json("consumer/proposed-cases-roster.json.gz"),
                self.fixture_json("consumer/existing-controls-roster.json"))

    def consumer_group_binaries(self):
        # Fixed unit expectations for the four frozen execution environments. P3 supplies the sealed
        # group's independently measured binary-name/hash map, never a map inferred from a property.
        return {"C": {"lean-reader": "b" * 64, "rocq-twin": "c" * 64},
                "real-beta": {"bet-grade": "9" * 64}, "rocq-check": {"rocq-check": "a" * 64}, "isolated": {}}

    def scanner_case_expected(self, row, group, stage):
        self.assertIn(stage, ("baseline", "repair"))
        return {"case_id": row["node"] + "[" + row["case"] + "]", "group": group,
                "producer_sha": F, "consumer_sha": CONSUMER_BASE if stage == "baseline" else "8" * 40,
                "harness_sha256": "d" * 64, "binary_sha256": self.consumer_group_binaries()[group],
                "observations": copy.deepcopy(row["observations"]["before" if stage == "baseline" else "after"])}

    def scanner_record(self, row, group, stage):
        """One canonical in-memory property value, not serialized or claimed as observed output."""
        self.assertIn(stage, ("baseline", "repair"))
        return {"schema_version": 1, "case_id": row["node"] + "[" + row["case"] + "]",
                "producer_sha": F, "consumer_sha": CONSUMER_BASE if stage == "baseline" else "8" * 40,
                "harness_sha256": "d" * 64, "binary_sha256": self.consumer_group_binaries()[group],
                "observations": copy.deepcopy(row["observations"]["before" if stage == "baseline" else "after"])}

    def consumer_expected(self, stage):
        proposed, existing = self.consumer_rosters()
        groups = self.fixture_json("consumer/execution-plan.json")["groups"]
        cases = {}
        for row in proposed["cases"]:
            group = next(g for g, nodes in groups.items() if row["node"] in nodes)
            case = self.scanner_case_expected(row, group, stage)
            cases[case["case_id"]] = case
        return {"stage": stage, "cases": cases, "proposed_roster": proposed, "existing_roster": existing,
                "groups": groups, "binary_sha256_by_group": self.consumer_group_binaries()}

    def inert_consumer_facts(self, stage):
        """Normalized in-memory rows only; never pretend to serialize observed JUnit execution."""
        proposed, existing = self.consumer_rosters()
        execution = self.fixture_json("consumer/execution-plan.json")
        rows = []
        for row in proposed["cases"]:
            group = next(g for g, nodes in execution["groups"].items() if row["node"] in nodes)
            changed = row["observations"]["before"] != row["observations"]["after"]
            state = {"case_id": row["node"] + "[" + row["case"] + "]", "group": group,
                     "scanner_observed": self.scanner_record(row, group, stage),
                     "status": "failed" if stage == "baseline" and changed else "passed"}
            rows.append(state)
        for row in existing["selectors"]:
            for item in row["cases"]:
                rows.append({"case_id": row["function"] + "[" + item["id"] + "]",
                             "group": "C" if row["section"] == "C" else "isolated", "status": "passed"})
        return {"description": "INERT normalized count/state inputs, not JUnit evidence", "stage": stage,
                "rows": rows, "groups": list(execution["groups"])}

    def consumer_record_errors(self, check):
        """The same seven-key/type/binding matrix is exercised here and by test_record_states."""
        proposed, _ = self.consumer_rosters()
        groups = self.fixture_json("consumer/execution-plan.json")["groups"]
        for group, nodes in groups.items():
            row = next(r for r in proposed["cases"] if r["node"] in nodes)
            record = self.scanner_record(row, group, "repair")
            expected = self.scanner_case_expected(row, group, "repair")
            self.assertEqual(set(record), set(SCANNER_OBS_KEYS))
            self.assertEqual(check.scanner_observation_findings(record, expected), [])
            for key in SCANNER_OBS_KEYS:
                with self.subTest(record="scanner_observed", group=group, row="missing-" + key):
                    altered = copy.deepcopy(record)
                    del altered[key]
                    self.named_findings(check.scanner_observation_findings(altered, expected), key)
            for key in ("stage", "source", "binaries", "test_harness", "observed", "identity", "extra"):
                with self.subTest(record="scanner_observed", group=group, row="extra-" + key):
                    altered = dict(record, **{key: "forbidden extra field"})
                    self.named_findings(check.scanner_observation_findings(altered, expected), key)
            bad_types = {"schema_version": (True, False, 1.0, "1", None, [], {}),
                         "case_id": (True, 1, 1.0, None, [], {}),
                         "producer_sha": (True, 1, 1.0, None, [], {}),
                         "consumer_sha": (True, 1, 1.0, None, [], {}),
                         "harness_sha256": (True, 1, 1.0, None, [], {}),
                         "binary_sha256": (True, 1, 1.0, None, [], "binary"),
                         "observations": (True, 1, 1.0, None, [], "observation")}
            for key, values in bad_types.items():
                for value in values:
                    with self.subTest(record="scanner_observed", group=group, row="type-" + key, value=value):
                        altered = copy.deepcopy(record)
                        altered[key] = value
                        self.named_findings(check.scanner_observation_findings(altered, expected), key)
            for value in (0, 2, -1):
                with self.subTest(record="scanner_observed", group=group, row="version", value=value):
                    self.named_findings(check.scanner_observation_findings(dict(record, schema_version=value), expected),
                                        "schema_version")
            for key, width in (("producer_sha", 40), ("consumer_sha", 40), ("harness_sha256", 64)):
                for value in ("", "f" * (width - 1), "F" * width, "g" * width, "0" * width):
                    with self.subTest(record="scanner_observed", group=group, row="binding-" + key, value=value):
                        altered = copy.deepcopy(record)
                        altered[key] = value
                        self.named_findings(check.scanner_observation_findings(altered, expected), key)
            foreign = next(r for r in proposed["cases"] if r["case"] != row["case"])
            for value in ("", row["case"], foreign["node"] + "[" + foreign["case"] + "]"):
                with self.subTest(record="scanner_observed", group=group, row="case-binding", value=value):
                    self.named_findings(check.scanner_observation_findings(dict(record, case_id=value), expected),
                                        "case_id")
            maps = [{"unexpected-binary": "0" * 64}, {1: "0" * 64}]
            if record["binary_sha256"]:
                key = next(iter(record["binary_sha256"]))
                maps.extend([{}, {k: v for k, v in record["binary_sha256"].items() if k != key}])
                for value in (True, None, 1, [], {}, "", "f" * 63, "F" * 64, "g" * 64, "0" * 64):
                    bad = dict(record["binary_sha256"])
                    bad[key] = value
                    maps.append(bad)
            for value in maps:
                with self.subTest(record="scanner_observed", group=group, row="binary-map", value=value):
                    self.named_findings(check.scanner_observation_findings(dict(record, binary_sha256=value), expected),
                                        "binary_sha256")
            legacy = {"schema_version": 1, "case_id": record["case_id"], "source": record["consumer_sha"],
                      "binaries": record["binary_sha256"], "test_harness": record["harness_sha256"],
                      "observed": record["observations"]}
            with self.subTest(record="scanner_observed", group=group, row="legacy-schema"):
                self.assertTrue(check.scanner_observation_findings(legacy, expected))
        row = next(r for r in proposed["cases"] if r["row"] == "DS-N-read" and r["params"].get("shape") == "serial")
        self.assertIn(row["node"], groups["isolated"])
        record = self.scanner_record(row, "isolated", "repair")
        expected = self.scanner_case_expected(row, "isolated", "repair")
        self.assertEqual(check.scanner_observation_findings(record, expected), [])
        missing_key, nullable = "wire.object_reread", "failure.agent_at_fault"
        marker = record["observations"][missing_key]
        self.assertEqual(set(marker), {"$absent"})
        self.assertIs(marker["$absent"], True)
        self.assertIs(record["observations"][nullable], None)
        for value in ("$absent", False, True, 1, None, {}, {"$absent": False}, {"$absent": 1},
                      {"$absent": 1.0}, {"$absent": True, "extra": None}):
            with self.subTest(record="scanner_observed", row="absent-key-type", value=value):
                altered = copy.deepcopy(record)
                altered["observations"][missing_key] = value
                self.named_findings(check.scanner_observation_findings(altered, expected), "observations")
        for value in ({"$absent": True}, "$absent", False, 1, {}):
            with self.subTest(record="scanner_observed", row="nullable-attribute-type", value=value):
                altered = copy.deepcopy(record)
                altered["observations"][nullable] = value
                self.named_findings(check.scanner_observation_findings(altered, expected), "observations")
        for key in (missing_key, nullable):
            with self.subTest(record="scanner_observed", row="projection-field-omitted", key=key):
                altered = copy.deepcopy(record)
                del altered["observations"][key]
                self.named_findings(check.scanner_observation_findings(altered, expected), "observations")
        for key, value in (("object_reread_launches", True), ("object_reread_launches", 1.0)):
            with self.subTest(record="scanner_observed", row="integer-observation-type", value=value):
                altered = copy.deepcopy(record)
                self.assertIs(type(expected["observations"][key]), int)
                altered["observations"][key] = value
                self.named_findings(check.scanner_observation_findings(altered, expected), "observations")
        for value in (1, 1.0):
            with self.subTest(record="scanner_observed", row="boolean-observation-type", value=value):
                altered = copy.deepcopy(record)
                self.assertIs(expected["observations"]["first_report"]["ran"], True)
                altered["observations"]["first_report"]["ran"] = value
                self.named_findings(check.scanner_observation_findings(altered, expected), "observations")
        for key, value in (("producer_sha", CONSUMER_BASE), ("consumer_sha", F)):
            with self.subTest(record="scanner_observed", row="source-role-substituted", key=key):
                self.named_findings(check.scanner_observation_findings(dict(record, **{key: value}), expected), key)

    def test_consumer_roster_inventory(self):
        check = self.check()
        proposed, existing = self.consumer_rosters()
        self.assertEqual(proposed["by_section"], {"A": 113, "B": 116, "C": 36, "E": 68, "N": 1710, "G": 30})
        self.assertEqual(existing["required_cases_by_section"], {"A": 32, "B": 381, "C": 31, "N": 10})
        self.assertEqual(existing["source_commit"], CONSUMER_BASE)
        expected = {"proposed": [r["node"] + "[" + r["case"] + "]" for r in proposed["cases"]],
                    "existing": [r["function"] + "[" + case["id"] + "]"
                                 for r in existing["selectors"] for case in r["cases"]]}
        self.assertEqual(check.consumer_keys(proposed, existing), expected)
        for name, n in (("proposed", 2073), ("existing", 454)):
            keys = expected[name]
            self.assertEqual((len(keys), len(set(keys))), (n, n))
            self.assertEqual(check.validate_inventory("scanner-" + name, keys), [])
            for row, altered, needles in (
                    ("missing", keys[:-1], (keys[-1],)), ("duplicate", keys + keys[:1], (keys[0],)),
                    ("substituted", keys[:-1] + ["foreign::case"], (keys[-1], "foreign::case"))):
                with self.subTest(roster=name, row=row):
                    self.named_findings(check.validate_inventory("scanner-" + name, altered), *needles)

    def test_consumer_observation_stages(self):
        check = self.check()
        proposed, _ = self.consumer_rosters()
        execution = self.fixture_json("consumer/execution-plan.json")
        self.assertEqual(execution["required_cases"], {"C": 36, "real-beta": 492, "rocq-check": 90, "isolated": 1455})
        self.assertEqual(execution["total"], 2073)
        for row in proposed["cases"]:
            self.assertIn("before", row["observations"], row["case"])
            self.assertIn("after", row["observations"], row["case"])
        self.consumer_record_errors(check)
        states, expected = {}, {}
        for stage in ("baseline", "repair"):
            with self.subTest(row=stage):
                states[stage] = self.inert_consumer_facts(stage)
                expected[stage] = self.consumer_expected(stage)
                self.assertEqual(len(states[stage]["rows"]), 2527)
                self.assertEqual(check.validate_consumer_observations(states[stage], expected[stage], stage), [])
        with self.subTest(row="negative-control"):
            controls = [row for row in states["repair"]["rows"]
                        if "::test_scanner_table_rejects_what_it_cannot_prove[" in row["case_id"]]
            self.assertEqual(len(controls), 7)
            for row in controls:
                self.assertEqual(row["status"], "passed")
                self.assertEqual(row["scanner_observed"]["observations"]["node_result"], "fail")
            # Controls are validated inside the complete 2527-case repair execution, not a third mode
            # or a short inventory that could be mistaken for a repaired-consumer pass.
            self.assertEqual(check.validate_consumer_observations(states["repair"], expected["repair"], "repair"), [])
        with self.subTest(row="wrong-outer-stage"):
            self.named_findings(check.validate_consumer_observations(states["baseline"], expected["repair"], "repair"),
                                "stage")
        facts, bindings = self.inert_facts("k2"), self.expected_bindings()
        facts["consumer"], bindings["consumer"] = states, expected
        self.core_controls("k2", ("consumer-baseline-all-pass-no-change", "consumer-repair-behavior-failure",
                                  "consumer-required-skip", "consumer-observation-missing",
                                  "consumer-wrong-source", "consumer-wrong-binary", "consumer-wrong-harness",
                                  "consumer-null-key-omitted", "consumer-observation-wrong-stage",
                                  "consumer-control-rejection-unobserved"), facts=facts, expected=bindings)

    # ================================================================== k3 publication and production (701-755)

    def test_published_identity(self):
        check = self.check()
        commit = self.fixture_json("representative/G/G1-commit.json")
        tag = self.fixture_json("representative/G/G2-annotated-tag.json")
        refs = self.fixture_json("representative/G/G2-tag-refs.json")
        branch = self.fixture_json("representative/G/G3-release-ref.json")
        expected = {"A": B, "tree": BT, "parents": self.fixture_text("baseline-carriage/parents.txt").splitlines(),
                    "branch": "release/9.2/2026-12-08-speed-8.1.4", "tag": "bet/rocq-9.2-speed-8.1.4"}
        self.assertEqual(check.published_identity_findings(commit, tag, refs, branch, expected), [])
        for row in ("commit-unverified", "tag-wrong-target", "tree-mismatch", "parent-reordered",
                    "lightweight-tag", "branch-wrong-target", "signed-tag"):
            with self.subTest(row=row):
                c, t, r, b = copy.deepcopy(commit), copy.deepcopy(tag), copy.deepcopy(refs), copy.deepcopy(branch)
                if row == "commit-unverified":
                    c["verification"]["verified"] = False
                elif row == "tag-wrong-target":
                    t["object"]["sha"] = F
                elif row == "tree-mismatch":
                    c["tree"]["sha"] = F
                elif row == "parent-reordered":
                    c["parents"][0], c["parents"][1] = c["parents"][1], c["parents"][0]
                elif row == "lightweight-tag":
                    selected = next(x for x in r if x["ref"] == "refs/tags/" + expected["tag"])
                    selected["object"] = {"type": "commit", "sha": B}
                elif row == "branch-wrong-target":
                    b["object"]["sha"] = F
                else:
                    t["verification"]["reason"] = "valid"
                    t["verification"]["verified"] = True
                self.assertTrue(check.published_identity_findings(c, t, r, b, expected))
        self.core_rule("k3", "validate_published_identity", ("commit-unverified", "tag-wrong-target"))

    def test_adopter_pointer_boundary(self):
        self.core_rule("k3", "validate_pointer_boundary", ("pointer-written-by-child", "pointer-writer-missing"))

    def test_adoption_handoff(self):
        comment = self.fixture_json("representative/D/D2-release-handoff.json")["comment"]
        self.assertEqual(comment["issue_key"], "BET-2240")
        self.assertIn(B, comment["body"])
        self.assertEqual(len(comment["mentions"]), 2)
        self.core_rule("k3", "validate_adoption_handoff",
                         ("handoff-missing", "handoff-mention-missing", "handoff-release-misbound"))

    def test_original_issue_reconciliation(self):
        check = self.check()
        facts, expected = self.inert_facts("k3"), self.expected_bindings()
        original = copy.deepcopy(facts)
        with self.subTest(row="original-F-pr26-and-port-H-own-pr"):
            self.assertEqual(check.validate_original_issue_reconciliation(facts, expected), [])
        with self.subTest(row="port-H-labelled-pr26"):
            altered = check.plant_fault("k3", "reconciliation-port-labelled-pr26", facts)
            self.assertEqual(facts, original)
            notice = altered["reconciliation"]
            comment = notice["comment"]["comment"]
            before_notice = original["reconciliation"]
            before_body = before_notice["comment"]["comment"]["body"]
            before = json.loads(re.search(r"```rocq-release-provenance\n(.*?)\n```", before_body, re.S).group(1))
            block = json.loads(re.search(r"```rocq-release-provenance\n(.*?)\n```", comment["body"], re.S).group(1))
            forbidden = {"subject": expected["H"], "relation": "is_commit_of", "object": "sjawhar/rocq#26"}
            self.assertNotIn(forbidden, before["claims"])
            self.assertEqual(block["claims"], before["claims"] + [forbidden])
            self.assertEqual({k: v for k, v in block.items() if k != "claims"},
                             {k: v for k, v in before.items() if k != "claims"})
            self.assertEqual(comment["mentions"], before_notice["comment"]["comment"]["mentions"])
            self.assertEqual(notice["original_pr"], before_notice["original_pr"])
            self.assertEqual(notice["port_pr"], before_notice["port_pr"])
            self.assertEqual(notice["semantic_check"]["comment_id"], "inert-comment")
            # Rebound digests isolate the forbidden relation, rather than a stale transport/current-body receipt.
            digest = sha256(comment["body"].encode())
            self.assertEqual(notice["body_sha256"], digest)
            self.assertEqual(notice["semantic_check"]["body_sha256"], digest)
            self.assertEqual(notice["comment_sha256"], sha256(json.dumps(notice["comment"], sort_keys=True).encode()))
            self.named_findings(check.validate_original_issue_reconciliation(altered, expected),
                                "port-labelled-original-pr")
        self.core_controls("k3", ("reconciliation-port-labelled-pr26", "reconciliation-missing"))

    def test_current_image_ancestry(self):
        check = self.check()
        with self.subTest(row="historical-current-is-not-A-or-H"):
            entry = self.require_capture("current-image")
            # The old entry's built_from.rocq is O, not an adoption of the new release.
            self.assertIn(O, entry.read_text())
            self.named_findings(check.current_image_findings(entry, B, F), "ancestry", O)
        self.core_rule("k3", "validate_current_image", ("image-not-current", "image-wrong-ancestry"))

    def test_regrade_disposition(self):
        self.core_rule("k3", "validate_regrade",
                         ("assessment-missing", "affected-lane-answer-missing", "assessment-limits-missing"))

    def test_proposed_k11(self):
        check = self.check()
        with self.subTest(row="X3-pending-PASS-is-not-preflight"):
            self.require_capture("x3-pending-output")
            text = self.fixture_text(NO_REAL_CAPTURE["x3-pending-output"][0])
            self.assertEqual(int(self.fixture_text("preedit/x3/status.txt")), 0)
            self.assertEqual(text.splitlines()[-1], "PASS")
            self.assertIn("required: 1 children: BET-2522; treated as closed: BET-2522; --pending: never fails", text)
            self.assertIn("R11 check: k3", text)
            self.assertIn("pending BET-2522: no merged pull request", text)
            self.assertIn("pending mode: 1 finding(s) that fail a plain run:", text)
            run = self.capture_run("preedit/x3", self.tmpdir() / "pending")
            self.named_findings(check.proposed_k11_findings(self.reader_facts(check, run), self.expected_bindings()),
                                "pending")
        self.core_rule("k3", "validate_proposed_k11", ("member-tip-deleted", "digest-deleted"))

    # ================================================================== publication state table (1024-1046)

    def publication_records(self, published=False, production=False):
        """Inert normalized before/after receipts consumed by k3, not publisher instructions."""
        parents = self.fixture_text("baseline-carriage/parents.txt").splitlines() + ["1" * 40]
        identity = {"H": "1" * 40, "tree": "5" * 40, "parents": parents,
                    "member_inclusion": ["1" * 40], "resolution": "e" * 64}
        record = {"C": "2" * 40, "M": "3" * 40, **copy.deepcopy(identity),
                  "candidate_readback": copy.deepcopy(identity),
                  "review_link": "dispatch://BET-2522/comment/00000000-0000-4000-8000-000000000001",
                  "branch_ref": "release/9.2/2099-01-01-speed-8.1.99",
                  "tag_ref": "bet/rocq-9.2-speed-8.1.99", "handoffs": {},
                  "preparation": {"exit": 0, "remote": "release", "ref_confirmed": True},
                  "A": None, "api": None, "adopt": None, "branch": None, "tag": None,
                  "writes": [], "readbacks": None, "publication_complete": False,
                  "revalidation_required": False, "promotion": None, "assessment": None,
                  "regrade": None, "preflight": None, "closing_result": None, "closed": False,
                  "live_k11": None, "r11_record": None, "post_close_complete": False,
                  "original_reconciliation_required": True}
        if published or production:
            record.update(A="4" * 40, branch="4" * 40, publication_complete=True)
            record["api"] = {"response_status": "created", "verified": True, "attempts": 1,
                "readback_before_retry": None,
                "request": {"tree": "5" * 40, "parents": parents,
                            "message": "INERT release receipt\n\nReview: " + record["review_link"]},
                "object": {"sha": "4" * 40, "tree": "5" * 40, "parents": parents}}
            record["adopt"] = {"exit": 0, "target": "4" * 40}
            record["tag"] = {"object": "f" * 40, "target": "4" * 40, "type": "tag", "signature": "unsigned"}
            record["readbacks"] = {"branch": "4" * 40, "tag_object": "f" * 40,
                                   "peeled_tag": "4" * 40, "signature": "unsigned", "pushed": True}
            record["handoffs"] = {"BET-2240": "00000000-0000-4000-8000-000000000002",
                                    "BET-2469": "00000000-0000-4000-8000-000000000003"}
        if production:
            record["promotion"] = {"status": "current", "digest": "sha256:" + "6" * 64,
                                    "built_from": {"rocq": "4" * 40}}
            record["assessment"] = {"affected": False, "source": "inert assessment source",
                                     "limits": "inert assessment limits"}
            record["preflight"] = {"exit": 0, "verdict": "PASS", "pending": False,
                                    "member_tip": "1" * 40, "digest": "sha256:" + "6" * 64,
                                    "reader_sha256": V60_SHA256}
        return copy.deepcopy(record), copy.deepcopy(record)

    def assert_publication(self, before, after, reason=None):
        check = self.check()
        unchanged = copy.deepcopy((before, after))
        findings = check.validate_publication_transition(before, after, self.expected_bindings())
        self.assertEqual((before, after), unchanged, "the validator changed publication records")
        if reason is None:
            self.assertEqual(findings, [])
        else:
            self.named_findings(findings, reason)

    def closing_receipt(self):
        return {"commit": "3" * 40, "verdict": "pass", "member_tip": "1" * 40, "digest": "sha256:" + "6" * 64}

    def test_candidate_identity_changed(self):
        changes = {"H": F, "tree": BT, "member_inclusion": [], "resolution": "0" * 64}
        changes["parents"] = list(reversed(self.fixture_text("baseline-carriage/parents.txt").splitlines()
                                           + ["1" * 40]))
        for field, value in changes.items():
            with self.subTest(row=field):
                before, after = self.publication_records()
                after["candidate_readback"][field] = value
                after["revalidation_required"] = True
                self.assert_publication(before, after)
                after["writes"] = [{"kind": "api-create", "target": "4" * 40}]
                self.assert_publication(before, after, "candidate-identity-changed")

    def test_preparation_failure(self):
        for step in ("cut", "internal-write-push"):
            with self.subTest(row=step):
                before, after = self.publication_records()
                before["preparation"] = {"operation": step, "exit": None, "remote": "release",
                                          "ref_confirmed": False}
                after["preparation"] = {"operation": step, "exit": 1, "remote": "release",
                                         "ref_confirmed": False}
                self.assert_publication(before, after)
                after["preparation"]["ref_confirmed"] = True
                self.assert_publication(before, after, "preparation-unconfirmed")
                after["preparation"]["exit"] = 0
                self.assert_publication(before, after)

    def test_api_creation_inputs(self):
        before, after = self.publication_records()
        _, published = self.publication_records(published=True)
        after["api"], after["A"] = published["api"], "4" * 40
        after["writes"] = [{"kind": "api-create", "target": "4" * 40}]
        self.assert_publication(before, after)
        for row in ("tree", "single-parent", "review", "author", "committer", "remote", "cut-not-pushed"):
            with self.subTest(row=row):
                altered = copy.deepcopy(after)
                request = altered["api"]["request"]
                if row == "tree":
                    request["tree"] = F
                elif row == "single-parent":
                    request["parents"] = ["1" * 40]
                elif row == "review":
                    request["message"] = "INERT release receipt without its review"
                elif row in ("author", "committer"):
                    request[row] = {"name": "inert explicit identity"}
                elif row == "remote":
                    altered["preparation"]["remote"] = "origin"
                else:
                    altered["preparation"]["ref_confirmed"] = False
                self.assert_publication(before, altered, "api-creation-inputs")

    def test_api_response_failure(self):
        for status in ("failed", "ambiguous", "unreadable"):
            with self.subTest(row=status):
                before, after = self.publication_records()
                after["api"] = {"response_status": status, "verified": None, "object": None,
                                "attempts": 1, "readback_before_retry": None}
                self.assert_publication(before, after)
                assumed = copy.deepcopy(after)
                assumed["A"] = "4" * 40
                self.assert_publication(before, assumed, "api-response-unconfirmed")
                after["api"]["attempts"] = 2
                self.assert_publication(before, after, "api-retry-uninspected")
                after["api"]["readback_before_retry"] = {"object_absent": True, "refs_unchanged": True}
                self.assert_publication(before, after)

    def test_api_unverified(self):
        for verified in (False, None):
            with self.subTest(row=verified):
                before, after = self.publication_records()
                _, created = self.publication_records(published=True)
                after["api"], after["A"] = created["api"], "4" * 40
                after["api"]["verified"] = verified
                self.assert_publication(before, after)
                altered = copy.deepcopy(after)
                altered["A"] = F
                self.assert_publication(before, altered, "api-identity-changed")
                after["branch"] = "4" * 40
                after["writes"] = [{"kind": "branch", "target": "4" * 40, "remote": "release"}]
                self.assert_publication(before, after, "api-unverified")

    def test_adopt_failure(self):
        before, after = self.publication_records()
        _, created = self.publication_records(published=True)
        before.update(A="4" * 40, api=created["api"])
        after.update(A="4" * 40, api=copy.deepcopy(created["api"]), adopt={"exit": 1, "target": "4" * 40})
        self.assert_publication(before, after)
        altered = copy.deepcopy(after)
        altered["writes"] = [{"kind": "api-create", "target": "4" * 40}]
        self.assert_publication(before, altered, "adopt-recreated-api")
        after["adopt"]["exit"] = 0
        after["writes"] = [{"kind": "adopt", "target": "4" * 40}]
        self.assert_publication(before, after)

    def test_partial_publication(self):
        before, after = self.publication_records(published=True)
        before.update(tag=None, readbacks=None, publication_complete=False, handoffs={})
        after["writes"] = [{"kind": "tag", "target": "4" * 40, "object": "f" * 40, "remote": "release"}]
        self.assert_publication(before, after)
        for write in ({"kind": "branch", "target": F, "remote": "release"},
                      {"kind": "api-create", "target": "4" * 40}):
            with self.subTest(row=write["kind"]):
                altered = copy.deepcopy(after)
                altered["writes"].append(write)
                self.assert_publication(before, altered, "partial-publication-rewrite")

    def test_tag_collision(self):
        before, after = self.publication_records(published=True)
        for record in (before, after):
            record["tag"] = {"object": "0" * 40, "target": F, "type": "tag", "signature": "unsigned"}
            record.update(publication_complete=False, readbacks=None, handoffs={})
        self.assert_publication(before, after)
        after["tag"] = {"object": "f" * 40, "target": "4" * 40, "type": "tag", "signature": "unsigned"}
        after["writes"] = [{"kind": "tag", "target": "4" * 40, "object": "f" * 40, "remote": "release"}]
        self.assert_publication(before, after, "tag-collision")

    def test_publication_readback(self):
        before, after = self.publication_records(published=True, production=True)
        self.assert_publication(before, after)
        # This is the actual k3 semantic consumer of the transition rule, not an unused publisher API.
        check, facts, expected = self.check(), self.inert_facts("k3"), self.expected_bindings()
        facts["publication"] = {"before": before, "after": after}
        self.assertEqual(check.validate_evidence_facts("k3", facts, expected), [])
        for field, value in (("branch", F), ("peeled_tag", F), ("signature", "signed"),
                             ("pushed", False), ("tag_object", None)):
            with self.subTest(row=field):
                altered = copy.deepcopy(after)
                altered["readbacks"][field] = value
                self.assert_publication(before, altered, "publication-readback")
                facts["publication"]["after"] = altered
                self.named_findings(check.validate_evidence_facts("k3", facts, expected), "publication-readback")
        for field, value in (("C", F), ("H", F), ("tree", BT), ("parents", ["1" * 40])):
            with self.subTest(identity=field):
                altered = copy.deepcopy(after)
                altered[field] = value
                self.assert_publication(before, altered, "publication-identity-changed")

    def test_promotion_pending(self):
        for status in ("absent", "failed", "trial", "non-current"):
            with self.subTest(row=status):
                before, after = self.publication_records(published=True, production=True)
                after["promotion"] = {"status": status}
                self.assert_publication(before, after)
                lost = copy.deepcopy(after)
                del lost["handoffs"]["BET-2240"]
                self.assert_publication(before, lost, "publication-state-lost")
                after["closing_result"] = self.closing_receipt()
                self.assert_publication(before, after, "promotion-pending")

    def test_assessment_unavailable(self):
        for status in ("absent", "unreadable"):
            with self.subTest(row=status):
                before, after = self.publication_records(published=True, production=True)
                after["assessment"] = {"status": status}
                self.assert_publication(before, after)
                after["closing_result"] = self.closing_receipt()
                self.assert_publication(before, after, "assessment-unavailable")

    def test_regrade_incomplete(self):
        for lane, answer in ((None, None), ("S3", None), ("S3", "in progress")):
            with self.subTest(lane=lane, answer=answer):
                before, after = self.publication_records(published=True, production=True)
                after["assessment"]["affected"] = True
                after["regrade"] = {"lane": lane, "answer": answer}
                self.assert_publication(before, after)
                after["closing_result"] = self.closing_receipt()
                self.assert_publication(before, after, "regrade-incomplete")

    def test_regrade_none_identified(self):
        before, after = self.publication_records(published=True, production=True)
        after["closing_result"] = self.closing_receipt()
        self.assert_publication(before, after)
        for field in ("source", "limits"):
            with self.subTest(row=field):
                altered = copy.deepcopy(after)
                del altered["assessment"][field]
                self.assert_publication(before, altered, "regrade-assessment-incomplete")
        after["regrade"] = {"lane": "S3", "answer": "invented regrade"}
        self.assert_publication(before, after, "fictitious-regrade")

    def test_close_order(self):
        before, after = self.publication_records(published=True, production=True)
        after["closing_result"] = self.closing_receipt()
        self.assert_publication(before, after)
        for row in ("release-not-merge", "preflight-missing", "pending-preflight", "live-before-close"):
            with self.subTest(row=row):
                altered = copy.deepcopy(after)
                if row == "release-not-merge":
                    altered["closing_result"]["commit"] = "4" * 40
                    reason = "closing-result-commit"
                elif row == "live-before-close":
                    altered["live_k11"] = {"exit": 0, "verdict": "PASS"}
                    reason = "live-k11-before-close"
                else:
                    if row == "preflight-missing":
                        altered["preflight"] = None
                    else:
                        altered["preflight"]["pending"] = True
                    reason = "preflight-required"
                self.assert_publication(before, altered, reason)

    def test_post_close_order(self):
        before, after = self.publication_records(published=True, production=True)
        for record in (before, after):
            record.update(closed=True, closing_result=self.closing_receipt())
        after["live_k11"] = {"exit": 0, "verdict": "PASS", "pending": False,
                              "children": ["BET-2522"], "reader_sha256": V60_SHA256}
        after["r11_record"] = {"root": "BET-790", "child": "BET-2522",
                                "live_sha256": sha256(json.dumps(after["live_k11"], sort_keys=True).encode())}
        after["post_close_complete"] = True
        self.assert_publication(before, after)
        for field in ("live_k11", "r11_record", "original_reconciliation_required"):
            with self.subTest(row=field):
                altered = copy.deepcopy(after)
                altered[field] = False if field == "original_reconciliation_required" else None
                self.assert_publication(before, altered,
                                        "original-reconciliation-waived" if field == "original_reconciliation_required"
                                        else "post-close-incomplete")

    # ================================================================== k4 delivery boundary (772-871)

    def register_rows(self, check):
        self.require_capture("register-public")
        text = self.fixture_text(NO_REAL_CAPTURE["register-public"][0])
        rows = check.delivery_snapshot(text, DELIVERY_ROWS)
        self.assertEqual([(r["row_id"], r["defect_cell_id"], r["fix_cell_id"], r["primary"]) for r in rows],
                         list(DELIVERY_ROWS))
        return rows

    def delivery_reader_fixture(self, case):
        key = {"selected-delivery-positive": "k7-positive-output",
               "delivery-child-record-still-required": "k7-failure-output"}.get(case)
        if key:
            self.require_capture(key)
        prefix = "delivery-reader/" + case + "/"
        return self.fixture_text(prefix + "stdout.txt"), self.fixture_json(prefix + "result.json")

    def test_delivery_row_roster(self):
        check = self.check()
        for optional, count in ((False, 38), (True, 46)):
            with self.subTest(row="complete-control-set", include_optional=optional):
                expected = set(delivery_controls(optional))
                self.assertEqual(len(expected), count)
                actual = list(check.delivery_control_ids(optional))
                self.assertEqual(len(actual), count)
                self.assertEqual(set(actual), expected)
        rows = self.register_rows(check)
        self.assertEqual(check.delivery_row_findings(rows[:2], rows, False), [])
        for row, altered, needle in (
                ("missing", rows[:1], DELIVERY_ROWS[1][0]),
                ("duplicate-row", rows[:2] + rows[:1], DELIVERY_ROWS[0][0]),
                ("false-optional", rows, DELIVERY_ROWS[2][0])):
            with self.subTest(row=row):
                self.named_findings(check.delivery_row_findings(altered, rows, False), needle)
        # The real v1240 optional row has no marker. It cannot pass the three-row branch.
        self.named_findings(check.delivery_row_findings(rows, rows, True), DELIVERY_ROWS[2][0])
        self.core_rule("k4", "validate_delivery_rows", ("duplicate-row", "unexpected-row"))
        raw_cases = set(COMMON_FAILURE_ROWS) - {"short-count"}
        self.core_controls("k4", [c for c in delivery_controls(True) if c not in raw_cases],
                           facts=self.inert_facts("k4", True), expected=self.expected_bindings(True))

    def test_delivery_preserved_fields(self):
        check = self.check()
        rows = self.register_rows(check)
        for i, row in enumerate(rows):
            self.assertEqual(row["cells"]["Owner"].strip(), "BET-790")
            self.assertEqual(row["cells"]["Kind"].strip(), "grading" if i == 2 else "other")
            self.assertEqual(row["cells"]["Fixed"].strip(), "\u2014")
        for i in (0, 1):
            for field in ("Kind", "Owner", "Fixed"):
                with self.subTest(row=rows[i]["row_id"], cell=field):
                    altered = copy.deepcopy(rows[:2])
                    # Whitespace is protected too: these are byte-preservation rules.
                    altered[i]["cells"][field] += " "
                    self.named_findings(check.delivery_row_findings(altered, rows, False),
                                        rows[i]["row_id"], field)
        self.core_controls("k4", tuple("%s-%s" % (case, r[0]) for r in DELIVERY_ROWS[:2]
                                        for case in ("changed-kind", "changed-owner", "changed-fixed")))

    def test_delivery_reader_identity(self):
        check = self.check()
        self.assertEqual(sha256(self.fixture_bytes("preedit/delivery-children.txt")), DELIVERY_SHA256)
        document = {"issue": "BET-783", "artifact": "spec", "version": 1240, "snapshot_sha256": REGISTER_SHA256}
        self.assertEqual(check.delivery_identity_findings(K7_SHA256, DELIVERY_SHA256, document), [])
        for row, reader, delivery, doc in (
                ("reader-digest", V60_SHA256, DELIVERY_SHA256, document),
                ("input-digest", K7_SHA256, V60_SHA256, document),
                ("document-identity", K7_SHA256, DELIVERY_SHA256, dict(document, issue="BET-790")),
                ("document-version-missing", K7_SHA256, DELIVERY_SHA256, dict(document, version=None)),
                ("protected-snapshot-mismatch", K7_SHA256, DELIVERY_SHA256, dict(document, snapshot_sha256=V60_SHA256))):
            with self.subTest(row=row):
                self.assertTrue(check.delivery_identity_findings(reader, delivery, doc))
        self.core_controls("k4", ("reader-digest", "input-digest", "document-identity"))

    def test_delivery_reader_verdict(self):
        check = self.check()
        cases = (("selected-delivery-positive", 0, "PASS"),
                 ("delivery-child-record-still-required", 1, "FAIL BET-2522: R7 new defects absent in body file"),
                 ("selection-empty-read-error", 2, "READ ERROR delivery children file"))
        for case, code, last in cases:
            with self.subTest(row=case):
                text, result = self.delivery_reader_fixture(case)
                self.assertEqual(result["returncode"], code)
                self.assertTrue(text.splitlines()[-1].startswith(last))
                accepted, reason = check.delivery_reader_verdict(text, code)
                self.assertEqual(accepted, code == 0, reason)
                if code:
                    self.assertIn(text.splitlines()[-1], reason)
                self.assertEqual(self.fixture_text("delivery-reader/" + case + "/stderr.txt"), "")
                self.assertIn("invented", result["body_source"])
        with self.subTest(row="silent-zero"):
            self.assertFalse(check.delivery_reader_verdict("", 0)[0])
        self.core_controls("k4", ("reader-fail-complete-roster", "reader-read-error"))

    def test_delivery_children_file(self):
        check = self.check()
        two = self.fixture_bytes("preedit/x2-children.txt")
        self.assertEqual(two, b"BET-2469\nBET-2522\n")
        # A file-format input, not a claim that the optional member is included.
        three = b"BET-2469\nBET-2483\nBET-2522\n"
        for optional, exact in ((False, two), (True, three)):
            with self.subTest(row="exact-file", include_optional=optional):
                self.assertEqual(check.delivery_children_findings(exact, optional), [])
        for row, data, key in (
                ("children-omits-delivery-child", b"BET-2469\n", "BET-2522"),
                ("children-extra-key", three, "BET-2483"),
                ("children-duplicate-key", two + b"BET-2469\n", "BET-2469"),
                ("children-empty", b"", "children"),
                ("children-no-final-LF", two[:-1], "children"),
                ("children-reordered", b"BET-2522\nBET-2469\n", "children")):
            with self.subTest(row=row):
                self.named_findings(check.delivery_children_findings(data, False), key)
        self.core_controls("k4", ("children-omits-delivery-child", "children-extra-key",
                                   "children-duplicate-key", "children-empty"))

    def test_delivery_body_reads(self):
        check = self.check()
        self.require_capture("x2-live-output")
        text = self.fixture_text(NO_REAL_CAPTURE["x2-live-output"][0])
        self.assertEqual(text.splitlines()[-1], "PASS")
        self.assertEqual(int(self.fixture_text("preedit/x2-corrected/reader/status.txt")), 0)
        self.assertIn("BET-2522: no PR yet (status ", text)
        self.assertIn("BET-2469: reads the body of rocq#26:", text)
        # Expected gh-pr-list input shape, not a manufactured capture of the future port PR.
        lists = {"BET-2469": [{"number": 26, "headRefName": "legion/BET-2469"}],
                 "BET-2522": self.fixture_json("preedit/x2-corrected/pr-list/stdout.txt")}
        self.assertEqual(lists["BET-2522"], [])
        self.named_findings(check.delivery_body_read_findings(text, ["BET-2469", "BET-2522"], lists),
                            "BET-2522", "body-read-no-pr-yet")
        self.assertEqual(check.delivery_body_read_findings(text, ["BET-2469"], lists), [])
        line = next(l for l in text.splitlines() if l.startswith("BET-2469: reads the body of rocq#26:"))
        for row, altered in (
                ("missing", text.replace(line, "")), ("second", text + line + "\n"),
                ("foreign-pr", text.replace("BET-2469: reads the body of rocq#26:",
                                           "BET-2469: reads the body of rocq#27:")),
                ("via-r7-comment", text.replace(line, "BET-2469: no PR on legion/BET-2469; reads R7 record")),
                ("all-closed", text.replace(line, "BET-2469: every PR on legion/BET-2469 closed unmerged"))):
            with self.subTest(row=row):
                self.named_findings(check.delivery_body_read_findings(altered, ["BET-2469"], lists), "BET-2469")
        self.core_controls("k4", ("body-read-no-pr-yet", "body-read-via-r7-comment", "body-read-line-missing"))

    def test_delivery_incomplete_roster(self):
        check = self.check()
        text, result = self.delivery_reader_fixture("selected-delivery-positive")
        self.assertEqual(check.delivery_reader_verdict(text, result["returncode"])[0], True)
        rows = self.register_rows(check)
        self.named_findings(check.delivery_row_findings(rows[:1], rows, False), DELIVERY_ROWS[1][0])
        self.core_controls("k4", ("incomplete-roster",))

    def test_delivery_marker_classes(self):
        check = self.check()
        rows = self.register_rows(check)
        for i in (0, 1):
            for case in K4_ROW_CONTROLS[:5]:
                with self.subTest(row="%s-%s" % (case, rows[i]["row_id"])):
                    altered = copy.deepcopy(rows[:2])
                    cells = altered[i]["cells"]
                    if case == "remove-marker":
                        cells["Fix"] = cells["Fix"].replace(DELIVERY_MARKER, "")
                    elif case == "plain-link":
                        cells["Fix"] = cells["Fix"].replace(DELIVERY_MARKER, "dispatch://BET-2522")
                    elif case == "wrong-column":
                        cells["Fix"] = cells["Fix"].replace(DELIVERY_MARKER, "")
                        cells["Defect"] += DELIVERY_MARKER
                    elif case == "primary-removed":
                        cells["Fix"] = cells["Fix"].replace("Legion child dispatch://BET-2469", "")
                    else:
                        cells["Fix"] = cells["Fix"].replace(DELIVERY_MARKER, "Legion child dispatch://BET-2522")
                    self.assertNotEqual(altered, rows[:2])
                    self.named_findings(check.delivery_row_findings(altered, rows, False), rows[i]["row_id"])
        self.core_controls("k4", tuple("%s-%s" % (case, r[0]) for r in DELIVERY_ROWS[:2]
                                        for case in K4_ROW_CONTROLS[:5]))

    def test_normal_child_still_primary(self):
        check = self.check()
        rows = self.register_rows(check)
        self.assertEqual(check.normal_child_primary_findings(rows, "BET-2469"), [])
        altered = copy.deepcopy(rows)
        for row in altered[:2]:
            row["cells"]["Fix"] = row["cells"]["Fix"].replace("Legion child dispatch://BET-2469",
                                                            "Release delivery dispatch://BET-2469")
        self.named_findings(check.normal_child_primary_findings(altered, "BET-2469"), "BET-2469")
        self.core_controls("k4", ("normal-child-delivery-only",))


if __name__ == "__main__":
    unittest.main()
