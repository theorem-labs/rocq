#!/usr/bin/env python3
"""Release-evidence predicates and the authenticated capture CLI (standard library only).

Pure APIs take normalized values and INDEPENDENT expectations. The k1/k2/k3/k4
CLI input is not those values: it is a v1 bundle of record.py captures, retained files and
a native collector recipe. Header expectations come from the independent Job
request, source/T exports, post-build measurements and reviewed dispositions.
No fixture mode or facts-only input can produce a release pass.

Consumer observations have a separate authenticated input command in this validator:
  consumer-packet --packet P.tgz --rosters R.tgz --supplement S.tgz --bundle V.tgz
    [--profile {seal8,seal9,seal10,seal11,seal12,seal13}] [--before-base SHA] [--after-head SHA] [--producer-sha SHA]
    [--packet-sha256 SHA256] [--packet-bytes N] [--seal S.tgz] [--seal-sha256 SHA256] [--seal-bytes N]
    [--carry C.json] [--carry-sha256 SHA256] [--carry-bytes N] [--out DIR]
The default seal8 profile retains the historical seal-8 packet and 274af5bd input
head for diagnostics only. Explicit seal9 selects the architect-designated successor
under dispatch://BET-2522/comment/14903a09-11f5-4476-864f-7c5fc6a36625. Explicit seal10
selects the seal-10 input, whose binaries are built at its e6c4ecee execution head
and whose moved assertion sites are pinned per profile, under
dispatch://BET-2522/comment/3228a6d4-b932-4835-a4df-88fc480814a8 and
dispatch://BET-2522/comment/fec0a020-2048-4635-a47b-9dfa2e361056; seal8 and seal9 are unchanged.
Explicit seal11 selects the seal-11 input, now history, under
dispatch://BET-2522/comment/b4df93b7-7d86-4c59-b37e-0e427348c9e3: its evidence packet holds no
seal or stage parameters, so --seal names the separately pinned seal archive that holds them.
Only seal11, seal12 and seal13 accept --seal, and each requires it. The packet's runtime summary must name that
archive's SHA-256, the same seal, harness, BEFORE/AFTER commits and trees, and each stage's
run_label prefix. Under dispatch://BET-2522/comment/fe393b6d-5011-4aa8-81af-dce658a03bee,
seal11 also binds its location-coverage step, its 17 jobs.tsv Jobs to the seal's rendered
manifests, and each stage's downloaded objects and run records to that stage's own run.
Explicit seal12 selects the seal-12 input, now history, under
dispatch://BET-2522/comment/177c95cd-94b2-4aac-a546-3f67e301bdba, with the same packet rules in
seal 12's own layout: the seal archive holds each stage's parameters at
execution-profile/<stage>/params.json and each binary's build record under build-records/;
each stage lists its own Jobs in its run directory and its downloaded objects as gs:// URLs.
Every observation binds to a18dc6a9's own capture identities and to the binaries those build
records record. da38e5d9 is never an execution head: it is refused as the AFTER head. Through the
reviewed carry of dispatch://BET-2522/comment/bc998e37-f779-4dab-923f-b26d76086ec2 only, an
accepted seal12 report names da38e5d9 as the final consumer head, beside the carry record's pin,
when --carry gives that record and it matches the pin's bytes and SHA-256 before any parse.
Explicit seal13 selects the current input under
dispatch://BET-2522/comment/0a87480b-ad51-4654-a387-893310629bd0, with the same packet rules on seal 13's own
records: its static validation, at the seal archive root, names each of the 17 rendered manifests by its
stage/file path and SHA-256, and that manifest's one sealed index entry must state the same SHA-256 and the slug
of its job_slug literal; each stage's downloaded-object index, like its listing, holds only that stage's prefix.
Its BEFORE location-coverage failure must be at line 287, read from the sealed location test's git blob 50477c34;
any other blob of that file needs a new line read. Its AFTER ran at 746a69ae itself, so seal13 reads no carry.
Profile selection is not acceptance of runtime claims; no successor pin is inferred.
The report separates baseline acceptance from repair, and leaves candidate-C
comparison open. Exit 1 means semantic/status findings; exit 2 means a read,
authentication or setup error. Packet summaries are never comparison inputs; seal11, seal12 and seal13
read their runtime summaries only for those identity bindings.

Catalog authority and public CI. The expanded B/C rosters and the original-assertion
target map are authenticated, before any parse, by CATALOG_ORIGINALS: the COMPLETE
private originals' names, sizes and SHA-256. Only a private checking surface stages
those originals, at their logical fixtures/catalog/ paths; a missing, empty, changed
or merely projected file is a RecordError and no public file is substituted. The
public tree holds three reviewed projections (*.public.json: the same documents
with each runtime image reduced to its sha256 digest). Only a test may select them,
by setting CATALOG_FIXTURES on its own fresh module instance; imports, the CLI and
every other caller keep it empty, and no environment variable, file or command-line
option sets it. Importing this module reads no catalog. The catalogs supply
identities and metadata only: no native verdict, applicability approval or runtime
placement, crafted, original-judgment or build-profile result comes from them.
Image and OCaml identity checks do not measure native word size or constructor
tag limit; native profile enforcement is a separate required check.

One wire format (paths below are relative to the bundle, never '..'):
  schema_version: 1; check: k1|k2|k3|k4
  collection_contract: bet2522-release-v2 (required for k1/k2/k3, including R1)
  B, B_tree: the fixed baseline identities
  scope: baseline|candidate|pair|release
  identities: purpose-specific independent expectations:
    baseline: B,B_tree,source_sha256,binary_sha256,tests_sha256,tests_generation,image,ocaml
    candidate: baseline fields plus H,C,C_tree,C_parents (ordered), using C's OWN source/binaries
    mutants: {name: H,C,C_tree,C_parents,source_sha256,tests_sha256,tests_generation,
              image,ocaml,mutant,patch_sha256,binary_sha256}, using that patched build's measurements
    release: B,B_tree,H,C,C_tree,C_parents; k3 also M,A,tag
    C_parents is exactly release_parents(H): B's 37 ordered parents, H, then VM_MEMBER (BET-2571).
    Each actual phase additionally declares build_profiles: {approved_profile:
      {recipe_source,runtime_identity,build_identity_record,binary_sha256}}.
    Common source/test/image/tree/parents remain phase fields. Profile entries never override them.
    A profile's build_identity_record selects its authenticated post-build capture, not a future input hash.
  full_suite_run: {record,receipt,inventory} when C's complete suite is captured.
    record selects its capture; receipt/inventory are exactly {ref,sha256}, with an immutable
    Dispatch @vN or generation-pinned gs://...#N reference. Baseline collections claim no C suite.
  expected: independent semantic bindings. The release composition is fixed (no optional member):
    B's 37 ordered parents, the one port H, then the required BET-2571 member VM_MEMBER, never a new port.
    k3's expected.I is an independently supplied promoted-image result binding,
    NOT a prerequisite measurement in a pre-publication command's input.
    k3's expected.whole_suite_receipt is the selected S_acc that accepted_c must bind, and
    expected.k3_tester_session is the native k3 recording tester, never a notice writer.
    k2's expected.consumer_base and consumer_head are the reviewed consumer
    execution binding's baseline and repair source pins, two distinct 40-hex
    commits; a frozen roster's source_commit is census provenance, not a pin.
  records: {capture_id: {path: directory, kind: execution|reader|tool,
                         bindings: identity_input_file, output: selected_output_name}}
  files: {retained_relative_path: {bytes: integer, sha256: lower_hex}}
  input_paths: {capture_id: {original_captured_input_path: retained_relative_path}}
    Each v2 capture resolves only its own exact input index. Different profile Jobs may retain
    different bytes at the same original /w path; neither raw records nor identities are rewritten.
  evidence: nested objects/lists of native projections (collect_bundle).

A baseline scope contains ONLY identities.baseline. Candidate normally contains
ONLY identities.candidate. Its sole exception is the reference-only B layout:
identities.baseline has the independent B fields and ONLY focused-developer,
whose build_identity_record is baseline-build. executions.baseline has exactly
the six crafted/H2-{load,check,norec}-j{1,16} keys and crafted/H1-lazyopaque-stock,
each [B-reference-id]; executions.candidate has [C-native-id,B-reference-id] for
each same key. Stages and support_captures stay candidate-only. The imported B
build and seven captures have ordinary hash-checked records/files/input_paths;
each reference consumes that exact B build's build-identity.json. No full B
profile, other B execution or mutant field is allowed in this candidate scope.
Pair contains baseline,candidate,mutants. Release contains ONLY identities.release.
Old global H/C/source/binary headers are not accepted.
Every binary-name/hash map is nonempty and typed; T generation is a positive
decimal string. B/C share T/hash/generation and the pinned image/OCaml context.

Purpose is inferred from executions/stages/mutant_runs, not selected by a record
descriptor. A test input identity contains its phase's measured binaries.
Setup/compile/apply/build input identities OMIT not-yet-created binary hashes.
Successful compile/build captures retain a genuine post-build output named
build-identity.json. The same identity_findings policy checks that output and
the later assertion inputs against the independently expected measured build.
Publisher api_create inputs omit future A/I; later publisher reads bind A, and
the returned production data is compared with independently expected I.
Profiled kit-v4 inputs also bind build_profile, recipe_source and the measured runtime_identity.
The actual build command and its attached native runtime records must agree; a label is not a build.
Historical raw records keep their original identity grammar and cannot qualify as new profiled runs.

Record transport: record.json plus argv.json/stdout.txt/stderr.txt/status.txt;
every extra native log/JUnit sidecar is in that record's files map. Streams are
read beside record.json, never from stale absolute files[].path locations.
Every original input is retained and hash-checked through input_paths. Large
artifacts are hashed in streams; only parsed values are loaded into memory.
This authenticates a trusted capture kit's retained evidence, not arbitrary
scripts which print asserted facts or a cryptographic signature.

k1/R1 additionally carry:
  stages: {role: {tool,job,module,compile,forge,readback,reference: capture_id}}
  executions: {role: {frozen_R1_key: [capture_id,...]}}
  support_captures: {role: [additional support capture_id,...]} when needed
  mutant_runs: {name: {stages:{setup,apply,build:capture_id}, results:{red_id:capture_id}}}
Profiles/bindings/mutant results are COLLECTED from those real executions, never
supplied as a second recipe. Behavior invocations consume a retained input
release-case.json containing exactly {"key":"BEHAVIOR/<frozen key>"}.
Full k1 requires pair scope, both complete source-catalog roles (1393 baseline and
2486 candidate rows) and all 76 mutant outcomes; static catalog validation does
not establish a runtime pass.
r1 --records DIR reads DIR/k1.json and accepts baseline or candidate scope for
that role without demanding unrelated roles/mutants. A baseline-only report is
never a full k1 release PASS. Each real native unit/Make target log must be retained;
a zero Make exit is not per-case evidence.
Native support leaves use parser support-native on the support Make capture;
the collector authenticates its retained records.tsv/summary.txt/logs against
the declared per-case transports in support_captures. The parser returns
revision,make_exit,report_exit,scripts,assertions,cached_twins, not asserted JSON.
EXT keys share one whole-run judgment with the query and compile captures.

GRADE outer captures consume one grade-composition.json input (schema 1).
Its exact fields and the reverted identity/install manifest grammar are listed
directly above grade_composition_findings. All record/manifest/capture selectors there
are original absolute pre-command input paths, not new collection-header keys.
TESTED's identity is the role's ordinary identity; REVERTED is its separately
built patched composition. Failed patch/build/forgery compilation is setup.

k2/k3/k4 require native roots documented by authenticate_native_roots. In k3,
raw.api_create names the actual gh api commit-creation capture. request-json
reads the captured --input file or native field flags, NEVER its response.
dispatch api --path is a native JSON reader; arbitrary facts scripts and output
transformations are refused. k2's historical allowance is always derived from
the immutable AUDIT_SHA256 source; caller-provided expected.audit is refused.
k2's parent_readers record v60 k1/k2/k4/k5 and the separately staged v61 root k3, whose
--provenance-owner-sessions input must be the pinned R3_OWNERS_SHA256 bytes (reader parser). The
reader parser digests the exact invoked script path (reader_invocation_index under record cwd).
k3's reconciliation is two child-keyed receipts, reconciliation.BET-2469 and .BET-2483, each collected
through ordinary leaves: the native Dispatch comment response (json), its body/comment transport digests,
the original and port gh pr records, the completion command's record (parser notice-publication: argv,
cwd, exit, stdout, pre-command inputs), the image observation that command consumed (its retained output
sha256 and parsed state) and the independent k3 tester judgment (parser notice-judgment: its author is
the native /comment/author, never a body field). reconciliation_notice_findings owns the per-child rule.

Example after the REAL recorder runs knives audit rocq --json:
  evidence.audit.report = {"capture":"audit","parser":"json","pointer":""}
  evidence.audit.argv = {"capture":"audit","parser":"record","pointer":"/argv"}
  evidence.audit.native_exit = {"capture":"audit","parser":"record","pointer":"/exit"}
  raw.audit = "audit"
Retain the original sidecars and pre-command inputs; native exit 3 stays 3.
These projections alone are not a complete k2 bundle.

k2's provenance (validate_provenance) is the knives notch on legion/BET-2522: one fenced
rocq-release-provenance-notch JSON block in its note's -m text (parser knives-note-block:rocq-release-provenance-notch,
pointer /entries/<n>, optionally continued into the value). Only the exact native `knives notch legion/BET-2522
--repo rocq --json` read at exit 0, with matched equal to its entries, is read. The selected entry must be a note on
that subject holding exactly one such block with exactly the seven notch fields. subject, kind, anchor and evidence
come from the knives entry; a block naming one is refused, never merged. Every such leaf of one collection reads the
same entry, and the review is a separate leaf (dispatch://BET-2522/comment/9d9ef322-23c4-41d4-9d32-1075603bf1f2).

Consumer JUnit/collection/runtime maps are documented by authenticate_consumer.
Object-only observations, exact independent stage-value checks and 2073/454
frozen populations remain strict. Reviewed typed/prose/symbol bindings are an
external integration prerequisite; planning prose must not be emitted as data.

mutate makes a private copy, plants the deciding raw value with the inverse of
the SAME parser, and runs the SAME validator. source-validator/ retains a real
preflight; the root argv/stdout/stderr/status/record retain the actual planted
validator run. A preparation failure is explicitly not a validator refusal.
The C-only VM controls (VM_K1_CONTROLS, VM_K2_CONTROLS) plant the raw roots' own bytes, exits, inputs or
native comments in that copy (_plant_vm_control); the BET-2571 member controls (VM_MEMBER_CONTROLS,
vm-interp-extra-delta, VM_K3_CONTROLS) are semantic plants inverted into their capture leaves. On a positive
member report a content-review control also adds the judgment's own native comment read (one
rocq-release-vm-content-review block, posted by the session it names; _plant_vm_content_review); on an
already judged report, vm-content-review-missing removes that comment read and its native authority with the
judgment (_drop_vm_content_review). A vm-config-* control ends at exit 2 with a READ ERROR that names its code:
from the build-profile rule that refuses the measured lines first, or else from the k1 native-root gate. Plan v58's
OM-1 gate controls (VM_GATE_CONTROLS) plant the gate-only capture, raw.vm_source's gate inputs or report,
raw.vm_source_controls' inputs or a VM-selecting run's own gate record; vm-om1-gate-uncertified has no plant.

Native cyclic placements are read from the existing capture's cyclic-placements.json and
runs/<Spec.name>/placement.json, never aggregate stdout. The 621 native Specs supply 668 CY
judgments; all members bind their aggregate, the 89 singletons bind both, and C6-linear remains
the native derived judgment over its three retained runs. The reader authenticates oracle bytes
against the sealed test checkout and reuses its actual parameterized cases.py/judges.py predicates.
That checkout's rocqchk_cyclic files must therefore accompany this validator, not a relocated check.py alone.

original_assertions is collected, not supplied in evidence: two issue-keyed projections retain the
601 original predicates and all 1160 ordered target judgments, with actual per-capture run bindings.
The independent composition_applicability leaf selects exactly one native Dispatch comment's
rocq-release-applicability block (parser dispatch-block:rocq-release-applicability, pointer "").
The comment's native issue_key, author and current body timestamp bind attribution and chronology: the native
created_at, edited_at and deleted_at keys are required, deleted_at must be null, and a non-null edited_at
(timezone-aware, not earlier than created_at) is the judgment time instead of created_at;
composition_authority is derived by the collector and cannot be supplied as asserted evidence.
The judgment names H/C/tree/parents, source/tests/binaries, used build_profiles, the original mapping
and both roster descriptors, and whole_suite_receipt equal to full_suite_run.receipt. producer_sessions
is an independent request binding. The completed receipt's bytes must already be a captured input.
An optional implementer_receipt is historical S_impl, never an alternate S_acc. k2 additionally
requires raw.standing_k1: its native tester result must match expected.k1_result_id and
k1_check_sha256, H and current k1 words. Its one bundle locator must match expected.k1_bundle;
retain that exact bundle as an authenticated input to the standing-result capture. That bundle
selects the same receipt/inventory and C-source/test composition. No future result ID is required
in a tester's own k1 collection, and no later formal approval is a prerequisite of either check.

C-only BET-2571 VM proof (root record types v4, plan v53; the nine raw.vm_* keys of bet2522-release-v2):
  k1 raw is exactly {vm_source, vm_source_controls, vm_runtime, vm_runtime_config, vm_judge}. vm_source and
  vm_source_controls are execution captures of the sealed text-only audit_gc_roots_c.py and run_controls.py on
  `--root <C checkout>` (candidate-build, the declared focused-developer profile; no rocq/rocqchk/coqc and no
  build-identity.json input); vm_runtime runs the sealed r1job_c.sh (candidate, focused-developer or
  complete-suite-developer) and retains the C Job log tree, including the three headers its build generated;
  vm_runtime_config is the build_identity_record of that profile, whose runtime-command stdout is the measured
  ocamlopt -config; vm_judge runs the sealed r1judge_c.py (candidate, the runtime's profile) with --head C over
  exactly the runtime's log tree. capture_purposes assigns them before the profiled fallback; none may be listed in
  support_captures. VM_TOOL_SHA256 pins the Q-FS frozen tools by retained file name, pending BET-790's tool delta review;
  VM_C_SOURCE_SHA256 pins C's whole source closure (the 14 kernel/byterun files and the generator) and
  VM_DERIVED_HEADER_SHA256 the three headers that generator derives.
  k2 raw adds vm_audit_review (a release-read `dispatch read` of the independent pre-runtime audit review comment)
  and vm_applicability (a release-read Dispatch comment holding one rocq-release-vm-applicability block with
  exactly VM_APPLICABILITY_FIELDS) beside vm_member_report, vm_member_ancestry and the unchanged standing_k1.
  authenticate_vm_integration joins the roots into the derived facts.vm_integration (a recipe field of that
  name is refused); validate_vm_integration judges it in k1 and in k2 item 6. Every C run whose selection reaches
  the six VM paths (raw.vm_runtime and each full_suite_run: S_impl, S_acc, a rerun) holds among its native
  pre-command inputs the positive vm_source and vm_source_controls output hashes and exactly one input named
  vm-audit-review.pin of '<comment id> <raw-body sha256>' and LF, and starts after those captures finished.
  k2 checks the pins that the standing k1 bundle header records (input_paths entry and files hash) and S_acc's
  own pin and start against the review comment, and binds the k1 VM proof only through raw.standing_k1 and
  raw.vm_applicability. A non-positive member report's carriage.required_vm.content_review is one
  rocq-release-vm-content-review block of a native Dispatch comment read; authenticate_vm_content_review derives
  facts.vm_content_authority from that comment's native author (a recipe field of that name is refused), and
  the block's `session` must be that author and outside producer_sessions (plan v56; BET-790's approval).
  OM-1 gate (plan v58). VM_OM1_GATE embeds the sealed om1-gate.json's own SHA-256 and its fields that name no
  customer; it holds no gate_options and no direct_runs (BET-790's decision
  dispatch://BET-2522/comment/07eb541d-f082-4c50-85d4-58661b0c36de, plan v67). k1, k2, k3, k4, mutate and r1 take
  --om1-gate-pin <the kit's vm/om1-gate.json>: load_vm_om1_gate refuses a missing, unreadable or empty file and bytes
  whose SHA-256 is not VM_OM1_GATE['sha256'] (READ ERROR, exit 2) before it parses them, and only then takes those
  two fields (VM_OM1_LOADED); every rule that reads them refuses while no pin is loaded. One gate-only k1 capture,
  an ordinary candidate capture of the sealed r1job_c.sh in gate mode (no raw key, never a support capture), built
  exact C on PRIMARY_IMAGE and ran om1-gate.json's check_pins.py before raw.vm_source started, with no VM test output.
  raw.vm_source runs the auditor with `--om1-gate <om1-gate/ record>` and reads that record's files (and
  om1-gate.json) as pre-command inputs equal by name and hash to the gate capture's retained om1-gate/ outputs;
  collect_bundle counts the gate capture as consumed through them. raw.vm_source prints exactly the two
  OM1-LIFTED lines om1-gate.json names, and raw.vm_source_controls takes no gate record. raw.vm_runtime and each
  full_suite_run retain their own gate record (om1-gate/ outputs); raw.vm_judge reads the runtime's copy and
  om1-gate.json. vm_gate_problems mirrors the sealed auditor's rule 15 for one record in its Job mode: the gate
  capture uses --gate-run alone (J1); raw.vm_runtime uses its runtime mode (two --run records, --runs 2);
  full_suite_run uses the separate full_suite mode (run-direct, run-suite, one --run, --runs 1 and only the
  rocq-config direct label, Q-FS 70fc25b4). Every record meets the pin's bundle hash, counts and build pins. Its
  source-archive equals the SHA-256 of the exact native clone tar at source_archive_input: record.inputs,
  inputs_after and retained bytes agree through _native_input_bytes. source_export's no-.git archive is different
  and keeps its own identity. Every checkout has HEAD C and tree C_tree; every mode's run record is clean before
  build, at that HEAD, with BASH_ENV/OCAMLRUNPARAM/CAMLRUNPARAM unset and C_ROOT the checked source. Each direct
  record equals its shell record, with CWD in C and one absolute CWDP (the Job checks physical containment).
  image-digest.txt is the mode-selected record's copy: run-gate for gate/runtime, run-direct for full_suite.
  The full suite's exact make argv/recipe/cwd/recorder comes from full_suite_make. Its native collector at
  full_suite_collector_record runs bash sealed r1job_c.sh in-place after make, with unchanged sealed/native inputs,
  exactly one job mode: full_suite line and exit 0 before acceptance. Source approval still precedes execution.
  No gate record is accepted while VM_OM1_GATE names an uncertified table. The gate capture's image-digest.txt
  equals its capture image identity (plan v61, Q-J; vm-om1-gate-image).

Full-suite protocol (schema 1, no additional collection-header fields):
  authenticate_full_suite resolves full_suite_run through the ordinary read_record/load_bundle graph.
  The inventory's exact bytes must be an input of the selected make capture, frozen before execution.
  The complete receipt's exact bytes must be retained in that graph and consumed by the later judgment.
  JSON kinds are rocq-full-suite-receipt and rocq-full-suite-inventory; their closed fields live in
  _full_suite_documents. source_export retains generation-pinned C archive bytes/hash and the kit source.py
  source/extraction and tests manifests. Their raw commits, Git trees, selections and retained archive members
  are recomputed. Every selected T member and the complete C/H test tree must agree.
  During that same authenticated C-archive read, every member outside test-suite/ is scanned for the
  whole identifier regular_file_end_with. The seek-seam rule runs on the derived paths and cross-checks
  any recipe-supplied seek_seam.paths; omitting a production caller from that row cannot hide it.
  Retain the generated config, Rocq config, C test-suite/Makefile and resolved Make database by immutable hash.
  The database includes root MAIN_TARGETS, final suite variable assignments, subsystem dependencies and the
  resolved recipe for every primary log. Companion obligations come from those recipes, not category counts.
  Each completion is {target,run_id,primary,checker}; each non-null stage is
  {exit,output:{ref,bytes,sha256}}. TEST/CHECK command-stage evidence and fresh per-target logs are required.
  Successful companion logs may be empty. The archived C source selects each unit program's contract: Utest
  records/summaries, or a reviewed standalone parser program's exit-code-backed result log.
  Retain the three ordered command argv/status/raw-stream tuples, complete build/profile/dependency identities,
  effective MAKEFLAGS/selection, source-defined omissions and the native terminal Job manifest/UID/pinned image.
  The independent applicability block additionally has full_suite equal to the receipt's source_export, build,
  configuration, inventory, binary_sha256 and omissions fields. That separately authenticated block must name
  the finished whole_suite_receipt hash; it is never included in the receipt itself. k1 and k2 use the same owner.
  _plant_full_suite_control changes these native bytes in the existing private mutation-copy path only.
"""
import argparse
import ast
import base64
import collections
import copy
import contextlib
import csv
import gzip
import hashlib
import io
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime, timezone
from types import MappingProxyType, SimpleNamespace
import xml.etree.ElementTree as ET
import zlib

B = 'a21277fb70e55ae59fa6df524377bce8befcedb1'
BT = 'f8fd3e66140972109d3083500d2733966f8e3bb1'
O = '07e45e36f6e9966faa88bcc16fa5a1bd7bc34b72'
F = 'f89a66dc2071a95fcac37358103271d32f099b9d'
G = '4c6ca87e1a0d1c372d410747d8f139cdfbf3a98b'
# Plan v52 "BET-2571: separate required member and C-only VM evidence": the exact BET-2571 member tip. It is C's
# zero-based parent 38, after B's 37 ordered parents and the one port H (37). It is internal carriage.required_vm
# only: never a new port, port_report entry, optional-port field or 38th paired-original report. A moved
# legion/BET-2571 branch never substitutes a later tip.
VM_MEMBER = '67ed4aab8b94203c69a4644997344ee4bcd2c0f5'
VM_PARENT_INDEX = 38
# The member's six contribution paths (plan v52 "Source footprint and the whole-C map"): a separate
# member-contribution map beside H's frozen 114-path map, never in either original port hunk map or C2486.
VM_MEMBER_PATHS = ('kernel/byterun/rocq_interp.c','dev/ci/ldshiftexp-cases.sh',
                   'test-suite/misc/bug_checkldshiftexp_gc.sh','test-suite/primitive/float/ldshiftexp.v',
                   '.github/workflows/ci-github.yml','doc/changelog/01-kernel/XXXXX-checkldshiftexp-gc-Fixed.rst')
# C may change this VM path only by the carried member delta; no reviewed adaptation covers more (plan v52: the
# question returns to BET-790).
VM_INTERP_PATH = 'kernel/byterun/rocq_interp.c'
# Plan v56 "Adjacent fix: bash 5.3 TIMEFORMAT precision" (spec v17 R1, "Adjacent fix outside the port"): H's own
# third component of the whole-C path map, of exactly these two paths. It is not a port hunk, not one of
# HARNESS_PATHS and not a release parent: these are B's test files, in no other component. Bash 5.3 rounds the
# TIMEFORMAT microseconds to precision 3 with no carry into the seconds (5.9996 s prints 5.:00); at precision 6 it
# does not round. Each row binds b_blob and h_blob, the path's blob at B and at H (git hash-object), and
# delta_sha256, the SHA-256 of the exact one-line delta: the bytes that
# `git diff --no-ext-diff --no-renames --full-index --unified=0 B H -- <path>` prints (no color, a/ and b/ prefixes),
# whose index line also names both blobs and the mode. A row of facts.timeformat_evidence is C's observation: its
# h_blob is the path's blob in C's tree and its delta_sha256 the same digest of C's B..C diff of the path, so the
# row equals these values only when C carries exactly the one-line fix and nothing else in the file.
TIMEFORMAT_FIX_COMPONENT = 'adjacent fix: bash 5.3 TIMEFORMAT precision'
TIMEFORMAT_FIX = MappingProxyType({
    'test-suite/misc/rocqchk_cpu_limit.bash':MappingProxyType(dict(
        b_blob='a1214363524dd08dff2b49253949ef745a225791',h_blob='62bbc1aecbe7ea4c85319cf04b93baa3e8195507',
        delta_sha256='23188c3581001c58e07f7bd90e8e30dfd9dc1c06d0678bf5195a28beecb36df7')),
    'test-suite/misc/print-assumptions-memo-limits.sh':MappingProxyType(dict(
        b_blob='fc205c02f2a8c9acd8ab9978dbf4302d887e5101',h_blob='a2342b9ba27d07150aaf9d810befc30d5ec966f0',
        delta_sha256='05c0ff11682eebd41fba8df60d62c6a6ef250412df77714bafe5733b4ae3df22'))})
# Plan v53 "C source auditor and patched runtime": the Q-FS frozen C-only VM tools (om1-gate.json SHA-256
# f1060349432d56d3b54da85363995455c039c778c7849504735452cca2307123, which names table v11 as BET-790 certified it at
# dispatch://BET-2522/comment/29d48cfa-d830-4bf5-b81b-c0f04790f7d9), prepared and pending BET-790's tool delta review.
# Earlier pins were reviewed at dispatch://BET-790/artifact/bet2522-vm-c-applicability-review-v2-md; that review does
# not approve these tool deltas. Each hash below is computed from the frozen file itself, by retained file name.
# raw.vm_source runs the adapted auditor with its frozen C inventory, R4 map and rows;
# raw.vm_source_controls runs the control battery over its registry; raw.vm_runtime runs the C Job body;
# raw.vm_judge runs the C judge over the kit's 40 case identities, and its KIT-parser-fixtures case runs the kit's
# contract rows at C, the battery and the tools' unit tests. Only a test replaces these pins, on its own fresh module
# instance (like CATALOG_FIXTURES); imports and the CLI keep them.
VM_TOOL_SHA256 = MappingProxyType({
    'audit_gc_roots_c.py':'4a4f5e6c38d9fe04bc78693575d0d89ec5ddd7b17da7fe700f053e940c5fcb2f',
    'c-inventory.json':'85bc358ba83cf2f9c0f6d20528c58192ee039e25b916876a5df5a679e11797e2',
    'r4_map.tsv':'fc44d7f0d5321650d5e6ac5439827c5928a5da9e3fae3fd7d56fa0df659efbe8',
    'rows_c.txt':'0d06a4e80fec4fddc04abb224bf843337890f612f2c73b9482283544307164e1',
    'run_controls.py':'dd17da8fd20ae1374f8392cbf0abf0ece279c38babeddefa403ff592286d3bc2',
    'controls.json':'b54a9fc7805c7816103148fba61022d260ca0f5a6ed3b7370535b8346c380c36',
    'r1job_c.sh':'842373a84c3ce337489cef08832fedc25ccd8a5fa9a43604833f59a511ba6cc4',
    'r1judge_c.py':'2296a3fd88f83068ed471b9ab237a5b3c8c595b421a00171ac927704d47687a5',
    'case_ids.txt':'3b90bc844902ffc276a0a876fd16636126c672729d415e42f7d2da85e6e04fb7',
    'test_kit_c.py':'430fe865da9c97b6fc58f10709e05f3208756914e8dd7397ccd1fbb1cd327c7a',
    'test_vm_tools.py':'3fe28bad91bc505a98aff5dab4dbf8929de3b4ff08abcd49c4f0d68d09782b33'})
# The kit's own 120-site auditor (original/audit_gc_roots.py): its base/head proof stays under the member's scope.
VM_KIT_AUDITOR_SHA256 = '629ff8b1f5ee5e01b4a7040d89da69ebbbcfb4c3ee5b64c31df9e551772f741e'
# C's whole source closure (rule 9): exactly the 14 files of kernel/byterun/ (the audited target, six headers, four
# helper sources, rocq_interp.h, rocq_values.c and dune) and B's generator kernel/genOpcodeFiles.ml, whose 146
# opcodes (last CHECKPOSADD) print the three derived headers below. No other file under kernel/byterun/ is C.
VM_GENERATOR = 'kernel/genOpcodeFiles.ml'
VM_C_SOURCE_SHA256 = MappingProxyType({
    'kernel/byterun/rocq_interp.c':'c817bd82d1ef933b9021fa89260d7056ca8fe0bf190d77d1f6f4351ea39d8444',
    'kernel/byterun/rocq_uint63_native.h':'c415bb3d3cdfd517524a02890812091f88751d8eff7f9db5034708272a1a7065',
    'kernel/byterun/rocq_uint63_emul.h':'05edcfe63a86fa9fce99694bf6e0acc38f7e6f69d502cfd0a7fa62e37f42523b',
    'kernel/byterun/rocq_binnum.h':'aa5c7c9e77d19c11328e8d0ce484a2b29362fd800a726b54abb7114f4d37d1f0',
    'kernel/byterun/rocq_fix_code.h':'1c7412ba10e90c0bdf17c64e837c9ae388cb46f727318e3fb8af32e0d22291b7',
    'kernel/byterun/rocq_memory.h':'185492a6c4c4da278b37cc62aeb09d850254ccf614354e86c35a3243472deeb4',
    'kernel/byterun/rocq_values.h':'7c092406048fe743d0a6fbc60770c7a77041525a1a8a6272382113528b3521ad',
    'kernel/byterun/rocq_binnum.c':'d0fd3453d902fe7be373bddd7cdb2469b2e135b4380030af056ff54aa59b8c35',
    'kernel/byterun/rocq_fix_code.c':'fa6fa37fce9b7f87c41d5b8aba3981d5c45d6338590d7b82ec7f53a0ffb675ab',
    'kernel/byterun/rocq_memory.c':'28c420dbae353433fbe7bf59a5185695ad68e435740acc3fc04f3de252cdb60a',
    'kernel/byterun/rocq_float64.c':'7efc98e22d617d619d42649ab77423158f425e1cca3451e390495b136fc39243',
    'kernel/byterun/rocq_interp.h':'77d738cc8dc26eb94aed40bc4bf570dc58e5089ec0b30778ab3a645093c56553',
    'kernel/byterun/rocq_values.c':'559aa281d7af457b131d3dd07afeb7ca36309d57d3d8c3a5a6e684dac0b8e1e1',
    'kernel/byterun/dune':'1f13fcdaa5cd62abd7d464defed69d022d98a3bed85352c0e01eea4a0b8e3acf',
    VM_GENERATOR:'a2bf5e3a9530b12f5f748dcb6911dabbcbaabac3649bcd5b59a63651f1a952a8'})
# The headers kernel/byterun/dune generates (genOpcodeFiles.exe enum, jump, arity): the texts the pinned generator's
# printing code prints. They are no source file; the C Job keeps the built ones (built-<name>) for the judge.
VM_DERIVED_HEADER_SHA256 = MappingProxyType({
    'rocq_instruct.h':'10debae353ff23c1ddf77bea1ab5510cd7a4a47d9e8f15f5d69e6a4e595eaae7',
    'rocq_jumptbl.h':'aa260edc6eb324e8c7b623170ed3cb67c57b5ca01d9b785d4831886a1b902277',
    'rocq_arity.h':'7b2068ff304e47b0f695042efe619aa8dc2778774e9a7edb2db11a90df42d85c'})
VM_OPCODES = (146,'CHECKPOSADD')
# Measured counts that c-inventory.json freezes: C's 131 audited sites in 73 blocks, by class, and its 247 root
# writes, each compared by line, block, slot and class. r4_map.tsv freezes 13 R4 paths; controls.json lists 287 source
# controls. The kit's 40 case identities (case_ids.txt, Part-E manifest) start with 12 arithmetic wrong-expected-value controls.
VM_SITE_COUNT = 131
VM_BLOCK_COUNT = 73
VM_SITE_CLASSES = MappingProxyType({'alloc':59,'uint63':49,'stack-check':9,'callback':6,'gc-save':3,'pending':3,
                                    'exception':2})
VM_ROOT_WRITES = 247
VM_R4_PATHS = 13
VM_SOURCE_CONTROL_COUNT = 287
# The auditor's one full-match line (rule 14), printed only when every compared fact equals the default inventory.
VM_INVENTORY_EQUAL = ('inventory: equal (%d sites, %d blocks, %d classes, %d root writes by line, block, slot and class, '
                      '%d files of the source closure, the generator and %d derived headers; c-inventory.json)' %
                      (VM_SITE_COUNT,VM_BLOCK_COUNT,len(VM_SITE_CLASSES),VM_ROOT_WRITES,len(VM_C_SOURCE_SHA256)-1,
                       len(VM_DERIVED_HEADER_SHA256)))
# The kit's count rule: one canonical `cases required:` declaration, and none in another spelling on stdout or stderr.
VM_COUNT_DECLARATION = re.compile(r'(?i)(?:cases\s+required|required\s+cases)\s*:')
VM_CASE_IDS = ('ARITH-one','ARITH-neg-1-5','ARITH-max-norm','ARITH-min-norm','ARITH-max-subn','ARITH-min-subn',
    'ARITH-neg-min-subn','ARITH-pzero','ARITH-nzero','ARITH-pinf','ARITH-ninf','ARITH-nan',
    'STUCK-float','STUCK-shift','STUCK-both',
    'GC-vmcast-even-0','GC-vmcast-even-2100','GC-vmcast-even-2102','GC-vmcast-even-max63',
    'GC-vmcompute-even-0','GC-vmcompute-even-2100','GC-vmcompute-even-2102','GC-vmcompute-even-max63',
    'GC-rocqchk-even-0','GC-rocqchk-even-2100','GC-rocqchk-even-2102','GC-rocqchk-even-max63',
    'GC-ctrl-vmcast-odd-2101','GC-ctrl-vmcast-odd-1','GC-ctrl-vmcompute-odd-2101','GC-ctrl-vmcompute-odd-1',
    'GC-ctrl-rocqchk-odd-2101','GC-ctrl-rocqchk-odd-1',
    'GC-v01-even-2102','INV-rocq-interp-sites','INV-boundary-classes','ENV-nnp-config','KIT-parser-fixtures',
    'SUITE-float-existing','SUITE-ldshiftexp-and-misc')
VM_ARITH_CONTROLS = VM_CASE_IDS[:12]
# The measured `ocamlopt -config` lines of raw.vm_runtime's profile; the last two are semantic, not identity fields.
VM_CONFIG_LINES = (('version','4.14.2'),('word_size','64'),('flambda','true'),('naked_pointers','false'))
# The one review-pin pre-command input of a VM-selecting C run: '<comment id> <raw-body sha256>\n'.
VM_REVIEW_PIN = 'vm-audit-review.pin'
VM_REVIEW_PIN_GRAMMAR = re.compile(rb'[A-Za-z0-9][A-Za-z0-9-]* [0-9a-f]{64}\n')
# Root record types v4: the five k1 roots and their one existing purpose each; the two further k2 roots are release-read.
VM_K1_ROOTS = {'vm_source':'candidate-build','vm_source_controls':'candidate-build','vm_runtime':'candidate',
               'vm_runtime_config':'candidate-build','vm_judge':'candidate'}
VM_K2_ROOTS = ('vm_audit_review','vm_applicability')
# The C Job's log tree that the sealed judge reads (r1job_c.sh outputs, r1judge_c.py inputs), including the three
# headers C's build generated, which the judge compares with the derived hashes.
VM_RUNTIME_LOGS = ('done.txt','ocamlopt-config.txt','ldshiftexp-cases.sh','ldshiftexp-cases.sha256',
    'test-suite-logs.tar.gz','cases.out','cases.rc','existing.out','existing.rc','v01.rc','v01.vo_size',
    'v01.stderr')+tuple('ctrl_%s.%s' % (cid,ext) for cid in VM_ARITH_CONTROLS for ext in ('rc','log'))+tuple(
    'built-'+name for name in VM_DERIVED_HEADER_SHA256)
# The sealed files each VM tool run reads from its own directory.
VM_SOURCE_TOOLS = ('audit_gc_roots_c.py','c-inventory.json','r4_map.tsv','rows_c.txt')
VM_CONTROLS_TOOLS = ('run_controls.py','controls.json')+VM_SOURCE_TOOLS
VM_JUDGE_TOOLS = ('r1judge_c.py','case_ids.txt','test_kit_c.py','test_vm_tools.py')+VM_CONTROLS_TOOLS
# The independent applicability record: one machine block of an attributed Dispatch comment, with closed fields.
VM_APPLICABILITY_BLOCK = 'rocq-release-vm-applicability'
VM_APPLICABILITY_FIELDS = frozenset(('schema_version','H','C','k1_result_id','k1_check_sha256','captures',
    'inventory_sha256','auditor_sha256','runner_sha256','judge_sha256','contribution_map','verdict'))
# The independent C content judgment of a non-positive BET-2571 member report (carriage.required_vm.content_review,
# VM_REVIEW_FIELDS): one machine block of a native Dispatch comment read. A positive report needs none, so the mutate
# inverse of a content-review control on a positive report adds one such comment (_plant_vm_content_review).
VM_CONTENT_REVIEW_BLOCK = 'rocq-release-vm-content-review'
# Plan v58 "OM-1 gate record and the gate-only capture" (dispatch://BET-2522/comment/34a00a25-7fd2-44e8-a3be-a203497ab91f,
# registered at dispatch://BET-2522/comment/cc44a2b5-874e-42ee-aa38-4ccb1ec7fe25; plan v64): the VM tools' one gate pin
# om1-gate.json. sha256 is the file's own SHA-256: the pin raw.vm_source's sealed auditor, raw.vm_judge and the
# full-suite collector must read, and the one expected hash with which load_vm_om1_gate loads the file. Every other
# value embedded here is the file's, without its prose (purpose, the notes and gate_options_interface) and without
# gate_options and direct_runs: under BET-790's decision dispatch://BET-2522/comment/07eb541d-f082-4c50-85d4-58661b0c36de
# this module holds no copy of those two fields and takes them only from the authenticated file at run time
# (VM_OM1_LOADED). run_records names each mode's run record directories, make_runs each mode's count of
# make-invocation records, and run_record_unset the variables each record must report once as unset. The file names
# table v11 as certified, with its certified bundle, artifact, independent check and acceptance (BET-790's decision
# dispatch://BET-2522/comment/29d48cfa-d830-4bf5-b81b-c0f04790f7d9); integration packet v2's pin 599479e5 named it
# uncertified. Certification is not approval to run. A gate record is still judged against every pinned field, and an
# uncertified pin refuses every gate record (vm-om1-gate-uncertified, vm-runtime-gate-mismatch). This constant and
# VM_TOOL_SHA256 are re-pinned together. Only a test replaces it, on its own fresh module instance.
VM_OM1_GATE = MappingProxyType({
    'sha256':'f1060349432d56d3b54da85363995455c039c778c7849504735452cca2307123',
    'schema':'bet2522-p3-om1-gate/1',
    'table_version':'v11',
    'certified':True,
    'artifact':'dispatch://BET-2522/artifact/om1-hand-audit-table-v11-tgz@v1',
    'independent_check':'dispatch://BET-2522/artifact/qfs-v2-conformance-review-v1-tgz@v1 (SHA-256 '
                        'c094e6788ceb93c999023449c636d972f3dd8b1a67f2df5c08aada5dd7cc8df9; record '
                        'dispatch://BET-2522/comment/5087162c-6960-4cf9-beba-b531fe4f671a)',
    'acceptance':'dispatch://BET-2522/comment/29d48cfa-d830-4bf5-b81b-c0f04790f7d9',
    'bundle':MappingProxyType({'bytes':22583429,
                               'sha256':'c995abed7744b99ae539fd85e96c728bc916caf06910ae1dfe50658fe153c7ee'}),
    'uncertified_bundle':None,
    'staged_name':'om1-table.tgz',
    'bundle_dir':'bet2522-om1',
    'members':MappingProxyType({
        'om1-table.md':'ed05367cfe1f2f915b7caf700a74f4049a7cccc9bdc0f7fc1f979a2dfb7df5c2',
        'pins.json':'7ef1b3fbf4b917ef43f2c887a90d96f93be385d8c8b4316383760d7db03fb5c7',
        'check_pins.py':'f1b2f1df1423b9731ec2fbe6e4a09724c4c715f9490e0883665989749a86a5be',
        'run_controls.py':'9350e6778745b4eb5e794cb867984b21279b8f738cc325f601e66dc56d608608',
        'plugin-set.json':'863e040c14c5123665c5dd173c5f94da0cd4cde29ce4737618be23e007174627',
        'make_plugin_set.py':'c00c6dd77e11154c8d67e7241a29d33a440099dc60887dd7f8c72805dccee250',
        'records/clean-checkout.sh':'f21a217782aa91fad2dc1a3dd9a9ed04dfd46686694fa59419670b4ec0a2881d',
        'records/run-env.sh':'9d72b54753b34148f212d1e759311d9179a45ebbc7d5deeb34e42969b70734b0',
        'records/census.sh':'3940f3982cba17c5a3fbb5ec30b23fade23108f09b937dd531e6fda3dd07a470'}),
    'pin_count':1240,
    'check_count':17,
    'full_suite_collector_record':'om1-gate/collector',
    'source_archive_input':'/w/out/vm-source-clone.tar.gz',
    'run_records':MappingProxyType({'gate':('run-gate',),'runtime':('run-direct','run-cases','run-existing'),
                                    'full_suite':('run-direct','run-suite')}),
    'make_runs':MappingProxyType({'count_option':'--runs','gate':0,'runtime':2,'full_suite':1}),
    'run_record_files':('git-status.txt','git-head.txt','run-env.txt','tracked.z','image-digest.txt'),
    'run_record_unset':MappingProxyType({'BASH_ENV':'F-1','OCAMLRUNPARAM':'Q-OR','CAMLRUNPARAM':'Q-OR'}),
    'full_suite_make':MappingProxyType({
        'cwd':'{src}','goal':'om1-run-record','record':'run-suite','recorder':'records/run-env.sh',
        'recipe':'om1-run-record: ; @OM1_COQPREFIX=$(COQPREFIX) OM1_BIN=$(BIN) OM1_ROCQLIB=$(ROCQLIB) bash "{recorder}" "{src}" "{gate}/run-suite" > "{gate}/run-suite/run-env.out" 2>&1',
        'argv':('make','--eval','om1-run-record: ; @OM1_COQPREFIX=$(COQPREFIX) OM1_BIN=$(BIN) OM1_ROCQLIB=$(ROCQLIB) bash "{recorder}" "{src}" "{gate}/run-suite" > "{gate}/run-suite/run-env.out" 2>&1',
                'om1-run-record','-j','{jobs}','-C','test-suite','all','TIMED=','PRINT_LOGS=1','DISABLED_SUBSYSTEMS=')}),
    'gate_record_files':('toolchain.txt','gcc-v.txt','compiler-bins.txt','rocqworker-link-stderr.txt',
                         'rocqnative-link-stderr.txt','loadables.txt','outside.txt'),
    'build_pins':MappingProxyType({
        'config/dune.c_flags':'73b5f8a2bd00141385093c22670a1074ab46f7a3976aab767fb897f796a770d4',
        'kernel/byterun/rocq_arity.h':'7b2068ff304e47b0f695042efe619aa8dc2778774e9a7edb2db11a90df42d85c',
        'kernel/byterun/rocq_instruct.h':'10debae353ff23c1ddf77bea1ab5510cd7a4a47d9e8f15f5d69e6a4e595eaae7',
        'kernel/byterun/rocq_jumptbl.h':'aa260edc6eb324e8c7b623170ed3cb67c57b5ca01d9b785d4831886a1b902277'}),
    'lifted_forms':((1028,'BINNUMCALL','accu','accu=res->part[0].imm'),(1037,'BINNUMCALL','accu','accu=part->imm')),
    'row':'RO.30'})
# The pin's file name in the sealed tools' directory, and the top-level files every check_pins.py gate run retains
# under its om1-gate/ directory besides om1-gate.json's gate_record_files and its run record directories: the
# auditor's OM1_GATE_RECORD, with image-digest.txt (plan v61, Q-J), the digest of the image its Job ran in.
VM_OM1_GATE_PIN = 'om1-gate.json'
VM_OM1_RECORD = ('argv.txt','stdout.txt','stderr.txt','exit.txt','bundle.sha256','build-identity.txt','image-digest.txt')
# The two pin fields read only from the authenticated file (BET-790's decision 07eb541d), as load_vm_om1_gate returns
# them: gate_options holds one argv form per Job mode, where a string is an option of every mode and a {mode, options}
# element stands for its options in that mode only (J1: the gate-only Job passes --gate-run alone; a runtime gate
# passes --shell-run with --run and --runs, Q-GN), with the placeholders {src}, {gate}, {om1} and {make_runs};
# direct_runs is the Job shell record of the direct `rocq c` runs (Q-GO, Q-CW), with its optional physical CWD line
# (Q-CP). VM_OM1_LOADED is None in every import: main sets it from --om1-gate-pin before it reads any bundle, and only a
# test sets it otherwise, on its own fresh module instance. vm_om1_loaded refuses every reader while it is None.
VM_OM1_LOADED_FIELDS = ('gate_options','direct_runs')
VM_OM1_LOADED = None
# Rule 15's image-digest.txt (one line sha256:<64 hex>) and Git object names (checkout-head, checkout-tree).
VM_IMAGE_DIGEST = re.compile(r'sha256:[0-9a-f]{64}\n')
VM_SHA40 = re.compile(r'[0-9a-f]{40}')
# The C Job body's outputs that only a VM test selection writes (r1job_c.sh after its gate step): a gate-only capture
# holds none of them.
VM_TEST_OUTPUTS = tuple(name for name in VM_RUNTIME_LOGS if name not in ('done.txt','ocamlopt-config.txt') and
                        not name.startswith('built-'))+('cases.err','existing.err','v01.stdout')
# The VM controls (plan v53 input/outcome census), each planted by mutate through its real boundary. Raw controls
# change the raw roots or their captured bytes (_plant_vm_control); member controls are semantic plant_fault plants.
VM_ROOT_CONTROLS = ('vm-root-missing','vm-root-empty','vm-root-unreadable','vm-root-wrong-hash',
                    'vm-root-tool-failure','vm-root-undeclared-purpose')
# Plan v58's OM-1 gate controls, each planted by mutate through the gate capture, raw.vm_source, raw.vm_source_controls
# or a VM-selecting run (raw.vm_runtime, or the full_suite_run where no raw.vm_runtime exists). vm-om1-gate-uncertified
# has no plant: certification is a property of VM_OM1_GATE, which no planted byte changes.
VM_GATE_CONTROLS = ('vm-om1-gate-missing','vm-om1-gate-duplicate','vm-om1-gate-input-hash','vm-om1-gate-exit',
                    'vm-om1-gate-counts','vm-om1-gate-binding','vm-om1-gate-bundle','vm-om1-gate-late',
                    'vm-om1-gate-selects-test','vm-om1-gate-support','vm-om1-gate-controls','vm-om1-lift-unbound',
                    'vm-om1-lift-count','vm-om1-lift-form','vm-runtime-gate-missing','vm-runtime-gate-mismatch',
                    'vm-om1-gate-image')
VM_K1_CONTROLS = VM_ROOT_CONTROLS+(
    'vm-support-capture','vm-inventory-absent','vm-inventory-empty','vm-inventory-missing-site',
    'vm-inventory-extra-site','vm-inventory-moved-site','vm-source-stale-header','vm-source-stale-macro',
    'vm-source-unclassified','vm-source-violation','vm-source-controls','vm-runtime-binding','vm-profile',
    'vm-config-missing','vm-config-duplicate','vm-config-aliased','vm-config-version','vm-config-word-size',
    'vm-config-flambda','vm-config-nnp','vm-cases-39','vm-cases-41','vm-cases-omitted','vm-cases-duplicate',
    'vm-cases-unexpected','vm-cases-skip','vm-cases-partial','vm-cases-silent','vm-cases-exit-only',
    'vm-cases-failed','vm-cases-controls','vm-old-source','vm-old-inventory','vm-summary-only',
    'vm-runtime-before-audit','full-suite-before-vm-audit')+VM_GATE_CONTROLS
VM_K2_CONTROLS = ('vm-audit-review-edited','vm-audit-review-deleted','vm-audit-review-edit-fields-missing',
                  'vm-audit-review-body','vm-audit-review-producer','vm-applicability-stale-k1',
                  'vm-applicability-producer','full-suite-before-vm-audit','vm-runtime-gate-missing',
                  'vm-runtime-gate-mismatch')
VM_MEMBER_CONTROLS = ('vm-parent-missing','vm-parent-extra','vm-tip','vm-order','vm-ancestry','vm-carriage-status',
                      'vm-content-review-missing','vm-content-review-stale','vm-content-review-producer',
                      'vm-not-carried','vm-edited-old-r3','vm-as-new-port')
VM_K3_CONTROLS = ('vm-published-ancestry','vm-image-ancestry')
DROPPED_SOURCE_PATHS = ('checker/loadRefusal.ml','checker/loadRefusal.mli')

# Plan v40 consumer authority. These pins are independent of Rocq's B/H/C identities.
CONSUMER_BEFORE_BASE = '7d3ebc4d11e4f551fee378bb125e94700820f347'
CONSUMER_AFTER_HEAD = '274af5bd3188081ce2ec94e523947500c876f033'
CONSUMER_PACKET_BYTES = 2639096
CONSUMER_PACKET_SHA256 = 'dc727ff8bf97aad5160accfe57f307c4738f4cd39f721b8652b822434ed2b2ca'
CONSUMER_ARCHIVE_MEMBER_CAP = 64 * 1024 * 1024
CONSUMER_ARCHIVE_TOTAL_CAP = 256 * 1024 * 1024
CONSUMER_OVERLAY_SHA256 = '3c675603a6dba2c35a81fea42e21f60a09cd6382d2d355bd8bd2ef65e3049439'
CONSUMER_PLAN_SHA256 = 'c17fbb638aebe0816e46bab66818203cba32cc3f2afa58a428733287495b2c0d'
CONSUMER_PACKET_DESCRIPTORS = ('seal.json','before-params.json','after-params.json')


def _consumer_profile_pins(value):
    """Keep profile descriptors immutable, including nested seal objects and lists."""
    if type(value) is dict:
        return MappingProxyType({key:_consumer_profile_pins(pin) for key,pin in value.items()})
    if type(value) is list:
        return tuple(_consumer_profile_pins(pin) for pin in value)
    return value


CONSUMER_SEAL9 = _consumer_profile_pins({
 'consumer_head':'466464fc22c1a447ca4c2362054abc0bf194c322',
 'consumer_tree':'bcf6727a7a112ae09d2db038b32a4558866586a4',
 'before_base':'869aa3eda1590419ae48be6fd3fee98eb252e3a2',
 'before_tree':'f1923eb0a5df771687f3c4b896b7171a1aa64e6d',
 'plan_version':23, 'plan_sha256':CONSUMER_PLAN_SHA256,
 'assertion_fix_authority':'dispatch://BET-2533/comment/8adddae7-8f36-4cd9-b27b-9d9d2cc90e4b',
 'drift_authority':'dispatch://BET-2533/comment/fad0d67d-bac7-4a73-9fb7-b689727907d6',
 'binary_reuse_authority':'dispatch://BET-2533/comment/485cb67d-cd70-44aa-85d9-36c06c5d9e9e',
 'corrected_reuse_authority':'dispatch://BET-2533/comment/9e5f94e1-e153-45ad-8883-f393abdfab9e',
 'harness_sha256':'db7d13c2d6b5a6d6939fac7a6d27e543c766f534b95963e900b88b30b51bb5de',
 'harness_file_count':88,
 'harness_file_map_sha256':'9c7d786a875e4237671b8801f86ac87cddd8a43b3206f23e7c8124e280d3d1d4',
 'changed_harness_files_from_seal8':['bet-grader/tests/test_be_binding_beside_gate.py'],
 'overlay':{
  'tar':{
   'url':'gs://theorem-build-io/in/BET-2533/overlay-final-seal9-9c7d786a-7f8a2ff5/overlay.tar.gz',
   'generation':'1796791784337279',
   'sha256':'bc4c9f559e812124bbfba544d2c3d5a89c15be66ba03e5f5252f7915b465dae1'},
  'manifest':{
   'url':'gs://theorem-build-io/in/BET-2533/overlay-final-seal9-9c7d786a-7f8a2ff5/overlay-manifest.json',
   'generation':'1796791784472723',
   'sha256':'7f8a2ff5debb6d7eaea45dd761e7996e2081a79150087aea2220ecf183cc5ff6'}},
 'binary_source_binding':{
  'approval':'dispatch://BET-2533/comment/485cb67d-cd70-44aa-85d9-36c06c5d9e9e',
  'build_source':{
   'commit':'a8ada1f9ab20592092ff9fe2b8df3566a89c02fe',
   'tree':'f766b5ec5d2777a1ae72f517556b971e67f921ab'},
  'execution_source':{
   'commit':'466464fc22c1a447ca4c2362054abc0bf194c322',
   'tree':'bcf6727a7a112ae09d2db038b32a4558866586a4'},
  'delta':{
   'bet-grader/tests/test_be_binding_beside_gate.py':{
    'build_blob':'efe31d4f519a604349e94b85f8f4bea76108f953',
    'execution_blob':'1d7e529a14f97bf803ed4491f9c90202f2b11fb8'},
   'formal/README.md':{
    'build_blob':'4cd298c26faf6201c8d5fd319834462ef38e9c52',
    'execution_blob':'c95e8debab1b64bedc4d92bd4d65d294c6d92ab3'}},
  'tracked_worktree_clean':True,
  'source_root':'/legion/workspaces/theorem-labs/grading-tools/bet-2533',
  'equivalence_basis':'Exact reviewed commit/tree objects and complete two-file Git blob delta; '
                      '--source-root HEAD is the execution commit and its tracked working tree is clean.'},
 'source_population':{'frozen':2073,'supplement':683,'existing_controls':454,'separate_policy_selections':[8,7]},
 'rendered_jobs':17, 'runtime_evidence_claimed':False,
 'old_seal8_baseline_status_evidence':'Rejected and preserved unchanged at '
  'dispatch://BET-2533/artifact/paired-evidence-seal8-274af5bd-tgz',
 'new_status_rule':'The same frozen AFTER assertion remains; missing literal keys project to the exact ABSENT marker, '
                   'not null. No observation or expectation changed.'})

CONSUMER_SEAL10 = _consumer_profile_pins({
 'consumer_head':'e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786',
 'consumer_tree':'e8357fe533a3a10bb41bcc8685279f7a9519054c',
 'before_base':'869aa3eda1590419ae48be6fd3fee98eb252e3a2',
 'before_tree':'f1923eb0a5df771687f3c4b896b7171a1aa64e6d',
 'plan_version':23, 'plan_sha256':CONSUMER_PLAN_SHA256,
 'correction_authority':'dispatch://BET-2533/comment/0280af13-acbb-4cb0-ad95-98b8a92e00b6',
 'harness_sha256':'7b1b6a9832971f8fad1b87e2e869dd791d7e988d2adae62a63d12663df053391',
 'harness_file_count':88,
 'harness_file_map_sha256':'8ea5829c2242f07296d38b3e568224dc4f463344fc6c18740f1b43da37b6c131',
 'changed_harness_files_from_seal9':['bet-grader/tests/test_lean_vendor_carried_reuse.py',
                                     'formal/tests/test_scanner_refusal_readers.py',
                                     'grading-tools/tests/scanner_refusal_cases.py'],
 'overlay':{
  'tar':{
   'url':'gs://theorem-build-io/in/BET-2533/overlay-final-seal10-8ea5829c-00f8674a/overlay.tar.gz',
   'generation':'1796799303581469',
   'sha256':'4ae8b0462765b25cb44a47ef9c362666843b361f031cfe8921cb586237b57600'},
  'manifest':{
   'url':'gs://theorem-build-io/in/BET-2533/overlay-final-seal10-8ea5829c-00f8674a/overlay-manifest.json',
   'generation':'1796799303703950',
   'sha256':'00f8674a01742fdd6e1832ab260f7c7736163c80322b5a9db5484f4b00e107d4'}},
 'binary_source_binding':{
  'build_source':{
   'commit':'e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786',
   'tree':'e8357fe533a3a10bb41bcc8685279f7a9519054c'},
  'execution_source':{
   'commit':'e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786',
   'tree':'e8357fe533a3a10bb41bcc8685279f7a9519054c'},
  'equivalence_basis':'Identical execution-source and build-source commit/tree.'},
 'binary_provenance':{
  'oracle_main':{
   'commit':'e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786',
   'tree':'e8357fe533a3a10bb41bcc8685279f7a9519054c',
   'build_record':{
    'url':'gs://theorem-build-io/out/BET-2533/current-e6c4ecee-oracle-4cjsaiv2/'
          'bet2533-cand-oracle-gj6st-9hfjt/build-identity.json',
    'generation':'1796799940599299',
    'sha256':'325671ca7bb11a9c39d128ccd42279a1a80471f66edf2622dcf79db1a65cf025'}},
  'bet_grade':{
   'commit':'e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786',
   'tree':'e8357fe533a3a10bb41bcc8685279f7a9519054c',
   'build_record':{
    'url':'gs://theorem-build-io/out/BET-2533/current-e6c4ecee-lean-4cjsaiv2/'
          'bet2533-cand-lean-8g8ct-dhgd8/build-identity.json',
    'generation':'1796799922388069',
    'sha256':'4c446d85c07a3ddbb1a63ac54a8a93277b69daff74916ea6fcfb530bb33a024b'}},
  'rocq_check':{
   'commit':'e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786',
   'tree':'e8357fe533a3a10bb41bcc8685279f7a9519054c',
   'build_record':{
    'url':'gs://theorem-build-io/out/BET-2533/current-e6c4ecee-lean-4cjsaiv2/'
          'bet2533-cand-lean-8g8ct-dhgd8/build-identity.json',
    'generation':'1796799922388069',
    'sha256':'4c446d85c07a3ddbb1a63ac54a8a93277b69daff74916ea6fcfb530bb33a024b'}}},
 'corpus_binaries':{
  'bet-grade':{'sha256':'3b382fb0a1024a6092b466dac38c346e18c15ac5a59092fd9378d83f5729ab7e','size':139300992},
  'forbidden-stream':{'sha256':'8170087e108d4ce436e9beeab687486b60779d1baa5d935ad011ed5334004e0a','size':6382632},
  'rocq-check':{'sha256':'bef3ce61134b0145c06a13ab38f6342540a0f17e2a280760df47193b74aca7b6','size':128516824}},
 'source_population':{'frozen':2073,'supplement':683,'existing_controls':454,'separate_policy_selections':[8,7]},
 'rendered_jobs':17, 'runtime_evidence_claimed':False, 'fresh_kind_B_recording_required':True,
 'earlier_receipts':'All seal9, m02, corpus and review receipts retain their original identities. '
                    'No carry to this correction head is granted by this seal.'})

CONSUMER_SEAL11 = _consumer_profile_pins({
 'consumer_head':'beb6785f5c34da19b7d237129afac50c37b91d24',
 'consumer_tree':'54d6395a16b77e0a91e09cbb87532ad4428984a1',
 'before_base':'869aa3eda1590419ae48be6fd3fee98eb252e3a2',
 'before_tree':'f1923eb0a5df771687f3c4b896b7171a1aa64e6d',
 'plan_version':23, 'plan_sha256':CONSUMER_PLAN_SHA256,
 'approval':'dispatch://BET-2533/comment/2e58db94-bb38-4cc0-b2a4-19eda9653759',
 'plan_departure':'dispatch://BET-2533/comment/a4250cc6-1d6a-4e3a-9831-8a3a4c395a3d',
 'harness_sha256':'4a8659174230742172e6212e83c22b0f270677e37c173ee5f746374ec9d35d74',
 'harness_file_count':90,
 'harness_file_map_sha256':'9d976911a3b81b5a813f867568fbee6b346407d4ab69292a255165d7c8ad159a',
 'changed_harness_files_from_seal10':['bet-grader/lean/scripts/coqchk_output_differential.py (added)',
                                      'bet-grader/scripts/required_tests/bet2533_scanner_paths_real_beta.tsv (line 7)',
                                      'bet-grader/tests/test_lean_coqchk_output_differential.py (added)',
                                      'grading-tools/tests/scanner_refusal_cases.py (_HARNESS_FILES tuple)'],
 'overlay':{
  'tar':{
   'url':'gs://theorem-build-io/in/BET-2533/overlay-final-seal11-9d976911-ba954f36/overlay.tar.gz',
   'generation':'1796815091008884',
   'sha256':'cdcf68c023d600ca1de0c0d92ed50300c0d931fbe4e029316aad4ed26ed5828e'},
  'manifest':{
   'url':'gs://theorem-build-io/in/BET-2533/overlay-final-seal11-9d976911-ba954f36/overlay-manifest.json',
   'generation':'1796815091139296',
   'sha256':'ba954f3694d9b41aece944feb6241576eb59076ca39e8c1725ad9a1c97f3f240'}},
 'binary_source_binding':{
  'before':{
   'commit':'869aa3eda1590419ae48be6fd3fee98eb252e3a2',
   'tree':'f1923eb0a5df771687f3c4b896b7171a1aa64e6d'},
  'after':{
   'commit':'beb6785f5c34da19b7d237129afac50c37b91d24',
   'tree':'54d6395a16b77e0a91e09cbb87532ad4428984a1'},
  'equivalence_basis':'Each stage uses binaries built from its own execution commit and tree.'},
 'binary_provenance':{
  'before':{
   'oracle_main':{
    'commit':'869aa3eda1590419ae48be6fd3fee98eb252e3a2',
    'tree':'f1923eb0a5df771687f3c4b896b7171a1aa64e6d',
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-869aa3ed-oracle-4qgqt58-/'
           'bet2533-cand-oracle-7rj2m-6ltjf/build-identity.json',
     'generation':'1796790977587954',
     'sha256':'ffa1b87ddb6e197a3f1a1f4ce3d468d9e17ab7ef33bea6e71cd4b16500151844'}},
   'bet_grade':{
    'commit':'869aa3eda1590419ae48be6fd3fee98eb252e3a2',
    'tree':'f1923eb0a5df771687f3c4b896b7171a1aa64e6d',
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-869aa3ed-lean-4qgqt58-/'
           'bet2533-cand-lean-42c8d-htwg7/build-identity.json',
     'generation':'1796790602726197',
     'sha256':'51a7954c1371cbdf3d506b5c640ba9781da2af7b1db6023fd4e77287512a0b35'}},
   'rocq_check':{
    'commit':'869aa3eda1590419ae48be6fd3fee98eb252e3a2',
    'tree':'f1923eb0a5df771687f3c4b896b7171a1aa64e6d',
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-869aa3ed-lean-4qgqt58-/'
           'bet2533-cand-lean-42c8d-htwg7/build-identity.json',
     'generation':'1796790602726197',
     'sha256':'51a7954c1371cbdf3d506b5c640ba9781da2af7b1db6023fd4e77287512a0b35'}}},
  'after':{
   'oracle_main':{
    'commit':'beb6785f5c34da19b7d237129afac50c37b91d24',
    'tree':'54d6395a16b77e0a91e09cbb87532ad4428984a1',
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-beb6785f-oracle-ejksp-ht/'
           'bet2533-cand-oracle-6qnp4-827sc/build-identity.json',
     'generation':'1796815723393944',
     'sha256':'e97c7335a139213d51f26ea616a5413b965c701a95c0ffedbd088d09b69cd5bc'}},
   'bet_grade':{
    'commit':'beb6785f5c34da19b7d237129afac50c37b91d24',
    'tree':'54d6395a16b77e0a91e09cbb87532ad4428984a1',
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-beb6785f-lean-ejksp-ht/'
           'bet2533-cand-lean-9b6bn-jt6wk/build-identity.json',
     'generation':'1796815406104517',
     'sha256':'c04e87ebe0e33579541382337cd6ae0d358c7c6a87f2854fc994f3d13d2a1f7f'}},
   'rocq_check':{
    'commit':'beb6785f5c34da19b7d237129afac50c37b91d24',
    'tree':'54d6395a16b77e0a91e09cbb87532ad4428984a1',
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-beb6785f-lean-ejksp-ht/'
           'bet2533-cand-lean-9b6bn-jt6wk/build-identity.json',
     'generation':'1796815406104517',
     'sha256':'c04e87ebe0e33579541382337cd6ae0d358c7c6a87f2854fc994f3d13d2a1f7f'}}}},
 'binaries':{
  'before':{
   'oracle_main':'ecfe2869fff29b658f3c9213d32a36f023ebb5635ba85bd6c24a34f362a156e9',
   'bet_grade':'667dfd898f53066626878e7eb385284ccfd2384baab068be788388f11cdb3153',
   'rocq_check':'c3f8b9c2a2a244984c02f116f4c882da79060cf4914f7476a547a3ff959bf395'},
  'after':{
   'oracle_main':'51ab850df73b0863013b151f7bef03825b6b870ae241dcd8ec4a1ae2d9f3623f',
   'bet_grade':'3b382fb0a1024a6092b466dac38c346e18c15ac5a59092fd9378d83f5729ab7e',
   'rocq_check':'bef3ce61134b0145c06a13ab38f6342540a0f17e2a280760df47193b74aca7b6'}},
 'corpus_binaries':{
  'bet-grade':'3b382fb0a1024a6092b466dac38c346e18c15ac5a59092fd9378d83f5729ab7e',
  'forbidden-stream':'8170087e108d4ce436e9beeab687486b60779d1baa5d935ad011ed5334004e0a'},
 'source_population':{'frozen':2073,'supplement':683,'existing_controls':454,'separate_policy_selections':[8,7]},
 'execution_profile_change_from_seal10':'One added step, location-coverage, last in existing-controls at both stages: '
  'bet-grader/tests/test_lean_coqchk_output_differential.py::test_parse_coqchk_answers_carry_both_fatal_locations, '
  'real-beta environment, one process, expected_cases 1. BEFORE records its result; AFTER is strict. '
  'No other command, input or limit changed.',
 'rendered_jobs':17, 'expected_sequential_pytest_processes':66, 'runtime_evidence_claimed':False,
 'corpus_recording':{
  'run_id':'bet2533-beb6785f-r1',
  'stamp':'20261209t112710z-0688',
  'record':'gs://theorem-build-io/out/BET-2533/program-corpus/runs/bet2533-beb6785f-r1.json',
  'record_generation':'1796815646139302'},
 'earlier_receipts':'Seal-10 packet stays historical evidence for e6c4ecee. m02, the twelve historical mutants '
                    'and the other carried receipts keep their identities as item 2 and 3 of the approval say.'})

# seal.json of the seal-12 archive designated at dispatch://BET-2522/comment/177c95cd-94b2-4aac-a546-3f67e301bdba.
# It states no plan version, rendered-Job count or separate digest map: each binary's object is stated
# inside its provenance, and each stage's sources and run label beside them.
CONSUMER_SEAL12 = _consumer_profile_pins({
 'consumer_head':'a18dc6a95b153c7cd188d652993f9a1967797142',
 'consumer_tree':'1d66cb897ca2f1340b52dd19e613b3f30ccf2ca4',
 'before_base':'f74e1549510f7048c4e5949685ebd82d52028956',
 'before_tree':'6d175c690849f42f0f453a3c831b1f1e8cf73cb5',
 'parents_of_head':['345a2a7198cfe2b99cf2fbe7852e06cc95a9a670','f74e1549510f7048c4e5949685ebd82d52028956'],
 'authorization':'dispatch://BET-2533/comment/fc9994b7-e10b-4415-92f4-3b04cc1f19e2',
 'previous_seal':{
  'name':'seal 11',
  'archive':'dispatch://BET-2533/artifact/final-harness-seal11-v1-tgz@v1',
  'archive_sha256':'522029573bff282d117d374a44207c22443660c7ba3247c9d611c3559fc64e16',
  'harness_sha256':'4a8659174230742172e6212e83c22b0f270677e37c173ee5f746374ec9d35d74',
  'harness_file_map_sha256':'9d976911a3b81b5a813f867568fbee6b346407d4ab69292a255165d7c8ad159a'},
 'harness_sha256':'eb455c17c363d7899b55ede1e6055ade7a8bd873000517908688dd81b4dba703',
 'harness_file_count':90,
 'harness_file_map_sha256':'b4cca41e1fbd2a1b79e2f83aa99fd1ad7cef01b6485013d345b3b2b9d5d3d401',
 'changed_harness_files_from_seal11':{
  'bet-grader/tests/test_lean_vendor_carried_reuse.py':{
   'seal11_sha256':'a78f5dd7ee8b683ff9d89be3ac7e8c9b5dc25cecd48def8106e93bf126380088',
   'seal12_sha256':'109c30fcd8d915aefa448259e0ba4f0f6bcd700536245bf25d79414617f4a181',
   'equals_blob_at':'a18dc6a95b153c7cd188d652993f9a1967797142'}},
 'overlay':{
  'tar':{
   'url':'gs://theorem-build-io/in/BET-2533/overlay-final-seal12-b4cca41e-8d5e2e99/overlay.tar.gz',
   'generation':'1796878614445028',
   'sha256':'19b4127f99417ee64c03fed47c7b253b30883d71893bd52726b285a755b2ba5b'},
  'manifest':{
   'url':'gs://theorem-build-io/in/BET-2533/overlay-final-seal12-b4cca41e-8d5e2e99/overlay-manifest.json',
   'generation':'1796878614550838',
   'sha256':'8d5e2e99a976ceb636106c6fd517495956dde7dd8de61062d3b3bacb094297e6'}},
 'binary_provenance':{
  'before':{
   'bet_grade':{
    'commit':'f74e1549510f7048c4e5949685ebd82d52028956',
    'tree':'6d175c690849f42f0f453a3c831b1f1e8cf73cb5',
    'binary':{
     'url':'gs://theorem-build-io/out/BET-2533/current-f74e1549-lean-15681f/bet2533-cand-lean-jsgb7-zg98q/bet-grade',
     'generation':'1796879040362895',
     'sha256':'35fd1de63c449fad9e8a67676c628843bdbae3e8459b47dd6a6e25e5e89f9b91'},
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-f74e1549-lean-15681f/'
           'bet2533-cand-lean-jsgb7-zg98q/build-identity.json',
     'generation':'1796879043415923',
     'sha256':'11fdc545784c750725a6b78aba4d2a14e84e2fb3d83ebeae69d9630037958741'}},
   'rocq_check':{
    'commit':'f74e1549510f7048c4e5949685ebd82d52028956',
    'tree':'6d175c690849f42f0f453a3c831b1f1e8cf73cb5',
    'binary':{
     'url':'gs://theorem-build-io/out/BET-2533/current-f74e1549-lean-15681f/bet2533-cand-lean-jsgb7-zg98q/rocq-check',
     'generation':'1796879047968849',
     'sha256':'d6b175021dcc9a417cc86c7145e508f218098fa46cb63e311fccb81f181624ef'},
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-f74e1549-lean-15681f/'
           'bet2533-cand-lean-jsgb7-zg98q/build-identity.json',
     'generation':'1796879043415923',
     'sha256':'11fdc545784c750725a6b78aba4d2a14e84e2fb3d83ebeae69d9630037958741'}},
   'oracle_main':{
    'commit':'f74e1549510f7048c4e5949685ebd82d52028956',
    'tree':'6d175c690849f42f0f453a3c831b1f1e8cf73cb5',
    'binary':{
     'url':'gs://theorem-build-io/out/BET-2533/current-f74e1549-oracle-15681f/bet2533-cand-oracle-rwcwp-6vx29/main.exe',
     'generation':'1796879816924031',
     'sha256':'ecfe2869fff29b658f3c9213d32a36f023ebb5635ba85bd6c24a34f362a156e9'},
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-f74e1549-oracle-15681f/'
           'bet2533-cand-oracle-rwcwp-6vx29/build-identity.json',
     'generation':'1796879815231340',
     'sha256':'285b34994c2151a912fa138540cdc19fe63973ec6e3d56a2ab03c1856f6735cd'}}},
  'after':{
   'bet_grade':{
    'commit':'a18dc6a95b153c7cd188d652993f9a1967797142',
    'tree':'1d66cb897ca2f1340b52dd19e613b3f30ccf2ca4',
    'binary':{
     'url':'gs://theorem-build-io/out/BET-2533/current-a18dc6a9-lean-408064/bet2533-cand-lean-4vccd-ftsfn/bet-grade',
     'generation':'1796878965041148',
     'sha256':'b21092838b381afcc8bad9b2f6ad9b21503f8b4e8cc862d49fc81221a1eb6dc6'},
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-a18dc6a9-lean-408064/'
           'bet2533-cand-lean-4vccd-ftsfn/build-identity.json',
     'generation':'1796878967723095',
     'sha256':'6d3af5739d95225476029ea74dcd6dd2c4516f8db2cf8259c2243380e2cdb7fc'}},
   'rocq_check':{
    'commit':'a18dc6a95b153c7cd188d652993f9a1967797142',
    'tree':'1d66cb897ca2f1340b52dd19e613b3f30ccf2ca4',
    'binary':{
     'url':'gs://theorem-build-io/out/BET-2533/current-a18dc6a9-lean-408064/bet2533-cand-lean-4vccd-ftsfn/rocq-check',
     'generation':'1796878970965310',
     'sha256':'d7733c061b9af192324f399d3b15fca800e0a5e64257c66ff47554722d14b571'},
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-a18dc6a9-lean-408064/'
           'bet2533-cand-lean-4vccd-ftsfn/build-identity.json',
     'generation':'1796878967723095',
     'sha256':'6d3af5739d95225476029ea74dcd6dd2c4516f8db2cf8259c2243380e2cdb7fc'}},
   'oracle_main':{
    'commit':'a18dc6a95b153c7cd188d652993f9a1967797142',
    'tree':'1d66cb897ca2f1340b52dd19e613b3f30ccf2ca4',
    'binary':{
     'url':'gs://theorem-build-io/out/BET-2533/current-a18dc6a9-oracle-408064/bet2533-cand-oracle-x6fln-ppljf/main.exe',
     'generation':'1796879671634597',
     'sha256':'51ab850df73b0863013b151f7bef03825b6b870ae241dcd8ec4a1ae2d9f3623f'},
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-a18dc6a9-oracle-408064/'
           'bet2533-cand-oracle-x6fln-ppljf/build-identity.json',
     'generation':'1796879669629887',
     'sha256':'f0505a2f93d6572f42d11187f1dbcc09988defbbe69c279025b78b7f6d5f9e80'}}}},
 'sources':{
  'before':{
   'source_tar':{
    'url':'gs://theorem-build-io/in/BET-2533/current-f74e1549-2/source.tar.gz',
    'generation':'1796878452226277',
    'sha256':'ff678329fafceb07c21ac57fd64b613a8b4f9896f68b58e5e92f2f5536d2145a'},
   'source_git_tar':{
    'url':'gs://theorem-build-io/in/BET-2533/current-f74e1549-2/source-git.tar.gz',
    'generation':'1796878452238293',
    'sha256':'320bd8610d916ab87db42a343092fdb6838f7524b8420fd979e3bc5c7c9781ba'}},
  'after':{
   'source_tar':{
    'url':'gs://theorem-build-io/in/BET-2533/current-a18dc6a9-3/source.tar.gz',
    'generation':'1796878447273828',
    'sha256':'7aef80663a3c21aca5e0b7141c65f999583d1b98b66c11087bcb85ca7f487440'},
   'source_git_tar':{
    'url':'gs://theorem-build-io/in/BET-2533/current-a18dc6a9-3/source-git.tar.gz',
    'generation':'1796878447256588',
    'sha256':'8747b14166c27f4d70985f8381fd2d1f3c1cc3060b8f6acfdedb151e07fa9738'}}},
 'run_labels':{'before':'final-before-seal12-f74e1549','after':'final-after-seal12-a18dc6a9'},
 'equivalence_basis':'Each stage uses binaries built from its own execution commit and tree.'})

# The reviewed seal-12 carry from a18dc6a9 to the final consumer head (dispatch://BET-2522/comment/
# bc998e37-f779-4dab-923f-b26d76086ec2). It names that head only: every observation keeps a18dc6a9's capture
# identities, and nothing ran at the final head. Kept beside CONSUMER_SEAL12, which is seal.json exactly.
CONSUMER_SEAL12_CARRY = _consumer_profile_pins({
 'ref':'dispatch://BET-2522/artifact/seal12-carry-review-v3-json@v1', 'bytes':27896,
 'sha256':'2b6d7bfa3111221345b9f3dc2fadeaabf609908edc299632dfe1591436bbcc06',
 'from_head':CONSUMER_SEAL12['consumer_head'], 'final_head':'da38e5d90d392d1520b2c04f826c2a74b301fc83'})

# seal.json of the seal-13 archive designated at dispatch://BET-2522/comment/0a87480b-ad51-4654-a387-893310629bd0.
# Like seal 12's it states no plan version, rendered-Job count or separate digest map; each stage's sources also
# state that stage's commit and tree. AFTER ran at the final consumer head itself, so no carry record goes with it.
CONSUMER_SEAL13 = _consumer_profile_pins({
 'name':'seal 13',
 'consumer_head':'746a69ae3445c3dbeba29c678f3427e0ae087271',
 'consumer_tree':'b56d64832ceb945cb0953ef9a36a74f541062b88',
 'before_base':'dbd35adb0d9d9e6b7c07a0d8d27ca2c28b45831d',
 'before_tree':'3e3ba5612f5e66d4377be11f4f3e5ceab26790dd',
 'parents_of_head':['02b01555e0a666d66ae64ebf66c8dde982459b0c'],
 'authorization':'envoy://797822d2ea958672b7bb6e227f3d1a3d',
 'previous_seal':{
  'name':'seal 12',
  'archive':'dispatch://BET-2533/artifact/final-harness-seal12-v1-tgz@v1',
  'archive_sha256':'993385469fe4784ffb3fe6cf28f2e4adc1e3cdc49a54e0b4f0ecba547bbdfb5f',
  'seal_json_sha256':'1c0bae6d0bd5c11ed419f979e0670f648eb1c2d1946ebbac4f4a4da04acf4346',
  'harness_sha256':'eb455c17c363d7899b55ede1e6055ade7a8bd873000517908688dd81b4dba703',
  'harness_file_map_sha256':'b4cca41e1fbd2a1b79e2f83aa99fd1ad7cef01b6485013d345b3b2b9d5d3d401'},
 'harness_sha256':'5dff20e292948de7eb20ef9bb1907971484a292ef8af8e6a68b409c15cf76fb2',
 'harness_file_map_sha256':'44d96ca93c254de7ab217ae65d2aa5b4b4b1c919b1fb1a46ae8aa864681b0b1d',
 'harness_file_count':90,
 'changed_harness_files_from_seal12':{
  'bet-grader/lean/scripts/coqchk_output_differential.py':{
   'seal12_sha256':'8542588ccd0a88e5e3aea14a4986e8cec2ecde3a95aaaff49a6299e1a7f62980',
   'seal13_sha256':'2298457063971606ef79168d0e76d2d17dfdc924be1ddcf6ec98eee409aeb276',
   'equals_blob_at':'746a69ae3445c3dbeba29c678f3427e0ae087271'},
  'bet-grader/tests/test_lean_coqchk_output_differential.py':{
   'seal12_sha256':'68cf9c16d3c9b58a8ec2870a4aeb6c8bfa1c9cd53769b420f2717270a33b83b4',
   'seal13_sha256':'cd3b38664cc35a46149e673f3eb5271b952965de6d522f2a34434fa9fe94550b',
   'equals_blob_at':'746a69ae3445c3dbeba29c678f3427e0ae087271'},
  'bet-grader/tests/test_lean_vendor_comparator_differential.py':{
   'seal12_sha256':'e7e733e1e7f2ce3f8a0612ed1cde5fd58506b1d29f17da0668d050ab7ea8328f',
   'seal13_sha256':'dcdc0a3343575e6c4be19b59cb7fad0d41365a702f11a8fffad5253926e354e4',
   'equals_blob_at':'746a69ae3445c3dbeba29c678f3427e0ae087271'},
  'grading-tools/tests/test_compare.py':{
   'seal12_sha256':'b93fe7bdbf3a5cd8fc3ed8db9c55ac5dc34b133740362a6b26660aa83a5d496a',
   'seal13_sha256':'d5f67f223d172f46e25ac550cb0f13f7398d1983e982948e6ae3d853aabcfb35',
   'equals_blob_at':'746a69ae3445c3dbeba29c678f3427e0ae087271'}},
 'overlay':{
  'tar':{
   'url':'gs://theorem-build-io/in/BET-2533/overlay-final-seal13-44d96ca9-78e729c8/overlay.tar.gz',
   'generation':'1796946124797557',
   'sha256':'2f56178f1d9a9528aec04b94f27cdbac7bf792d6bcd8caa9c3a0cf86fdd8560e'},
  'manifest':{
   'url':'gs://theorem-build-io/in/BET-2533/overlay-final-seal13-44d96ca9-78e729c8/overlay-manifest.json',
   'generation':'1796946124903269',
   'sha256':'78e729c8482ba3c0590c3f8349ced1cff5aa1c6f884a7664b58c627c72457bb6'}},
 'sources':{
  'before':{
   'commit':'dbd35adb0d9d9e6b7c07a0d8d27ca2c28b45831d',
   'tree':'3e3ba5612f5e66d4377be11f4f3e5ceab26790dd',
   'source_tar':{
    'url':'gs://theorem-build-io/in/BET-2533/current-dbd35adb-411951df/source.tar.gz',
    'generation':'1796939711502425',
    'sha256':'c560775710fcfdefe3cdc8dc7f6af6889e6e17a7675aef96ab588909ee0d7d50'},
   'source_git_tar':{
    'url':'gs://theorem-build-io/in/BET-2533/current-dbd35adb-411951df/source-git.tar.gz',
    'generation':'1796939711402793',
    'sha256':'ecba95b74aecdfd94e6a96b2cb2fd6a1e43108636b460fb1e4d507b33fe33120'}},
  'after':{
   'commit':'746a69ae3445c3dbeba29c678f3427e0ae087271',
   'tree':'b56d64832ceb945cb0953ef9a36a74f541062b88',
   'source_tar':{
    'url':'gs://theorem-build-io/in/BET-2533/current-746a69ae-seal13/source.tar.gz',
    'generation':'1796943389589571',
    'sha256':'a63480779bf31cd57dc53d5c82515b25a21da005fc922acd69428af4e75a2ebe'},
   'source_git_tar':{
    'url':'gs://theorem-build-io/in/BET-2533/current-746a69ae-seal13/source-git.tar.gz',
    'generation':'1796943389473180',
    'sha256':'0d15472394690eb113fdcb6e8d80a74259f0c52fcdc7b0f9cf739f1afefabd90'}}},
 'run_labels':{'before':'final-before-seal13-dbd35adb','after':'final-after-seal13-746a69ae'},
 'binary_provenance':{
  'before':{
   'bet_grade':{
    'commit':'dbd35adb0d9d9e6b7c07a0d8d27ca2c28b45831d',
    'tree':'3e3ba5612f5e66d4377be11f4f3e5ceab26790dd',
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-dbd35adb-lean-m21/bet2533-cand-lean-khfnv-29wmk/'
           'build-identity.json',
     'generation':'1796940924027273',
     'sha256':'5d7e43f69b62771de3103f987db3ff4793bba695735590629940d1e6bbf2d484'},
    'binary':{
     'url':'gs://theorem-build-io/out/BET-2533/current-dbd35adb-lean-m21/bet2533-cand-lean-khfnv-29wmk/bet-grade',
     'generation':'1796940920237807',
     'sha256':'122eacfb941e887e7421a078b2fa53bf8bcf099ee0b7f4cb08cae5ccb1311da4'}},
   'rocq_check':{
    'commit':'dbd35adb0d9d9e6b7c07a0d8d27ca2c28b45831d',
    'tree':'3e3ba5612f5e66d4377be11f4f3e5ceab26790dd',
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-dbd35adb-lean-m21/bet2533-cand-lean-khfnv-29wmk/'
           'build-identity.json',
     'generation':'1796940924027273',
     'sha256':'5d7e43f69b62771de3103f987db3ff4793bba695735590629940d1e6bbf2d484'},
    'binary':{
     'url':'gs://theorem-build-io/out/BET-2533/current-dbd35adb-lean-m21/bet2533-cand-lean-khfnv-29wmk/rocq-check',
     'generation':'1796940928186706',
     'sha256':'d6b175021dcc9a417cc86c7145e508f218098fa46cb63e311fccb81f181624ef'}},
   'oracle_main':{
    'commit':'dbd35adb0d9d9e6b7c07a0d8d27ca2c28b45831d',
    'tree':'3e3ba5612f5e66d4377be11f4f3e5ceab26790dd',
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-dbd35adb-oracle-m21/bet2533-cand-oracle-llvxl-hpnn8/'
           'build-identity.json',
     'generation':'1796941043043872',
     'sha256':'8f72d9d7ded124a6b7b29e8a30614499e5a5fdb0d4e6510fb6ca13f74d138bb6'},
    'binary':{
     'url':'gs://theorem-build-io/out/BET-2533/current-dbd35adb-oracle-m21/bet2533-cand-oracle-llvxl-hpnn8/main.exe',
     'generation':'1796941044498680',
     'sha256':'ecfe2869fff29b658f3c9213d32a36f023ebb5635ba85bd6c24a34f362a156e9'}}},
  'after':{
   'bet_grade':{
    'commit':'746a69ae3445c3dbeba29c678f3427e0ae087271',
    'tree':'b56d64832ceb945cb0953ef9a36a74f541062b88',
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-746a69ae-lean-s13/bet2533-cand-lean-kch72-g4rnt/'
           'build-identity.json',
     'generation':'1796945299482977',
     'sha256':'09cc1d4cabb623963336695c996bd73b7c7f65084b8ab0ae1260c8faf853c6fa'},
    'binary':{
     'url':'gs://theorem-build-io/out/BET-2533/current-746a69ae-lean-s13/bet2533-cand-lean-kch72-g4rnt/bet-grade',
     'generation':'1796945295232215',
     'sha256':'0e9262b512394e1693edbfc4a79adc754c5146e90eb9bc6e936ff885243eab81'}},
   'rocq_check':{
    'commit':'746a69ae3445c3dbeba29c678f3427e0ae087271',
    'tree':'b56d64832ceb945cb0953ef9a36a74f541062b88',
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-746a69ae-lean-s13/bet2533-cand-lean-kch72-g4rnt/'
           'build-identity.json',
     'generation':'1796945299482977',
     'sha256':'09cc1d4cabb623963336695c996bd73b7c7f65084b8ab0ae1260c8faf853c6fa'},
    'binary':{
     'url':'gs://theorem-build-io/out/BET-2533/current-746a69ae-lean-s13/bet2533-cand-lean-kch72-g4rnt/rocq-check',
     'generation':'1796945304146618',
     'sha256':'d7733c061b9af192324f399d3b15fca800e0a5e64257c66ff47554722d14b571'}},
   'oracle_main':{
    'commit':'746a69ae3445c3dbeba29c678f3427e0ae087271',
    'tree':'b56d64832ceb945cb0953ef9a36a74f541062b88',
    'build_record':{
     'url':'gs://theorem-build-io/out/BET-2533/current-746a69ae-oracle-s13/bet2533-cand-oracle-qfjxp-whmlp/'
           'build-identity.json',
     'generation':'1796945956643224',
     'sha256':'0734d4fe9e456ad50bcb8b1e5b7cb66e7a49805e63db5d8dd950be6047a80a84'},
    'binary':{
     'url':'gs://theorem-build-io/out/BET-2533/current-746a69ae-oracle-s13/bet2533-cand-oracle-qfjxp-whmlp/main.exe',
     'generation':'1796945959173081',
     'sha256':'51ab850df73b0863013b151f7bef03825b6b870ae241dcd8ec4a1ae2d9f3623f'}}}},
 'equivalence_basis':'Each stage uses binaries built from its own execution commit and tree.',
 'runtime_evidence':False,
 'runtime_pass_claimed':False,
 'static_validation':'Not run by assembly; run tools/static_seal13.py separately.'})

# Three AFTER assertion functions moved at seal 10: each line is the identical statement in the
# seal-10 overlay. The seal-11 overlay keeps those three test files unchanged (source metadata only).
CONSUMER_SEAL10_ASSERTION_SITES = _consumer_profile_pins({
 'bet-grader/tests/test_lean_vendor_carried_reuse.py':{
  'test_bet2522_scanner_refusal_is_not_a_stale_object_recovery':(2576,2584,2585,2586,2587,2588,2589,2590,2593,2594)},
 'formal/tests/test_scanner_refusal_readers.py':{
  'test_scanner_table_rejects_what_it_cannot_prove':(762,763),
  'test_scanner_table_uses_all_three_readers':(493,512)}})

# Seal 12 replaces test_lean_vendor_carried_reuse.py with its a18dc6a9 blob, which moves that
# function's identical statements 402 lines (2576-2594 to 2978-2996). The readers file is unchanged.
CONSUMER_SEAL12_ASSERTION_SITES = _consumer_profile_pins({
 'bet-grader/tests/test_lean_vendor_carried_reuse.py':{
  'test_bet2522_scanner_refusal_is_not_a_stale_object_recovery':(2978,2986,2987,2988,2989,2990,2991,2992,2995,2996)},
 'formal/tests/test_scanner_refusal_readers.py':{
  'test_scanner_table_rejects_what_it_cannot_prove':(762,763),
  'test_scanner_table_uses_all_three_readers':(493,512)}})

# Seal 13 replaces test_lean_vendor_comparator_differential.py and test_compare.py with their 746a69ae blobs, which
# move these functions' identical statements 30 and 143 lines. Every other assertion site is seal 12's.
CONSUMER_SEAL13_ASSERTION_SITES = _consumer_profile_pins({**CONSUMER_SEAL12_ASSERTION_SITES,
 'bet-grader/tests/test_lean_vendor_comparator_differential.py':{
  'test_a_scanner_scaffold_flag_result_keeps_the_comparator_refusal':
   (2291,2292,2293,2294,2295,2309,2310,2325,2327,2328,2329,2331,2332,2348,2349,2350,2353,2354,2356,2357,2358),
  'test_a_scanner_scaffold_flag_result_keeps_the_original_checker_refusal':
   (2174,2177,2178,2179,2181,2182,2183,2184,2185,2186,2187,2188,2189)},
 'grading-tools/tests/test_compare.py':{
  'test_bet2522_scanner_refusal_preserves_comparator_ending':(1653,1654,1656,1657,1662,1669,1672,1673,1675,1676,1678,1679)}})


def _consumer_profiles(profiles):
    """Reject inconsistent paired-run/seal-archive definitions, then freeze the profile table."""
    for name,pins in profiles.items():
        archive = pins['seal_archive'] if 'seal_archive' in pins else None
        if archive is None:
            if 'paired_run' in pins:
                raise ValueError('consumer profile '+name+' paired_run requires seal_archive')
        elif 'paired_run' not in pins or pins['paired_run'] is None:
            raise ValueError('consumer profile '+name+' seal_archive requires paired_run')
    return _consumer_profile_pins(profiles)


CONSUMER_PROFILES = _consumer_profiles({
 'seal8':{
  'stage_dirs':{'baseline':'final-before-seal8/collected/','repair':'final-after-seal8/collected/'},
  'before_base':CONSUMER_BEFORE_BASE, 'after_head':CONSUMER_AFTER_HEAD,
  'packet_bytes':CONSUMER_PACKET_BYTES, 'packet_sha256':CONSUMER_PACKET_SHA256,
  'seal_checker':'seal8', 'binary_provenance':'stage-commit', 'assertion_sites':{}, 'aggregation_site':514,
  'helper_sites':(306,308), 'seal_archive':None},
 'seal9':{
  'stage_dirs':{'baseline':'final-before-seal9/collected/','repair':'final-after-seal9/collected/'},
  'before_base':CONSUMER_SEAL9['before_base'], 'after_head':CONSUMER_SEAL9['consumer_head'],
  'packet_bytes':2278291, 'packet_sha256':'1209a2878967886787d93b417c7449a92b8c2f61eb0ddefcea394dc4c5059fd9',
  'seal_checker':'seal9', 'binary_provenance':'reviewed-build-source', 'seal':CONSUMER_SEAL9,
  'assertion_sites':{}, 'aggregation_site':514, 'helper_sites':(306,308), 'seal_archive':None,
  'after_build_records':{
   'oracle_main':{
    'url':'gs://theorem-build-io/out/BET-2533/current-a8ada1f9-oracle-kjhuoxa3/'
          'bet2533-cand-oracle-cpf8z-4z9b8/build-identity.json',
    'generation':'1796790267553553',
    'sha256':'2b8eaf53eacaa5ec9ee9f284e7cc316e66cd0935fc9ab5cc1d51d4de90555687'},
   'bet_grade':{
    'url':'gs://theorem-build-io/out/BET-2533/current-a8ada1f9-lean-kjhuoxa3/'
          'bet2533-cand-lean-brkr9-lwqfs/build-identity.json',
    'generation':'1796789999444808',
    'sha256':'fab23b7aeb9bd9072df2fb5bb18c041c2f3db7800b666179d2ebb03258744ce3'},
   'rocq_check':{
    'url':'gs://theorem-build-io/out/BET-2533/current-a8ada1f9-lean-kjhuoxa3/'
          'bet2533-cand-lean-brkr9-lwqfs/build-identity.json',
    'generation':'1796789999444808',
    'sha256':'fab23b7aeb9bd9072df2fb5bb18c041c2f3db7800b666179d2ebb03258744ce3'}}},
 # seal10 binaries are built at each stage's own commit/tree; its AFTER build records are the seal's own.
 # Its harness moved three AFTER assertion functions of CONSUMER_AFTER_ASSERTIONS (see above).
 'seal10':{
  'stage_dirs':{'baseline':'final-before-seal10/collected/','repair':'final-after-seal10/collected/'},
  'before_base':CONSUMER_SEAL10['before_base'], 'after_head':CONSUMER_SEAL10['consumer_head'],
  'packet_bytes':2297756, 'packet_sha256':'1f39012a92d29ea2b7dd7b0667bd3ffab56694921ec094574bd0d32b804c3bd6',
  'seal_checker':'seal10', 'binary_provenance':'execution-source', 'seal':CONSUMER_SEAL10,
  'after_build_records':{name:pin['build_record'] for name,pin in CONSUMER_SEAL10['binary_provenance'].items()},
  'assertion_sites':CONSUMER_SEAL10_ASSERTION_SITES, 'aggregation_site':512, 'helper_sites':(306,308),
  'seal_archive':None},
 # seal11 binaries are built at each stage's own commit/tree, and its seal pins both stages' records.
 # Its packet holds no seal or stage parameters: they come from the separately pinned seal archive
 # that the packet's runtime summary names. Its harness adds two _HARNESS_FILES entries above the
 # scanner_refusal_cases.py record-change assertions, so those identical statements move from
 # 306/308 to 308/310; the three seal-10 moved functions keep their seal-10 lines.
 'seal11':{
  'stage_dirs':{'baseline':'evidence-before-seal11/collected/','repair':'evidence-after-seal11/collected/'},
  'before_base':CONSUMER_SEAL11['before_base'], 'after_head':CONSUMER_SEAL11['consumer_head'],
  'packet_bytes':1625476, 'packet_sha256':'5f11030d052510b250994183e14a0fff9d1384c39bf489c8da793132182071c7',
  'seal_checker':'seal11', 'binary_provenance':'execution-source', 'seal':CONSUMER_SEAL11,
  'after_build_records':{name:pin['build_record'] for name,pin in CONSUMER_SEAL11['binary_provenance']['after'].items()},
  'assertion_sites':CONSUMER_SEAL10_ASSERTION_SITES, 'aggregation_site':512, 'helper_sites':(308,310),
  'seal_archive':{
   'ref':'dispatch://BET-2533/artifact/final-harness-seal11-v1-tgz@v1', 'bytes':1862223,
   'sha256':'522029573bff282d117d374a44207c22443660c7ba3247c9d611c3559fc64e16',
   'packet_summary':'paired-packet/paired-runtime-summary.json'},
  # Paired-run rules of dispatch://BET-2533/comment/d96aafc2-fcab-4306-8cb2-3e737cb13ccb items 1-3,
  # decided at dispatch://BET-2522/comment/fe393b6d-5011-4aa8-81af-dce658a03bee.
  'paired_run':{
   'checker':'seal11', 'jobs':'paired-seal11-run/jobs.tsv',
   'manifests':'execution-profile/static-validation.json', 'manifest_dir':'execution-profile',
   'object_indexes':{'before':'evidence-before-seal11/downloaded-object-index.json',
                     'after':'evidence-after-seal11/downloaded-object-index.json'},
   'stage_prefixes':{'before':'gs://theorem-build-io/out/BET-2533/final-before-seal11-869aa3ed/',
                     'after':'gs://theorem-build-io/out/BET-2533/final-after-seal11-beb6785f/'},
   'run_record':'run-record.json',
   'location':{
    'node':'bet-grader/tests/test_lean_coqchk_output_differential.py::test_parse_coqchk_answers_carry_both_fatal_locations',
    'junit':'location-coverage.xml', 'job_slug':'existing-controls',
    'before_frame':('bet-grader/tests/test_lean_coqchk_output_differential.py','286','AssertionError'),
    'before_message':'answers lack a location key',
    'overlay':'overlay.tar.gz', 'tsv':'bet-grader/scripts/required_tests/bet2533_scanner_paths_real_beta.tsv',
    'tsv_line':7, 'wrapper_slug':'paths-real-beta', 'wrapper_junit':'positive.xml'}}},
 # seal12 (dispatch://BET-2522/comment/177c95cd-94b2-4aac-a546-3f67e301bdba) is seal 11 with one harness file
 # changed, in seal 12's own layout. Every observation binds to a18dc6a9's capture identities and to the
 # binaries that the seal's build records record. Its stage parameters are execution-profile/<stage>/params.json
 # of the seal archive; each stage lists its own Jobs in its run directory and its downloaded objects as gs://
 # URLs, and its seal states no rendered-Job count, so the profile pins the 17 Jobs of the packet rules. The
 # merged test_lean_vendor_carried_reuse.py moves its assertion statements (see above); scanner_refusal_cases.py
 # and the readers file are seal 11's. Its carry names the final consumer head, which is never an execution head.
 'seal12':{
  'stage_dirs':{'baseline':'evidence-before-seal12/collected/','repair':'evidence-after-seal12/collected/'},
  'before_base':CONSUMER_SEAL12['before_base'], 'after_head':CONSUMER_SEAL12['consumer_head'],
  'carry':CONSUMER_SEAL12_CARRY,
  'packet_bytes':1613250, 'packet_sha256':'466fb734afd3d7555f3456211c3dfc08fe23ee44718feea3096a9e004793edd2',
  'seal_checker':'seal12', 'binary_provenance':'execution-source', 'seal':CONSUMER_SEAL12,
  'after_build_records':{name:pin['build_record'] for name,pin in CONSUMER_SEAL12['binary_provenance']['after'].items()},
  'assertion_sites':CONSUMER_SEAL12_ASSERTION_SITES, 'aggregation_site':512, 'helper_sites':(308,310),
  'seal_archive':{
   'ref':'dispatch://BET-2533/artifact/final-harness-seal12-v1-tgz@v1', 'bytes':1963787,
   'sha256':'993385469fe4784ffb3fe6cf28f2e4adc1e3cdc49a54e0b4f0ecba547bbdfb5f',
   'packet_summary':'paired-packet/paired-runtime-summary.json',
   'descriptors':('seal.json','execution-profile/before/params.json','execution-profile/after/params.json'),
   # Each binary's build record member and the name under which that record states the binary.
   'build_records':{stage:{'oracle_main':('build-records/'+stage+'/oracle/build-identity.json','main.exe'),
                           'bet_grade':('build-records/'+stage+'/lean/build-identity.json','bet-grade'),
                           'rocq_check':('build-records/'+stage+'/lean/build-identity.json','rocq-check')}
                    for stage in ('before','after')}},
  # The paired-run rules of dispatch://BET-2533/comment/d96aafc2-fcab-4306-8cb2-3e737cb13ccb items 1-3, unchanged.
  'paired_run':{
   'checker':'seal12', 'stage_jobs':{'before':'before-run/jobs.tsv','after':'after-run/jobs.tsv'},
   'manifests':'execution-profile/static-validation-seal12.json', 'manifest_dir':'execution-profile',
   'object_listings':{'before':'evidence-before-seal12/object-listing.txt',
                      'after':'evidence-after-seal12/object-listing.txt'},
   'stage_prefixes':{'before':'gs://theorem-build-io/out/BET-2533/final-before-seal12-f74e1549/',
                     'after':'gs://theorem-build-io/out/BET-2533/final-after-seal12-a18dc6a9/'},
   'rendered_jobs':17, 'run_record':'run-record.json',
   'location':{
    'node':'bet-grader/tests/test_lean_coqchk_output_differential.py::test_parse_coqchk_answers_carry_both_fatal_locations',
    'junit':'location-coverage.xml', 'job_slug':'existing-controls',
    'before_frame':('bet-grader/tests/test_lean_coqchk_output_differential.py','286','AssertionError'),
    'before_message':'answers lack a location key',
    'overlay':'overlay.tar.gz', 'tsv':'bet-grader/scripts/required_tests/bet2533_scanner_paths_real_beta.tsv',
    'tsv_line':7, 'wrapper_slug':'paths-real-beta', 'wrapper_junit':'positive.xml'}}},
 # seal13 (dispatch://BET-2522/comment/0a87480b-ad51-4654-a387-893310629bd0) replaces seal12 as the current input. AFTER
 # ran at 746a69ae itself, so it carries nothing. It keeps seal 12's layout, except that its static validation sits at the
 # seal archive root and names each manifest by its stage/file path beside its SHA-256, three sealed indexes state each
 # manifest's SHA-256 and slug, and each stage also indexes its downloaded objects. Its harness moves three AFTER
 # assertion functions (see above) and the location test's first assertion to line 287 of one blob.
 'seal13':{
  'stage_dirs':{'baseline':'evidence-before-seal13/collected/','repair':'evidence-after-seal13/collected/'},
  'before_base':CONSUMER_SEAL13['before_base'], 'after_head':CONSUMER_SEAL13['consumer_head'],
  'packet_bytes':5254880, 'packet_sha256':'d2fb05022576ed844355da7d5881cb597b469f60e67844011f5e4b5f8e742875',
  'seal_checker':'seal13', 'binary_provenance':'execution-source', 'seal':CONSUMER_SEAL13,
  'after_build_records':{name:pin['build_record'] for name,pin in CONSUMER_SEAL13['binary_provenance']['after'].items()},
  'assertion_sites':CONSUMER_SEAL13_ASSERTION_SITES, 'aggregation_site':512, 'helper_sites':(308,310),
  'seal_archive':{
   'ref':'dispatch://BET-2533/artifact/final-harness-seal13-v1-tgz@v1', 'bytes':1955586,
   'sha256':'0342bd463e930b6424bf7bae3717f90a7258b6ef18560dbd7c72cf654ca8bcd2',
   'packet_summary':'paired-packet/paired-runtime-summary.json',
   'descriptors':('seal.json','execution-profile/before/params.json','execution-profile/after/params.json'),
   'build_records':{stage:{'oracle_main':('build-records/'+stage+'/oracle/build-identity.json','main.exe'),
                           'bet_grade':('build-records/'+stage+'/lean/build-identity.json','bet-grade'),
                           'rocq_check':('build-records/'+stage+'/lean/build-identity.json','rocq-check')}
                    for stage in ('before','after')}},
  # The paired-run rules of dispatch://BET-2533/comment/d96aafc2-fcab-4306-8cb2-3e737cb13ccb items 1-3 on seal 13's own
  # records. Rule 2 also binds each manifest's SHA-256 and slug to its sealed index entry, and rule 1 binds the BEFORE
  # line to the location test blob it was read from (dispatch://BET-2522/comment/0a87480b-ad51-4654-a387-893310629bd0).
  'paired_run':{
   'checker':'seal13', 'stage_jobs':{'before':'before-run/jobs.tsv','after':'after-run/jobs.tsv'},
   'manifests':'static-validation-seal13.json', 'manifest_dir':'execution-profile',
   'manifest_indexes':('execution-profile/before/rendered-manifest-index.json',
                       'execution-profile/after/rendered-manifest-index.json','execution-profile/path-wrapper-index.json'),
   'object_listings':{'before':'evidence-before-seal13/object-listing.txt',
                      'after':'evidence-after-seal13/object-listing.txt'},
   'object_url_indexes':{'before':'evidence-before-seal13/downloaded-object-index.json',
                         'after':'evidence-after-seal13/downloaded-object-index.json'},
   'stage_prefixes':{'before':'gs://theorem-build-io/out/BET-2533/final-before-seal13-dbd35adb/',
                     'after':'gs://theorem-build-io/out/BET-2533/final-after-seal13-746a69ae/'},
   'rendered_jobs':17, 'run_record':'run-record.json',
   'location':{
    'node':'bet-grader/tests/test_lean_coqchk_output_differential.py::test_parse_coqchk_answers_carry_both_fatal_locations',
    'junit':'location-coverage.xml', 'job_slug':'existing-controls',
    'before_frame':('bet-grader/tests/test_lean_coqchk_output_differential.py','287','AssertionError'),
    'before_message':'answers lack a location key',
    # Line 287 was read from this blob of the frame's file in the sealed overlay; any other blob needs a new line read.
    'before_source':{'blob':'50477c34bc1e4d10254819bef8ad005de511f707',
                     'sha256':'cd3b38664cc35a46149e673f3eb5271b952965de6d522f2a34434fa9fe94550b'},
    'overlay':'overlay.tar.gz', 'tsv':'bet-grader/scripts/required_tests/bet2533_scanner_paths_real_beta.tsv',
    'tsv_line':7, 'wrapper_slug':'paths-real-beta', 'wrapper_junit':'positive.xml'}}}})

CONSUMER_AUTHORITIES = {
 'rosters-v4': {
  'bytes':217265, 'sha256':'ed723112ea5d77a07d3a3fac1afe4381ee841afc4f057e78448207b4cd510a5a',
  'members':{
   'proposed-cases-roster.json':(10317285,'592fdbb6ad9231c7b6d70e4fedb6d0b47ff302c25b2069d4608e0f84bfe817f0'),
   'existing-controls-roster.json':(500497,'2d545f15ff9d5c34577d123d494c2911e779fa02669d9d1d92177e0baf9c5ce3'),
   'execution-plan.json':(3601,'78a5a2464e20ed85453750daead8a29195285f86cf9cfff9f5bde99ab00b9569')}},
 'supplement-v4': {
  'bytes':258334, 'sha256':'fc5dae542fe9ae860f405a86e9893902b62f4c368f91f72d790bd36c602b86e6',
  'members':{
   'proof-supplement-v4/supplement-roster.json':(5036269,'1941eea8377cd4c3aeb682b1fa7eb03defef773b9e4ca3fe2f3052d9d59f9868')}},
 'bundle-v6': {
  'bytes':932132, 'sha256':'436000bf9380fb7cd9ae67fefaa764c469effc980a7d338871f0e2ab746bd7ac',
  'members':{
   './source-authorities/proof-supplement-rosters-v4.tgz':(258334,'fc5dae542fe9ae860f405a86e9893902b62f4c368f91f72d790bd36c602b86e6'),
   './checker/symbols.json':(160588,'e2ede41416634fa56232ac660b9293b5ac041fdfb503593acead2db3fe117c8c'),
   './expectations/expectations.json':(4538098,'e0a18c058656782a4dff11e3b0789abb2b8e1b1d4a0deadafeb1277b14af0b59'),
   './checker/leaves.json':(22629106,'61d2684cafcb3ed069b2d96fab72d3efbcd21e9c3d4904a23876320845568b55'),
   './checker/resolve_check.py':(68149,'285b1fbc1d9bdc713fb2aa4b74629108646afdc366f2cea7d7a368fd428fe12c'),
   './checker/inventory_gate.py':(13351,'bad592915bb7648bdbe7c3dcd0c1f2ab380b3147e126678d75ddf0257faad515'),
   './checker/inventory_controls.py':(13225,'78812011d960697532ab8a8882266c6ead0545545447520f25947b9e1301addc'),
   './checker/build_symbols.py':(33714,'4ebaabfa3b90c7834a701f6a24f7fe2aef2aa8907a70611f432a5364f4ec9a89')}}}
CONSUMER_SECTIONS = {
 'frozen-v4':{'A':113,'B':116,'C':36,'E':68,'G':30,'N':1710},
 'supplement-v4':{'A':55,'B':38,'C':2,'E':8,'G':10,'N':570}}
CONSUMER_ENVIRONMENTS = {
 'frozen-v4':{'C':36,'isolated':1455,'real-beta':492,'rocq-check':90},
 'supplement-v4':{'C':2,'isolated':489,'real-beta':162,'rocq-check':30}}
CONSUMER_PROPOSED_COUNTS = {'C':38,'isolated':1944,'real-beta':654,'rocq-check':120}
CONSUMER_CONTROL_COUNTS = {'controls-isolated':434,'controls-oracle':15,'controls-bet-grade':5}
CONSUMER_TYPED_ROWS = 359
CONSUMER_TYPED_FIELDS = 3682
# Source locations of AFTER assertions following observation emission in the sealed
# overlay above. These are source metadata, not locations learned from a run.
CONSUMER_AFTER_ASSERTIONS = {
 'bet-grader/tests/test_be_binding_beside_gate.py':{
  'test_bet2522_scanner_reread_ends_the_python_gate_only_where_settlement_keeps_it':
   (2270,2272,2276,2277,2278,2279,2282,2283,2284,2286,2287,2288,2289,2291,2293,2294)},
 'bet-grader/tests/test_be_comparator_challenge.py':{
  'test_scanner_challenge_refusal_obeys_selected_caller_policy':(728,729,730,731,732,736,739,740,741)},
 'bet-grader/tests/test_be_comparator_shipped.py':{
  'test_scanner_shipped_refusal_obeys_selected_caller_policy':(1071,1072,1073,1074,1075,1079,1082,1083,1084)},
 'bet-grader/tests/test_be_cut_floor_faults.py':{
  'test_scanner_packaging_refusal_obeys_selected_caller_policy':(409,410,411,412,416,419,420,421,422,423,424,425)},
 'bet-grader/tests/test_be_vt_scaffold_env_differential.py':{
  'test_scanner_scaffold_recheck_obeys_selected_caller_policy':(1246,1247,1248,1249,1253,1262,1263,1264,1265,1266,1267,1269,1271)},
 'bet-grader/tests/test_bet977_object_reread.py':{
  'test_bet2522_scanner_rereads_reach_python_gate_and_outside_records':
   (2630,2631,2632,2633,2634,2639,2640,2641,2642,2643,2644,2645,2646,2647,2648,2649,2651,2655,2656,2658,2662,2663,2664,2666,2667,2668,2669),
  'test_bet2522_scanner_wide_memory_run_preserves_reread_suppression':
   (2384,2385,2386,2388,2389,2390,2391,2392,2393,2394,2396,2397,2398,2399,2400,2402,2403,2404,2405,2407,2408,2409,2410,2411,2412,2414,2415,2417,2418),
  'test_scanner_outside_after_refused_gate_obeys_selected_caller_policy':(2839,2840,2841,2842,2843,2847,2850,2851,2852,2870)},
 'bet-grader/tests/test_lean_driver_binding_beside_reread.py':{
  'test_bet2522_scanner_object_reread_obeys_gate_settlement':
   (750,751,752,753,754,758,760,761,762,763,764,765,767,768,769,770,771,772,773,775,776,777,778,779,780,781,783,784,786,787,788,789,790,792,793,794,795,796),
  'test_bet2522_scanner_vm_off_reread_keeps_its_records':(970,971,972,973,974,975,977,978,979,980,981,983,984,985,986,987,988,989,990,991)},
 'bet-grader/tests/test_lean_driver_universe_witness.py':{
  'test_bet2522_scanner_refusal_keeps_the_witness_error_grammar':(4002,4003,4005,4008,4014,4016,4018)},
 'bet-grader/tests/test_lean_vendor_carried_reuse.py':{
  'test_bet2522_scanner_refusal_is_not_a_stale_object_recovery':(2598,2606,2607,2608,2609,2610,2611,2612,2615,2616)},
 'bet-grader/tests/test_lean_vendor_comparator_differential.py':{
  'test_a_scanner_scaffold_flag_result_keeps_the_comparator_refusal':(2261,2262,2263,2264,2265,2279,2280,2295,2297,2298,2299,2301,2302,2318,2319,2320,2323,2324,2326,2327,2328),
  'test_a_scanner_scaffold_flag_result_keeps_the_original_checker_refusal':(2144,2147,2148,2149,2151,2152,2153,2154,2155,2156,2157,2158,2159)},
 'bet-grader/tests/test_lean_vt_real_binary.py':{
  'test_bet2522_a_deferred_scanner_gate_raises_only_where_bet_grade_keeps_it':(7555,7556,7557,7558,7560,7561),
  'test_bet2522_scanner_refusals_keep_real_bet_grade_records':(7674,7675,7676,7677,7678,7679,7680,7681,7682,7683,7738,7739,7740,7741,7745,7746,7778,7779,7780,7781,7782,7783,7784,7785,7786,7787,7788,7789,7790,7791),
  'test_scanner_outside_after_refused_gate_obeys_selected_caller_policy':(7913,7914,7915,7916,7919,7920,7921,7928,7929,7930)},
 'bet-grader/tests/test_rocq_check_cli.py':{
  'test_scanner_rocq_check_refusal_obeys_selected_caller_policy':(1513,1515,1516,1517,1518,1521,1522,1523,1524,1525,1527)},
 'formal/tests/test_scanner_refusal_readers.py':{
  'test_scanner_table_rejects_what_it_cannot_prove':(764,765),
  'test_scanner_table_uses_all_three_readers':(495,514)},
 'grading-tools/tests/test_compare.py':{
  'test_bet2522_scanner_refusal_preserves_comparator_ending':(1510,1511,1513,1514,1519,1526,1529,1530,1532,1533,1535,1536)},
 'grading-tools/tests/test_coqchk_object_reread.py':{
  'test_bet2522_captured_scan_diagnostics_keep_object_attribution':(1535,1537,1542,1543,1544,1545,1546,1547,1548,1549,1550,1556,1558,1571,1577,1583),
  'test_bet2522_scanner_partition_counts_refusing_processes':(1410,1411,1413,1414,1415,1416,1423,1424,1425),
  'test_bet2522_scanner_refusal_extracts_the_checked_tree_path':(1028,1029,1030,1031,1032,1033,1034,1037,1038,1039,1040,1042,1043,1044,1045,1051,1052),
  'test_bet2522_scanner_reread_keeps_the_existing_outcome_rule':(1272,1273,1274,1275,1276,1277,1278,1281,1282,1283,1289,1290,1293,1295,1296,1297,1298,1299,1300,1301,1302,1303,1306,1307,1313,1314,1320,1322,1323,1324,1325,1326,1329,1330,1332,1334,1335,1337,1339,1341,1343)},
 'grading-tools/tests/test_coqchk_vm_off_shape.py':{
  'test_bet2522_scanner_partition_keeps_the_vm_off_refusal_target':(985,987,988,989,994,996,997,998)},
 'rlt-grader/tests/test_pipeline_direct.py':{
  'test_bet2522_scanner_reread_capacity_zero_stays_in_its_variant':(2625,2627,2628,2631,2633)},
 'rlt-grader/tests/test_rlt_vo_reverification.py':{
  'test_bet2522_scanner_object_rereads_keep_the_rlt_gate_decision':(1472,1474,1475,1476,1477,1478,1481,1482,1484,1490,1492,1493,1494,1499,1501,1502,1503,1512)}}
CONSUMER_RECORD_CHANGE_TESTS = frozenset((
 'test_scanner_challenge_refusal_obeys_selected_caller_policy',
 'test_scanner_shipped_refusal_obeys_selected_caller_policy',
 'test_scanner_packaging_refusal_obeys_selected_caller_policy',
 'test_scanner_scaffold_recheck_obeys_selected_caller_policy',
 'test_bet2522_scanner_rereads_reach_python_gate_and_outside_records',
 'test_scanner_outside_after_refused_gate_obeys_selected_caller_policy',
 'test_bet2522_scanner_refusal_is_not_a_stale_object_recovery',
 'test_bet2522_scanner_refusals_keep_real_bet_grade_records',
 'test_scanner_rocq_check_refusal_obeys_selected_caller_policy',
 'test_scanner_table_uses_all_three_readers',
 'test_bet2522_captured_scan_diagnostics_keep_object_attribution',
 'test_bet2522_scanner_reread_capacity_zero_stays_in_its_variant',
 'test_bet2522_scanner_object_rereads_keep_the_rlt_gate_decision'))
V60_SHA256 = '98a7121b83d9223acba841f36b2231df82f809d0dceaadba7417a78538d19e5f'
# Plan v40 lines 1506-1509: v61 is staged separately for root R3 only, with its explicit provenance-owner input.
V61_SHA256 = 'ba3941738bb91bd70a5e02576a5b99473c729ab8aaf3cd66604401556765dd7e'
R3_OWNERS_SHA256 = '1be49b91fdc1776c124f3a311dbb33a8268ef6efa277fc9157a15073aed7529d'
K7_SHA256 = '7b1ceca0fd68502f0dcd6c0f6d9993b3fcfc10509f174cdd08a19a76427704a9'
# Plan v52 lines 725-729: every current k11 run (proposed preflight and post-close live) is the separately staged
# v66 reader. It authorizes no parent read (k1-k5) and no k7 delivery read; v60, v61 and k7 keep their pins.
K11_V66_SHA256 = '837a689d9807529c8d7b4cd9a5938bf323326d168358af1b0a210b90700cb709'
# The staged file names of the pinned readers; a reader record has exactly one of them as an input.
READER_FILES = ('bet790_reads.py','bet790_reads_r3_v61.py','bet790_reads_k11_v66.py','bet790_reads_delivery_candidate.py')
# Parent reader -> (staged file, pinned SHA-256). v60 keeps k1, k2, k4 and k5; v61 serves root k3 only.
PARENT_READERS = {name:('bet790_reads_r3_v61.py',V61_SHA256) if name=='k3' else ('bet790_reads.py',V60_SHA256)
                  for name in ('k1','k2','k3','k4','k5')}
PARENT_READER_CONTROLS = ('parent-reader-k3-v60','parent-reader-v61-outside-k3',
                          'parent-reader-provenance-owners-missing','parent-reader-provenance-owners-wrong')
DELIVERY_SHA256 = '1328f78dd0b63df3a4aaf59ff8d668ba730abe551d4203a04332f6d3140c6bf3'
# Plan v40 lines 1513 and 1517: the pinned protected-field snapshot dispatch://BET-783/spec@v1268 (1,026,401
# bytes). The earlier v1240 two-row snapshot (c757b6d9...) is historical provenance only.
REGISTER_SHA256 = 'ff0ca964a10ff7b199ef1a15865609d619492443c288479f19feb0345f7c11a1'
REGISTER_VERSION = 1268
AUDIT_SHA256 = '6b7a72ca9ab25078274d22988ff155606147346832c41207099f300b89d18a09'
TABLE_ID = 'ab088bc7-cdca-4a74-adff-341eea9c70ce'
DELIVERY_MARKER = 'Release delivery dispatch://BET-2522'
DELIVERY_ROWS = (
 ('3b680668-ef87-4b09-8b5f-ef922c2e7088','a482dba7-0674-479a-a80b-200a10326e37','0bbffb90-14df-4b6c-ac83-0c2d529d68bf','BET-2469'),
 ('be050065-bdfb-4cde-b5fe-a28b36145f41','3a65e93a-d86b-4306-9781-78a0ce900742','5f9720d5-8034-474f-90e3-56f4a2a36e3e','BET-2469'),
 ('162f53af-ac3b-4d10-ad1c-ea0fccaaef67','3158436d-a585-434b-9905-c8a195f40688','e75570ff-9eab-4cd4-92fb-58fcb38ad7ef','BET-2483'))
# Plan v40 lines 1515-1525: protected cells, unchanged from v1240 through the v1268 snapshot, keyed by stable row ID.
DELIVERY_PINNED_CELLS = {
 '3b680668-ef87-4b09-8b5f-ef922c2e7088':dict(Kind='other',Owner='BET-790',Fixed='\u2014'),
 'be050065-bdfb-4cde-b5fe-a28b36145f41':dict(Kind='other',Owner='BET-790',Fixed='\u2014'),
 '162f53af-ac3b-4d10-ad1c-ea0fccaaef67':dict(Kind='grading',Owner='BET-790',Fixed='\u2014')}
HARNESS_PATHS = tuple('test-suite/misc/' + p for p in (
 'rocqchk_admitted_summary.sh','rocqchk_alias_label.sh','rocqchk_name_library.sh',
 'rocqchk_name_parts.sh','rocqchk_names/lib.sh','rocqchk_private_include.sh',
 'rocqchk_release/check.py','rocqchk_release/fixtures/','rocqchk_release/test_check.py',
 'rocqchk_release_contract.sh'))
KERNEL_BUGS = ('bug_22383','bug_22947','bug_22947_quality')
CONSUMER_UNITS = ('checkWorkers_test','validate_tags_test','checkDischarged_capture_test','name_slots_test')
CONSUMER_MISC_LOGS = tuple('misc/' + p + '.log' for p in ('votour','rocqchk_parallel','rocqchk_release',
 'rocqchk_cook','rocqchk_reorder','rocqchk_releasetable','statement_report_unreadable',
 'statement_report_incomplete','norec-validation-order'))
VO_FILES = ('Init/Prelude.vo','Init/Datatypes.vo','Init/Logic.vo','Init/Nat.vo')
PARENT_LABELS = ('R1 setup','R1 check','R1 before','R1 after','R1 grade','R2 statements',
 'R2 specification','R2 implementation','R2 approval','R3 review','R3 grading decision',
 'R3 open blocking findings','R4 map','R4 without','R5 cases','R5 missing file','R5 empty',
 'R5 silence','R5 partial','R5 skipped','R5 negative control','R7 row','R7 new defects','R11')
COMMON_FAILURES = ('missing-file','empty-output','silent-zero','skipped-one','skipped-all','short-count')
SUPPORT_CONTROLS = ('support-log-missing','support-log-empty','support-fail-under-make-zero',
 'support-success-row-missing','support-report-failed','support-count-short','support-duplicate-case',
 'support-substituted-case','support-fixed-log-as-run','support-bug-pair-missing','support-consumer-short',
 'support-consumer-extra','support-consumer-log-missing','support-votour-refusal','support-ext-count',
 'support-ext-refuse','support-ext-error','support-ext-setup')
K4_GLOBAL = ('incomplete-roster','normal-child-delivery-only','reader-digest','input-digest',
 'document-identity','duplicate-row','unexpected-row','children-omits-delivery-child','children-extra-key',
 'children-duplicate-key','children-empty','reader-fail-complete-roster','reader-read-error',
 'body-read-no-pr-yet','body-read-via-r7-comment','body-read-line-missing') + COMMON_FAILURES
K4_ROW = ('remove-marker','plain-link','wrong-column','primary-removed','primary-substituted',
 'changed-kind','changed-owner','changed-fixed')
FIXTURES = Path(__file__).resolve().parent / 'fixtures'
# These are immutable source/plan rosters, not observed execution answers.
PINS = {
 'derived/f-cyclic-inventory.tsv':'3a382c633f79ae39bccaddcc575b1fdac9daf99ec987fee3d39f46a3d4ffb11b',
 'derived/f-case-table.tsv':'30c5aba96f1eecd87a48b042156910d4edc8e9a2ce006f0a23b1400085be6763',
 'derived/f-lazyopaque-targets.tsv':'ba20c9c177146879e8d69f08b155a9f2c6c5d43dfa3f144dac9ca39c134366a7',
 'derived/b-compare-runs.tsv':'fd45a6ce84774a0bea20ba12a5d7b4f9a7d50c5ed707f34d72ee17c216245e60',
 'derived/b-consumer-unit-names.json':'de3120b9bd703e6660ccc9396beccd4bfcc4ea2833f815118678846541e0bce9',
 'derived/inherited-conflicts.tsv':'6c07957f9496ab3a597d907d7f8a62707cf39431eba56659f95ec1d73066aacc',
 'derived/o-f-name-status.txt':'3ebcaba2932f3eed9cee77bb9aff31e1f4aa08e9484897055f20af68338d8298',
 'derived/o-f-hunks.json':'80f60124cb2692a957282f728cbb374b6058a94ee558fa1663a24bd8185da5cb',
 'derived/kit-v7-mutants.tsv':'d3967d084d273366c5be9026585b21afaeeb62337ac71685b9f50a4833cd12dd',
 'derived/o-g-hunks.json':'966d8ce4518d1245c6f91bbcca31b7967f9c89a5194d5c3bbef87f3ca7bb789e',
 'derived/g-crafted-refusals.txt':'99aa8c56dbd4057214f7af1cfdfce6886b1e72e23ceb52c0c776a3f523dd2fff',
 'derived/kit-v17-mutants.tsv':'665c8e84713bbf64991828c1bf088f55768d86f01b7df249642b9c968592579a',
 'derived/kit-v17-unit-rows.json':'69a450845c40fb420a0ac633159d1c4b88c07b715cbdb53ab6ab601ecea7e06f',
 'derived/b-inherited-ls-tree.txt':'e6f28bdb993c3c3fdee11a00ab2eb081338cbb0d4256d911b20429a94cf3f29d',
 'baseline-content/source-ls-tree.txt':'e891d16234cf832a1a2686de36bb6f8a5d0e6a316f11ed3e57a16575d3762c88',
 'baseline-content/source-g-ls-tree.txt':'939d7be792e27fdb12f5f7f586a713db59fbd500e7b0483226505ec23e421edb',
 'audited-reaching-map/misc-support-cases.tsv':'69fa0b574819dc9441ffa828f0e0b343b0ec362bcc1f62c1713dd7b53dcd4edd',
 'audited-reaching-map/misc-support-roster.json':'f462acfca4f2e1947ca7832651946b1ca0852f048ddbabf34bfe0787a0bb8735',
 'audited-reaching-map/audited-reaching-map.json':'15ecff1d6a8353af448c96973e7c59285f3627c47647fca8cb773d337ddbd42b',
 'baseline-carriage/parents.txt':'6705a3d39275f0e4f5813d95e5ce3971ec27d2c341dbf07483bd697b17e75960',
 'baseline-carriage/baseline-carriage-roster.json':'7b10f1f75921b1c0e0462d412e9ed846dc86749bc76dcfb85bcb87b54443229b',
 'consumer/proposed-cases-roster.json.gz':'c2987accd28eeab7b9ffdd830822bbab5e7fed7f6f49226f09df11df555efb16',
 'consumer/existing-controls-roster.json':'2d545f15ff9d5c34577d123d494c2911e779fa02669d9d1d92177e0baf9c5ce3',
 'consumer/execution-plan.json':'78a5a2464e20ed85453750daead8a29195285f86cf9cfff9f5bde99ab00b9569',
 'audit/historical-object-gap-v1.json':AUDIT_SHA256,
 'catalog/placement-selector-completeness-v2.json':'1e718ca9111e6b22ade6199d6058cad6aa504e16ce7a2d5d39d0dcc92388a911',
 'catalog/bet2469-kit-v7-inventory.tsv':'c6049ba7a629703b9551a59547dd9daa75b4ee38fdf7d9eaceb7dfafd5b42fc4',
 'catalog/bet2483-kit-v17-inventory.tsv':'b5bd5b66c1e54735c4dfed83eab19e12c6c5e0848b8419caa1add4c1da3a42b3',
 'catalog/bet2469-kit-v7-geninventory-h1-targets.py.txt':'db1ceda81eb8a92ea5f2d31a9a2f9c0796db41ffd42bdc7cd45b0f5274919207',
 'catalog/bet2483-kit-v17-r1judge-h1-targets.py.txt':'bd2f7bf7f0514afa3cec13220c9f3f304e4447085f108fe13103a2a6ffa2282f',
 # The public excerpt of the three selected rows of the REGISTER_SHA256 document (MANIFEST provenance).
 'register/spec-v1268-rows.md':'29eed393217a0952f79868ed0cab0d4683fe5dcc1f38140bb9a9cb26b9ebd757'}

# The complete private originals: logical fixture path -> (bytes, SHA-256). The public tree never holds them.
CATALOG_ORIGINALS = {
 'catalog/expanded-release-baseline-v2.json':(375830,'5658ed5a636a62db7e7357830947f69f091bd3a693679adcc66d70500a292efc'),
 'catalog/expanded-release-candidate-v3.json':(769539,'ae18d22f30fae589a944869db11de6801b48c2166ef1830cee65cf700dd415e2'),
 'catalog/original-assertion-targets-v4.json':(936742,'dc21c5c3df410c307854cf0b102d6f38710baf1b4600ba75417bdbc8c0a644b0')}
# Public-CI test context, empty in every ordinary import and CLI run. A test sets it on its own fresh module
# instance: logical original path -> (path under FIXTURES, bytes, SHA-256) of that original's reviewed public
# projection. An entry authenticates the projection alone, never as the original, and a missing or damaged
# projection never falls back to the original path.
CATALOG_FIXTURES = {}


class RecordError(Exception):
    def __init__(self, reason):
        self.reason = reason
        super().__init__(reason)


READ_ERRORS = (RecordError,OSError,ValueError,KeyError,TypeError,AttributeError,IndexError,
               RuntimeError,zlib.error,StopIteration,AssertionError,ImportError,SystemExit,
               subprocess.SubprocessError)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def _bytes(path):
    try:
        return Path(path).read_bytes()
    except FileNotFoundError as exc:
        raise RecordError('missing ' + str(path)) from exc
    except OSError as exc:
        raise RecordError('unreadable ' + str(path) + ': ' + str(exc)) from exc


def _text(data, label):
    try:
        return data.decode('utf-8')
    except UnicodeError as exc:
        raise RecordError('unreadable ' + str(label)) from exc


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise RecordError('contradictory duplicate key ' + key)
        result[key] = value
    return result


def _json(data, label='JSON'):
    text = _text(data, label) if isinstance(data, bytes) else data
    if not text.strip():
        raise RecordError('empty ' + str(label))
    try:
        return json.loads(text, object_pairs_hook=_pairs,
                          parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))
    except (ValueError,TypeError,RecursionError) as exc:
        raise RecordError('malformed ' + str(label) + ': ' + str(exc)) from exc


def _source_identity(name):
    """Where one logical source lives (a path under FIXTURES) and the size/hash that authenticate its bytes."""
    if name in CATALOG_FIXTURES:
        return CATALOG_FIXTURES[name]
    if name in CATALOG_ORIGINALS:
        return (name,)+CATALOG_ORIGINALS[name]
    return name,None,PINS[name]


def _frozen(name):
    path,size,digest = _source_identity(name)
    raw = _bytes(FIXTURES / path)
    if sha256(raw) != digest or (size is not None and len(raw) != size):
        raise RecordError('source authentication ' + path)
    if name.endswith('.gz'):
        raw = gzip.decompress(raw)
    return _text(raw, name)


def _source_json(name):
    return _json(_frozen(name), name)


def _tsv(name, fieldnames=None):
    return list(csv.DictReader(io.StringIO(_frozen(name)), fieldnames=fieldnames, delimiter='\t'))


def release_parents(h):
    """The one protected C parent constructor (plan v52): published B's 37 ordered parents, read from the
    authenticated frozen baseline-carriage/parents.txt, then the one port H (zero-based index 37), then
    VM_MEMBER (index 38).

    _bundle_expected, validate_flat_parents, the full-suite source export and the publication checks take C's
    ordered parents only from it: no expectation, header or caller adds, drops, reorders or substitutes a member.
    """
    return _frozen('baseline-carriage/parents.txt').splitlines()+[h,VM_MEMBER]


def expanded_roster(role):
    """Full ordered source rows of the authenticated B1393/C2486 catalog; every read re-authenticates its bytes."""
    if role not in ('baseline','candidate'):
        raise ValueError('unknown role '+str(role))
    name = {'baseline':'expanded-release-baseline-v2.json',
            'candidate':'expanded-release-candidate-v3.json'}[role]
    return _source_json('catalog/'+name)['rows']


def original_assertion_targets():
    """All ordered source-map rows, including metadata and repeated target memberships."""
    return _source_json('catalog/original-assertion-targets-v4.json')['rows']


def _same(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    return a == b


def _inventory(name, observed, expected):
    counts = collections.Counter(observed)
    want = set(expected)
    findings = [name + ' missing ' + str(k) for k in expected if k not in counts]
    findings += [name + ' duplicate ' + str(k) for k, n in counts.items() if n > 1]
    findings += [name + ' unexpected ' + str(k) for k in counts if k not in want]
    return findings


def _ordered_source_rows(name, rows, expected_keys, identity_fields):
    """Check typed row identities before counting or comparing their source order."""
    if type(rows) is not list:
        return [name+' malformed rows'],[]
    findings,entries = [],[]
    for index,row in enumerate(rows):
        if type(row) is not dict:
            findings.append(name+' malformed row '+str(index+1))
            continue
        invalid = [field for field in identity_fields
                   if type(row.get(field)) is not str or not row[field]]
        if invalid:
            findings += [name+' malformed row '+str(index+1)+' '+field for field in invalid]
            continue
        key = '/'.join(row[field] for field in identity_fields)
        entries.append((key,row))
        if index < len(expected_keys) and key != expected_keys[index]:
            findings.append(name+' order '+str(index+1)+' expected '+expected_keys[index]+' got '+key)
    findings += _inventory(name,[key for key,_ in entries],expected_keys)
    return findings,entries


def _lazy_key(r):
    return '{group}/{selection}/{mutation}/j{j}/{debug}'.format(**r)


def consumer_keys(proposed_roster, existing_roster, supplement_roster=None):
    proposed = [r['node'] + '[' + r['case'] + ']' for r in proposed_roster['cases']]
    if supplement_roster is not None:
        proposed += [r['node'] + '[' + r['case'] + ']' for r in supplement_roster['cases']]
    return {'proposed':proposed,
            'existing':[r['function'] + '[' + c['id'] + ']' for r in existing_roster['selectors'] for c in r['cases']]}


def manifest(name):
    if name in ('source-kept-paths','known-source-paths'):
        return [row['path'] for row in source_hunk_census()['paths'] if name=='known-source-paths' or
                row['disposition']=='kept']
    if name=='source-paths-g':
        return original_source_paths('derived/o-g-hunks.json')
    if name == 'original-assertions' or name.startswith('original-assertions:'):
        sources = (('BET-2469','catalog/bet2469-kit-v7-inventory.tsv'),
                   ('BET-2483','catalog/bet2483-kit-v17-inventory.tsv'))
        selected = [entry for entry in sources if name == 'original-assertions' or
                    name == 'original-assertions:'+entry[0]]
        if not selected:
            raise ValueError('unknown manifest '+name)
        return [issue+'/'+row['case_id'] for issue,path in selected
                for row in _tsv(path,('case_id','requirements'))]
    literal = [l.split('\t') for l in _frozen('derived/f-cyclic-inventory.tsv').splitlines()]
    primary = [r[0] for r in literal if len(r) < 3 or r[2] != 'tag-above-limit']
    behavior = [k for k in primary if k.startswith('S') and k != 'S16-vm']
    lazy = _tsv('derived/f-lazyopaque-targets.tsv')
    common = [_lazy_key(r) for r in lazy if r['group'] in ('o','p','t','u')]
    support = _tsv('audited-reaching-map/misc-support-cases.tsv')
    skeys = [r['script'] + '/' + r['id'] for r in support]
    scripts = list(dict.fromkeys(r['script'] for r in support))
    units = _source_json('derived/b-consumer-unit-names.json')
    roster = _source_json('baseline-carriage/baseline-carriage-roster.json')['parents']
    table = {
        'cyclic-literal':[r[0] for r in literal], 'cyclic-strict':[k for k in primary if k != 'DIFF-corpus'],
        'behavior-cyclic':behavior, 'behavior':behavior + common, 'lazy-full':[_lazy_key(r) for r in lazy],
        'lazy-common':common, 'unit-marshalScan':['UT%d' % i for i in range(1,11)], 'diff':['DIFF-corpus'],
        'python-judges':['test_' + n for n in ('growth_2_24_ok','growth_2_25_ok','growth_just_above_2_25_fails',
          'growth_2_26_fails','lookups_equal_edges_ok','lookups_edges_plus_one_fails','bytes_equal_length_ok',
          'bytes_length_plus_one_fails','bytes_length_minus_one_fails','order_growth_counter_before_step',
          'order_growth_steps_in_order','order_growth_before_lookups','order_lookups_in_run_order','c6_linear_not_run')],
        'honest-fixtures':['chaldep/ClC4.v','lazyu/Dep.v'] + ['src/' + n + '.v' for n in
          ('C2','C4','C5','C5s','ClC2','ClC4','ClC5','ClC5s','ClX','Swap','UseSwap','X')] + ['swapj/Swap.v'],
        'compare':[r['key'] for r in _tsv('derived/b-compare-runs.tsv')],
        'forge':['parray-630','rocq-22760','rocq-fdelta-sealed','rocq-fdelta-sealedac','rocq-private-functor',
          'rocq-private-include','rocqchk-alias-label','rocqchk-register-type','rocqchk-repeated-label'],
        'support-records':skeys, 'support-scripts':scripts,
        'support-fixed-log':[k for k,r in zip(skeys,support) if r['kind'] == 'fixed-log policy assertion'],
        'support-checker':[k for k,r in zip(skeys,support) if r['kind'] != 'fixed-log policy assertion'],
        'kernel-bug-pairs':list(KERNEL_BUGS), 'consumer-misc-logs':list(CONSUMER_MISC_LOGS),
        'vo_relevance-files':list(VO_FILES), 'source-paths':[l.split('\t')[1] for l in _frozen('derived/o-f-name-status.txt').splitlines()],
        'parent-reports-baseline':[r['parent'] for r in roster], 'parent-reports-candidate':[r['parent'] for r in roster],
        'verify-baseline':['baseline/verify'], 'verify-candidate':['candidate/verify'],
        'baseline-positive':[r['parent'] for r in roster if r['class'] == 'positive'],
        'baseline-non-positive':[r['parent'] for r in roster if r['class'] == 'non-positive'],
        'parent-record-labels':list(PARENT_LABELS), 'k2-items':['k2/%d' % i for i in range(1,10)],
        'k3-items':['k3/%d' % i for i in range(1,8)]}
    if name.startswith('case-table-'):
        return [r['name'] for r in _tsv('derived/f-case-table.tsv') if r['limit'] == name.rsplit('-',1)[1]]
    if name.startswith('support:'):
        return [k for k in skeys if k.startswith(name[8:] + '/')]
    if name.startswith('consumer:'):
        return list(units[name[9:]]['names'])
    if name.startswith('scanner-'):
        return consumer_keys(_source_json('consumer/proposed-cases-roster.json.gz'),
                             _source_json('consumer/existing-controls-roster.json'))[name[8:]]
    if name.startswith('audit-historical-'):
        entries = audit_historical_entries(_frozen('audit/historical-object-gap-v1.json').encode(), AUDIT_SHA256)
        return ([e['problem'] for e in entries] if name.endswith('problems') else
                [json.dumps(e['finding'], sort_keys=True) for e in entries])
    if name not in table:
        raise ValueError('unknown manifest ' + name)
    return list(table[name])


def validate_inventory(name, observed_keys):
    return _inventory(name, observed_keys, manifest(name))


def validate_expanded_roster(role, rows):
    """Static ordered key/path/kind/stage/runtime identity, not a native execution verdict."""
    if role not in ('baseline','candidate'):
        return ['expanded roster unknown role '+str(role)]
    source = expanded_roster(role)
    expected = {row['key']:row for row in source}
    label = 'expanded roster '+role
    findings,entries = _ordered_source_rows(label,rows,[row['key'] for row in source],('key',))
    for key,row in entries:
        if key not in expected:
            continue
        for field in ('path','kind','stage','runtime_profile'):
            if not _same(row.get(field),expected[key][field]):
                findings.append(label+' '+key+' '+field+' mismatch')
    return findings


def validate_original_assertion_map(rows):
    """Static inventory/map integrity and candidate target resolution, not runtime judgment."""
    source = original_assertion_targets()
    expected = {row['issue']+'/'+row['case_id']:row for row in source}
    candidate = {row['key']:row for row in expanded_roster('candidate')}
    findings,entries = _ordered_source_rows('original assertion',rows,manifest('original-assertions'),
                                           ('issue','case_id'))
    for identity,row in entries:
        if identity not in expected:
            continue
        target = expected[identity]
        label = 'original assertion '+identity
        for field,value in target.items():
            if field == 'expanded_assertions':
                continue
            if field not in row or not _same(row[field],value):
                findings.append(label+' '+field+' expected '+repr(value)+' got '+repr(row.get(field)))
        findings += [label+' unexpected field '+str(field) for field in row if field not in target]
        targets = target['expanded_assertions']
        target_by_key = {entry['key']:entry for entry in targets}
        problems,observed = _ordered_source_rows(label+' expanded_assertions',row.get('expanded_assertions'),
                                                [entry['key'] for entry in targets],('key',))
        findings += problems
        for key,entry in observed:
            if key in target_by_key:
                for field,value in target_by_key[key].items():
                    if not _same(entry.get(field),value):
                        findings.append(label+' '+key+' '+field+' mismatch')
                findings += [label+' '+key+' unexpected field '+str(field)
                             for field in entry if field not in target_by_key[key]]
            if key not in candidate:
                findings.append(label+' unresolved target '+key)
                continue
            for field in ('stage','runtime_profile'):
                if not _same(entry.get(field),candidate[key][field]):
                    findings.append(label+' '+key+' candidate '+field+' mismatch')
    return findings


def cyclic_source_findings(roster, mapping):
    """Independent native-table completeness: neither submitted mappings nor aggregate counts define names."""
    if type(roster) is not list or type(mapping) is not list:
        return ['cyclic placement malformed roster/map']
    table = [row for row in _tsv('derived/f-case-table.tsv') if row['limit']=='245' and row['id']!='DIFF-corpus']
    roster_keys = [row.get('key') for row in roster if type(row) is dict]
    by_original = {row['case_id']:row for row in mapping
                   if type(row) is dict and row.get('issue')=='BET-2469' and type(row.get('case_id')) is str}
    expected = list(dict.fromkeys('CY/'+row['id'] for row in table))+['CY/C6-linear']
    expected += ['CY/'+row['name'] for row in table if row['name']!=row['id']]
    findings = _inventory('cyclic placement roster',[key for key in roster_keys if isinstance(key,str) and key.startswith('CY/')],expected)
    for row in table:
        key = 'CY/'+row['name']
        targets = by_original.get(row['id'],{}).get('expanded_assertions',[])
        if type(targets) is not list or sum(type(t) is dict and t.get('key')==key for t in targets)!=1:
            findings.append('cyclic placement map missing/duplicate BET-2469/'+row['id']+' '+key)
    return findings


def original_assertion_projection(profile):
    """Derive two child-qualified projections from collected judgments, retaining every shared membership."""
    rows = profile.get('rows',[])
    by_key = {}
    for row in rows:
        key = row['key']
        if key in by_key:
            raise RecordError('duplicate original raw judgment '+key)
        by_key[key] = row
    result = {'BET-2469':[],'BET-2483':[]}
    fields = ('key','status','reason','raw_outputs','run_bindings')
    for source in original_assertion_targets():
        entry = copy.deepcopy(source)
        judgments = []
        for target in source['expanded_assertions']:
            key = target['key']
            if key not in by_key:
                raise RecordError('missing original raw judgment '+key)
            row = by_key[key]
            judgments.append({field:copy.deepcopy(row.get(field)) for field in fields})
        entry['judgments'] = judgments
        entry['status'] = 'ok' if all(row['status']=='ok' for row in judgments) else 'fail'
        result[source['issue']].append(entry)
    return result


def validate_original_assertions(facts, expected):
    """Validate source predicates AND actual ordered raw judgments; original projections are not R1 rosters."""
    projection = facts.get('original_assertions')
    if type(projection) is not dict or set(projection)!={'BET-2469','BET-2483'}:
        return ['original assertion missing/malformed child projections']
    findings,combined = [],[]
    sources = original_assertion_targets()
    for issue in ('BET-2469','BET-2483'):
        rows = projection[issue]
        problems,entries = _ordered_source_rows('original assertion '+issue,rows,
            manifest('original-assertions:'+issue),('issue','case_id'))
        findings += problems
        combined += [row for _,row in entries]
    static = [{field:value for field,value in row.items() if field not in ('judgments','status')} for row in combined]
    findings += validate_original_assertion_map(static)
    findings += cyclic_source_findings(expanded_roster('candidate'),static)
    profiles = facts.get('profiles')
    profile = profiles.get('candidate') if type(profiles) is dict else None
    raw = profile.get('rows') if type(profile) is dict else None
    if (type(raw) is not list or any(type(row) is not dict or type(row.get('key')) is not str for row in raw)):
        return findings+['original assertion missing/malformed candidate raw judgments']
    findings += validate_r1_rows(profile,expected)
    findings += ['original assertion binding '+field for field in
                 identity_findings('candidate',profile.get('bindings',{}),expected,exact=False)]
    raw_by_key = {}
    for row in raw:
        if type(row) is dict and type(row.get('key')) is str:
            raw_by_key.setdefault(row['key'],[]).append(row)
    frozen = {row['issue']+'/'+row['case_id']:row for row in sources}
    for row in combined:
        identity = row['issue']+'/'+row['case_id']
        source = frozen.get(identity)
        if source is None:
            continue
        label = 'original assertion '+identity
        targets = [target['key'] for target in source['expanded_assertions']]
        problems,judgments = _ordered_source_rows(label+' judgment',row.get('judgments'),targets,('key',))
        findings += problems
        if row.get('status')!='ok':
            findings.append(label+' failed/partial status')
        for key,judgment in judgments:
            actual = raw_by_key.get(key,[])
            if len(actual)!=1:
                findings.append(label+' missing/duplicate raw judgment '+key)
                continue
            for field in ('status','reason','raw_outputs','run_bindings'):
                if not _same(judgment.get(field),actual[0].get(field)):
                    findings.append(label+' '+key+' raw judgment '+field+' mismatch')
            if judgment.get('status')!='ok':
                findings.append(label+' '+key+' failed/partial judgment')
            if type(judgment.get('reason')) is not str:
                findings.append(label+' '+key+' missing judgment reason')
            if type(judgment.get('raw_outputs')) is not list or not judgment['raw_outputs']:
                findings.append(label+' '+key+' missing raw_outputs')
            if type(judgment.get('run_bindings')) is not dict or not judgment['run_bindings']:
                findings.append(label+' '+key+' missing run_bindings')
                continue
            for identifier,binding in judgment['run_bindings'].items():
                profile_name = binding.get('build_profile') if type(binding) is dict else None
                try:
                    reference = original_reference_findings(facts,expected,key,identifier,binding,judgment)
                    if reference is not None:
                        errors = reference
                    else:
                        want = _profile_expectation(expected,'candidate',profile_name) if 'build_profiles' in expected else expected
                        errors = identity_findings('candidate',binding,want,exact=False)
                except (RecordError,TypeError,AttributeError) as exc:
                    errors = [exc.reason if isinstance(exc,RecordError) else 'malformed run identity']
                findings += [label+' '+key+' run '+str(identifier)+' binding '+field for field in errors]
            for output in judgment['raw_outputs'] if type(judgment.get('raw_outputs')) is list else ():
                if (type(output) is not dict or set(output)!={'capture','output','sha256'} or
                        type(output.get('capture')) is not str or output['capture'] not in judgment['run_bindings'] or
                        type(output.get('output')) is not str or not output['output'] or
                        not _identity_type_ok('source_sha256',output.get('sha256'))):
                    findings.append(label+' '+key+' malformed raw_outputs')
    findings += ['original assertion '+finding for finding in validate_composition_applicability(facts,expected)]
    return findings


def _immutable_descriptor(value):
    return (type(value) is dict and set(value)=={'ref','sha256'} and
            _identity_type_ok('source_sha256',value.get('sha256')) and type(value.get('ref')) is str and
            re.fullmatch(r'(?:dispatch://BET-[1-9][0-9]*/artifact/[A-Za-z0-9._-]+@v[1-9][0-9]*|'
                         r'gs://[^/#\s]+/[^#\s]+#[1-9][0-9]*)',value['ref']) is not None)


FULL_SUITE_CONTROLS = tuple('full-suite-'+name for name in (
    'wrong-source','wrong-tree','wrong-parents','source-archive','reduced-build','wrong-binary',
    'disabled-subsystem','unit-noop','partial-selection','empty-inventory','missing-target',
    'missing-checker-stage','stale-logs','unexplained-omission','nonzero-status','hidden-failure',
    'unit-failure','missing-receipt','empty-output','silent-zero','job-incomplete','truncated-output',
    'unbound-ci','judgment-missing','judgment-producer','judgment-stale-receipt-hash',
    'implementer-receipt-substituted','selected-receipt-mismatch','rerun-review-stale',
    'judgment-negative','judgment-other-composition','deadline','cancelled','oom','running'))
FULL_SUITE_IDENTITIES = ('H','C','C_tree','C_parents','source_sha256','tests_sha256','tests_generation','image','ocaml')
FULL_SUITE_JUDGMENT = ('source_export','build','configuration','inventory','binary_sha256','omissions')
FULL_SUITE_MAIN = ('rocq-runtime.install','coq-core.install','rocq-core.install',
                   'coqide-server.install','rocq-devtools.install')


def _full_suite_object(value, fields, label):
    if type(value) is not dict or set(value)!=set(fields):
        raise RecordError('full-suite malformed '+label+' fields')
    return value


def _full_suite_strings(value, label, empty=False):
    if (type(value) is not list or (not empty and not value) or
            any(type(item) is not str or not item for item in value)):
        raise RecordError('full-suite malformed '+label)
    return value


def _full_suite_output(spec, outputs, label, allow_empty=False, path=None):
    """Authenticate retained native bytes, not a log total or a producer's success flag."""
    _full_suite_object(spec,('ref','sha256','bytes'),label)
    if (not _immutable_descriptor({key:spec[key] for key in ('ref','sha256')}) or
            type(spec['bytes']) is not int or spec['bytes']<0):
        raise RecordError('full-suite malformed '+label+' descriptor')
    raw = outputs.get(path) if path is not None else outputs.get(spec['sha256'])
    if type(raw) is not bytes or len(raw)!=spec['bytes'] or sha256(raw)!=spec['sha256']:
        raise RecordError('full-suite missing/contradictory '+label+' raw output')
    if not allow_empty and not raw.strip():
        raise RecordError('full-suite empty '+label+' raw output')
    return _text(raw,label)


def _full_suite_make_targets(raw, variables):
    """Resolve primary/companion obligations from C's frozen Make database, never a category/count guess."""
    text = _text(raw,'full-suite resolved Make data')
    rules,recipes,observed = {},{},{}
    current = []
    for line in text.splitlines():
        if line.startswith('\t'):
            for target in current:
                recipes.setdefault(target,[]).append(line)
            continue
        assignment = re.fullmatch(r'([A-Z_]+)\s*:?=\s*(.*)',line)
        if assignment:
            current = []
            if assignment[1] in variables and type(variables[assignment[1]]) is list:
                if assignment[1] in observed:
                    raise RecordError('full-suite duplicate resolved Make variable '+assignment[1])
                observed[assignment[1]] = assignment[2].split()
        rule = re.fullmatch(r'([^\s#:=][^:=]*):(?:\s+(.*))?',line)
        if rule:
            current = [target.removeprefix('./') for target in rule[1].split()]
            for target in current:
                if '%' not in target:
                    rules.setdefault(target,[]).extend((rule[2] or '').split())
    for name,value in variables.items():
        if type(value) is list and name not in ('primitive_wildcard','inherited_profiles'):
            if not _same(observed.get(name),value):
                raise RecordError('full-suite resolved Make variable mismatch '+name)
    found,seen = {},set()
    def visit(target):
        target = target.removeprefix('./')
        if target in seen or target=='|':
            return
        seen.add(target)
        if target.endswith('.log'):
            recipe = '\n'.join(recipes.get(target,()))
            if not recipe:
                raise RecordError('full-suite missing resolved primary recipe '+target)
            # The native checker recipe writes this side-effect log; success need not put a marker in it.
            checked = '.chk.log' in recipe
            if checked and not target.endswith('.v.log'):
                raise RecordError('full-suite unknown companion recipe '+target)
            found[target] = target.removesuffix('.v.log')+'.chk.log' if checked else None
        else:
            for prerequisite in rules.get(target,()):
                visit(prerequisite)
    for subsystem in variables['SUBSYSTEMS']:
        visit(subsystem)
    return found


def _full_suite_path(path):
    if (type(path) is not str or '\0' in path or
            any(part in ('','.','..','.git') for part in path.split('/'))):
        raise RecordError('full-suite-source-archive malformed extracted file path')
    return path


def _full_suite_tree(files, full):
    """Recompute Git's tree object graph, including directory ordering, file modes and path conflicts."""
    if type(files) is not dict or not files:
        raise RecordError('full-suite-source-archive malformed file manifest')
    nested = {}
    for path,entry in files.items():
        _full_suite_path(path)
        _full_suite_object(entry,('mode','blob','bytes','sha256') if full else ('mode','blob'),'extracted file')
        if (entry['mode'] not in ('100644','100755','120000') or not _identity_type_ok('C',entry['blob']) or
                (full and (type(entry['bytes']) is not int or entry['bytes']<0 or
                           not _identity_type_ok('source_sha256',entry['sha256'])))):
            raise RecordError('full-suite-source-archive malformed extracted file')
        node = nested
        *parents,leaf = path.split('/')
        for part in parents:
            if part in node and type(node[part]) is not dict:
                raise RecordError('full-suite-source-archive file/directory conflict')
            node = node.setdefault(part,{})
        if leaf in node:
            raise RecordError('full-suite-source-archive file/directory conflict')
        node[leaf] = (entry['mode'],entry['blob'])
    def tree(node):
        body = bytearray()
        for name,value in sorted(node.items(),key=lambda item:os.fsencode(item[0])+(b'/' if type(item[1]) is dict else b'')):
            mode,digest = ('40000',tree(value)) if type(value) is dict else value
            body.extend(mode.encode('ascii')+b' '+os.fsencode(name)+b'\0'+bytes.fromhex(digest))
        return hashlib.sha1(b'tree '+str(len(body)).encode('ascii')+b'\0'+body).hexdigest()
    return tree(nested)


def _full_suite_manifest(doc, kind):
    fields = ('schema_version','kind','commit','raw_commit','tree','parents','files','file_count','archive')
    _full_suite_object(doc,fields+(('selections','origin') if kind=='tests' else ()),kind+' manifest')
    if (type(doc['schema_version']) is not int or doc['schema_version']!=1 or doc['kind']!=kind or
            not _identity_type_ok('C',doc['commit']) or not _identity_type_ok('C_tree',doc['tree']) or
            type(doc['parents']) is not list or any(not _identity_type_ok('C',parent) for parent in doc['parents']) or
            type(doc['raw_commit']) is not str):
        raise RecordError('full-suite-source-archive malformed '+kind+' manifest')
    try:
        raw = base64.b64decode(doc['raw_commit'],validate=True)
        headers,separator,_ = raw.partition(b'\n\n')
        lines = headers.split(b'\n')
        trees = [line[5:].decode('ascii') for line in lines if line.startswith(b'tree ')]
        parents = [line[7:].decode('ascii') for line in lines if line.startswith(b'parent ')]
        if (not separator or not lines[0].startswith(b'tree ') or len(trees)!=1 or
                any(not _identity_type_ok('C',oid) for oid in trees+parents)):
            raise ValueError('commit headers')
    except (ValueError,UnicodeError) as exc:
        raise RecordError('full-suite-source-archive invalid raw_commit') from exc
    commit = hashlib.sha1(b'commit '+str(len(raw)).encode('ascii')+b'\0'+raw).hexdigest()
    if commit!=doc['commit'] or trees[0]!=doc['tree'] or not _same(parents,doc['parents']):
        raise RecordError('full-suite-source-archive raw_commit identity/tree/parents mismatch')
    file_tree = _full_suite_tree(doc['files'],True)
    if type(doc['file_count']) is not int or doc['file_count']!=len(doc['files']):
        raise RecordError('full-suite-source-archive malformed file_count')
    if kind=='tests':
        origin_tree = _full_suite_tree(doc['origin'],False)
        selections = _full_suite_strings(doc['selections'],'test selections')
        chosen = set()
        for selection in selections:
            _full_suite_path(selection)
            matches = {path for path in doc['origin'] if path==selection or path.startswith(selection+'/')}
            if not selection.startswith('test-suite/') or not matches or chosen & matches:
                raise RecordError('full-suite-source-archive missing/overlapping test selection')
            chosen.update(matches)
        if chosen!=set(doc['files']):
            raise RecordError('full-suite-source-archive truncated test selection')
        for path,entry in doc['files'].items():
            if not _same({key:entry[key] for key in ('mode','blob')},doc['origin'][path]):
                raise RecordError('full-suite-source-archive selected test blob mismatch')
        file_tree = origin_tree
    if file_tree!=doc['tree']:
        raise RecordError('full-suite-source-archive manifest tree mismatch')
    archive = _full_suite_object(doc['archive'],('bytes','sha256'),'source archive')
    if type(archive['bytes']) is not int or archive['bytes']<0 or not _identity_type_ok('source_sha256',archive['sha256']):
        raise RecordError('full-suite-source-archive malformed archive identity')


class _ArchiveHashReader:
    """Hash exactly the compressed bytes supplied to the tar reader, through one open stream."""
    def __init__(self, stream):
        self.stream = stream
        self.digest = hashlib.sha256()
        self.bytes = 0

    def read(self, size=-1):
        data = self.stream.read(size)
        self.digest.update(data)
        self.bytes += len(data)
        return data


def _full_suite_archive(doc, retained, units=False):
    """Verify native tar members and return (captured unit sources, outside-test-suite seek-seam paths)."""
    descriptor = doc['archive']
    if descriptor['sha256'] not in retained:
        raise RecordError('full-suite-source-archive missing retained archive')
    value = dict.__getitem__(retained,descriptor['sha256'])
    captured,seen,seek_paths = {},set(),set()
    try:
        with contextlib.ExitStack() as stack:
            raw_stream = io.BytesIO(value) if type(value) is bytes else stack.enter_context(open(value,'rb'))
            stream = _ArchiveHashReader(raw_stream)
            with tarfile.open(fileobj=stream,mode='r|gz') as archive:
                for member in archive:
                    path = _full_suite_path(member.name)
                    if path in seen or path not in doc['files']:
                        raise RecordError('full-suite-source-archive duplicate/unexpected archive member '+path)
                    seen.add(path)
                    entry = doc['files'][path]
                    collect = units and path.startswith('test-suite/unit-tests/') and path.endswith('.ml')
                    parts = [] if collect else None
                    scan = None if path.startswith('test-suite/') else _SeekSeamScan()
                    if member.issym() and member.mode==0o777 and member.size==0:
                        data,mode = os.fsencode(member.linkname),'120000'
                        size,digest,blob = len(data),sha256(data),hashlib.sha1(
                            b'blob '+str(len(data)).encode('ascii')+b'\0'+data).hexdigest()
                        if collect:
                            parts.append(data)
                        if scan is not None:
                            scan.feed(data)
                    elif member.isfile() and member.mode in (0o644,0o755) and member.size==entry['bytes']:
                        mode,size = ('100755' if member.mode==0o755 else '100644'),0
                        digest,blob = hashlib.sha256(),hashlib.sha1(b'blob '+str(member.size).encode('ascii')+b'\0')
                        with archive.extractfile(member) as source:
                            for chunk in iter(lambda:source.read(1024*1024),b''):
                                size += len(chunk)
                                digest.update(chunk)
                                blob.update(chunk)
                                if scan is not None:
                                    scan.feed(chunk)
                                if collect:
                                    parts.append(chunk)
                        digest,blob = digest.hexdigest(),blob.hexdigest()
                    else:
                        raise RecordError('full-suite-source-archive invalid archive mode/size '+path)
                    if not _same(entry,dict(mode=mode,bytes=size,sha256=digest,blob=blob)):
                        raise RecordError('full-suite-source-archive archive member mismatch '+path)
                    if scan is not None and scan.done():
                        seek_paths.add(path)
                    if collect:
                        captured[path.removeprefix('test-suite/')] = b''.join(parts)
            # tarfile may stop at its end marker before the underlying stream's EOF. Include all retained bytes.
            for _ in iter(lambda:stream.read(1024*1024),b''):
                pass
            actual = dict(bytes=stream.bytes,sha256=stream.digest.hexdigest())
            if not _same(actual,descriptor):
                raise RecordError('full-suite-source-archive archive bytes/hash mismatch')
    except (tarfile.TarError,EOFError,OSError,UnicodeError) as exc:
        raise RecordError('full-suite-source-archive unreadable archive') from exc
    if seen!=set(doc['files']):
        raise RecordError('full-suite-source-archive truncated archive')
    return captured,seek_paths


def _full_suite_sources(export, retained, receipt):
    """Authenticate native source.py commit/tree proofs, archive members, and the complete C/H test trees."""
    manifests = []
    for name,kind in (('extraction_manifest','source'),('tests_manifest','tests')):
        descriptor = export[name]
        if not _immutable_descriptor(descriptor) or descriptor['sha256'] not in retained:
            raise RecordError('full-suite-source-archive missing '+name)
        doc = _json(retained[descriptor['sha256']],'full-suite '+name)
        _full_suite_manifest(doc,kind)
        manifests.append(doc)
    source,tests = manifests
    if (source['commit']!=receipt['C'] or source['tree']!=receipt['C_tree'] or
            not _same(source['parents'],receipt['C_parents']) or
            not _same(source['archive'],dict(bytes=export['bytes'],sha256=receipt['source_sha256'])) or
            tests['commit']!=receipt['H'] or tests['archive']['sha256']!=receipt['tests_sha256']):
        raise RecordError('full-suite-source-archive source/test export mismatch')
    def test_tree(files):
        return {path:{field:entry[field] for field in ('mode','blob')} for path,entry in files.items()
                if path.startswith('test-suite/')}
    if not _same(test_tree(source['files']),test_tree(tests['origin'])):
        raise RecordError('full-suite-source-archive complete C/H test-tree mismatch')
    for path,entry in tests['files'].items():
        if not path.startswith('test-suite/') or not _same(source['files'].get(path),entry):
            raise RecordError('full-suite-source-archive selected T member mismatch '+path)
    unit_sources,seek_paths = _full_suite_archive(source,retained,units=True)
    _full_suite_archive(tests,retained)
    return source['files'],unit_sources,seek_paths


def _full_suite_documents(suite, expected, findings):
    """Authenticate the selected receipt/inventory documents. Returns (receipt, inventory, export)."""
    _full_suite_object(suite,('receipt','inventory','receipt_raw','inventory_raw','record','bindings',
                             'stdout','stderr','logs','retained','gate_topology'), 'required receipt')
    if _same(suite['receipt'],expected.get('implementer_receipt')):
        findings.append('full-suite-implementer-receipt-substituted')
    for field in ('receipt','inventory'):
        if not _immutable_descriptor(suite[field]) or type(suite[field+'_raw']) is not bytes:
            raise RecordError('full-suite missing/unreadable '+field)
        if sha256(suite[field+'_raw'])!=suite[field]['sha256']:
            raise RecordError('full-suite contradictory '+field+' hash')
    if not _same(suite['receipt'],expected.get('whole_suite_receipt')):
        findings.append('full-suite-selected-receipt-mismatch')
    receipt = _json(suite['receipt_raw'],'full-suite receipt')
    inventory = _json(suite['inventory_raw'],'full-suite inventory')
    _full_suite_object(receipt,FULL_SUITE_IDENTITIES+('schema_version','kind','status','binary_sha256',
        'build_jobs','run_id','fresh_outputs','source_export','build','configuration','inventory',
        'completions','omissions','commands','job','report'),'receipt')
    _full_suite_object(inventory,('schema_version','kind','C','source_sha256','config_sha256',
        'source_rules','resolved_make','variables','targets'),'inventory')
    for doc,kind in ((receipt,'receipt'),(inventory,'inventory')):
        if type(doc['schema_version']) is not int or doc['schema_version']!=1 or doc['kind']!='rocq-full-suite-'+kind:
            raise RecordError('full-suite unknown '+kind+' version/kind')
    receipt_types = dict(status=str,binary_sha256=dict,build_jobs=int,run_id=str,fresh_outputs=bool,
        source_export=dict,build=dict,configuration=dict,inventory=dict,completions=list,omissions=list,
        commands=list,job=dict,report=dict)
    for field,kind in receipt_types.items():
        if type(receipt[field]) is not kind or (kind in (str,dict) and not receipt[field]) or (
                field in ('completions','commands') and not receipt[field]):
            raise RecordError('full-suite malformed receipt '+field+' type')
    if receipt['status']!='complete' or receipt['fresh_outputs'] is not True:
        findings.append('full-suite-job-incomplete not a fresh completed run')
    for field in FULL_SUITE_IDENTITIES:
        if not _identity_type_ok(field,receipt[field]) or not _same(receipt[field],expected.get(field)):
            findings.append('full-suite binding '+field)
    if receipt['C_parents']!=release_parents(receipt['H']):
        findings.append('full-suite-wrong-parents not release_parents(H): B37, H, then the BET-2571 member')
    if receipt['C']==receipt['H']:
        findings.append('source-field-relabelled-h')
    for field in ('C','source_sha256'):
        if not _same(inventory[field],receipt[field]):
            findings.append('full-suite inventory binding '+field)
    if not _same(receipt['inventory'],suite['inventory']):
        findings.append('full-suite inventory descriptor mismatch')
    export = _full_suite_object(receipt['source_export'],
        ('C','tree','parents','archive','bytes','extraction_manifest','tests_manifest'),'source export')
    if (not _immutable_descriptor(export['archive']) or not export['archive']['ref'].startswith('gs://') or
            export['archive']['sha256']!=receipt['source_sha256'] or type(export['bytes']) is not int or
            export['bytes']<=0 or not _immutable_descriptor(export['extraction_manifest']) or
            export['C']!=receipt['C'] or export['tree']!=receipt['C_tree'] or
            not _same(export['parents'],receipt['C_parents'])):
        findings.append('full-suite-source-archive')
    return receipt,inventory,export


def _full_suite_build(suite, receipt, expected, findings):
    """Bind the complete-suite build to its independent profile. Returns (main targets, run binding)."""
    profile = expected.get('full_suite_profile')
    if type(profile) is not dict:
        raise RecordError('full-suite missing independent complete-suite-developer profile')
    binaries = profile.get('binary_sha256')
    if (not _identity_type_ok('binary_sha256',binaries) or
            not {'rocq','rocqchk','timelog2html'}<=set(binaries) or
            not _same(receipt['binary_sha256'],binaries)):
        findings.append('full-suite-wrong-binary')
    binding = suite['bindings']
    for field in FULL_SUITE_IDENTITIES+('binary_sha256',):
        want = binaries if field=='binary_sha256' else expected.get(field)
        if type(binding) is not dict or not _same(binding.get(field),want):
            findings.append('full-suite actual run binding '+field)
    build = _full_suite_object(receipt['build'],('profile','recipe_source','runtime_identity','main_targets',
                                               'installed_targets','timelog2html'),'build')
    if (build['profile']!='complete-suite-developer' or binding.get('build_profile')!=build['profile'] or
            not _recipe_source_ok(build['recipe_source'],build['profile']) or
            not _runtime_identity_ok(build['runtime_identity'])):
        findings.append('full-suite-reduced-build profile')
    for field in ('recipe_source','runtime_identity'):
        if not _same(build[field],profile.get(field)) or not _same(binding.get(field),build[field]):
            findings.append('full-suite build '+field)
    main = _full_suite_strings(build['main_targets'],'MAIN_TARGETS')
    installed = _full_suite_strings(build['installed_targets'],'installed targets')
    if not set(FULL_SUITE_MAIN)<=set(main) or set(main)!=set(installed) or len(installed)!=len(set(installed)):
        findings.append('full-suite-reduced-build missing server/plugins/devtools install')
    tool = _full_suite_object(build['timelog2html'],('path','target','sha256'),'timelog2html')
    if (tool['path']!='_build/install/default/lib/rocq-devtools/timelog2html' or
            tool['target']!='_build/default/dev/bench/rocqtimelog2html.exe' or
            tool['sha256']!=binaries.get('timelog2html')):
        findings.append('full-suite-wrong-binary timelog2html resolution')
    return main,binding


def _full_suite_configuration(receipt, inventory, main, findings):
    """Check the inherited Make configuration and C selection. Returns (config, variables, subsystems)."""
    config = _full_suite_object(receipt['configuration'],
        ('MAKEFLAGS','generated','rocq','effective_flags','libraries'),'configuration')
    if (type(config['MAKEFLAGS']) is not str or
            re.search(r'(?:^|\s)(?:MAIN_TARGETS|SUBSYSTEMS|VSUBSYSTEMS|UNIT_TESTS|INTERACTIVE|COMPLEXITY)\s*=|'
                      r'(?:^|\s)DISABLED_SUBSYSTEMS\s*=\S+|(?:^|\s)(?:--just-print|--dry-run|--question|--touch|-[a-zA-Z]*[nqt][a-zA-Z]*)(?:\s|$)|'
                      r'^\s*[a-zA-Z]*[nqt][a-zA-Z]*(?:\s|$)',
                      config['MAKEFLAGS']) or type(config['effective_flags']) is not dict or
            any(name in config['effective_flags'] for name in
                ('MAIN_TARGETS','SUBSYSTEMS','VSUBSYSTEMS','UNIT_TESTS','INTERACTIVE','COMPLEXITY','profile'))):
        findings.append('full-suite partial/reduced inherited Make configuration')
    for name in ('generated','rocq'):
        if not _immutable_descriptor(config[name]):
            findings.append('full-suite missing configuration '+name)
    if inventory['config_sha256']!=config['generated'].get('sha256'):
        findings.append('full-suite configuration inventory mismatch')
    libraries = _full_suite_object(config['libraries'],('ounit2','yojson','camlzip','zlib'),'libraries')
    for name,library in libraries.items():
        _full_suite_object(library,('version','path','sha256'),name+' dependency')
        if (type(library['version']) is not str or not library['version'] or
                type(library['path']) is not str or not library['path'] or
                not _identity_type_ok('source_sha256',library['sha256']) or
                (name in ('ounit2','yojson','camlzip') and
                 library['version']!={'ounit2':'2.2.7','yojson':'2.2.2','camlzip':'1.11'}[name])):
            findings.append('full-suite dependency '+name)
    variables = _full_suite_object(inventory['variables'],('SUBSYSTEMS','VSUBSYSTEMS','DISABLED_SUBSYSTEMS',
        'INTERACTIVE','UNIT_TESTS','COMPLEXITY','primitive_wildcard','MAIN_TARGETS','overrides','inherited_profiles'),
        'resolved Make variables')
    for name,value in variables.items():
        if name!='overrides':
            _full_suite_strings(value,name,empty=name in ('DISABLED_SUBSYSTEMS','COMPLEXITY','inherited_profiles'))
    if variables['DISABLED_SUBSYSTEMS'] or variables['overrides']!={} or variables['inherited_profiles']:
        findings.append('full-suite-disabled-subsystem selection override/profile')
    if variables['UNIT_TESTS']!=['unit-tests'] or variables['INTERACTIVE']!=['interactive']:
        findings.append('full-suite-unit-noop interactive/unit default changed')
    primitive = variables['primitive_wildcard']
    if any(not re.fullmatch(r'primitive/[^/\s]+',name) for name in primitive):
        findings.append('full-suite invalid C primitive wildcard expansion')
    vsubsystems = ('prerequisite success failure bugs bugs-nocoqchk output output-coqtop output-modulo-time'.split()+
        variables['INTERACTIVE']+variables['COMPLEXITY']+['modules','stm','coqdoc','ssr']+primitive+['ltac2','coqchk'])
    subsystems = list(dict.fromkeys(vsubsystems+['misc','ide','ide','coqchk','output-coqchk','coqwc',
        'coq-makefile','precomputed-time-tests','tools']+variables['UNIT_TESTS']))
    if (list(dict.fromkeys(variables['VSUBSYSTEMS']))!=vsubsystems or
            list(dict.fromkeys(variables['SUBSYSTEMS']))!=subsystems or variables['MAIN_TARGETS']!=main):
        findings.append('full-suite-partial-selection C resolved subsystems')
    return config,variables,subsystems


def _full_suite_retained_sources(suite, receipt, inventory, export, config, findings):
    """Authenticate source/config/Make evidence. Returns (retained, source_files, unit_sources, seek_paths)."""
    retained = suite['retained']
    if not isinstance(retained,dict):
        raise RecordError('full-suite missing retained Make/source/config evidence')
    for descriptor in (inventory['source_rules'],inventory['resolved_make'],config['generated'],config['rocq'],
                       export['extraction_manifest']):
        if not _immutable_descriptor(descriptor) or descriptor['sha256'] not in retained:
            findings.append('full-suite missing retained source/config/Make evidence')
    source_files,unit_sources,seek_paths = _full_suite_sources(export,retained,receipt)
    return retained,source_files,unit_sources,seek_paths


def _full_suite_seek_seam(facts, expected, seek_paths):
    """Apply the shared rule to authenticated C bytes, then cross-check the recipe's source row."""
    findings = validate_seek_seam_exclusion({'seek_seam':{'paths':sorted(seek_paths)}},expected)
    row = facts.get('seek_seam')
    if type(row) is dict and type(row.get('paths')) is list and all(type(p) is str for p in row['paths']):
        declared = {p for p in row['paths'] if not p.startswith('test-suite/')}
        findings += ['seek-seam-source-row-missing '+p for p in sorted(seek_paths-declared)]
        findings += ['seek-seam-source-row-extra '+p for p in sorted(declared-seek_paths)]
    return findings


def _full_suite_inventory(inventory, retained, source_files, variables, findings):
    """Match the C Make rules and resolved targets to the selected inventory. Returns (selected, entries)."""
    if source_files.get('test-suite/Makefile',{}).get('sha256')!=inventory['source_rules']['sha256']:
        findings.append('full-suite-source-archive C Make rules mismatch')
    resolved = retained.get(inventory['resolved_make'].get('sha256'))
    selected = _full_suite_make_targets(resolved,variables)
    targets = inventory['targets']
    problems,entries = _ordered_source_rows('full-suite target',targets,
        [row.get('target') for row in targets] if type(targets) is list else [],('target',))
    findings += problems
    if not entries:
        findings.append('full-suite-empty-inventory')
    if {key for key,_ in entries}!=set(selected):
        findings.append('full-suite-partial-selection resolved target inventory mismatch')
    return selected,entries


def _full_suite_failed(text):
    return re.search(r'Error!|==========> FAILURE <==========|^\s*(?:FAILED(?:\s|$)|FAILURES\s*$)|'
                     r'TEST (?:FAILED|DID NOT SUCCEED):',text,re.M) is not None


FULL_SUITE_LOCATION = re.compile(
    r'\|\s*line_nb:\s*(\d+)\s*\|\s*bol_pos:\s*(\d+)\s*\|\s*line_nb_last:\s*(\d+)\s*\|'
    r'\s*bol_pos_last:\s*(\d+)\s*\|\s*bp:\s*(\d+)\s*\|\s*ep:\s*(\d+)\s*\|')


def _full_suite_unit(source, text, sources):
    """Derive the result contract from the verified C program, not a producer's Utest/standalone label."""
    code = _text(sources.get(source,b''),'full-suite unit source '+source)
    qualified = re.search(r'\bUtest\s*\.\s*run_tests\b',code)
    unqualified = re.search(r'\bopen\s+Utest\b',code) and re.search(r'\brun_tests\s+__FILE__\b',code)
    if qualified or unqualified:
        records = parse_native_unit_log(text)
        summaries = UNIT_SUMMARY.findall(text)
        return (bool(records) and len({label for label,_ in records})==len(records) and len(summaries)==1 and
                all(status=='succeeded' for _,status in records) and
                tuple(map(int,summaries[0]))==(len(records),len(records),0) and
                '==========> SUCCESS <==========' in text)
    if not re.search(r'\bif\s+res\s+then\s+exit\s+0\s+else\s+exit\s+1\b',code):
        return False
    if source=='unit-tests/parsing/lexer_recovery.ml' and 'fail lexer test passed:' in code:
        prefix = 'fail lexer test passed:'
        if not text.startswith(prefix):
            return False
        location = FULL_SUITE_LOCATION.fullmatch(text[len(prefix):].strip())
        assertions = dict(re.findall(r'\bloc\.(line_nb|bol_pos|bp|ep)\s*=\s*(\d+)',code))
        if location is None or set(assertions)!={'line_nb','bol_pos','bp','ep'}:
            return False
        observed = dict(zip(('line_nb','bol_pos','line_nb_last','bol_pos_last','bp','ep'),map(int,location.groups())))
        return all(observed[name]==int(value) for name,value in assertions.items())
    if source=='unit-tests/parsing/resumption.ml' and 'split parsing test passed:' in code:
        if not re.search(r'List\.for_all\s+\(fun t -> t = reference\)\s+tests',code):
            return False
        cases = len(re.findall(r'\bparse_n(?:_offset)?\s+\d+',code))
        sections = re.split(r'^locs\s*$',text,flags=re.M)
        if cases==0 or len(sections)!=cases+1 or sections[0].strip()!='split parsing test passed: true':
            return False
        locations = []
        for section in sections[1:]:
            rows = FULL_SUITE_LOCATION.findall(section)
            if not rows or FULL_SUITE_LOCATION.sub('',section).strip():
                return False
            locations.append(rows)
        return all(rows==locations[0] for rows in locations)
    return False


def _full_suite_targets(suite, receipt, entries, subsystems, source_files, selected, unit_sources, findings):
    """Judge each selected target's completion and logs. Returns (by_target, stdout, outputs)."""
    completions = receipt['completions']
    problems,completed = _ordered_source_rows('full-suite completion',completions,[key for key,_ in entries],('target',))
    findings += problems
    by_target = dict(completed)
    stdout,stderr = (_text(suite[field],'full-suite '+field) for field in ('stdout','stderr'))
    if not stdout.strip():
        findings.append('full-suite-empty-output')
    if not re.search(r'^\s*TEST\s+\S+',stdout,re.M):
        findings.append('full-suite-silent-zero')
    stages = {(stage,source.removeprefix('./')) for stage,source in
              re.findall(r'^\s*(TEST|CHECK)\s+(\S+)',stdout,re.M)}
    logs = suite['logs']
    if isinstance(logs,CaptureBytes):
        paths = {digest:dict.__getitem__(logs,name) for name,digest in logs.digests.items()}
        outputs = CaptureBytes(paths,{digest:digest for digest in paths})
    else:
        outputs = {sha256(raw):raw for raw in logs.values() if type(raw) is bytes}
    if _full_suite_failed(stdout+'\n'+stderr):
        findings.append('full-suite-hidden-failure')
    for key,target in entries:
        _full_suite_object(target,('target','source','subsystem','kind','checker'),'target')
        source = target['source']
        primary = (source.removesuffix('/run.sh')+'.log' if target['kind']=='run' else
                   source.removesuffix('.sh')+'.log' if target['kind']=='sh' else source+'.log')
        extension = {'v':'.v','sh':'.sh','fake':'.fake','unit':'.ml','run':'/run.sh'}.get(target['kind'])
        if (type(source) is not str or source.startswith('/') or '..' in source.split('/') or
                target['subsystem'] not in subsystems or not source.startswith(target['subsystem']+'/') or
                extension is None or not source.endswith(extension) or key!=primary or
                (target['kind']=='unit' and (not source.startswith('unit-tests/') or '/src/' in source))):
            findings.append('full-suite malformed selected target '+key)
        if 'test-suite/'+source not in source_files:
            findings.append('full-suite-source-archive selected source missing '+source)
        if target['checker']!=selected.get(key):
            findings.append('full-suite-missing-checker-stage inventory '+key)
        completion = by_target.get(key)
        if completion is None:
            continue
        _full_suite_object(completion,('target','run_id','primary','checker'),'completion')
        if completion['run_id']!=receipt['run_id']:
            findings.append('full-suite-stale-logs '+key)
        for stage,path in (('primary',key),('checker',target['checker'])):
            if path is None:
                if completion[stage] is not None:
                    findings.append('full-suite unexpected checker stage '+key)
                continue
            outcome = _full_suite_object(completion[stage],('exit','output'),stage+' stage '+key)
            if type(outcome['exit']) is not int or outcome['exit']!=0:
                findings.append('full-suite-nonzero-status '+key+'/'+stage)
            text = _full_suite_output(outcome['output'],suite['logs'],key+'/'+stage,stage=='checker',path)
            if _full_suite_failed(text):
                findings.append('full-suite-hidden-failure '+key+'/'+stage)
            marker = 'CHECK' if stage=='checker' else 'TEST'
            command_source = source.removesuffix('/run.sh') if target['kind']=='run' else source
            if (marker,command_source) not in stages:
                findings.append('full-suite missing '+stage+' command stage '+key)
            if target['kind']=='unit' and stage=='primary' and not _full_suite_unit(source,text,unit_sources):
                findings.append('full-suite-unit-failure '+key)
    return by_target,stdout,outputs


def _full_suite_omissions(receipt, config, variables, source_files, retained, by_target, findings):
    """Each omission must be an exact C conditional branch whose prerequisite is observed absent."""
    omissions = receipt['omissions']
    if type(omissions) is not list:
        raise RecordError('full-suite malformed omissions')
    conditions = []
    for omission in omissions:
        _full_suite_object(omission,('condition','branch','observed','targets','executed'),'conditional omission')
        branch = _full_suite_object(omission['branch'],('path','line','sha256','expression'),'omission branch')
        if (omission['condition'] not in ('complexity-bogomips','native-compiler','pdflatex') or
                omission['executed'] is not False or type(omission['observed']) is not dict or
                not omission['observed'] or type(branch['path']) is not str or
                not branch['path'].startswith('test-suite/') or '..' in branch['path'].split('/') or
                type(branch['line']) is not int or branch['line']<=0 or
                not _identity_type_ok('source_sha256',branch['sha256']) or
                type(branch['expression']) is not str or not branch['expression']):
            findings.append('full-suite-unexplained-omission')
        file = source_files.get(branch['path'],{})
        lines = _text(retained.get(branch['sha256'],b''),'full-suite omission branch').splitlines()
        if (file.get('sha256')!=branch['sha256'] or not 1<=branch['line']<=len(lines) or
                branch['expression'] not in lines[branch['line']-1]):
            findings.append('full-suite-unexplained-omission exact C branch mismatch')
        observed = omission['observed']
        prerequisite = {'complexity-bogomips':'bogomips','native-compiler':'native_compiler',
                        'pdflatex':'pdflatex'}.get(omission['condition'])
        if (observed.get('configuration_sha256')!=config['generated']['sha256'] or
                prerequisite not in observed or not any(_same(observed[prerequisite],value) for value in (None,False,'','no')) or
                observed.get('ocaml',receipt['ocaml'])!=receipt['ocaml']):
            findings.append('full-suite-unexplained-omission observed prerequisite/configuration mismatch')
        omitted = _full_suite_strings(omission['targets'],'omitted targets')
        if set(omitted)&set(by_target):
            findings.append('full-suite omitted target claimed as executed')
        conditions.append(omission['condition'])
    if (len(conditions)!=len(set(conditions)) or
            bool(variables['COMPLEXITY'])==('complexity-bogomips' in conditions)):
        findings.append('full-suite-unexplained-omission conditional selection')


def _full_suite_completion(suite, receipt, binding, outputs, stdout, retained, findings):
    """Bind the native commands, full report and terminal Job state to this run."""
    jobs = receipt['build_jobs']
    if type(jobs) is not int or not 1<=jobs<=16 or binding.get('build_jobs')!=jobs:
        findings.append('full-suite malformed build CPU budget')
    commands = receipt['commands']
    argv = (['ocamlfind','query','ounit2','yojson','camlzip'],['make','world','DUNEOPT=-j '+str(jobs)],
            _full_suite_make_argv(suite,jobs,findings))
    if type(commands) is not list or len(commands)!=len(argv):
        raise RecordError('full-suite partial native command records')
    for index,(command,want) in enumerate(zip(commands,argv)):
        _full_suite_object(command,('argv','exit','stdout','stderr'),'native command')
        if not _same(command['argv'],want) or type(command['exit']) is not int or command['exit']!=0:
            findings.append('full-suite-nonzero-status or reduced native command '+str(index))
        for field in ('stdout','stderr'):
            text = _full_suite_output(command[field],outputs,'command '+str(index)+'/'+field,field=='stderr')
            if _full_suite_failed(text):
                findings.append('full-suite-hidden-failure command '+str(index))
    if (not _same(suite['record'].get('argv'),argv[-1]) or type(suite['record'].get('exit')) is not int or
            suite['record']['exit']!=0 or commands[-1]['stdout']['sha256']!=sha256(suite['stdout']) or
            commands[-1]['stderr']['sha256']!=sha256(suite['stderr'])):
        findings.append('full-suite actual command/status/raw streams mismatch')
    report = _full_suite_object(receipt['report'],('completed','summary'),'report')
    summary = _full_suite_output(report['summary'],outputs,'full report')
    if report['completed'] is not True or 'NO FAILURES' not in stdout.splitlines() or _full_suite_failed(summary):
        findings.append('full-suite-truncated-output or failed report')
    job = _full_suite_object(receipt['job'],('uid','name','image','manifest','state'),'Job')
    if (job['state']!='Complete' or type(job['uid']) is not str or not job['uid'] or
            receipt['run_id']!=job['uid'] or type(job['name']) is not str or not job['name'] or
            job['image']!=receipt['image'] or not _immutable_descriptor(job['manifest'])):
        findings.append('full-suite-job-incomplete')
    manifest = job['manifest']
    if not _immutable_descriptor(manifest) or manifest['sha256'] not in retained:
        raise RecordError('full-suite-job-incomplete missing native Job manifest')
    native_job = _json(retained[manifest['sha256']],'full-suite Job manifest')
    status = native_job.get('status',{})
    containers = native_job.get('spec',{}).get('template',{}).get('spec',{}).get('containers')
    if (native_job.get('kind')!='Job' or
            native_job.get('metadata',{}).get('uid')!=job['uid'] or
            native_job.get('metadata',{}).get('name')!=job['name'] or
            type(containers) is not list or not containers or
            any(type(row) is not dict or type(row.get('image')) is not str or
                row['image'].split('@')[-1]!=receipt['image'] for row in containers) or
            type(status.get('succeeded')) is not int or status['succeeded']!=1 or
            any(type(status.get(name,0)) is not int or status.get(name,0)!=0 for name in ('active','failed')) or
            type(status.get('completionTime')) is not str or not status['completionTime'] or
            type(status.get('conditions')) is not list or
            sum(_same(row.get('type'),'Complete') and _same(row.get('status'),'True')
                for row in status['conditions'])!=1 or
            any(row.get('type')=='Failed' and row.get('status')=='True' for row in status['conditions'])):
        findings.append('full-suite-job-incomplete native terminal state/UID/image')


def _full_suite_judgment(facts, receipt, findings):
    judgment = facts.get('composition_applicability',{})
    binding = {field:receipt[field] for field in FULL_SUITE_JUDGMENT}
    if type(judgment) is not dict or not _same(judgment.get('full_suite'),binding):
        findings.append('full-suite judgment source/config/binary/selection/omission mismatch')


def _full_suite_vm_dependency(facts):
    """Every complete C suite reaches the six VM paths, so S_impl, S_acc and each rerun need the pre-runtime VM
    dependency of vm_dependency_findings, read from the selected record's own native pre-command inputs and
    retained bytes (the frozen-before-execution rule of authenticate_full_suite) against the derived
    facts.vm_integration dependency. A missing suite is already the composition's own finding."""
    suite = facts.get('full_suite')
    if type(suite) is not dict:
        return []
    record = suite.get('record') if type(suite.get('record')) is dict else {}
    inputs = record.get('inputs')
    retained = suite.get('retained') if isinstance(suite.get('retained'),dict) else {}
    pins = {}
    if type(inputs) is dict:
        for path,digest in inputs.items():
            if type(path) is str and Path(path).name==VM_REVIEW_PIN:
                try:
                    pins[path] = retained.get(digest) if type(digest) is str else None
                except RecordError:
                    pins[path] = None
    vm = facts.get('vm_integration')
    return vm_dependency_findings('full-suite-before-vm-audit',inputs,record.get('started'),pins,
                                  vm.get('dependency') if type(vm) is dict else None)


def _full_suite_native_capture(suite, path):
    """A capture view of the selected full-suite record for _native_input_bytes at one original path: the record
    itself (inputs, inputs_after) and the retained bytes of the digest recorded for that exact path, if any."""
    record = suite.get('record') if type(suite.get('record')) is dict else {}
    inputs = record.get('inputs') if type(record.get('inputs')) is dict else {}
    retained = suite.get('retained') if isinstance(suite.get('retained'),dict) else {}
    try:
        raw = retained.get(inputs.get(path)) if type(inputs.get(path)) is str else None
    except RecordError:
        raw = None
    return dict(record=record,inputs={} if raw is None else {path:raw})


def vm_full_suite_make_argv(jobs, src, gate, recorder):
    """The one exact make command of a complete C suite (Q-FS item 5, 70fc25b4): om1-gate.json's full_suite_make.argv,
    with its placeholders {jobs}, {src}, {gate} and {recorder} expanded as the producer and profile_jobs.finalize_suite
    expand them. It keeps all, -j <jobs>, TIMED=, PRINT_LOGS=1 and DISABLED_SUBSYSTEMS= and adds the pinned H9
    recording recipe of the same make invocation; the suite record's argv and the receipt's command must equal it whole."""
    return [item.format(jobs=jobs,src=src,gate=gate,recorder=recorder)
            for item in VM_OM1_GATE['full_suite_make']['argv']]


def _full_suite_make_argv(suite, jobs, findings):
    """vm_full_suite_make_argv for the selected suite. {src}, {gate} and the bundle directory come from the suite's own
    full_suite gate argv, which _full_suite_vm_gate judges against the pin; {recorder} is that bundle's
    records/run-env.sh, which must be an authenticated native input of the suite record (_native_input_bytes) with the
    pinned member hash. Returns the exact argv, or None after a finding when the own gate names no roots."""
    logs = suite.get('logs') if isinstance(suite.get('logs'),dict) else {}
    try:
        raw = logs.get('om1-gate/argv.txt')
        argv = _text(raw,'full-suite own gate argv').split('\n') if type(raw) is bytes else []
    except RecordError:
        argv = []
    if argv[-1:]==['']:
        argv.pop()
    if len(argv)<3 or '--toolchain' not in argv[:-1]:
        findings.append('full-suite exact make command: no own gate argv names its source root, record directory and '
                        'bundle')
        return None
    recorder = str(Path(argv[1]).parent)+'/'+VM_OM1_GATE['full_suite_make']['recorder']
    try:
        _,digest = _native_input_bytes(_full_suite_native_capture(suite,recorder),recorder,'full-suite recorder')
    except RecordError:
        digest = None
    if digest!=VM_OM1_GATE['members']['records/run-env.sh']:
        findings.append('full-suite exact make command: recorder %s is not an unchanged native input with the pinned '
                        'records/run-env.sh hash' % recorder)
    try:
        src,gate = argv[2],str(Path(argv[argv.index('--toolchain')+1]).parent)
        cwd = VM_OM1_GATE['full_suite_make']['cwd'].format(jobs=jobs,src=src,gate=gate,recorder=recorder)
        if suite.get('record',{}).get('cwd')!=cwd:
            findings.append('full-suite exact make command: native cwd is not '+cwd)
        return vm_full_suite_make_argv(jobs,src,gate,recorder)
    except (KeyError,IndexError,ValueError) as exc:
        raise RecordError('full-suite malformed full_suite_make contract in om1-gate.json') from exc


def _full_suite_collector_findings(suite, archive):
    """Q-FS: authenticate only full_suite_collector_record, a nested native record retained on the inner suite.
    Its script, pin, clone tar and recorder are unchanged native inputs; the selected mode's run records are outputs
    of the suite and inputs of the post-suite collector. Before/after/retained bytes must agree for every collector
    input. The exact make recipe is bound separately by _full_suite_make_argv through the same pin. The pin input is
    authenticated against VM_OM1_GATE['sha256'] itself; the direct records come from the authenticated pin's
    direct_runs, read before the evidence so that a missing pin is a read error, never a collector finding."""
    prefix = VM_OM1_GATE['full_suite_collector_record']
    direct = vm_om1_loaded()['direct_runs']
    outer = dict(record=suite.get('record',{}),outputs=suite.get('logs',{}))
    label = 'vm-runtime-gate-mismatch full_suite_run collector'
    try:
        native = _json(_native_output_bytes(outer,prefix+'/record.json',label),label)
        if (type(native) is not dict or type(native.get('schema_version')) is not int or native['schema_version']!=1 or
                type(native.get('argv')) is not list or type(native.get('files')) is not dict or
                type(native.get('inputs')) is not dict or native.get('inputs')!=native.get('inputs_after') or
                native.get('skipped') or native.get('status','ok')!='ok'):
            raise RecordError(label+' malformed/changed native record')
        streams = {}
        for name in ('argv.json','stdout.txt','stderr.txt','status.txt'):
            data = _native_output_bytes(outer,prefix+'/'+name,label)
            spec = native['files'].get(name)
            if type(spec) is not dict or spec.get('bytes')!=len(data) or spec.get('sha256')!=sha256(data):
                raise RecordError(label+' native sidecar mismatch '+name)
            streams[name] = data
        if (_json(streams['argv.json'],label)!=native['argv'] or type(native.get('exit')) is not int or
                streams['status.txt']!=('%d\n' % native['exit']).encode() or native['exit']!=0):
            raise RecordError(label+' command/status mismatch or nonzero collector exit')
        completed,started,finished = (_vm_time(value) for value in
                                      (suite.get('record',{}).get('finished'),native.get('started'),native.get('finished')))
        if completed is None or started is None or finished is None or not completed<=started<=finished:
            raise RecordError(label+' does not follow the suite command completion')
        if [line for line in _text(streams['stdout.txt'],label).splitlines() if line.startswith('job mode: ')]!=[
                'job mode: full_suite']:
            raise RecordError(label+' must record exactly one job mode: full_suite')
        argv = native['argv']
        if (len(argv)!=2 or type(argv[0]) is not str or type(argv[1]) is not str or Path(argv[0]).name!='bash' or
                Path(argv[1]).name!='r1job_c.sh' or type(native.get('cwd')) is not str):
            raise RecordError(label+' does not run bash sealed r1job_c.sh')
        script = _recorded_path(native['cwd'],argv[1])
        pin = str(Path(script).parent)+'/'+VM_OM1_GATE_PIN
        gate_argv = _text(_native_output_bytes(outer,'om1-gate/argv.txt',label),label).splitlines()
        if len(gate_argv)<3 or '--toolchain' not in gate_argv[:-1]:
            raise RecordError(label+' has no own full_suite gate argv')
        gate = str(Path(gate_argv[gate_argv.index('--toolchain')+1]).parent)
        recorder = str(Path(gate_argv[1]).parent)+'/'+VM_OM1_GATE['full_suite_make']['recorder']
        required = {script:VM_TOOL_SHA256['r1job_c.sh'],pin:VM_OM1_GATE['sha256'],
                    recorder:VM_OM1_GATE['members'][VM_OM1_GATE['full_suite_make']['recorder']]}
        clone = VM_OM1_GATE['source_archive_input']
        required[clone] = archive
        run_files = [directory+'/'+name for directory in VM_OM1_GATE['run_records']['full_suite']
                     for name in VM_OM1_GATE['run_record_files']]
        run_files += ['%s/%s/%s/run-env.txt' % (direct['record'],direct['dir'],name)
                      for name in direct['full_suite']]
        for name in run_files:
            required[gate+'/'+name] = sha256(_native_output_bytes(outer,'om1-gate/'+name,label))
        captured = {}
        for path in native['inputs']:
            if path.startswith(gate+'/'):
                data = _native_output_bytes(outer,'om1-gate/'+path[len(gate)+1:],label)
            else:
                data,_ = _native_input_bytes(_full_suite_native_capture(suite,path),path,label)
            captured[path] = data
        view = dict(record=native,inputs=captured)
        for path,want in required.items():
            _,got = _native_input_bytes(view,path,label)
            if want is None or got!=want:
                raise RecordError(label+' wrong sealed/native input '+path)
    except (RecordError,KeyError,TypeError,IndexError,UnicodeError) as exc:
        return [exc.reason if isinstance(exc,RecordError) else label+' malformed native collector evidence']
    return []


def _full_suite_vm_gate(facts, expected):
    """Plan v58 and Q-FS (70fc25b4): every complete C suite is a VM-selecting run, so its Job runs the OM-1 gate again
    on its own build after the suite make and before any output is accepted, and retains that record under om1-gate/
    on the inner suite record (facts.full_suite.logs), with its run records and direct records. vm_runtime_gate_findings
    judges every retained om1-gate/ file in the full_suite mode, never the runtime mode, against om1-gate.json, with
    C's commit and C_tree as the head and checkout tree its build identity must name and the suite record's own
    clone tar (vm_source_archive at source_archive_input) as its source-archive. A file that does not decode is missing.
    gate_topology holds the directory problems authenticate_full_suite derives from the retained tree. A missing suite
    is already the composition's own finding."""
    suite = facts.get('full_suite')
    if type(suite) is not dict:
        return []
    logs = suite.get('logs') if isinstance(suite.get('logs'),dict) else {}
    record = {}
    for path in logs:
        if type(path) is not str or not path.startswith('om1-gate/'):
            continue
        try:
            raw = logs.get(path)
            record[path[len('om1-gate/'):]] = raw.decode('utf-8') if type(raw) is bytes else None
        except (RecordError,UnicodeDecodeError):
            record[path[len('om1-gate/'):]] = None
    archive = vm_source_archive(_full_suite_native_capture(suite,VM_OM1_GATE['source_archive_input']))
    findings = vm_runtime_gate_findings(record,'full_suite',expected.get('C'),expected.get('C_tree'),'full_suite_run',
                                        suite.get('gate_topology',()),archive)
    return findings+_full_suite_collector_findings(suite,archive)


def validate_full_suite(facts, expected):
    """Compose the exact-C rules in record/build/selection/target/omission/completion/judgment order.

    Each rule reads only its parameters and returns what later rules need. Malformed evidence inside a
    rule ends the composition with that rule's finding. An error raised by this composer itself, such
    as a wrong argument list or return shape, is a coding bug, not evidence, and propagates. The suite reaches
    the six VM paths, so the pre-runtime VM dependency rule (_full_suite_vm_dependency) and the suite's own OM-1 gate
    record (_full_suite_vm_gate, plan v58) apply to it too.
    """
    if type(facts) is not dict or type(expected) is not dict:
        return ['full-suite malformed facts/expectations']
    findings = []
    suite = facts.get('full_suite')
    try:
        receipt,inventory,export = _full_suite_documents(suite,expected,findings)
        main,binding = _full_suite_build(suite,receipt,expected,findings)
        config,variables,subsystems = _full_suite_configuration(receipt,inventory,main,findings)
        retained,source_files,unit_sources,seek_paths = _full_suite_retained_sources(
            suite,receipt,inventory,export,config,findings)
        findings += _full_suite_seek_seam(facts,expected,seek_paths)
        selected,entries = _full_suite_inventory(inventory,retained,source_files,variables,findings)
        by_target,stdout,outputs = _full_suite_targets(
            suite,receipt,entries,subsystems,source_files,selected,unit_sources,findings)
        _full_suite_omissions(receipt,config,variables,source_files,retained,by_target,findings)
        _full_suite_completion(suite,receipt,binding,outputs,stdout,retained,findings)
        _full_suite_judgment(facts,receipt,findings)
    except (RecordError,TypeError,ValueError,KeyError,AttributeError,IndexError) as exc:
        if exc.__traceback__.tb_next is None:
            raise
        findings.append(exc.reason if isinstance(exc,RecordError) else 'full-suite malformed required evidence')
    findings += validate_composition_applicability(facts,expected)
    findings += _full_suite_vm_dependency(facts)
    findings += _full_suite_vm_gate(facts,expected)
    return findings


def authenticate_full_suite(header, captures, facts):
    """Collect receipt/inventory from the SAME authenticated capture graph; no normalized evidence input.
    gate_topology is an internal list from the retained gate tree's directory checks, not a receipt or wire field."""
    if 'full_suite' in facts:
        raise RecordError('full-suite is collected from required records, not a second recipe')
    metadata = header.get('full_suite_run')
    if metadata is None:
        return
    _full_suite_object(metadata,('record','receipt','inventory'),'full_suite_run')
    if _same(metadata['receipt'],header.get('expected',{}).get('implementer_receipt')):
        raise RecordError('full-suite-implementer-receipt-substituted')
    capture = captures.get(metadata['record'])
    if capture is None:
        raise RecordError('full-suite missing required record')
    paths = {}
    for run in captures.values():
        for group in ('inputs','outputs'):
            values = run.get(group,{})
            digests = (run['record']['inputs'] if group=='inputs' else
                       {name:spec['sha256'] for name,spec in run['record']['files'].items()})
            for name,digest in digests.items():
                if name in values:
                    paths[digest] = dict.__getitem__(values,name)
    retained = CaptureBytes(paths,{digest:digest for digest in paths})
    def required(name):
        raw = retained.get(metadata[name]['sha256'])
        if raw is None:
            raise RecordError('full-suite missing required '+name+' bytes')
        return raw
    inventory = required('inventory')
    if metadata['inventory']['sha256'] not in capture['record']['inputs'].values():
        raise RecordError('full-suite inventory was not frozen before execution')
    facts['full_suite'] = dict(receipt=copy.deepcopy(metadata['receipt']),inventory=copy.deepcopy(metadata['inventory']),
        receipt_raw=required('receipt'),inventory_raw=inventory,record=copy.deepcopy(capture['record']),
        bindings=copy.deepcopy(capture['bindings']),stdout=capture['outputs']['stdout.txt'],
        stderr=capture['outputs']['stderr.txt'],logs=capture['outputs'],retained=retained,
        gate_topology=vm_gate_directory_problems(capture['directory']/'om1-gate','full_suite'))


def _plant_full_suite_control(root, header, case):
    """Change retained deciding bytes in a private mutation copy, then rebind transport separately."""
    metadata = header.get('full_suite_run')
    if type(metadata) is not dict:
        raise RecordError('full-suite control requires the actual selected receipt')
    if case=='full-suite-missing-receipt':
        del header['full_suite_run']
        return
    node = header.get('evidence',{}).get('composition_applicability')
    if type(node) is not dict or node.get('capture') not in header['records']:
        raise RecordError('full-suite control requires the actual independent applicability capture')
    review = _mutable_capture(root,header,node['capture'])
    if case=='full-suite-judgment-missing':
        plant_capture_leaf(review,node['parser'],node['pointer'],{})
        return
    judgment = capture_leaf(review,node['parser'],node['pointer'])
    if case in ('full-suite-judgment-producer','full-suite-judgment-negative','full-suite-judgment-other-composition',
                'full-suite-judgment-stale-receipt-hash','full-suite-rerun-review-stale','source-field-relabelled-h'):
        if case=='full-suite-judgment-producer':
            producers = header['expected'].get('producer_sessions')
            if type(producers) is not list or not producers:
                raise RecordError('full-suite control missing independent producer binding')
            judgment['session'] = producers[0]
            native = capture_leaf(review,'json')
            comment = native.get('comment',native)
            comment['author'] = dict(kind='session',id=producers[0])
            plant_capture_leaf(review,'json','',native)
        elif case=='full-suite-judgment-negative':
            judgment['verdict'] = 'fail'
        elif case in ('full-suite-judgment-other-composition','source-field-relabelled-h'):
            judgment['C'] = judgment['H']
        else:
            judgment['whole_suite_receipt']['sha256'] = '0'*64
            if case=='full-suite-rerun-review-stale':
                ref = judgment['whole_suite_receipt']['ref']
                version = re.search(r'(@v|#)([1-9][0-9]*)$',ref)
                if version is None:
                    raise RecordError('full-suite control requires an immutable selected reference')
                number = int(version[2])
                judgment['whole_suite_receipt']['ref'] = ref[:version.start()]+version[1]+str(number-1 if number>1 else 2)
        plant_capture_leaf(review,node['parser'],node['pointer'],judgment)
        return
    if case=='full-suite-implementer-receipt-substituted':
        historical = header['expected'].get('implementer_receipt')
        if not _immutable_descriptor(historical):
            raise RecordError('full-suite control requires historical S_impl descriptor')
        metadata['receipt'] = copy.deepcopy(historical)
        return
    if case=='full-suite-selected-receipt-mismatch':
        metadata['receipt']['ref'] = 'gs://inert/diagnostic-suite-receipt#1'
        return
    def retained(descriptor):
        matches = [_relative(root,name) for name,spec in header['files'].items()
                   if spec['sha256']==descriptor['sha256']]
        if not matches:
            raise RecordError('full-suite control missing retained document')
        return matches
    receipt_paths,inventory_paths = retained(metadata['receipt']),retained(metadata['inventory'])
    receipt,inventory = (_json(_bytes(paths[0]),'full-suite control document') for paths in (receipt_paths,inventory_paths))
    suite = _mutable_capture(root,header,metadata['record'])
    def replace_output(descriptor, data):
        for name,spec in suite['record']['files'].items():
            if spec['sha256']==descriptor['sha256']:
                path = suite['directory']/name
                path.write_bytes(data)
                suite['outputs'][name] = data
        descriptor.update(sha256=sha256(data),bytes=len(data))
    name = case.removeprefix('full-suite-')
    if name in ('wrong-source','unbound-ci'):
        receipt['C'] = receipt['H'] if name=='wrong-source' else F
    elif name=='wrong-tree':
        receipt['C_tree'] = '0'*40
    elif name=='wrong-parents':
        receipt['C_parents'].reverse()
    elif name=='source-archive':
        receipt['source_export']['archive']['sha256'] = '0'*64
    elif name=='reduced-build':
        receipt['build']['installed_targets'].remove('rocq-devtools.install')
    elif name=='wrong-binary':
        receipt['binary_sha256']['timelog2html'] = '0'*64
    elif name=='disabled-subsystem':
        inventory['variables']['DISABLED_SUBSYSTEMS'] = ['misc']
    elif name=='unit-noop':
        inventory['variables']['UNIT_TESTS'] = []
    elif name=='partial-selection':
        inventory['variables']['SUBSYSTEMS'].remove('success')
    elif name=='empty-inventory':
        inventory['targets'] = []
    elif name=='missing-target':
        receipt['completions'].pop()
    elif name=='missing-checker-stage':
        row = next((row for row in receipt['completions'] if row['checker'] is not None),None)
        if row is None:
            raise RecordError('full-suite control missing actual companion stage')
        row['checker'] = None
    elif name=='stale-logs':
        receipt['completions'][0]['run_id'] = 'inert-earlier-run'
    elif name=='unexplained-omission':
        receipt['omissions'].append(dict(condition='unexplained'))
    elif name=='nonzero-status':
        receipt['commands'][0]['exit'] = 1
    elif name in ('empty-output','silent-zero','truncated-output'):
        raw = b'' if name=='empty-output' else b'NO FAILURES\n' if name=='silent-zero' else \
              suite['outputs']['stdout.txt'].replace(b'NO FAILURES',b'INERT unfinished report')
        replace_output(receipt['commands'][-1]['stdout'],raw)
    elif name in ('hidden-failure','unit-failure'):
        if name=='hidden-failure':
            descriptor = receipt['report']['summary']
            raw = b'Error!\n'
        else:
            target = next((row['target'] for row in inventory['targets'] if row['kind']=='unit'),None)
            row = next((row for row in receipt['completions'] if row['target']==target),None)
            if row is None:
                raise RecordError('full-suite control missing actual unit log')
            descriptor = row['primary']['output']
            raw = b'TEST FAILED: neutral\n*** Ran 1 tests, with 0 successes and 1 failures ***\n'
        replace_output(descriptor,raw)
    elif name in ('job-incomplete','running','deadline','cancelled','oom'):
        receipt['job']['state'] = {'deadline':'DeadlineExceeded','cancelled':'Cancelled','oom':'OOMKilled'}.get(name,'Running')
    else:
        raise RecordError('unknown full-suite control '+case)
    inventory_raw = (json.dumps(inventory,sort_keys=True)+'\n').encode()
    metadata['inventory']['sha256'] = sha256(inventory_raw)
    receipt['inventory'] = copy.deepcopy(metadata['inventory'])
    receipt_raw = (json.dumps(receipt,sort_keys=True)+'\n').encode()
    metadata['receipt']['sha256'] = sha256(receipt_raw)
    for paths,raw in ((inventory_paths,inventory_raw),(receipt_paths,receipt_raw)):
        for path in paths:
            path.write_bytes(raw)
    if 'whole_suite_receipt' in header['expected']:
        header['expected']['whole_suite_receipt'] = copy.deepcopy(metadata['receipt'])
    judgment['whole_suite_receipt'] = copy.deepcopy(metadata['receipt'])
    judgment['full_suite'] = {field:copy.deepcopy(receipt[field]) for field in FULL_SUITE_JUDGMENT}
    plant_capture_leaf(review,node['parser'],node['pointer'],judgment)


def validate_composition_applicability(facts, expected):
    """One exact-receipt, source/build/test/map and H/C rule, shared by originals and k2 item 8.

    The record is a native attributed independent judgment collected through the existing capture graph.
    producer_sessions and the selected receipt are independent request/result bindings, never its own labels.
    S_impl is optional historical evidence, not an alternate accepted receipt.
    """
    row = facts.get('composition_applicability')
    if type(row) is not dict or not row:
        return ['content-review original-assertion-judgment-missing full-suite-judgment-missing']
    findings = []
    if type(row.get('schema_version')) is not int or row['schema_version']!=1:
        findings.append('content-review unknown judgment schema_version')
    producers = expected.get('producer_sessions')
    if (type(producers) is not list or not producers or
            any(type(session) is not str or not session for session in producers)):
        findings.append('content-review missing independent producer_sessions')
        producers = []
    if type(row.get('session')) is not str or not row['session'] or row['session'] in producers:
        findings.append('content-review-producer original-assertion-judgment-producer full-suite-judgment-producer')
    if row.get('verdict')!='pass':
        findings.append('content-review negative/partial judgment')
    authority = facts.get('composition_authority')
    author = authority.get('author') if type(authority) is dict else None
    if type(author) is not dict or author.get('kind')!='session' or author.get('id')!=row.get('session'):
        findings.append('content-review missing/contradictory native author')
    try:
        if type(authority) is not dict:
            raise ValueError('missing native chronology')
        finish,judged = (datetime.fromisoformat(authority[field].replace('Z','+00:00'))
                         for field in ('receipt_finished','created_at'))
        if finish.tzinfo is None or judged.tzinfo is None or judged<=finish:
            raise ValueError('judgment did not follow completed receipt')
    except (ValueError,TypeError,KeyError,AttributeError):
        findings.append('full-suite-rerun-review-stale native receipt/judgment chronology')
    for field in ('H','C','C_tree','C_parents','source_sha256','tests_sha256','tests_generation','binary_sha256'):
        value = expected.get(field)
        if not _identity_type_ok(field,value) or not _same(row.get(field),value):
            findings.append('content-review-wrong-composition '+field+
                            (' source-field-relabelled-h' if field=='C' and row.get(field)==expected.get('H') else ''))
    for field in ('image','ocaml','build_profiles'):
        if field in expected and not _same(row.get(field),expected[field]):
            findings.append('content-review-wrong-composition '+field)
    selected = expected.get('whole_suite_receipt')
    historical = expected.get('implementer_receipt')
    historical_hash = historical.get('sha256') if _immutable_descriptor(historical) else None
    if not _immutable_descriptor(selected):
        findings.append('content-review missing standing tester whole_suite_receipt')
    if historical is not None and (historical_hash is None or
            (type(selected) is dict and selected.get('sha256')==historical_hash)):
        findings.append('full-suite-implementer-receipt-substituted')
    receipt = row.get('whole_suite_receipt')
    if not _immutable_descriptor(receipt):
        findings.append('content-review-missing-receipt')
    elif receipt['sha256']==historical_hash:
        findings.append('full-suite-implementer-receipt-substituted')
    elif not _same(receipt,selected):
        if _immutable_descriptor(selected) and receipt['ref']==selected['ref']:
            findings.append('full-suite-judgment-stale-receipt-hash')
        elif (_immutable_descriptor(selected) and
              re.sub(r'(?:@v|#)[1-9][0-9]*$','',receipt['ref'])==
              re.sub(r'(?:@v|#)[1-9][0-9]*$','',selected['ref'])):
            findings.append('full-suite-rerun-review-stale')
        else:
            findings.append('full-suite-selected-receipt-mismatch')
    mapping = _source_json('catalog/original-assertion-targets-v4.json')
    authority = _source_json('catalog/placement-selector-completeness-v2.json')
    if not _same(row.get('assertion_mapping'),authority['mapping']):
        findings.append('content-review-wrong-mapping original-assertion-judgment-stale-mapping')
    if not _same(row.get('expanded_rosters'),mapping['expanded_roster_sources']):
        findings.append('content-review-wrong-roster')
    return findings


def _source_constant(load):
    try:
        return load()
    except RecordError as exc:
        if __name__=='__main__':
            print('READ ERROR '+exc.reason)
            raise SystemExit(2) from exc
        raise


def _inherited_resolution():
    # The old 24-path roster stays immutable. A path changed by either kept port is ADAPT, not EQ.
    changed = {row['path'] for label in ('f','g') for row in _source_json('derived/o-'+label+'-hunks.json')['paths']
               if row['path'] not in DROPPED_SOURCE_PATHS}
    return {row['path']:'ADAPT' if row['path'] in changed else 'EQ'
            for row in _tsv('derived/inherited-conflicts.tsv')}


INHERITED_RESOLUTION = _source_constant(_inherited_resolution)
# One authenticated source for the native unit and mutant identities (v17 r1judge.py:UNIT_ROWS).
CRAFTED_UNIT_ROWS = _source_constant(lambda: _source_json('derived/kit-v17-unit-rows.json'))


def crafted_unit_labels():
    return [group+':'+str(i)+':'+name for group,names in CRAFTED_UNIT_ROWS.items() for i,name in enumerate(names)]


def source_hunk_census():
    """Authenticated 97 kept + 2 dropped + 17 EQ path records, with both source origins preserved."""
    paths = {}
    for label,commit in (('F',F),('G',G)):
        source = _source_json('derived/o-'+label.lower()+'-hunks.json')
        if source.get('O')!=O or source.get(label)!=commit:
            raise RecordError('source census origin '+label)
        for row in source['paths']:
            path = row['path']
            merged = paths.setdefault(path,dict(path=path,O_blob=row['O_blob'],hunks=[],
                disposition='dropped-by-resolution' if path in DROPPED_SOURCE_PATHS else 'kept'))
            if merged['O_blob']!=row['O_blob']:
                raise RecordError('source census contradictory O blob '+path)
            merged[label+'_blob'] = row[label+'_blob']
            for hunk in row['hunks']:
                item = dict(hunk,origin=commit)
                if label=='G':
                    item['id']='G:'+item['id']
                merged['hunks'].append(item)
    blobs = {line.split('\t')[1]:line.split()[2]
             for line in _frozen('derived/b-inherited-ls-tree.txt').splitlines()}
    for path,kind in INHERITED_RESOLUTION.items():
        if kind=='EQ':
            paths[path]=dict(path=path,B_blob=blobs[path],hunks=[],disposition='byte-equal')
    return dict(O=O,F=F,G=G,paths=[paths[path] for path in sorted(paths)])


def read_record(path, kind):
    """Authenticate one record.py transport (or one required text log).

    reader retains exits 0..3; execution retains process exits, including signals;
    tool additionally requires exit zero. All three authenticate all four streams.
    Input bytes are authenticated by load_bundle, where relocated paths are known.
    """
    path = Path(path)
    if kind == 'log':
        text = _text(_bytes(path), path)
        if not text.strip():
            raise RecordError('empty ' + str(path))
        if re.search(r'^\s*skip(?:ped)?\b', text, re.M | re.I):
            raise RecordError('skipped ' + str(path))
        return {'text':text}
    if kind not in ('tool','reader','execution'):
        raise RecordError('unknown record kind ' + kind)
    meta = path / 'record.json' if path.is_dir() else path
    raw = _bytes(meta)
    record = _json(raw, meta)
    if not isinstance(record, dict):
        raise RecordError('malformed record object ' + str(meta))
    if type(record.get('schema_version')) is not int or record['schema_version'] != 1:
        raise RecordError('unknown version ' + str(meta))
    required = ('argv','cwd','exit','started','finished','files','inputs','inputs_after')
    for key in required:
        if key not in record:
            raise RecordError('partial ' + str(meta) + ' missing ' + key)
    if (not isinstance(record['argv'], list) or not record['argv'] or
        any(not isinstance(v,str) for v in record['argv']) or type(record['exit']) is not int or
        not isinstance(record['cwd'],str) or not isinstance(record['files'],dict) or
        not isinstance(record['inputs'],dict) or not isinstance(record['inputs_after'],dict)):
        raise RecordError('malformed metadata ' + str(meta))
    if not record['argv'][0] or not record['cwd']:
        raise RecordError('malformed empty executable/cwd '+str(meta))
    for path,digest in record['inputs'].items():
        if type(path) is not str or not path or type(digest) is not str or not re.fullmatch('[0-9a-f]{64}',digest):
            raise RecordError('malformed input identity '+str(meta))
    try:
        start, finish = (datetime.fromisoformat(record[k].replace('Z','+00:00')) for k in ('started','finished'))
        if finish < start:
            raise ValueError('finish before start')
    except (ValueError, TypeError, AttributeError) as exc:
        raise RecordError('contradictory timestamps ' + str(meta)) from exc
    if record['inputs'] != record['inputs_after']:
        raise RecordError('contradictory inputs changed ' + str(meta))
    streams = {}
    required_streams = ('argv.json','stdout.txt','stderr.txt','status.txt')
    if any(name not in record['files'] for name in required_streams):
        raise RecordError('partial required streams '+str(meta))
    for name,spec in record['files'].items():
        if (not isinstance(name,str) or not name or Path(name).is_absolute() or
                any(part in ('','.', '..') for part in name.split('/'))):
            raise RecordError('malformed stream name '+str(name))
        if not isinstance(spec,dict) or set(spec) != {'path','bytes','sha256'}:
            raise RecordError('partial ' + str(meta) + ' ' + name)
        if name not in required_streams:
            try:
                _digest_file(meta.parent/name,{'bytes':spec['bytes'],'sha256':spec['sha256']})
            except RecordError as exc:
                prefix='partial ' if exc.reason.startswith(('missing','unreadable')) else 'contradictory stream '
                raise RecordError(prefix+str(meta.parent/name)) from exc
            continue
        try:
            data = _bytes(meta.parent / name)
        except RecordError as exc:
            raise RecordError('partial ' + exc.reason) from exc
        if type(spec['bytes']) is not int or len(data) != spec['bytes'] or sha256(data) != spec['sha256']:
            raise RecordError('contradictory stream ' + str(meta.parent / name))
        streams[name] = data
    if _json(streams['argv.json'], 'argv.json') != record['argv']:
        raise RecordError('contradictory argv ' + str(meta))
    if streams['status.txt'] != ('%d\n' % record['exit']).encode():
        raise RecordError('contradictory status ' + str(meta))
    if record.get('skipped') or ('status' in record and record['status']!='ok'):
        raise RecordError('skipped or partial/unknown record state ' + str(meta))
    if kind == 'tool' and record['exit'] != 0:
        raise RecordError('tool failure exit %d %s' % (record['exit'], meta))
    if kind == 'reader' and record['exit'] not in range(4):
        raise RecordError('tool failure reader exit %d' % record['exit'])
    if kind != 'execution' and not streams['stdout.txt'].strip() and not streams['stderr.txt'].strip():
        raise RecordError('silence ' + str(meta))
    # tool output is a required stdout result, not just a successful stderr banner.
    if kind == 'tool' and not streams['stdout.txt'].strip():
        raise RecordError('silence ' + str(meta))
    return record


def behavior_verdict(population, outcome):
    text = (outcome.get('output') or '') + (outcome.get('diagnostic') or '')
    lower = text.lower()
    code = outcome.get('exit')
    compare = outcome.get('compare_out')
    if outcome.get('timed_out'):
        reason = 'timeout'
    elif outcome.get('signal') or (isinstance(code,int) and code < 0):
        reason = 'signal ' + str(outcome.get('signal') or code)
    elif 'stack overflow' in lower or 'stack_overflow' in lower:
        reason = 'stack overflow'
    elif 'out of memory' in lower:
        reason = 'out of memory'
    elif 'anomaly' in lower:
        reason = 'anomaly'
    elif population != 'o-honest' and compare and re.search(r'pass|success|true', str(compare), re.I):
        reason = 'passing compare verdict'
    elif re.search(r'Fatal Error:.*(?:Corrupted file|changed while it was being checked|premature end of file)', text, re.S):
        reason = 'fatal object refusal' if code == 1 else 'fatal object refusal with wrong exit ' + str(code)
    elif 'validation failed' in lower:
        reason = 'validation failed'
    elif 'type error' in lower:
        reason = 'type error'
    elif code == 0:
        reason = 'exit 0'
    else:
        reason = 'incomplete outcome exit ' + str(code)
    if population == 'o-honest':
        complete = bool(compare) or ('CONTEXT SUMMARY' in text and '* Axioms:' in text and 'Inductives' in text)
        if reason == 'exit 0' and not complete:
            return 'fail','incomplete exit 0 result'
        return ('pass' if reason == 'exit 0' and complete else 'fail'), reason
    if population == 'o-schema':
        return ('pass' if reason in ('validation failed','type error') and code not in (None,0) else 'fail'), reason
    if population not in ('S1-S15','o-object','p','t','u'):
        return 'fail','unknown population ' + str(population)
    return ('pass' if reason == 'fatal object refusal' else 'fail'), reason


def parse_cyclic_log(text):
    rows = []
    for line in text.splitlines():
        m = re.fullmatch(r'ok (\S+)',line)
        if m:
            rows.append((m[1],'ok',None,None))
        m = re.fullmatch(r'FAIL (\S+) \(path (.+)\): (.*)',line)
        if m:
            rows.append((m[1],'FAIL',m[2],m[3]))
    return rows


def cyclic_log_verdict(text):
    rows = parse_cyclic_log(text)
    expected = [k for k in manifest('cyclic-literal') if k not in ('U1-tag-244','U1-tag-245')]
    findings = _inventory('cyclic', [r[0] for r in rows], expected)
    findings += [l for l in text.splitlines() if l.startswith('FAIL ')]
    return not findings, findings


def parse_judges_methods(text):
    return re.findall(r'^(test_\w+) \([^\n]*C6LinearRule\.',text,re.M)


UNIT_STATUS = {'SUCCEEDED':'succeeded','FAILED':'failed','DID NOT SUCCEED':'did-not-succeed'}
UNIT_SUMMARY = re.compile(r'^\*\*\* Ran (\d+) tests, with (\d+) successes and (\d+) failures \*\*\*$',re.M)


def parse_native_unit_log(text, known=()):
    """utest.ml's per-test records: [(full label, status)] in log order.

    The framework prints ``TEST SUCCEEDED: <label>`` and ``TEST FAILED: <label>
    (<message>)``; a message may continue on later lines. A known label wins
    over the first ``" ("`` split so labels containing parentheses stay whole.
    """
    records = []
    for match in re.finditer(r'^TEST (SUCCEEDED|FAILED|DID NOT SUCCEED): (.*)$',text,re.M):
        status,rest = UNIT_STATUS[match[1]],match[2]
        if status=='succeeded':
            label = rest
        else:
            names = [n for n in known if rest.startswith(n+' (')]
            label = max(names,key=len) if names else rest.split(' (',1)[0]
        records.append((label,status))
    return records


def _unit_identity(suite, label):
    """MarshalScan's suite exposes its UT<n> prefix; consumer suites use full labels."""
    if suite=='marshalScan_test':
        match = re.match(r'(UT\d+) ',label)
        return match[1] if match else label
    return label


def parse_unit_log(text):
    """MarshalScan view of the native records: [(UT id, status)]."""
    return [(_unit_identity('marshalScan_test',label),status) for label,status in parse_native_unit_log(text)]


def unit_suite_records(suite, text):
    """[(suite identity, status)] of one native unit log; suite is its .ml basename."""
    roster = manifest('unit-marshalScan' if suite=='marshalScan_test' else 'consumer:'+suite)
    known = () if suite=='marshalScan_test' else roster
    return [(_unit_identity(suite,label),status) for label,status in parse_native_unit_log(text,known)]


def native_unit_findings(suite, text, make_exit=0, require_success=True):
    """The single native utest.ml record/summary/trailer rule of one suite log."""
    expected_ids = manifest('unit-marshalScan' if suite=='marshalScan_test' else 'consumer:'+suite)
    records = unit_suite_records(suite,text)
    findings = _inventory(suite,[k for k,_ in records],expected_ids)
    findings += [suite+' '+k+' '+status for k,status in records
                 if status=='did-not-succeed' or (require_success and status!='succeeded')]
    if any(line.startswith('TEST ') and not re.match(r'^TEST (SUCCEEDED|FAILED|DID NOT SUCCEED): ',line)
           for line in text.splitlines()):
        findings.append(suite+' unknown native framework record')
    if sum(line.startswith('*** Ran ') for line in text.splitlines())!=len(UNIT_SUMMARY.findall(text)):
        findings.append(suite+' malformed native summary')
    summaries = list(UNIT_SUMMARY.finditer(text))
    if len(summaries)!=1:
        findings.append('%s summary count %d: %s' % (suite,len(summaries),'; '.join(m[0] for m in summaries)))
    else:
        total,successes,failures = map(int,summaries[0].groups())
        succeeded = sum(1 for _,status in records if status=='succeeded')
        if total!=len(expected_ids) or (require_success and (successes,failures)!=(len(expected_ids),0)):
            findings.append('%s summary %s; required %d tests, %d successes and 0 failures'
                            % (suite,summaries[0][0],len(expected_ids),len(expected_ids)))
        if (total,successes,failures)!=(len(records),succeeded,len(records)-succeeded):
            findings.append(suite+' summary contradicts its per-test records')
    failed=any(status!='succeeded' for _,status in records)
    expected_banner='==========> FAILURE <==========' if failed else '==========> SUCCESS <=========='
    other_banner='==========> SUCCESS <==========' if failed else '==========> FAILURE <=========='
    if text.splitlines().count(expected_banner)!=1 or other_banner in text:
        findings.append(suite+' framework summary banner contradicts per-test results')
    trailer='    unit-tests/checker/%s.ml ... %s' % (suite,'Error!' if failed else 'Ok')
    if text.splitlines().count(trailer)!=1:
        findings.append(suite+' framework file trailer missing')
    if make_exit!=0:
        findings.append(suite+' make exit %s' % make_exit)
    return findings


def unit_summary_verdict(text, make_exit):
    findings = native_unit_findings('marshalScan_test',text,make_exit)
    return not findings, '; '.join(findings)


def parse_lazy_rows(text):
    # Retention emits explicit coordinates; native SUCCESS/group names are not rows.
    return re.findall(r'^LAZY (\S+) (?:ok|FAIL)(?:\s|$)',text,re.M)


def lazy_log_verdict(text):
    if 'Segmentation fault' in text:
        return False,'Segmentation fault'
    findings = validate_inventory('lazy-full',parse_lazy_rows(text))
    return not findings, 'row inventory: '+'; '.join(findings) if findings else '283 rows'


def parse_forge_rows(text):
    rows = {}
    for name, assertion, code, error in re.findall(
            r'forge ([\w-]+): (reverted-chk Control|reverted-chk Forge|control|base-chk) exit=(-?\d+)(?: error=([^\n]*))?',text):
        slot = rows.setdefault(name,{})
        if assertion in slot:
            raise RecordError('contradictory duplicate forge ' + name + '/' + assertion)
        slot[assertion] = (int(code), error or None)
    return rows


def forge_row_findings(name, assertions):
    findings=[]
    for assertion in ('reverted-chk Control','reverted-chk Forge','control','base-chk'):
        row=assertions.get(assertion)
        if row is None or (row[0] not in (1,129) or not row[1] if assertion=='base-chk' else row[0]!=0):
            findings.append(name+' '+assertion+' missing or wrong outcome')
        elif assertion=='base-chk' and re.search(r'anomaly|stack.overflow|out.of.memory',row[1],re.I):
            findings.append(name+' base-chk crash/resource failure is not a controlled refusal')
    return findings


def forge_verdict(rows):
    findings=validate_inventory('forge',list(rows))
    for name in manifest('forge'):
        findings+=forge_row_findings(name,rows.get(name,{}))
    return not findings,findings


def _compare_rows(text):
    rows = []
    for match in re.finditer(r'^\s*ok (\S+)([^\n]*)',text,re.M):
        key,detail = match.groups()
        guard = 'the challenge does not compile' in detail
        if guard and key.startswith('forgeries/') and key.endswith(':'):
            key = key[:-1]
        rows.append((key,'challenge-compile-guard' if guard else 'comparator'))
    return rows


def compare_run_keys(text):
    """Return manifest-ordered held identities, preserving duplicates/extras."""
    order = {key:i for i,key in enumerate(manifest('compare'))}
    return sorted((key for key,_ in _compare_rows(text)),key=lambda key:order.get(key,len(order)))


def compare_run_kinds(text):
    return dict(_compare_rows(text))


def parse_compare_log(text):
    m = re.search(r'compare.sh: (\d+) ok, (\d+) skipped, (\d+) held',text)
    return dict(zip(('ok','skipped','held'),map(int,m.groups()))) if m else {'ok':0,'skipped':0,'held':0}


def compare_verdict(text):
    counts = parse_compare_log(text)
    findings = validate_inventory('compare',compare_run_keys(text))
    summary = '{ok} ok, {skipped} skipped, {held} held'.format(**counts)
    if counts != {'ok':532,'skipped':0,'held':532} or re.search(r'^skip ',text,re.M):
        findings.append(summary + '; required 532 ok, 0 skipped, 532 held')
    return not findings, '; '.join(findings) if findings else summary


def vo_relevance_rows(stdout):
    """The one FILE/PACKET grammar, shared by X1 and the whole-run EXT judgment."""
    files,findings = [],[]
    for line in stdout.splitlines():
        cols = line.split('\t')
        if cols[0]=='FILE':
            files.append(cols)
            if len(cols)!=5 or cols[-2:]!=['0','ok']:
                findings.append('support-ext-refuse '+line)
        elif cols[0]=='PACKET':
            if len(cols)!=14 or cols[-1]!='ok':
                findings.append('support-ext-error '+line)
        else:
            findings.append('support-ext-error '+line)
    return files,findings


def _vo_relevance_file_names(rows):
    """Normalize file names from already parsed FILE rows."""
    return [next((p for p in VO_FILES if cols[1].endswith('/'+p) or cols[1]==p),cols[1])
            for cols in rows if len(cols)>=2]


def vo_relevance_files(stdout):
    return _vo_relevance_file_names(vo_relevance_rows(stdout)[0])


def vo_relevance_verdict(x1_dir):
    root = Path(x1_dir)
    try:
        if read_record(root/'compile','execution')['exit'] != 0:
            return 'setup',['compile tool failure']
    except RecordError as exc:
        return 'setup',['compile ' + exc.reason]
    try:
        record = read_record(root/'run','execution')
        stdout = _text(_bytes(root/'run/stdout.txt'),'stdout')
        stderr = _text(_bytes(root/'run/stderr.txt'),'stderr')
    except RecordError as exc:
        return 'fail',[exc.reason]
    rows,protocol_findings = vo_relevance_rows(stdout)
    findings = validate_inventory('vo_relevance-files',_vo_relevance_file_names(rows))
    if record['exit'] or stderr:
        findings.append('vo_relevance exit/stderr ' + str(record['exit']))
    findings += protocol_findings
    return ('fail' if findings else 'pass'),findings


def _native_input_bytes(capture, path, label):
    """Authenticate one original pre-command input against record.inputs/inputs_after."""
    record = capture.get('record',{})
    inputs = capture.get('inputs',{})
    expected = record.get('inputs',{}).get(path)
    after = record.get('inputs_after',{}).get(path)
    if type(expected) is not str or expected!=after or not _identity_type_ok('source_sha256',expected):
        raise RecordError(label+' missing/changed input hash '+str(path))
    raw = inputs.get(path)
    if type(raw) is not bytes or sha256(raw)!=expected:
        raise RecordError(label+' missing/tampered input bytes '+str(path))
    return raw,expected


def _native_output_bytes(capture, name, label):
    record = capture.get('record',{})
    spec = record.get('files',{}).get(name)
    raw = capture.get('outputs',{}).get(name)
    if (type(spec) is not dict or type(spec.get('bytes')) is not int or
            not _identity_type_ok('source_sha256',spec.get('sha256')) or
            type(raw) is not bytes or len(raw)!=spec['bytes'] or sha256(raw)!=spec['sha256']):
        raise RecordError(label+' missing/tampered output '+str(name))
    return raw


def _native_input_record(capture, directory, label):
    if type(directory) is not str or not directory.startswith('/') or '\0' in directory:
        raise RecordError(label+' malformed capture path '+str(directory))
    base = directory.rstrip('/')
    raw = _native_input_bytes(capture,base+'/record.json',label)[0]
    record = _json(raw,label+' record.json')
    if (type(record) is not dict or type(record.get('argv')) is not list or not record['argv'] or
            type(record.get('exit')) is not int or type(record.get('inputs')) is not dict or
            record.get('inputs')!=record.get('inputs_after') or type(record.get('files')) is not dict):
        raise RecordError(label+' malformed nested capture '+base)
    for name in ('argv.json','stdout.txt','stderr.txt','status.txt'):
        data = _native_input_bytes(capture,base+'/'+name,label)[0]
        spec = record['files'].get(name)
        if type(spec) is not dict or spec.get('bytes')!=len(data) or spec.get('sha256')!=sha256(data):
            raise RecordError(label+' nested capture sidecar mismatch '+base+'/'+name)
    if _json(_native_input_bytes(capture,base+'/argv.json',label)[0],label)!=record['argv']:
        raise RecordError(label+' nested capture argv mismatch '+base)
    if _text(_native_input_bytes(capture,base+'/status.txt',label)[0],label).strip()!=str(record['exit']):
        raise RecordError(label+' nested capture status mismatch '+base)
    return record


def _setup_channel(setup_errors=None, findings=None):
    """The one 'setup, not defect' channel of a native judgment: returns (setup_errors, setup).

    setup_errors is the caller's list, or a fresh one. setup(reason) appends the reason to it and, when
    findings is given, to findings as well, then returns the reason. A helper called without findings
    only marks the reason as setup; its caller decides where the returned reason is listed.
    """
    errors = [] if setup_errors is None else setup_errors
    def setup(reason):
        if findings is not None:
            findings.append(reason)
        errors.append(reason)
        return reason
    return errors,setup


VO_RELEVANCE_SOURCE_SHA256 = 'ac01a8d8aa90c51e9b7725a026dc4d53b82e2c8feb313a64d0be2445e7b5ffa0'


def external_run_findings(records, setup_errors=None):
    """Whole-run EXT judgment: query/compile transports, pinned source, four ordered FILE ok rows, no ERROR."""
    findings = []
    setup_errors,setup = _setup_channel(setup_errors,findings)
    if type(records) is not list or not records or any(type(r) is not dict or type(r.get('record')) is not dict for r in records):
        setup('vo_relevance malformed records')
        return findings
    queries,compiles,runs = [],[],[]
    for capture in records:
        argv = capture['record'].get('argv')
        if type(argv) is not list or not argv or any(type(a) is not str or not a for a in argv):
            setup('vo_relevance malformed argv')
            return findings
        tool = Path(argv[0]).name
        if tool=='ocamlfind' and argv[1:3]==['query','rocq-runtime.checklib']:
            queries.append(capture)
        elif tool=='ocamlfind' and len(argv)>1 and argv[1]=='ocamlopt':
            compiles.append(capture)
        elif Path(argv[0]).name=='vo_relevance':
            runs.append(capture)
    if len(queries)!=1 or len(compiles)!=1 or len(runs)!=1:
        setup('vo_relevance requires one query, one compile and one run capture')
        return findings
    query,compile,run = queries[0],compiles[0],runs[0]
    for name,capture in (('query',query),('compile',compile)):
        code = capture['record'].get('exit')
        if type(code) is not int or code!=0:
            setup('vo_relevance '+name+' setup failure exit '+str(code))
    if setup_errors:
        return findings
    compiled_argv = compile['record']['argv']
    if '-o' not in compiled_argv or compiled_argv.index('-o')+1>=len(compiled_argv):
        setup('vo_relevance compile missing -o output')
        return findings
    executable = compiled_argv[compiled_argv.index('-o')+1]
    try:
        compiled_reader = _native_output_bytes(compile,Path(executable).name,'vo_relevance compile')
        for stage,capture in (('compile',compile),('run',run)):
            sources = [path for path in capture.get('inputs',{}) if Path(path).name=='vo_relevance.ml']
            if not sources:
                message = 'vo_relevance '+stage+' missing source input'
                if stage=='compile':
                    raise RecordError(message)
                findings.append(message)
            for path in sources:
                _,digest = _native_input_bytes(capture,path,'vo_relevance '+stage)
                if digest!=VO_RELEVANCE_SOURCE_SHA256:
                    findings.append('vo_relevance '+('run ' if stage=='run' else '')+'source sha256 mismatch '+path)
        run_argv = run['record']['argv']
        if run_argv[0]!=executable or len(run_argv)!=1+len(VO_FILES):
            findings.append('vo_relevance run argv/file count mismatch')
        else:
            reader_bytes,_ = _native_input_bytes(run,executable,'vo_relevance run')
            if reader_bytes!=compiled_reader:
                findings.append('vo_relevance generated reader hash mismatch')
            for argument,suffix in zip(run_argv[1:],VO_FILES):
                if not argument.endswith('/'+suffix):
                    findings.append('vo_relevance input order/suffix mismatch '+suffix)
                _native_input_bytes(run,argument,'vo_relevance run')
    except RecordError as exc:
        findings.append(exc.reason)
    code = run['record'].get('exit')
    if type(code) is not int or code in (126,127) or code<0:
        setup('vo_relevance run setup exit '+str(code))
    elif code!=0:
        findings.append('vo_relevance run exit '+str(code))
    stdout = _text(run['stdout'],'vo_relevance stdout')
    stderr = _text(run['stderr'],'vo_relevance stderr')
    if stderr or any(line.startswith('ERROR') for line in stderr.splitlines()):
        findings.append('vo_relevance stderr/ERROR present')
    rows,protocol_findings = vo_relevance_rows(stdout)
    findings += protocol_findings
    seen = [cols[1] if len(cols)>=2 else '' for cols in rows]
    expected_paths = run['record']['argv'][1:]
    if len(seen)!=len(VO_FILES) or any(not path.endswith('/'+suffix) for path,suffix in zip(seen,VO_FILES)):
        findings.append('vo_relevance FILE row population/order mismatch')
    elif len(expected_paths)==len(VO_FILES) and seen!=expected_paths:
        findings.append('vo_relevance FILE row path mismatch')
    return findings


def _install_manifest_check(capture, path, expected_sha256, binaries, label):
    raw,digest = _native_input_bytes(capture,path,label)
    if digest!=expected_sha256:
        raise RecordError(label+' install manifest sha256 mismatch')
    doc = _json(raw,label)
    if (type(doc) is not dict or set(doc)!={'schema_version','root','files'} or
            type(doc['schema_version']) is not int or doc['schema_version']!=1 or
            type(doc['root']) is not str or not doc['root'].startswith('/') or '\0' in doc['root'] or
            type(doc['files']) is not dict or not doc['files']):
        raise RecordError(label+' malformed install manifest')
    for rel,entry in doc['files'].items():
        _full_suite_path(rel)
        if type(entry) is not dict or entry.get('kind') not in ('file','symlink'):
            raise RecordError(label+' malformed install entry '+rel)
        if entry['kind']=='file':
            if (set(entry)!={'kind','bytes','sha256'} or type(entry['bytes']) is not int or entry['bytes']<0 or
                    not _identity_type_ok('source_sha256',entry['sha256'])):
                raise RecordError(label+' malformed install file '+rel)
        elif set(entry)!={'kind','target'} or type(entry['target']) is not str or not entry['target']:
            raise RecordError(label+' malformed install symlink '+rel)
    for name,want in binaries.items():
        entry = doc['files'].get('bin/'+name)
        if type(entry) is not dict or entry.get('kind')!='file' or entry.get('sha256')!=want:
            raise RecordError(label+' install binary mismatch '+name)
    return doc


# GRADE reverted-composition wire format (pre-command hashed input grade-composition.json):
#   schema_version: 1; row: one of the 9 dev/ci/forge/<ROW> names
#   patch_sha256: 64-hex SHA-256 of dev/ci/forge/<ROW>/unfix.patch at the tested source
#   patch_input, source_manifest_input, tested_build_identity_record, reverted_build_identity_record,
#   tested_install_manifest, reverted_install_manifest: original absolute pre-command input paths
#   tested_install_sha256, reverted_install_sha256: 64-hex SHA-256 of those install manifests
#   patch_apply_capture, reverted_build_capture: original absolute capture directories whose five
#     recorder files (record.json,argv.json,stdout.txt,stderr.txt,status.txt) are pre-command inputs
# Install manifest: {schema_version:1, root:absolute path, files:{relative:{kind:'file',bytes,sha256}|{kind:'symlink',target}}}.
# Reverted build identity: role's normal identity fields (with its own distinct binary_sha256) plus
#   patch_sha256, tested_build_identity_sha256, install_tree_sha256, job_uid.
GRADE_COMPOSITION_FIELDS = frozenset(('schema_version','row','patch_sha256','patch_input','source_manifest_input',
    'tested_build_identity_record','reverted_build_identity_record','tested_install_manifest',
    'reverted_install_manifest','tested_install_sha256','reverted_install_sha256',
    'patch_apply_capture','reverted_build_capture'))
GRADE_REVERTED_EXTRA = frozenset(('patch_sha256','tested_build_identity_sha256','install_tree_sha256','job_uid'))


def grade_composition_findings(row, capture, role=None, setup_errors=None):
    """Authenticate GRADE/ROW's patch/apply/build/install composition; authentication errors are setup."""
    findings = []
    _,setup = _setup_channel(setup_errors,findings)
    if row not in manifest('forge'):
        setup('grade composition unknown row '+str(row))
        return findings
    # load_bundle gives every capture its inputs as a CaptureBytes (a dict subclass): test the mapping, not the type.
    if type(capture) is not dict or type(capture.get('record')) is not dict or not isinstance(capture.get('inputs'),dict):
        setup('grade composition malformed capture '+row)
        return findings
    try:
        matches = [path for path in capture['inputs'] if Path(path).name=='grade-composition.json']
        if len(matches)!=1:
            raise RecordError('grade composition missing/duplicate provenance '+row)
        doc = _json(_native_input_bytes(capture,matches[0],'grade composition')[0],'grade-composition.json')
        if type(doc) is not dict or set(doc)!=GRADE_COMPOSITION_FIELDS:
            raise RecordError('grade composition malformed fields '+row)
        if type(doc['schema_version']) is not int or doc['schema_version']!=1:
            raise RecordError('grade composition schema_version '+row)
        if doc['row']!=row:
            raise RecordError('grade composition row mismatch '+row)
        for field in ('patch_sha256','tested_install_sha256','reverted_install_sha256'):
            if not _identity_type_ok('source_sha256',doc[field]):
                raise RecordError('grade composition '+field+' '+row)
        for field in ('patch_input','source_manifest_input','tested_build_identity_record',
                      'reverted_build_identity_record','tested_install_manifest','reverted_install_manifest',
                      'patch_apply_capture','reverted_build_capture'):
            if type(doc[field]) is not str or not doc[field].startswith('/') or '\0' in doc[field]:
                raise RecordError('grade composition '+field+' '+row)
        patch_bytes,patch_digest = _native_input_bytes(capture,doc['patch_input'],'grade patch')
        if patch_digest!=doc['patch_sha256'] or not patch_bytes:
            raise RecordError('grade composition patch_sha256 mismatch '+row)
        source_raw,source_digest = _native_input_bytes(capture,doc['source_manifest_input'],'grade source manifest')
        source_doc = _json(source_raw,'grade source manifest')
        _full_suite_manifest(source_doc,'source')
        normal = capture.get('bindings',{})
        # The role is the caller's phase or the capture's authenticated purpose, never inferred from its binding.
        phase = role if role in ('baseline','candidate') else capture.get('purpose')
        if phase not in ('baseline','candidate'):
            raise RecordError('grade composition unknown role '+row)
        tested_raw,tested_digest = _native_input_bytes(capture,doc['tested_build_identity_record'],'grade tested identity')
        tested = _json(tested_raw,'tested build identity')
        if type(tested) is not dict or not _same(tested,normal):
            raise RecordError('grade composition tested identity mismatch '+row)
        if identity_findings(phase,tested,normal):
            raise RecordError('grade composition invalid tested identity '+row)
        commit = normal['B' if phase=='baseline' else 'C']
        tree = normal['B_tree' if phase=='baseline' else 'C_tree']
        if (source_doc['commit']!=commit or source_doc['tree']!=tree or
                source_doc['archive']['sha256']!=normal['source_sha256'] or
                (phase=='candidate' and not _same(source_doc['parents'],normal['C_parents']))):
            raise RecordError('grade composition source manifest identity mismatch '+row)
        patch_rel = 'dev/ci/forge/'+row+'/unfix.patch'
        patch_entry = source_doc['files'].get(patch_rel)
        if type(patch_entry) is not dict or patch_entry.get('sha256')!=doc['patch_sha256']:
            raise RecordError('grade composition patch not committed at tested source '+row)
        reverted_raw,_ = _native_input_bytes(capture,doc['reverted_build_identity_record'],'grade reverted identity')
        reverted = _json(reverted_raw,'reverted build identity')
        if (type(reverted) is not dict or set(reverted)!=set(normal)|GRADE_REVERTED_EXTRA or
                reverted['patch_sha256']!=doc['patch_sha256'] or
                reverted['tested_build_identity_sha256']!=tested_digest or
                reverted['install_tree_sha256']!=doc['reverted_install_sha256'] or
                type(reverted['job_uid']) is not str or not reverted['job_uid']):
            raise RecordError('grade composition reverted identity binding '+row)
        reverted_core = {k:v for k,v in reverted.items() if k not in GRADE_REVERTED_EXTRA}
        expected_reverted = dict(normal,binary_sha256=reverted.get('binary_sha256'))
        if identity_findings(phase,reverted_core,expected_reverted):
            raise RecordError('grade composition reverted base identity mismatch '+row)
        if _same(reverted['binary_sha256'],normal['binary_sha256']) or doc['reverted_install_sha256']==doc['tested_install_sha256']:
            raise RecordError('grade composition reverted equals tested '+row)
        tested_tree = _install_manifest_check(capture,doc['tested_install_manifest'],doc['tested_install_sha256'],
                                              normal['binary_sha256'],'grade tested')
        reverted_tree = _install_manifest_check(capture,doc['reverted_install_manifest'],doc['reverted_install_sha256'],
                                                reverted['binary_sha256'],'grade reverted')
        if tested_tree['root']==reverted_tree['root']:
            raise RecordError('grade composition identical install roots '+row)
        argv = capture['record'].get('argv',[])
        if (len(argv)!=5 or Path(argv[0]).name!='bash' or argv[1]!='dev/ci/forge-check.sh' or
                argv[2]!='dev/ci/forge/'+row or argv[3]!=reverted_tree['root'] or argv[4]!=tested_tree['root']):
            raise RecordError('grade composition outer forge-check argv mismatch '+row)
        install_suffix = '/_build/install/default'
        if not reverted_tree['root'].endswith(install_suffix):
            raise RecordError('grade composition reverted install suffix mismatch '+row)
        reverted_source = reverted_tree['root'].removesuffix(install_suffix)
        for stage_field in ('patch_apply_capture','reverted_build_capture'):
            stage = _native_input_record(capture,doc[stage_field],'grade '+stage_field)
            if stage['exit']!=0:
                setup('grade composition '+stage_field+' setup exit '+str(stage['exit'])+' '+row)
            if stage.get('cwd')!=reverted_source:
                raise RecordError('grade composition '+stage_field+' reverted cwd mismatch '+row)
            if stage['inputs'].get(doc['patch_input'])!=patch_digest:
                raise RecordError('grade composition '+stage_field+' unbound patch '+row)
            stage_argv = stage['argv']
            if stage_field=='patch_apply_capture':
                if stage_argv!=['git','apply','--verbose',doc['patch_input']]:
                    raise RecordError('grade composition apply capture patch argv mismatch '+row)
            else:
                if stage['inputs'].get(doc['source_manifest_input'])!=source_digest:
                    raise RecordError('grade composition build capture unbound source manifest '+row)
                # Run the tb_world build recipe in the reverted tree; a successful `true` is not a build.
                prefix = '. "$1/treebuild.sh"; '
                budget = 'if [ -n "${TB_NJOBS:-}" ]; then tb_cpu_budget || exit 2; fi; '
                if (len(stage_argv)!=5 or Path(stage_argv[0]).name!='bash' or stage_argv[1]!='-c' or
                        stage_argv[2]!=prefix+budget+'tb_world' or stage_argv[3]!='treebuild' or
                        not Path(stage_argv[4]).is_absolute()):
                    raise RecordError('grade composition reverted build recipe argv mismatch '+row)
        stdout = _text(capture['stdout'],'grade stdout')
        if 'the reverted coqc did not compile' in stdout or 'cannot copy Control.v and Forge.v' in stdout:
            setup('grade composition reverted compile setup failure '+row)
    except RecordError as exc:
        setup(exc.reason)
    return findings


def _support_summary_section(text, title):
    lines,collecting,found = [],False,False
    header = '* '+title
    for line in text.splitlines():
        if line.startswith(header):
            collecting,found = True,True
            lines.append(line)
        elif collecting and line.startswith('* '):
            break
        elif collecting:
            lines.append(line)
    return found,lines


# The kit's support producer declares each native rocqchk_name_parts honest twin with this key prefix and phase
# honest-twin (plan v52 "Complete support roster at B and C": retained apart, never a target invocation).
SUPPORT_TWIN_PREFIX = 'SUPPORT/rocqchk_name_parts/TWIN '


def _support_classify(records):
    """Sort one role's authenticated support transports: (Make, report, {script: log}, {(key,phase): invocation},
    {(twin key, argv): declared honest twin invocation}). Declared twin invocations are kept apart: never an
    assertion, never a checker run; native_support_projection binds each one to its retention twin row."""
    makes,reports,logs,declared,twin_invocations = [],[],{},{},{}
    for capture in records:
        if type(capture) is not dict or type(capture.get('record')) is not dict:
            raise RecordError('support native malformed capture')
        record = capture['record']
        code = record.get('exit')
        if type(code) is not int or code<0 or code in (124,126,127):
            raise RecordError('support native setup tool/signal exit '+str(code))
        if record.get('inputs')!=record.get('inputs_after'):
            raise RecordError('support native changed pre/post inputs')
        for path in record.get('inputs',{}):
            _native_input_bytes(capture,path,'support native')
        argv = record.get('argv',[])
        # A non-empty program; a later empty argument is native data (rocqchk -R "$d" "" maps the empty prefix).
        if type(argv) is not list or not argv or any(type(a) is not str for a in argv) or not argv[0]:
            raise RecordError('support native malformed argv')
        tool = Path(argv[0]).name
        if tool in ('make','gmake') and 'report' in argv[1:]:
            reports.append(capture)
        elif tool in ('make','gmake') and any(a.startswith('misc/rocqchk_') and a.endswith('.log') for a in argv[1:]):
            makes.append(capture)
        elif tool=='cat' and len(argv)==2 and Path(argv[1]).name.endswith('.log'):
            name = Path(argv[1]).name.removesuffix('.log')
            if name in logs:
                raise RecordError('support native duplicate log capture '+name)
            logs[name] = capture
        else:
            case_inputs = [p for p in capture.get('inputs',{}) if Path(p).name=='support-case.json']
            if len(case_inputs)!=1:
                raise RecordError('support native missing/duplicate support-case.json')
            raw_in,digest = _native_input_bytes(capture,case_inputs[0],'support case')
            raw_out = _native_output_bytes(capture,'support-case.json','support case')
            if raw_in!=raw_out or sha256(raw_out)!=digest:
                raise RecordError('support native unbound support-case.json')
            decl = _json(raw_in,'support-case.json')
            if (type(decl) is not dict or set(decl)!={'key','phase'} or type(decl['key']) is not str or
                    decl['phase'] not in ('compiler','checker','honest-twin') or
                    (decl['phase']=='honest-twin')!=decl['key'].startswith(SUPPORT_TWIN_PREFIX)):
                raise RecordError('support native malformed declaration')
            if decl['phase']=='honest-twin':
                if _producer(argv)!='checker':
                    raise RecordError('support native honest twin is not a checker '+decl['key'])
                # Identity is (coordinate, actual argv): one coordinate may repeat with another library selection.
                pair = (decl['key'],tuple(argv))
                if pair in twin_invocations:
                    raise RecordError('support native duplicate honest twin '+decl['key'])
                twin_invocations[pair] = capture
                continue
            if _producer(argv)!=decl['phase']:
                raise RecordError('support native phase/argv mismatch '+decl['key'])
            pair = (decl['key'],decl['phase'])
            if pair in declared:
                raise RecordError('support native duplicate invocation '+decl['key']+'/'+decl['phase'])
            declared[pair] = capture
    if len(makes)!=1 or len(reports)!=1:
        raise RecordError('support native requires one make and one report capture')
    return makes[0],reports[0],logs,declared,twin_invocations


# The native shell retention grammar of misc/rocqchk_names/lib.sh (records.tsv, summary.txt).
SUPPORT_KINDS = ('fixed-log policy assertion','checker target assertion','honest checker setup/control','honest-twin')
SUPPORT_TSV_HEADER = ('ordinal','script','id','kind','exit','log','argv','verdict_file')
SUPPORT_SUMMARY_KEYS = ('script','total')+SUPPORT_KINDS+('exit',)


def _support_retention(make, script):
    """One script's retained records.tsv, summary.txt and per-record sidecars in the support Make capture.

    Returns ({case id: retained row}, [retention twin row]). A retention twin row carries what the kit's support
    producer binds a declared twin invocation to (support_producer.py native_twins): its coordinate (id), exit,
    argv (argv.nul, NUL-terminated, no empty argument), cwd and raw log. It is never projected as an assertion.
    """
    root = 'retention/'+script+'/'
    tsv_lines = _text(_native_output_bytes(make,root+'records.tsv','support retention '+script),'records.tsv').splitlines()
    if not tsv_lines or tuple(tsv_lines[0].split('\t'))!=SUPPORT_TSV_HEADER:
        raise RecordError('support native malformed records.tsv header '+script)
    summary_lines = _text(_native_output_bytes(make,root+'summary.txt','support retention '+script),'summary.txt').splitlines()
    summary = {}
    for line in summary_lines:
        parts = line.split('\t')
        if len(parts)!=2 or parts[0] in summary:
            raise RecordError('support native malformed summary.txt '+script)
        summary[parts[0]] = parts[1]
    if tuple(summary)!=SUPPORT_SUMMARY_KEYS or summary['script']!=script:
        raise RecordError('support native summary.txt fields '+script)
    _native_output_bytes(make,root+'fixtures.sha256','support retention '+script)
    tsv_rows,twin_rows,counts = {},[],collections.Counter()
    for index,line in enumerate(tsv_lines[1:],1):
        cols = line.split('\t')
        if len(cols)!=len(SUPPORT_TSV_HEADER):
            raise RecordError('support native malformed records.tsv row '+script)
        ordinal,row_script,case_id,kind,exit_str,log_rel,argv_rel,verdict_rel = cols
        if ordinal!=str(index) or row_script!=script or not re.fullmatch(r'-?[0-9]+',exit_str):
            raise RecordError('support native invalid records.tsv column '+script)
        if kind not in SUPPORT_KINDS:
            raise RecordError('support native unknown kind '+kind)
        rc = int(exit_str)
        if rc<0 or rc in (124,126,127):
            raise RecordError('support native setup exit in records.tsv '+script+'/'+case_id)
        counts[kind] += 1
        rec_prefix = root+'records/'+ordinal+'/'
        state = _text(_native_output_bytes(make,rec_prefix+'log-state.txt','support retention'),'log-state.txt').strip()
        if state not in ('present','absent') or (state=='present')==(log_rel=='-'):
            raise RecordError('support native contradictory log-state '+script+'/'+case_id)
        raw_case = _native_output_bytes(make,root+log_rel,'support raw log') if state=='present' else b''
        if _text(_native_output_bytes(make,rec_prefix+'exit.txt','support exit'),'exit.txt').strip()!=exit_str:
            raise RecordError('support native contradictory exit.txt '+script+'/'+case_id)
        cwd_raw = _native_output_bytes(make,rec_prefix+'cwd.txt','support cwd')
        argv_raw = _native_output_bytes(make,root+argv_rel,'support argv.nul') if argv_rel!='-' else None
        if kind=='honest-twin':
            if state!='present' or argv_raw is None or not argv_raw.endswith(b'\0') or b'\0\0' in argv_raw:
                raise RecordError('support native malformed honest twin row '+script+'/'+case_id)
            twin_rows.append(dict(id=case_id,exit=rc,argv=tuple(_text(argv_raw[:-1],'argv.nul').split('\0')),
                                  cwd=_text(cwd_raw,'cwd.txt').removesuffix('\n'),raw=raw_case))
            continue
        if case_id in tsv_rows:
            raise RecordError('support native duplicate records.tsv case '+script+'/'+case_id)
        tsv_rows[case_id] = dict(kind=kind,exit=rc,raw=raw_case,argv_rel=argv_rel,log_state=state)
    if summary['total']!=str(sum(counts.values())) or any(summary[k]!=str(counts[k]) for k in SUPPORT_KINDS):
        raise RecordError('support native summary.txt count mismatch '+script)
    return tsv_rows,twin_rows


def _support_observation(script, row, entry, log_text, log_capture, declared, used_pairs):
    """One frozen roster assertion from its retained row, complete script log and declared invocations."""
    case_id,expected,kind = row['id'],row['expected'],row['kind']
    if entry['kind']!=kind:
        raise RecordError('support native kind mismatch '+script+'/'+case_id)
    key = 'SUPPORT/'+script+'/'+case_id
    fixed = kind=='fixed-log policy assertion'
    honest = script=='rocqchk_private_include' and case_id.startswith('honest/')
    need = () if fixed else (('compiler','checker') if honest else ('checker',))
    case_records = []
    for phase in need:
        pair = (key,phase)
        if pair not in declared:
            raise RecordError('support native missing invocation '+key+'/'+phase)
        used_pairs.add(pair)
        case_records.append(declared[pair])
    if fixed and entry['argv_rel']!='-':
        raise RecordError('support native fixed-log carries argv '+key)
    if not fixed:
        checker = declared[(key,'checker')]
        if checker['record']['exit']!=entry['exit']:
            raise RecordError('support native exit mismatch '+key)
    raw_text = _text(entry['raw'],key)
    observed,ok = None,False
    if script=='rocqchk_name_parts':
        case_re = re.compile(r'^CASE '+re.escape(case_id)+r' observed=(\S+) exit=(-?\d+) verdict=(present|absent) .*\n  row=(\S+) blocks=\d+$',re.M)
        cases = case_re.findall(log_text)
        results = re.findall(r'^RESULT '+re.escape(case_id)+r' (ok|MISMATCH:.*)$',log_text,re.M)
        if len(cases)==1 and len(results)==1:
            reading,case_rc,_,rule = cases[0]
            result_val = 'ok' if results[0]=='ok' else results[0]
            observed = dict(reading=reading,rule=rule,result=result_val,occurrences=1)
            ok = int(case_rc)==entry['exit'] and result_val=='ok' and _same(observed,expected)
    elif honest:
        findings = honest_include_findings(key,case_id.removeprefix('honest/'),case_records,log_text,expected)
        observed = dict(exit=entry['exit'],fixture_compiles=declared[(key,'compiler')]['record']['exit']==0,occurrences=1)
        ok = not findings and _same(observed,expected)
    elif script=='rocqchk_private_include':
        target = case_id.removeprefix('target/')
        matches = re.findall(r'^case '+re.escape(target)+r': (accepted|refused: .*)$',log_text,re.M)
        outcome = 'accept' if entry['exit']==0 else 'refuse'
        pattern = expected.get('diagnostic_regex')
        matched = pattern is None or (re.search(pattern,raw_text) is not None and
                                      len(matches)==1 and re.search(pattern,matches[0]) is not None)
        observed = dict(outcome=outcome,diagnostic_regex=pattern if matched else None,occurrences=len(matches))
        ok = len(matches)==1 and matched and _same(observed,expected)
    elif script=='rocqchk_alias_label':
        outcome = 'accept' if entry['exit']==0 else 'refuse'
        pattern = expected.get('diagnostic_regex')
        matched = pattern is None or re.search(pattern,raw_text) is not None
        observed = dict(outcome=outcome,diagnostic_regex=pattern if matched else None,occurrences=1)
        ok = matched and _same(observed,expected)
    elif script=='rocqchk_name_library':
        findings = name_library_probe_findings(key,case_id,[log_capture]+case_records,log_text,expected)
        observed = dict(result='PASS-REFUSED' if not findings else 'FAIL',
                        exit='nonzero' if entry['exit']!=0 else 'zero',
                        forged_raw_ib_line=any('raw line yes' in f for f in findings),
                        message=expected['message'] if not findings else '',occurrences=1)
        ok = not findings and _same(observed,expected)
    elif script=='rocqchk_admitted_summary':
        found_unsafe,unsafe_lines = _support_summary_section(raw_text,'Constants/Inductives relying on unsafe (co)fixpoints')
        found_admit,admit_lines = _support_summary_section(raw_text,'Libraries admitted without checking')
        found_idx,idx_lines = _support_summary_section(raw_text,'Inductives relying on indices not mattering')
        actual = {}
        if 'unsafe_fixpoints' in expected['assertions']:
            if any('unsafe (co)fixpoints: <none>' in line for line in unsafe_lines):
                actual['unsafe_fixpoints'] = '<none>'
            else:
                actual['unsafe_fixpoints'] = [line[4:] for line in unsafe_lines if line.startswith('    ')]
        if 'admitted_libraries' in expected['assertions']:
            actual['admitted_libraries'] = [line[4:] for line in admit_lines if line.startswith('    ')]
        if 'admitted_libraries_section' in expected['assertions']:
            actual['admitted_libraries_section'] = found_admit
        if 'indices_not_mattering' in expected['assertions']:
            actual['indices_not_mattering'] = [line[4:] for line in idx_lines if line.startswith('    ')]
        # observed keeps the full section lists; the judgment is the native script's (see _support_expected_holds).
        observed = dict(exit=entry['exit'],assertions=actual,occurrences=1)
        ok = entry['exit']==expected['exit'] and _support_expected_holds(script,observed,expected)
    return dict(script=script,id=case_id,kind=kind,status='ok' if ok else 'fail',
                checker_runs=0 if fixed else 1,observed=observed)


def _support_expected_holds(script, observed, expected):
    """Whether one support observation meets its frozen roster expectation: the membership rule of
    _support_observation and validate_support_runs. (_raw_row's non-native SUPPORT fallback judges the same roster
    rows with its own substring rule.) rocqchk_admitted_summary judges as its native script asserts: a list-valued
    assertion holds when every expected entry is a line of the section (`grep -qx '    Lib'`; the section may list
    more, such as B's Corelib.Init libraries), while "<none>", admitted_libraries_section and the other fields stay
    exact. Every other script's observation must equal its expectation."""
    if script!='rocqchk_admitted_summary':
        return _same(observed,expected)
    if (type(observed) is not dict or type(expected) is not dict or set(observed)!=set(expected) or
            type(observed.get('assertions')) is not dict or type(expected.get('assertions')) is not dict):
        return False
    if any(not _same(observed[field],expected[field]) for field in expected if field!='assertions'):
        return False
    got,want = observed['assertions'],expected['assertions']
    if set(got)!=set(want):
        return False
    for name,value in want.items():
        if type(value) is list:
            if type(got[name]) is not list or any(item not in got[name] for item in value):
                return False
        elif not _same(got[name],value):
            return False
    return True


def _support_declared_script(key):
    """The <script> part of a declared SUPPORT/<script>/<coordinate> invocation key."""
    return key.split('/')[1]


def _support_bound_twins(twin_invocations, twin_rows, log_text, roster_rows):
    """Bind rocqchk_name_parts' declared twin invocations to its retention twin rows; return its cached twins.

    The reader checks at least what the kit's support producer binds (support_producer.py native_twins and expand).
    Each row's coordinate is '<case dir> <mode> <j1|j2>', with the mode and worker mode of a frozen checker row. The
    rows' (SUPPORT_TWIN_PREFIX+coordinate, argv.nul) pairs and the declared invocations' (key, argv) pairs are one
    population. The script log prints one TWIN line per row. Each invocation has its row's exit, cwd and
    stdout+stderr bytes. A cached twin is one bound row, with 0 checker runs.
    """
    modes = {tuple(row['id'].rsplit(' ',2)[1:]) for row in roster_rows if row['kind']!='fixed-log policy assertion'}
    rows = {}
    for row in twin_rows:
        parts = row['id'].rsplit(' ',2)
        if (len(parts)!=3 or tuple(parts[1:]) not in modes or parts[0].startswith('/') or
                any(part in ('','.','..') for part in parts[0].split('/'))):
            raise RecordError('support native unknown honest twin coordinate '+row['id'])
        pair = (SUPPORT_TWIN_PREFIX+row['id'],row['argv'])
        if pair in rows:
            raise RecordError('support native duplicate retention twin row '+row['id'])
        rows[pair] = row
    if set(rows)!=set(twin_invocations):
        raise RecordError('support native missing/extra honest twin '+repr(sorted(set(rows)^set(twin_invocations))[0]))
    printed = re.findall(r'^TWIN (.+) observed=',log_text,re.M)
    if collections.Counter(printed)!=collections.Counter(row['id'] for row in twin_rows):
        raise RecordError('support native TWIN log/retention population mismatch')
    for pair,row in rows.items():
        capture = twin_invocations[pair]
        bound = dict(exit=capture['record']['exit'],cwd=capture['record'].get('cwd'),
                     raw=_native_output_bytes(capture,'stdout.txt','support twin')+
                         _native_output_bytes(capture,'stderr.txt','support twin'))
        wrong = [field for field in ('exit','cwd','raw') if bound[field]!=row[field]]
        if wrong:
            raise RecordError('support native unbound honest twin '+'/'.join(wrong)+' '+pair[0])
    return [dict(id=row['id'],status='ok' if row['exit']==0 else 'fail',checker_runs=0) for row in twin_rows]


def native_support_projection(records, role='candidate', scripts=None):
    """Project native support Make/report/log/invocation transports into validate_support_runs facts."""
    if role not in ('baseline','candidate') or type(records) is not list or not records:
        raise RecordError('support native malformed records')
    selected = tuple(manifest('support-scripts')) if scripts is None else tuple(scripts)
    if not selected or any(script not in manifest('support-scripts') for script in selected):
        raise RecordError('support native unknown script selection')
    roster = _source_json('audited-reaching-map/misc-support-roster.json')['rows']
    by_script = {script:[row for row in roster if row['script']==script] for script in selected}
    make,report,logs,declared,twin_invocations = _support_classify(records)
    revision = make.get('bindings',{}).get('B' if role=='baseline' else 'C')
    script_rows,assertions,cached_twins,used_pairs = [],[],[],set()
    for script in selected:
        if script not in logs:
            raise RecordError('support native missing log capture '+script)
        log_capture = logs[script]
        log_raw = _native_output_bytes(log_capture,'stdout.txt','support log '+script)
        make_log = _native_output_bytes(make,script+'.log','support make log '+script)
        if log_raw!=make_log:
            raise RecordError('support native log mismatch '+script)
        log_text = _text(log_raw,script+'.log')
        if '==========> TESTING misc/'+script+'.sh <==========' not in log_text:
            raise RecordError('support native wrong script log '+script)
        script_rows.append(dict(id=script,log_state='present' if log_raw else 'empty',
                                success=not support_script_findings(script,log_text)))
        tsv_rows,twin_rows = _support_retention(make,script)
        # Twins stay apart: never projected as an assertion and never counted as a checker run.
        if script=='rocqchk_name_parts':
            cached_twins += _support_bound_twins(twin_invocations,twin_rows,log_text,by_script[script])
        elif twin_rows:
            raise RecordError('support native honest twin outside rocqchk_name_parts '+script)
        want_ids = [row['id'] for row in by_script[script]]
        if set(tsv_rows)!=set(want_ids):
            raise RecordError('support native records.tsv population mismatch '+script)
        for row in by_script[script]:
            assertions.append(_support_observation(script,row,tsv_rows[row['id']],log_text,log_capture,
                                                   declared,used_pairs))
    extra = {pair for pair in declared if _support_declared_script(pair[0]) in selected} - used_pairs
    if extra:
        raise RecordError('support native extra invocation '+repr(sorted(extra)[0]))
    return dict(revision=revision,make_exit=make['record']['exit'],report_exit=report['record']['exit'],
                scripts=script_rows,assertions=assertions,cached_twins=cached_twins)


def _native_support_layout(captures):
    """Detect native retention by output names, regardless of which support capture holds it.

    Every script's retention belongs on the one Make capture. Finding it elsewhere still triggers the
    native projection, whose placement checks refuse it rather than using the normalized per-row fallback.
    """
    return any(type(capture) is dict and
               any('retention/'+script+'/records.tsv' in capture.get('outputs',{})
                   for script in manifest('support-scripts'))
               for capture in captures)


def _native_support_verdict(projected, script, case_id):
    """The one projected-row lookup: (passed, reason) of SUPPORT/<script>/<case_id>."""
    entry = next((r for r in projected['assertions'] if r['script']==script and r['id']==case_id),None)
    return (entry is not None and entry['status']=='ok'), 'native support '+script+'/'+case_id




def support_script_findings(script, text):
    ok = ('==========> TESTING misc/' + script + '.sh <==========' in text and
          '==========> SUCCESS <==========' in text and
          re.search(re.escape(script) + r'\.sh?[^\n]*',text) is not None)
    return [] if ok and '==========> FAILURE <==========' not in text else [script + ' missing SUCCESS or failed log']


def consumer_log_findings(check_name, text, make_exit=0):
    if check_name not in CONSUMER_UNITS:
        return ['unknown consumer unit '+str(check_name)]
    return native_unit_findings(check_name,text,make_exit)


# The one identity-binding policy. Each purpose names exactly the identities
# an execution of that phase can observe; no phase may require a future one.
COMMON_RUN_FIELDS = ('tests_sha256','tests_generation','image','ocaml')
CAPTURE_FIELDS = {
    'baseline': ('B','B_tree','source_sha256','binary_sha256')+COMMON_RUN_FIELDS,
    'candidate': ('B','B_tree','H','C','C_tree','C_parents','source_sha256','binary_sha256')+COMMON_RUN_FIELDS,
    'mutant-build': ('H','C','C_tree','C_parents','source_sha256')+COMMON_RUN_FIELDS+('mutant','patch_sha256'),
    'mutant-assertion': ('H','C','C_tree','C_parents','source_sha256','binary_sha256')+COMMON_RUN_FIELDS+
                        ('mutant','patch_sha256'),
    'release-read': ('B','B_tree','H','C','C_tree','C_parents'),
    'publication-create': ('B','B_tree','H','C','C_tree','C_parents','M','tag'),
    'publication-read': ('B','B_tree','H','C','C_tree','C_parents','M','A','tag'),
}
BINDING_CONTROLS = {'source_sha256':'wrong-source','tests_sha256':'wrong-tests','tests_generation':'wrong-tests',
                    'ocaml':'wrong-runtime','image':'wrong-runtime','binary_sha256':'wrong-runtime'}
BUILD_PROFILES = {
    'focused-developer': ('tb_recipe','tb_ounit','tb_build','_build/install/default'),
    'complete-suite-developer': ('tb_recipe_full','tb_full_suite_deps','tb_build_full','_build/install/default'),
    'release-install': ('tb_recipe_release',None,'tb_build_release','release-prefix')}
PROFILE_FIELDS = ('build_profile','recipe_source','runtime_identity')
PROFILE_CONTROLS = ('profile-missing','profile-wrong-recipe','profile-wrong-binary','profile-label-spoofed',
                    'profile-release-fallback','profile-source-mismatch')
COLLECTION_CONTROLS = ('collection-contract-missing','collection-contract-wrong','collection-contract-label-only')


def _recipe_source_ok(value, profile):
    if type(value) is not dict or set(value)!={'path','sha256','recipe','setup','build','install_prefix'}:
        return False
    if profile not in BUILD_PROFILES:
        return False
    recipe,setup,build,prefix = BUILD_PROFILES[profile]
    return (value['path']=='kit/treebuild.sh' and _identity_type_ok('source_sha256',value['sha256']) and
            _same([value['recipe'],value['setup'],value['build'],value['install_prefix']],[recipe,setup,build,prefix]))


def _runtime_identity_ok(value):
    return _same(value,dict(id='ocaml-4.14.2-64-tag245',image=PRIMARY_IMAGE,ocaml='4.14.2',
                            word_size=64,last_non_constant_constructor_tag=245))


def _capture_fields(purpose, expected):
    fields = CAPTURE_FIELDS[purpose]
    if 'build_profile' in expected:
        fields += PROFILE_FIELDS
    return fields


def _identity_type_ok(field, value):
    hex40 = lambda v: type(v) is str and re.fullmatch('[0-9a-f]{40}',v) is not None
    hex64 = lambda v: type(v) is str and re.fullmatch('[0-9a-f]{64}',v) is not None
    if field in ('B','B_tree','H','C','C_tree','M','A','consumer_base','consumer_head'):
        return hex40(value)
    if field=='C_parents':
        return type(value) is list and bool(value) and all(map(hex40,value)) and len(set(value))==len(value)
    if field in ('source_sha256','tests_sha256','patch_sha256'):
        return hex64(value)
    if field=='tests_generation':
        return type(value) is str and re.fullmatch('[1-9][0-9]*',value) is not None
    if field=='binary_sha256':
        return (type(value) is dict and bool(value) and
                all(type(k) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._+-]*',k) and hex64(v) for k,v in value.items()))
    if field in ('image','I'):
        return type(value) is str and re.fullmatch('sha256:[0-9a-f]{64}',value) is not None
    if field=='ocaml':
        return type(value) is str and re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+',value) is not None
    if field=='mutant':
        return type(value) is str and value in MUTANT_BINDINGS
    if field=='tag':
        return type(value) is str and re.fullmatch(r'bet/[A-Za-z0-9._/-]+',value) is not None
    if field=='build_profile':
        return type(value) is str and value in BUILD_PROFILES
    if field=='recipe_source':
        return any(_recipe_source_ok(value,profile) for profile in BUILD_PROFILES)
    if field=='runtime_identity':
        return _runtime_identity_ok(value)
    raise ValueError('unknown identity field '+field)


def role_expectation(expected, role):
    """Resolve a role's identities: role-specific values override the shared ones."""
    resolved = {k:v for k,v in expected.items() if k!='roles'}
    resolved.update(expected.get('roles',{}).get(role,{}))
    return resolved


# identity_findings' purpose/command rule: a pre-build identity cannot bind a test executable, and a test identity
# cannot bind an API read.
TEST_EXECUTABLES = frozenset(('rocqchk','rocq','coqc'))
API_READERS = frozenset(('gh','dispatch','knives'))
# Command wrappers and the GNU coreutils option grammar _executed_programs resolves them with: (options that take a
# value, options that take none, operands before the wrapped command, such as timeout's DURATION). Each wrapper stops
# reading options at its first operand; env then takes NAME=VALUE operands, and splits -S's value into words that it
# reads again as arguments.
COMMAND_WRAPPERS = {
    'env':(('-u','--unset','-C','--chdir','-S','--split-string'),
           ('-i','--ignore-environment','-0','--null','-v','--debug','--list-signal-handling',
            '--default-signal','--ignore-signal','--block-signal'),0),
    'timeout':(('-k','--kill-after','-s','--signal'),('-f','--foreground','-p','--preserve-status','-v','--verbose'),1),
    'nice':(('-n','--adjustment'),(),0),
    'stdbuf':(('-i','--input','-o','--output','-e','--error'),(),0),
    'nohup':((),(),0),
}
# A shell given -c runs its command string, with its later arguments as $0, $1, ...
COMMAND_SHELLS = frozenset(('sh','bash','dash','ksh','zsh'))
_SHELL_QUOTING = re.compile(r'''['"\\]''')
_SHELL_WORD_BREAK = re.compile(r'[\s;&|()<>`{}$=:]+')


def _wrapped_command(wrapper, args):
    """The command one known wrapper runs with these arguments, or None when its options do not parse."""
    valued,flags,operands = COMMAND_WRAPPERS[wrapper]
    short_flags = ''.join(flag[1] for flag in flags if len(flag)==2)
    args = list(args)
    while args and args[0].startswith('-') and args[0]!='-':
        arg = args.pop(0)
        if arg=='--':
            break
        if wrapper=='nice' and re.fullmatch(r'-[-+]?[0-9]+',arg):
            continue  # nice's obsolete -ADJUSTMENT form
        if arg.startswith('--'):
            option,attached,value = arg.partition('=')
        else:
            # A cluster of short flags, then at most one valued option whose value is the rest or the next word.
            rest = arg[1:].lstrip(short_flags)
            if not rest:
                continue
            option,value = '-'+rest[0],rest[1:]
            attached = value
        if option not in valued:
            if option in flags:
                continue
            return None
        if not attached:
            if not args:
                return None
            value = args.pop(0)
        if option in ('-S','--split-string'):
            try:
                args = shlex.split(value)+args
            except ValueError:
                return None
    if wrapper=='env':
        if args[:1]==['-']:
            args.pop(0)
        while args and '=' in args[0]:
            args.pop(0)
    return args[operands:]


def _shell_runs_string(args):
    """Whether a shell's options, before its first operand, select -c."""
    index = 0
    while index<len(args) and args[index][:1] in ('-','+') and args[index] not in ('-','--'):
        option = args[index]
        if option[0]=='-' and not option.startswith('--') and 'c' in option[1:]:
            return True
        # -o/+o and -O/+O, alone or ending a cluster, and bash's --rcfile/--init-file take the next word.
        takes_word = option in ('--rcfile','--init-file') or (not option.startswith('--') and option[-1] in 'oO')
        index += 2 if takes_word else 1
    return False


def _named_programs(args):
    """The basename of every shell word of these arguments, with quotes and backslashes removed."""
    return {Path(word).name for arg in args for word in _SHELL_WORD_BREAK.split(_SHELL_QUOTING.sub('',arg)) if word}


def _executed_programs(argv):
    """Basenames of the programs one recorded argv may execute: the one command rule of identity_findings.

    A known wrapper (COMMAND_WRAPPERS) runs the command its option grammar leaves; when its options do not parse,
    every program its arguments name counts. A shell given -c (COMMAND_SHELLS) may run any program its command string
    or positional arguments name. Any other program runs only itself, never a later argument: the stage readback
    `sha256sum <bin>/rocq <bin>/rocqchk` hashes the built binaries and executes neither."""
    while argv:
        program = Path(argv[0]).name
        if program in COMMAND_WRAPPERS:
            wrapped = _wrapped_command(program,argv[1:])
            if wrapped is None:
                return {program}|_named_programs(argv[1:])
            if not wrapped:
                return {program}
            argv = wrapped
        elif program in COMMAND_SHELLS and _shell_runs_string(argv[1:]):
            return {program}|_named_programs(argv[1:])
        else:
            return {program}
    return set()


def identity_findings(purpose, observed, expected, exact=True, argv=None):
    """Field names whose observed identity is absent, mistyped or not the expected one.

    ``exact`` additionally refuses observed identities outside the purpose, such
    as a baseline record that claims the future candidate head.
    """
    if isinstance(expected,dict) and 'build_profiles' in expected and expected['build_profiles']:
        profile = observed.get('build_profile') if isinstance(observed,dict) else None
        if not _identity_type_ok('build_profile',profile):
            return ['build_profile']
        expected = _profile_expectation(expected,purpose,profile)
    fields = _capture_fields(purpose,expected) if isinstance(expected,dict) else CAPTURE_FIELDS[purpose]
    if not isinstance(expected,dict):
        raise RecordError('malformed independent expectation '+purpose)
    for field in fields:
        if not _identity_type_ok(field,expected.get(field)):
            raise RecordError('malformed independent expectation '+field)
    if not isinstance(observed,dict):
        return list(fields)
    optional = set()
    if 'build_profile' in expected:
        optional.add('build_jobs')
        if expected['build_profile']=='complete-suite-developer' and not purpose.endswith('-build'):
            optional.add('dependency_manifest')
    findings = ['unexpected '+k for k in sorted(set(observed)-set(fields)-optional)] if exact else []
    if 'build_jobs' in observed and 'build_jobs' in optional:
        if type(observed['build_jobs']) is not int or observed['build_jobs']<1:
            findings.append('build_jobs')
        elif 'build_jobs' in expected and observed['build_jobs']!=expected['build_jobs']:
            findings.append('build_jobs')
    if 'dependency_manifest' in observed and 'dependency_manifest' in optional:
        if type(observed['dependency_manifest']) is not dict or not observed['dependency_manifest']:
            findings.append('dependency_manifest')
    for field in fields:
        value = observed.get(field)
        if field=='binary_sha256' and _identity_type_ok(field,value):
            findings += ['binary_sha256/'+name for name in expected[field] if value.get(name)!=expected[field][name]]
            if set(value)!=set(expected[field]):
                findings.append('binary_sha256')
        elif not _identity_type_ok(field,value) or not _same(value,expected[field]):
            findings.append(field)
    if 'build_profile' in expected and not _recipe_source_ok(observed.get('recipe_source'),expected['build_profile']):
        findings.append('recipe_source')
    if argv is not None:
        # read_record has already required a non-empty list of strings (load_bundle passes record['argv']).
        executed = _executed_programs(argv)
        if purpose.endswith('-build') and executed & TEST_EXECUTABLES:
            findings.append('purpose/command: a test executable cannot use a pre-build identity')
        if purpose in ('baseline','candidate','mutant-assertion') and executed & API_READERS:
            findings.append('purpose/command: an API read is not a test execution')
    return findings


def r1_required(role):
    """The one R1 required-row projection of the authenticated expanded source roster."""
    return [{field:row[field] for field in ('key','path','kind')} for row in expanded_roster(role)]


def profile_verdict(facts):
    rows = facts.get('rows',[])
    for stage in facts.get('stages',[]):
        if stage.get('status') != 'ok':
            return dict(status='setup',reason=stage['name'] + ': ' + stage.get('reason','failed'),
                        rows={r['key']:'not run' for r in rows},defect_rows=[])
    failed = [r for r in rows if r.get('status') != 'ok']
    return dict(status='fail' if failed else 'pass',reason='; '.join(r['key']+': '+r.get('reason','failed') for r in failed),
                rows={r['key']:r['status'] for r in rows},defect_rows=[r['key'] for r in failed if r['kind']=='behavior'])


def collect_profile(job_dir):
    root = Path(job_dir)
    texts = '\n'.join(_text(_bytes(p),p) for p in root.rglob('*') if p.is_file() and p.suffix in ('.txt','.log','.json'))
    for needle in ('vo_segments','vo_segments.py','vo_segments import','BackoffLimitExceeded'):
        if needle in texts:
            return dict(status='setup',reason=needle,rows={},defect_rows=[])
    rows = []
    for path in root.glob('logs/misc/rocqchk_cyclic.log'):
        rows = parse_cyclic_log(_text(_bytes(path),path))
    mapped = {k:('ok' if s=='ok' else 'not run' if reason=='not run' else 'fail') for k,s,_,reason in rows}
    behavior = manifest('behavior-cyclic')
    if not rows or all(mapped.get(key)=='not run' for key in behavior):
        return dict(status='setup',reason='not run: fixture/setup failure',
                    rows={k:'ok' if status=='ok' else 'not run' for k,status in mapped.items()},defect_rows=[])
    failed = [k for k,v in mapped.items() if v != 'ok']
    return dict(status='fail' if failed else 'pass',reason='; '.join(k + ' ' + mapped[k] for k in failed),rows=mapped,
                defect_rows=[k for k in failed if mapped[k]=='fail'])


def validate_r1_rows(facts, expected):
    want = r1_required(facts.get('role'))
    rows = facts.get('rows',[])
    findings = _inventory('row',[r.get('key') for r in rows],[r['key'] for r in want])
    if [r.get('key') for r in rows] != [r['key'] for r in want]:
        findings.append('row order/population mismatch')
    for row, target in zip(rows,want):
        for field in ('path','kind'):
            if row.get(field) != target[field]:
                findings.append('row ' + target['key'] + ' ' + field)
        if row.get('status') not in ('ok','fail'):
            findings.append('row ' + target['key'] + ' partial status')
    return findings


def r1_report(facts, expected):
    profile = profile_verdict(facts)
    if profile['status'] == 'setup':
        return 2,'READ ERROR setup ' + profile['reason'] + '\n'
    role = facts.get('role')
    if role not in ('baseline','candidate'):
        return 2,'READ ERROR unknown role '+str(role)+'\n'
    mismatches = identity_findings(role,facts.get('bindings',{}),role_expectation(expected,role),exact=False)
    if mismatches:
        return 2,'READ ERROR binding ' + mismatches[0] + '\n'
    rows_bad = validate_r1_rows(facts,expected)
    if rows_bad:
        return 2,'READ ERROR ' + rows_bad[0] + '\n'
    bind, role = facts['bindings'],facts['role']
    lines = (['baseline %s tree %s' % (bind['B'],bind['B_tree'])] if role == 'baseline' else
             ['head '+bind['H'],'candidate %s tree %s parents %d' % (bind['C'],bind['C_tree'],len(bind['C_parents']))])
    lines.append('cases required: %d' % len(facts['rows']))
    passed = 0
    for row in facts['rows']:
        if row['status'] == 'ok':
            lines.append('ok '+row['key'])
            passed += 1
        else:
            lines.append('FAIL %s (path %s): %s' % (row['key'],row['path'],row['reason']))
    lines.append('cases passed: %d' % passed)
    if role=='baseline':
        preserved = [r for r in facts['rows'] if r['kind']!='behavior' and r['status']!='ok']
        if preserved:
            return 2,'READ ERROR preserved regression '+preserved[0]['key']+'\n'
    return (0 if passed==len(facts['rows']) else 1),'\n'.join(lines)+'\n'


def validate_baseline_pair(baseline, candidate, expected):
    findings = []
    for facts in (baseline,candidate):
        code,text = r1_report(facts,expected)
        if code == 2:
            findings.append(text.strip())
    behavior = [r for r in baseline.get('rows',[]) if r.get('status')=='fail' and r.get('kind')=='behavior']
    if not behavior:
        findings.append('negative control missing real baseline behavior failure')
    findings += ['baseline preserved '+r['key'] for r in baseline.get('rows',[]) if r.get('status')!='ok' and r.get('kind')!='behavior']
    findings += ['candidate '+r['key'] for r in candidate.get('rows',[]) if r.get('status')!='ok']
    return findings


def r1_stdout_problems(text, role, expected):
    rows = r1_required(role)
    # Stdout exposes source/count/row identity, not per-profile binary proof. Native collection owns that proof.
    text_expected = {key:value for key,value in role_expectation(expected,role).items() if key!='build_profiles'}
    bindings = {key:text_expected[key] for key in CAPTURE_FIELDS[role]}
    facts = dict(role=role,bindings=bindings,stages=[],rows=[dict(r,status='ok',reason='') for r in rows])
    lines = text.splitlines()
    for line in lines:
        m = re.fullmatch(r'FAIL (\S+) \(path (.+)\): (.*)',line)
        if m:
            for row in facts['rows']:
                if row['key']==m[1] and row['path']==m[2]:
                    row.update(status='fail',reason=m[3])
    _,canonical = r1_report(facts,text_expected)
    return [] if canonical==text else ['R4 map: R1 stdout row/count/identity mismatch: '+text]


def validate_support_runs(facts, expected):
    findings = []
    roster = _source_json('audited-reaching-map/misc-support-roster.json')['rows']
    by_key = {r['script']+'/'+r['id']:r for r in roster}
    for role in ('baseline','candidate'):
        data = facts.get('support',{}).get(role,{})
        if data.get('revision') != expected['B' if role=='baseline' else 'C']:
            findings.append('support revision '+role)
        if data.get('make_exit') != 0:
            findings.append('support make failed '+role)
        if data.get('report_exit') != 0:
            findings.append('support-report-failed '+role)
        scripts = data.get('scripts',[])
        findings += validate_inventory('support-scripts',[r['id'] for r in scripts])
        for row in scripts:
            if row.get('log_state') != 'present':
                findings.append('support-log-'+str(row.get('log_state'))+' '+row['id'])
            if row.get('success') is not True:
                findings.append('support-success-row-missing '+row['id'])
        assertions = data.get('assertions',[])
        keys = [r['script']+'/'+r['id'] for r in assertions]
        findings += ['support-count-short '+f for f in validate_inventory('support-records',keys) if 'missing' in f]
        findings += ['support-duplicate-case '+f for f in validate_inventory('support-records',keys) if 'duplicate' in f]
        findings += ['support-substituted-case '+f for f in validate_inventory('support-records',keys) if 'unexpected' in f]
        for row,key in zip(assertions,keys):
            target = by_key.get(key)
            if target is None:
                # Substitution must identify both the removed and inserted coordinates.
                findings.append('support-substituted-case '+key)
                for missing in set(by_key)-set(keys):
                    findings.append('support-substituted-case missing '+missing)
                continue
            if row.get('status') != 'ok' or not _support_expected_holds(target['script'],row.get('observed'),
                                                                        target['expected']):
                findings.append('support-fail-under-make-zero '+key)
            runs = 0 if target['kind']=='fixed-log policy assertion' else 1
            if row.get('kind') != target['kind'] or type(row.get('checker_runs')) is not int or row['checker_runs'] != runs:
                findings.append('support-fixed-log-as-run '+key)
        for twin in data.get('cached_twins',[]):
            if twin.get('checker_runs') != 0 or twin.get('status') != 'ok':
                findings.append('support-fixed-log-as-run cached '+twin.get('id',''))
        bugs = data.get('bugs',[])
        findings += validate_inventory('kernel-bug-pairs',[r['id'] for r in bugs])
        for row in bugs:
            if row.get('compile') != 'ok' or row.get('checker') != 'ok':
                findings.append('support-bug-pair-missing '+row['id'])
        units = data.get('units',[])
        findings += _inventory('consumer units',[r['id'] for r in units],CONSUMER_UNITS)
        for unit in units:
            name = unit['id']
            if name not in CONSUMER_UNITS:
                continue
            if unit.get('log_state') != 'present' or unit.get('summary') is not True or unit.get('make_exit') != 0:
                findings.append('support-consumer-log-missing '+name)
            cases = unit.get('cases',[])
            problems = validate_inventory('consumer:'+name,[r['id'] for r in cases])
            for problem in problems:
                findings.append(('support-consumer-short ' if 'missing' in problem else 'support-consumer-extra ')+problem)
            findings += [name+' '+r['id']+' failed' for r in cases if r.get('status')!='succeeded']
        logs = data.get('misc',[])
        findings += validate_inventory('consumer-misc-logs',[r['id'] for r in logs])
        findings += [r['id']+' missing/failed log' for r in logs if r.get('log_state')!='present' or r.get('success') is not True]
        if data.get('votour',{}).get('status') != 'guided-display':
            findings.append('support-votour-refusal VOTOUR/cyclic-summary')
        ext = data.get('external',{})
        if ext.get('compile') != 'ok' or ext.get('tool') != 'ok':
            findings.append('support-ext-setup compile')
        if ext.get('exit') != 0 or ext.get('errors') or ext.get('unknown_lines'):
            findings.append('support-ext-error '+repr(ext.get('errors'))+' '+repr(ext.get('unknown_lines')))
        files = ext.get('files',[])
        findings += ['support-ext-count '+f for f in validate_inventory('vo_relevance-files',[r['id'] for r in files])]
        findings += ['support-ext-refuse '+r['id'] for r in files if r.get('refused')!=0 or r.get('status')!='ok']
    return findings


def _map_rows(rows, label, identity='path'):
    """Validate a map's row identities before indexing or comparing any member."""
    if type(rows) is not list:
        return [label+' malformed rows'],[]
    findings,valid = [],[]
    for row in rows:
        key = None
        if type(row) is dict:
            if identity=='hunk':
                source = row.get('source')
                if type(source) is dict:
                    key = source.get('id')
            else:
                key = row.get(identity)
        if type(key) is not str or not key:
            findings.append(label+' malformed identity')
        else:
            valid.append((key,row))
    return findings,valid


def _map_strings(values, label, expected):
    if type(values) is not list or any(type(value) is not str or not value for value in values):
        return [label+' malformed population']
    return _inventory(label,values,expected)


def _path_kind(path):
    """The obligation kind a B..C path's evidence row states: interfaces build/API, prose per-sentence review."""
    return ('build/API' if path.endswith('.mli') else 'claim-review' if path.endswith(('.md','.rst')) else
            'support' if path=='.gitignore' else 'runtime')


def _path_evidence_findings(path, row, target):
    """One component map's evidence row of one path against its independently expected row."""
    findings = []
    kind = _path_kind(path)
    if row.get('kind')!=kind or target.get('kind')!=kind:
        findings.append(path+' kind required '+kind)
    for key in ('kind','entry','call_chain','required'):
        if type(row.get(key)) is not str or not row[key].strip() or row[key]!=target.get(key):
            findings.append(path+' '+key+' required '+str(target.get(key)))
    if kind=='claim-review':
        sentences = row.get('sentences')
        if type(sentences) is not list or not sentences or not _same(sentences,target.get('sentences')):
            findings.append(path+' sentence-level claim-review missing/changed')
            return findings
        seen = set()
        for sentence in sentences:
            if (type(sentence) is not dict or type(sentence.get('sentence')) is not str or
                    not sentence['sentence'].strip() or type(sentence.get('source')) is not str or
                    not sentence['source'].strip() or sentence.get('reviewed') is not True or
                    type(sentence.get('cases')) is not list or not sentence['cases'] or
                    any(type(case) is not str or not case for case in sentence['cases'])):
                findings.append(path+' invalid sentence review')
            elif sentence['sentence'] in seen:
                findings.append(path+' duplicate sentence review')
            else:
                seen.add(sentence['sentence'])
    return findings


def _timeformat_fix_findings(path, row, prefix=''):
    """One row of the TIMEFORMAT fix component against its TIMEFORMAT_FIX row: b_blob, h_blob and the exact one-line
    delta. prefix names an expected row."""
    return [prefix+path+' '+key+' required '+want for key,want in TIMEFORMAT_FIX[path].items() if row.get(key)!=want]


def validate_path_map(facts, expected):
    """The whole-C B..C path map: H's frozen component, the separate VM member component, H's separate adjacent-fix
    component and their exact union.

    expected.evidence is H's port/inherited/harness map (its 114 kept/EQ paths and the harness paths); it stays
    that component's complete obligation. expected.vm_evidence is the separate BET-2571 member-contribution map
    of exactly VM_MEMBER_PATHS; each of its rows also binds member_delta_sha256 (the recorded member delta of
    the path) and c_delta_sha256 (C's actual B..C delta of it). expected.timeformat_evidence is the separate
    TIMEFORMAT_FIX_COMPONENT map of exactly the two TIMEFORMAT_FIX paths, which neither H's map nor the harness list
    names; each of its rows, and each row of facts.timeformat_evidence (C's observation), also binds b_blob, h_blob
    and delta_sha256 to TIMEFORMAT_FIX. facts.candidate_paths must be the exact union of the three components, the
    actual conflict paths and the harness paths, each of them mapped; a path that both H's and the VM component name
    keeps both rows. The C-minus-B guard admits only the recorded H delta, the recorded VM contribution, reviewed
    adaptations (an expected VM row that records an adapted c_delta_sha256) and exactly the two one-line
    TIMEFORMAT_FIX deltas; kernel/byterun/rocq_interp.c admits no adaptation (vm-interp-extra-delta).
    """
    findings,entries = _map_rows(expected.get('evidence'),'expected path evidence')
    targets = dict(entries)
    known = {row['path'] for row in source_hunk_census()['paths']
             if row['disposition']!='dropped-by-resolution'} | set(HARNESS_PATHS)
    problems,vm_entries = _map_rows(expected.get('vm_evidence'),'expected VM member-contribution evidence')
    vm_targets = dict(vm_entries)
    findings += problems+_inventory('expected VM member-contribution paths',[path for path,_ in vm_entries],
                                    VM_MEMBER_PATHS)
    conflicts = expected.get('conflicts',list(INHERITED_RESOLUTION))
    harness = expected.get('harness_paths',list(HARNESS_PATHS))
    # H's adjacent TIMEFORMAT fix: its own component of exactly the TIMEFORMAT_FIX paths, in neither H's map nor
    # the harness list.
    fix_label = TIMEFORMAT_FIX_COMPONENT+' evidence'
    problems,fix_entries = _map_rows(expected.get('timeformat_evidence'),'expected '+fix_label)
    fix_targets = {path:row for path,row in fix_entries if path in TIMEFORMAT_FIX}
    findings += problems+_inventory('expected '+TIMEFORMAT_FIX_COMPONENT+' paths',[path for path,_ in fix_entries],
                                    TIMEFORMAT_FIX)
    for path,target in fix_targets.items():
        findings += _timeformat_fix_findings(path,target,'expected ')
    for field,keys in (('evidence',targets),('harness_paths',harness)):
        if type(keys) in (dict,list):
            findings += [TIMEFORMAT_FIX_COMPONENT+' path '+path+' duplicated in expected '+field
                         for path in TIMEFORMAT_FIX if path in keys]
    mapped = set(targets)|set(vm_targets)|set(fix_targets)
    want = list(dict.fromkeys([*targets,*vm_targets,*fix_targets,*(path for keys in (conflicts,harness)
                                                                  if type(keys) is list
                                                                  for path in keys if type(path) is str)]))
    findings += ['unmapped expected '+path for path in sorted((known-set(targets))|(set(want)-mapped))]
    for field,keys in (('candidate_paths',want),('conflicts',conflicts),('harness_paths',harness)):
        values = facts.get(field)
        findings += _map_strings(values,field,keys)
        if type(values) is list:
            findings += ['unmapped '+str(path) for path in values if type(path) is str and path not in mapped]
    problems,rows = _map_rows(facts.get('evidence'),'path evidence')
    findings += problems + _inventory('path evidence',[path for path,_ in rows],list(targets))
    for path,row in rows:
        if path not in targets:
            findings.append('unmapped '+path)
            continue
        findings += _path_evidence_findings(path,row,targets[path])
    problems,vm_rows = _map_rows(facts.get('vm_evidence'),'VM member-contribution evidence')
    findings += problems + _inventory('VM member-contribution evidence',[path for path,_ in vm_rows],VM_MEMBER_PATHS)
    for path,row in vm_rows:
        if path not in vm_targets:
            findings.append('unmapped VM member-contribution '+path)
            continue
        target = vm_targets[path]
        findings += _path_evidence_findings(path,row,target)
        for key in ('member_delta_sha256','c_delta_sha256'):
            if not _identity_type_ok('source_sha256',row.get(key)) or row.get(key)!=target.get(key):
                findings.append(path+' '+key+' required '+str(target.get(key)))
        if path==VM_INTERP_PATH and row.get('c_delta_sha256')!=row.get('member_delta_sha256'):
            findings.append('vm-interp-extra-delta '+path+': C changes it beyond the carried member delta')
    problems,fix_rows = _map_rows(facts.get('timeformat_evidence'),fix_label)
    findings += problems + _inventory(fix_label,[path for path,_ in fix_rows],TIMEFORMAT_FIX)
    for path,row in fix_rows:
        if path not in fix_targets:
            findings.append('unmapped '+fix_label+' '+path)
            continue
        findings += _path_evidence_findings(path,row,fix_targets[path])+_timeformat_fix_findings(path,row)
    return findings


def validate_hunk_map(facts, expected):
    census = source_hunk_census()
    want = {row['path']:row for row in census['paths']}
    findings,rows = _map_rows(facts.get('paths'),'source paths')
    findings += _inventory('source paths',[path for path,_ in rows],want)
    for path,row in rows:
        if not _same(row,want.get(path)):
            findings.append(path+' source census changed')
    alleged = expected.get('source_census',{})
    if not _same(alleged,census):
        findings.append('source census expected immutable O/F/G mismatch')
        if type(alleged) is dict:
            _,entries = _map_rows(alleged.get('paths'),'expected source paths')
            findings += _inventory('expected source paths',[path for path,_ in entries],want)
    return findings


def _review_findings(review, expected):
    if type(review) is not dict:
        return ['review missing']
    wanted = expected.get('review')
    if type(wanted) is not dict:
        return ['review expected record missing']
    keys = ('B','H','C','C_tree','C_parents','approved','hunk_ids','target_sha256')
    findings = ['review '+key for key in keys if key not in wanted or not _same(review.get(key),wanted[key])]
    findings += ['review binding '+key for key in keys[:5] if not _same(review.get(key),expected.get(key))]
    if review.get('approved') is not True:
        findings.append('review unapproved')
    if (type(review.get('hunk_ids')) is not list or not review['hunk_ids'] or
            any(type(key) is not str or not key for key in review['hunk_ids'])):
        findings.append('review missing hunk_ids')
    if (type(review.get('target_sha256')) is not str or
            re.fullmatch('[0-9a-f]{64}',review['target_sha256']) is None):
        findings.append('review missing target_sha256')
    return findings


def validate_inherited_resolution(facts, expected):
    findings,rows = _map_rows(facts.get('resolutions'),'resolution')
    findings += _inventory('resolution',[path for path,_ in rows],INHERITED_RESOLUTION)
    blobs = {line.split('\t')[1]:line.split()[2]
             for line in _frozen('derived/b-inherited-ls-tree.txt').splitlines()}
    for path,row in rows:
        if path not in INHERITED_RESOLUTION:
            continue
        kind = INHERITED_RESOLUTION[path]
        blob = blobs[path] if kind=='EQ' else expected.get('resolution_blobs',{}).get(path)
        if row.get('kind')!=kind or row.get('B_blob')!=blobs[path]:
            findings.append(path+' resolution kind/B_blob')
        if type(blob) is not str or re.fullmatch('[0-9a-f]{40}',blob) is None or row.get('C_blob')!=blob:
            findings.append(path+' C_blob '+str(row.get('C_blob'))+' expected '+str(blob))
        if row.get('disposition')!=('byte-equal' if kind=='EQ' else 'reviewed-adaptation'):
            findings.append(path+' disposition')
        findings += [path+' '+f for f in _review_findings(row.get('review'),expected)]
    return findings


def validate_port_hunks(facts, expected):
    source = {hunk['id']:(row['path'],hunk) for row in source_hunk_census()['paths'] for hunk in row['hunks']}
    findings,targets = _map_rows(expected.get('target_hunks'),'expected hunk','hunk')
    wanted = dict(targets)
    findings += _inventory('expected hunk',[key for key,_ in targets],source)
    problems,rows = _map_rows(facts.get('hunks'),'hunk','hunk')
    findings += problems + _inventory('hunk',[key for key,_ in rows],source)
    for key,row in rows:
        if not _same(row,wanted.get(key)):
            findings.append(key+' hunk correspondence')
        if key not in source:
            continue
        path,hunk = source[key]
        if row.get('path')!=path or not _same(row['source'],hunk):
            findings.append(key+' immutable source hunk correspondence')
        dropped = path in DROPPED_SOURCE_PATHS
        target = row.get('target')
        disposition = row.get('disposition')
        if dropped:
            if disposition!='dropped-by-resolution' or target is not None:
                findings.append(key+' dropped-by-resolution correspondence')
        elif (disposition not in ('ported','adapted','already-present') or type(target) is not dict or
              type(target.get('path')) is not str or not target['path'] or
              any(type(target.get(field)) is not int or target[field]<0 for field in ('start','count')) or
              type(target.get('body_sha256')) is not str or re.fullmatch('[0-9a-f]{64}',target['body_sha256']) is None):
            findings.append(key+' invalid target hunk correspondence')
    # The recorded targets of the three hunks the crafted v2 bytes change bind both the supplied expectation and the
    # observed rows (decision dispatch://BET-2522/comment/9d9ef322-23c4-41d4-9d32-1075603bf1f2 item 4).
    observed = dict(rows)
    for key,target in CRAFTED_PORT_TARGETS.items():
        for side,row in (('expected',wanted.get(key)),('observed',observed.get(key))):
            if type(row) is not dict or row.get('disposition')!='adapted' or not _same(row.get('target'),target):
                findings.append('crafted-target-pinned %s %s hunk is not the recorded adapted target %d,%d %s' % (
                    key,side,target['start'],target['count'],target['body_sha256']))
    findings += _review_findings(facts.get('review'),expected)
    findings += validate_path_map(facts,expected)
    return findings


def _expand(text):
    out = []
    for word in text.split(', '):
        if word in ('UT8','UT10','EXT/compile','VOTOUR/cyclic-summary'):
            out.append(word)
            continue
        first,*rest = word.split('/')
        out.append(first)
        prefix = first[:first.rindex('-')+1]
        out.extend(prefix+alt for alt in rest)
    return out


def _crafted_mutants():
    """Materialize plan28 T1-T4/T9 and W1-W14 selectors from the immutable v17 case coordinates."""
    inventory = _tsv('catalog/bet2483-kit-v17-inventory.tsv',('case_id','requirements'))
    cases = [row['case_id'] for row in inventory if not row['case_id'].startswith(('UT-','H1-','H2-'))]
    by_path = lambda path: [row['case_id'] for row in inventory if path in row['requirements'].split(',') and
                           row['case_id'] in cases]
    unit = lambda group,names: [group+':'+name for name in names.split()]
    rows = {
      # UT-w1's reason-builder row belongs to mu-w2-index, not the mutated accessor guard.
      'mu-w1':by_path('W1'),
      'mu-w2':by_path('W2'),
      'mu-w2-table':['O5-notaname-j1','O5-notaname-j2','UT-w2:w2-table-imm','UT-w2:w2-table-block'],
      'mu-w2-lookup-guard':['O5-notaname-j1'],'mu-w2-ready-guard':['O5-notaname-j2'],
      'mu-w2-index':['UT-w1:w1-index-block','UT-w2:w2-index-block'],
      'mu-w2-canonical':['UT-w2:w2-library-dual'],'mu-w2-nosuffix':['UT-w2:w2-reason-dual'],
      'mu-w2-caller-canonize':['O5-dual-report-j1','O5-dual-report-j2'],
      'mu-w3':by_path('W3')+['UT-catch:load-refused'],
      'mu-w3-noncritical':unit('UT-catch','assert-failure anomaly match-failure break out-of-memory stack-overflow'),
      'mu-w4-report':by_path('W4'),'mu-w4-explain':_frozen('derived/g-crafted-refusals.txt').splitlines(),
      'mu-w5':by_path('W5'),'mu-w6':by_path('W6'),'mu-w7':by_path('W7'),
      'mu-w7-maxeof':[cid for cid in cases if cid.startswith('S7-maxpos-') or
                      (cid.startswith('S7-maxeof-') and '-dep-' in cid)],
      # EOF, read-error and hash-fallback cases added later to W8 reach separate decision sites.
      'mu-w8':[cid for cid in by_path('W8') if cid.startswith('S6-')],
      'mu-w8-hole':[cid for cid in cases if cid.startswith('S7-hole-') and '-dep-' in cid],
      'mu-w8-intern-fallback':['S7-hole-opa-j2'],
      'mu-w9-left':[cid for cid in cases if cid.startswith(('T3-','T12-'))]+
                   unit('UT-namelen','left+1 max-past bit30-past left-0'),
      'mu-w9-convert':['UT-namelen:bit31-small-32'],
      # The original patch explicitly preserves Bad_vo; T7-hdr is not a catchall killer.
      'mu-w9-catchall':[cid for cid in cases if cid.startswith(('T5-','T6-','T7-','T8-','T13-')) and
                        '-hdr-' not in cid]+unit('UT-handler','eof failure sys-error'),
      'mu-w9-magic':[cid for cid in cases if cid.startswith(('T10-','T11-'))]+unit('UT-handler','magic version'),
      'mu-w10':by_path('W10'),
      'mu-w11':[cid for cid in by_path('W11') if cid not in ('WK-1023-j2','WK-1024-j2')]+
                unit('UT-cut','esc-over esc-over-ctl raw-over v65 n1025 quote-over bad8')+
                unit('UT-refusal','chain-1025 table-library-long constant-long'),
      'mu-refusal-twice':unit('UT-refusal','chain-1025 table-library-long reason-escape-once'),
      'mu-w12':by_path('W12'),'mu-w13':by_path('W13'),'mu-w14-worker-sys-error':by_path('W14')}
    names = [row['mutant'] for row in _tsv('derived/kit-v17-mutants.tsv')]
    known = set(cases) | {group+':'+name for group,subtests in CRAFTED_UNIT_ROWS.items() for name in subtests}
    for name,red in rows.items():
        if not red or len(red)!=len(set(red)) or any(cid not in known for cid in red):
            raise RecordError('unknown/empty/duplicate crafted mutant red selector '+name)
    problems = _inventory('crafted source mutants',list(rows),names)
    if problems:
        raise RecordError(problems[0])
    return {name:dict(kind='runtime',red=['crafted/'+cid for cid in rows[name]]) for name in names}


def _mutants():
    rows = {
      'w1-summary':'S1-sum-rec, S2-sum-depval, M6-self-rec, M7-two-rec, M8-schema-cycle-rec',
      'w1-library':'S5-lib-rec-c4/c2, S6-lib-depval-c4/c2',
      'w1-opaques':'S9-opaq-rec-j1-o/sr/cmp, S11-opaq-depval-j1',
      'w2-summary':'S3-sum-dep, S3b-sum-admit, S4-sum-chal, M6-self-dep, M7-two-dep',
      'w2-library':'S7-lib-dep-c4/c2, S7b-lib-admit-c4/c2, S8-lib-chal-c4/c2',
      'w2-opaques':'S12-opaq-dep-j1-sr/cmp/o, S14-opaq-chal-j1',
      'w2-challenge':'S4-sum-chal, S8-lib-chal-c4/c2, S8b-lib-chaldep-c4, S14-opaq-chal-j1, S15-opaq-chal-j2/j4',
      'w3-hash-only':'S10-opaq-rec-j2, S11-opaq-depval-j2, S13-opaq-dep-j2-sr/cmp/o, S15-opaq-chal-j2/j4, M2-chal-frame-j2',
      'w4-two-pass':'T1b-captured','w4-no-digest':'T1a-swap','w5-closure':'T2b-sr, T2b-cmp',
      'w5-report':'T2b-sr','w5-worker-exit':'T2a-worker','w6-datalen':'M2-datalen-dep',
      'w6-nobj':'M2-nobj-rec, M2-nobj-dep, M2-nobj1-dep',
      'w6-whsize':'M2b-whsize1-dep-j1/j2, M2b-whsize-huge-dep-j1/j2',
      'w6-arity':'M2-arity32-rec/dep, M2-arity64-rec/dep, M2-str-rec/dep',
      'w8-grey-black':', '.join(manifest('behavior-cyclic'))+', M6-self-rec/dep, M7-two-rec/dep, M8-schema-cycle-rec',
      'w8-recursive':'M5-deep-rec, M5-deep-dep','w8-hashtbl':'C6-linear','w10-fwd-build':'UT8',
      'port-stock-signature':'EXT/compile, UT10','port-votour-cycles':'VOTOUR/cyclic-summary'}
    groups = {
      'u1':'U1-tag-246/247/248s1/248s2/249/250s2/251/252/253/254/255, U1-fwd-int, U1-fwd-block',
      'u2':'U2-codeptr, U2-infix','u3':'U3-custom-_i/_j/_n/_j-old',
      'u4':'U4-wsize-below/major/max/zero, U4-nobj-below, U4-datalen-above',
      'u5':'U5-dblarr8-big/little, U5-dblarr32-big/little, U5-dblarr64-big/little'}
    for group,text in groups.items():
        for mode in (('dep','chal') if group=='u4' else ('rec','depval','dep','chal')):
            extra = ', U1-fwd0' if group=='u1' and mode in ('rec','dep') else ''
            if group=='u3' and mode in ('dep','chal'):
                extra = ', U3-custom-_bigarr02, U3-custom-_zz'
            rows['w10-'+group+'-'+mode] = text+extra
        rows['w3-'+group+'-scan'] = text + (', U3-custom-_bigarr02, U3-custom-_zz' if group=='u3' else '')
    bindings = {'mu-'+name:{'red':_expand(text),'kind':'compile' if name=='port-stock-signature' else 'runtime'}
                for name,text in rows.items()}
    bindings.update(_crafted_mutants())
    return bindings


MUTANT_BINDINGS = _source_constant(_mutants)


def validate_mutant_inventory(bindings):
    if type(bindings) is not dict:
        return ['mutant malformed inventory']
    findings = _inventory('mutant',list(bindings),MUTANT_BINDINGS)
    for name,row in bindings.items():
        if name not in MUTANT_BINDINGS:
            continue
        want = MUTANT_BINDINGS[name]
        if type(row) is not dict:
            findings.append('mutant malformed binding '+name)
            continue
        findings += _map_strings(row.get('red'),'mutant '+name+' required red',want['red'])
        if row.get('kind')!=want['kind']:
            findings.append('mutant '+name+' kind required '+want['kind'])
    return findings


def validate_mutant_red(facts, expected):
    observed = facts.get('bindings')
    if type(observed) is not dict:
        return ['binding malformed mutant']
    findings = ['binding '+f for f in ('name','head','patch_sha256') if observed.get(f)!=expected[f]]
    name = expected['name']
    contract = MUTANT_BINDINGS.get(name)
    if (contract is None or expected.get('kind')!=contract['kind'] or
            _map_strings(expected.get('required_red'),'expected required red',contract['red'])):
        findings.append('mutant expected required red/kind '+name)
    problems,stages = _map_rows(facts.get('stages'),'setup stages','name')
    findings += problems+_inventory('setup stages',[key for key,_ in stages],('setup','apply','build'))
    findings += ['setup '+key for key,row in stages if row.get('status')!='ok']
    problems,rows = _map_rows(facts.get('results'),'required red','id')
    findings += problems+_inventory('required red',[key for key,_ in rows],expected['required_red'])
    for key,row in rows:
        compile_only = expected['kind']=='compile'
        status = 'compile-failed' if compile_only else 'assertion-failed'
        kind = 'type-compatibility' if compile_only else 'behavior-assertion'
        assertion = ('consumer-compile' if compile_only else
                     'guided-display' if name=='mu-port-votour-cycles' else 'behavior')
        if (row.get('status')!=status or row.get('failure_kind')!=kind or row.get('assertion')!=assertion or
                type(row.get('reason')) is not str or not row['reason'].strip()):
            findings.append(key+' required red assertion (setup failure is not red): '+str(row))
    return findings


def _mutant_assertion_text(key, capture):
    if key.startswith('crafted/UT-') and ':' in key:
        outputs = capture.get('outputs',{})
        # Read by key, never .items(): a load_bundle CaptureBytes stores paths and authenticates bytes on read.
        logs = [outputs[path] for path in ('unit-tests/lib/objFile_test.ml.log','objFile_test.ml.log')
                if path in outputs]
        if logs:
            if len(logs)!=1:
                raise RecordError('duplicate crafted mutant unit logs '+key)
            return _text(logs[0],key)
    return _text(capture['stdout']+capture['stderr'],key)


def _votour_guided_red(capture):
    """Read attached record.py transports, not the wrapper's FAIL label.

    attach_tree retains votour-{compile,forge,guided}/ with each native transport and the compile/forge X.vo.
    The outer input index retains X.v, forge.ml, rocqchk_forge_lib.ml and the guided stdin. No header is added.
    """
    outputs = capture.get('outputs',{})

    def native(stage):
        prefix = 'votour-'+stage+'/'
        record = read_record(capture['directory']/prefix,'execution')
        if not _same(record,_json(outputs.get(prefix+'record.json',b''),'votour '+stage)):
            raise RecordError('contradictory votour '+stage+' transport')
        for name in ('record.json',)+tuple(record['files']):
            raw = outputs.get(prefix+name)
            spec = capture['record']['files'].get(prefix+name,{})
            if type(raw) is not bytes or spec.get('bytes')!=len(raw) or spec.get('sha256')!=sha256(raw):
                raise RecordError('missing/unbound votour '+stage+' '+name)
            if name!='record.json' and (record['files'][name]['bytes']!=len(raw) or
                                       record['files'][name]['sha256']!=sha256(raw)):
                raise RecordError('contradictory votour '+stage+' '+name+' payload')
        argv = _effective_argv(record)
        if len(argv)>=3 and Path(argv[0]).name=='timeout' and argv[1]=='--foreground' and argv[2].isdigit():
            argv = argv[3:]
        return record,argv,prefix

    def retained_input(record, path):
        raw = capture.get('inputs',{}).get(path)
        if (type(raw) is not bytes or record['inputs'].get(path)!=sha256(raw) or
                capture['record']['inputs'].get(path)!=sha256(raw)):
            raise RecordError('missing/unbound votour input '+path)
        return raw

    def binary(record, path, key):
        digest = capture.get('bindings',{}).get('binary_sha256',{}).get(key)
        return (type(digest) is str and re.fullmatch('[0-9a-f]{64}',digest) is not None and
                record['inputs'].get(path)==digest and capture['record']['inputs'].get(path)==digest)

    compile,argv,compiled_prefix = native('compile')
    if len(argv)!=8 or Path(argv[0]).name!='rocq':
        return False
    source = _recorded_path(compile['cwd'],argv[-1])
    compiler = _recorded_path(compile['cwd'],argv[0])
    expected = [argv[0],'c','-native-compiler','no','-R',argv[5],'T',argv[-1]]
    if (argv!=expected or _recorded_path(compile['cwd'],argv[5])!=str(Path(source).parent) or
            Path(source).name!='X.v' or compile['exit']!=0 or not binary(compile,compiler,'rocq')):
        return False
    misc = Path(__file__).resolve().parent.parent
    if retained_input(compile,source)!=_bytes(misc/'rocqchk_cyclic/src/X.v'):
        return False
    honest = outputs.get(compiled_prefix+'X.vo')
    if type(honest) is not bytes or not honest:
        return False
    forge,argv,forged_prefix = native('forge')
    if len(argv)!=6 or Path(argv[0]).name!='ocaml' or argv[2:4]!=['summary','m6'] or forge['exit']!=0:
        return False
    honest_path = _recorded_path(forge['cwd'],argv[4])
    cyclic_path = _recorded_path(forge['cwd'],argv[5])
    interpreter = _recorded_path(forge['cwd'],argv[0])
    if (honest_path!=str(Path(source).with_suffix('.vo')) or cyclic_path==honest_path or
            forge['inputs'].get(honest_path)!=sha256(honest) or
            not forge['inputs'].get(interpreter) or
            forge['inputs'][interpreter]!=capture['record']['inputs'].get(interpreter)):
        return False
    for path,local in ((_recorded_path(forge['cwd'],argv[1]),misc/'rocqchk_cyclic/forge.ml'),
                       (_recorded_path(forge['cwd'],'misc/rocqchk_forge_lib.ml'),misc/'rocqchk_forge_lib.ml')):
        if retained_input(forge,path)!=_bytes(local):
            return False
    verified = ('verified m6: '+argv[5]+
                ': md_info (summary field 3, Any) is a block whose one field is the block itself')
    forge_lines = _text(outputs[forged_prefix+'stdout.txt'],'votour forge').splitlines()
    if not forge_lines or forge_lines[-1]!=verified:
        return False
    cyclic = outputs.get(forged_prefix+'X.vo')
    if type(cyclic) is not bytes or not cyclic or cyclic==honest:
        return False
    guided,argv,prefix = native('guided')
    if (len(argv)!=7 or Path(argv[0]).name!='bash' or argv[1:4]!=['-c','exec "$1" "$2" < "$3"','_'] or
            Path(argv[4]).name!='votour' or guided['exit']<=0 or guided['exit'] in (124,126,127)):
        return False
    utility = _recorded_path(guided['cwd'],argv[4])
    if (not binary(guided,utility,'votour') or _recorded_path(guided['cwd'],argv[5])!=cyclic_path or
            guided['inputs'].get(cyclic_path)!=sha256(cyclic)):
        return False
    for before,after in ((compile,forge),(forge,guided)):
        if datetime.fromisoformat(before['finished'].replace('Z','+00:00'))>datetime.fromisoformat(
                after['started'].replace('Z','+00:00')):
            return False
    text = _text(outputs[prefix+'stdout.txt']+outputs[prefix+'stderr.txt'],'guided votour')
    # votour.ml:444-478 prints the runtime/table before Repr.input; :305-315 prints a successful root display.
    if (text.count('Welcome to votour !')!=1 or text.count('Object sizes are in words (64 bits)')!=1 or
            re.search(r'^Depth 0 Pos ',text,re.M) or re.search(r'^Here: summary\b',text,re.M)):
        return False
    tables = re.findall(r'^The file has ([0-9]+) segments, choose the one to visit:$',text,re.M)
    segments = re.findall(r'^  ([0-9]+): ([^,\n]+), starting at byte ([0-9]+) \(size ([0-9]+)w\)$',text,re.M)
    if (len(tables)!=1 or int(tables[0])!=len(segments) or not segments or
            [int(row[0]) for row in segments]!=list(range(len(segments)))):
        return False
    summary = [row for row in segments if row[1]=='summary']
    if len(summary)!=1:
        return False
    stdin = retained_input(guided,_recorded_path(guided['cwd'],argv[6]))
    if stdin!=(summary[0][0]+'\nx\n').encode():
        return False
    # The cycles-only mutant reaches the scanner through that selected summary and refuses before display.
    # Uncaught native exceptions use Printexc; a formatted refusal retains the scanner's exact cycle reason.
    exception = r'Fatal error: exception [A-Za-z0-9_.]*MarshalScan\.Load_refused\(_\)'
    refusal = (r'Corrupted file "'+re.escape(cyclic_path)+r'": library \?, segment summary: '
               r'its value holds a cycle: the item at byte [0-9]+ refers back to object [0-9]+, which contains it')
    return bool(re.search(exception,text) or re.search(refusal,text))


def mutant_assertion_red(key, capture, kind='runtime'):
    """A named assertion failed after native prerequisites; missing/setup/aggregate-only input is not red."""
    try:
        code = capture['record']['exit']
        text = _mutant_assertion_text(key,capture)
        if type(code) is not int:
            return False
        if kind=='compile':
            return (code>0 and code not in (124,126,127) and
                    bool(re.search(r'This expression has type|Values do not match|Signature mismatch',text,re.I)) and
                    not re.search(r'command not found|No such file|Unbound module',text,re.I))
        if kind!='runtime' or code not in (0,1):
            return False
        if key.startswith('crafted/'):
            cid = key.removeprefix('crafted/')
            if ':' in cid:
                group,name = cid.split(':',1)
                if name not in CRAFTED_UNIT_ROWS.get(group,()):
                    return False
                labels = crafted_unit_labels()
                rows = parse_native_unit_log(text,labels)
                if (_inventory('crafted mutant OUnit',[label for label,_ in rows],labels) or
                        any(status not in ('succeeded','failed') for _,status in rows)):
                    return False
                failed = sum(status=='failed' for _,status in rows)
                summary = [(str(len(labels)),str(len(labels)-failed),str(failed))]
                selected = group+':'+str(CRAFTED_UNIT_ROWS[group].index(name))+':'+name
                return UNIT_SUMMARY.findall(text)==summary and rows.count((selected,'failed'))==1
            # Identity authentication has already bound this capture to the patched C build.
            # Reuse the candidate *semantic* predicate without changing the native record or its identity.
            view = dict(capture,purpose='candidate')
            status,reasons = crafted_execution(key,[view],'candidate')
            return status=='fail' and bool(reasons)
        if key.startswith('UT'):
            return (parse_unit_log(text).count((key,'failed'))==1 and
                    not native_unit_findings('marshalScan_test',text,require_success=False))
        if key=='VOTOUR/cyclic-summary':
            return _votour_guided_red(capture)
        matches = [row for row in parse_cyclic_log(text) if row[0]==key]
        return len(matches)==1 and matches[0][1]=='FAIL' and matches[0][3]!='not run'
    except (RecordError,KeyError,TypeError,ValueError,AttributeError,IndexError):
        return False


def mutant_red_verdict(mutant, job_dir, head):
    root = Path(job_dir)
    if not (root/'apply.log').is_file() or not (root/'stages.txt').is_file():
        return 'setup','mutant not applied/built'
    steps = _text(_bytes(root/'steps.txt'),'steps')
    patches = {r['mutant']:r['sha256'] for r in _tsv('derived/kit-v7-mutants.tsv')}
    patch = root/'inputs'/(mutant+'.patch')
    if ('R1 at '+head+',') not in steps or ("mutant="+mutant+"'") not in steps:
        return 'binding','mutant/head binding'
    if not patch.is_file() or mutant not in patches or sha256(_bytes(patch))!=patches[mutant]:
        return 'binding','patch binding '+mutant
    stages = list(csv.DictReader(io.StringIO(_text(_bytes(root/'stages.txt'),'stages')),delimiter='\t'))
    for stage in ('tree-build','mutant-apply','mutant-rebuild'):
        found = [r for r in stages if r['stage']==stage]
        if len(found)!=1 or found[0]['status']!='0':
            return 'setup',stage
    if 'Applied patch' not in _text(_bytes(root/'apply.log'),'apply'):
        return 'setup','apply'
    rows = {k:(status,reason) for k,status,_,reason in parse_cyclic_log(_text(_bytes(root/'logs/misc/rocqchk_cyclic.log'),'cyclic'))}
    for key in MUTANT_BINDINGS[mutant]['red']:
        if key not in rows or rows[key][1]=='not run':
            return 'missing-case',key
        if rows[key][0]!='FAIL':
            return 'not-red',key
    return 'red',mutant+' required assertions red'


# Plan v40 "Paired original-parent carriage rule": knives 653c7f23 src/carriage.rs CarryVerdict (kebab-case),
# each spelling with the one native exit it pairs with. Bare rewritten/rebased and `missing` are no spellings.
NATIVE_CARRIAGE = {'carried-exact':(0,'positive'),'carried-rewritten':(0,'positive'),'carried-rebased':(0,'positive'),
                   'merged-then-edited':(3,'non-positive'),'not-carried':(1,'diagnostic'),'conflicted':(1,'diagnostic')}
NATIVE_CARRIAGE_FIELDS = ('repo','revision','checks','notes','problems')
# The negative rows of the shared carriage matrix: each plants one native fault in a normalized report.
NATIVE_CARRIAGE_CONTROLS = ('native-bare-alias','native-positive-nonzero','native-status-type','native-carriage-binding',
                            'native-carriage-checks','native-carriage-problems','native-unknown-verdict',
                            'native-nonexistent-missing','native-diagnostic-status')
NEW_PORT_RAW_CONTROLS = ('new-port-raw-missing','new-port-raw-binding')


def native_carriage_verdict(text, exit, member, target, target_name):
    """The one native --carries rule at the raw, normalized-parent and new-port boundaries.

    text is the complete native --json stdout; exit is the out-of-band process status, never a JSON field.
    The pinned knives envelope is exactly repo/revision/checks/notes/problems: repo rocq, revision
    `<member> @ <member[:12]>`, one check naming target_name and its resolved commit target, and problems
    present as []. role, evidence, notes and further check fields stay in text unchanged. Returns
    (classification, findings): positive (an exact carried-* spelling at integer exit 0), non-positive
    (merged-then-edited/3), diagnostic (not-carried/1, conflicted/1), else operational naming each native-* rule.
    """
    if type(text) is not str:
        return 'operational',['native-carriage-unreadable missing report text']
    try:
        record = _json(text,'native carriage report')
    except RecordError as exc:
        return 'operational',['native-carriage-unreadable '+exc.reason]
    if type(record) is not dict:
        return 'operational',['native-carriage-shape non-object report']
    findings = ['native-carriage-shape unknown field '+field for field in sorted(set(record)-set(NATIVE_CARRIAGE_FIELDS))]
    if type(record.get('notes')) is not list:
        findings.append('native-carriage-shape notes')
    if record.get('repo')!='rocq':
        findings.append('native-carriage-binding repo')
    if type(member) is not str or record.get('revision')!=member+' @ '+member[:12]:
        findings.append('native-carriage-binding revision')
    if 'problems' not in record or type(record['problems']) is not list or record['problems']:
        findings.append('native-carriage-problems '+(json.dumps(record['problems']) if 'problems' in record else 'absent'))
    if type(exit) is not int:
        findings.append('native-status-type '+repr(exit))
    checks = record.get('checks')
    if type(checks) is not list or len(checks)!=1 or type(checks[0]) is not dict:
        findings.append('native-carriage-checks '+(str(len(checks))+' entries' if type(checks) is list else 'malformed'))
        return 'operational',findings
    check = checks[0]
    if any(type(check.get(field)) is not str for field in ('role','evidence')):
        findings.append('native-carriage-checks malformed role/evidence')
    if check.get('target')!=target_name:
        findings.append('native-carriage-binding target name')
    if check.get('commit')!=target:
        findings.append('native-carriage-binding target commit')
    verdict = check.get('verdict')
    if type(verdict) is not str or verdict not in NATIVE_CARRIAGE:
        # Name the two retired acceptances: a bare alias of a carried-* spelling and the nonexistent `missing`.
        retired = ('native-bare-alias ' if type(verdict) is str and 'carried-'+verdict in NATIVE_CARRIAGE else
                   'native-nonexistent-missing ' if verdict=='missing' else '')
        findings.append(retired+'native-unknown-verdict '+(json.dumps(verdict) if 'verdict' in check else 'absent'))
    elif type(exit) is int and exit!=NATIVE_CARRIAGE[verdict][0]:
        cls = NATIVE_CARRIAGE[verdict][1]
        findings.append(('native-positive-nonzero ' if cls=='positive' else 'native-diagnostic-status ')+verdict+'/'+str(exit))
    return ('operational',findings) if findings else (NATIVE_CARRIAGE[verdict][1],[])


def native_carriage_capture(capture, member, target, target_name):
    """Authenticate the invocation before accepting its native --carries stdout.

    record.py measures input files before and after execution; load_bundle authenticates their retained bytes.
    Require an absolute knives executable path and its own unchanged measured input digest, not a binary label
    or a hash of another file named knives. The frozen binary digest identifies the baseline's v6.1.24 build
    for every B/C/H report and diagnostic probe. No shell, helper, PATH lookup or extra query can stand in for
    the canonical command. The parsed spelling/status rule remains native_carriage_verdict's responsibility.
    """
    text = _text(capture['stdout'],'native carriage stdout')
    record = capture['record']
    exit = record['exit']
    cls,findings = native_carriage_verdict(text,exit,member,target,target_name)
    argv = record.get('argv')
    if type(argv) is not list or not argv or any(type(arg) is not str for arg in argv):
        findings.append('native-carriage-command missing/malformed argv')
    else:
        executable = argv[0]
        if (not Path(executable).is_absolute() or Path(executable).name!='knives' or
                os.path.normpath(executable)!=executable or
                argv[1:]!=['release','--repo','rocq','--series','9.2','members',target_name,'--carries',member,'--json']):
            findings.append('native-carriage-command expected measured knives release --carries query')
        before,after = record.get('inputs'),record.get('inputs_after')
        if (type(before) is not dict or type(after) is not dict or
                before.get(executable)!=KNIVES_SHA256 or after.get(executable)!=KNIVES_SHA256):
            findings.append('native-carriage-tool missing/changed executable measurement '+executable)
    if capture.get('output')!='stdout.txt' or capture.get('outputs',{}).get('stdout.txt')!=capture['stdout']:
        findings.append('native-carriage-stdout report must be the invocation stdout.txt')
    return ('operational' if findings else cls),findings,text,exit


def parse_own_lines(text):
    data = _json(text)
    if not isinstance(data,dict) or not isinstance(data.get('audit',{}).get('members'),list):
        raise RecordError('malformed own-lines audit')
    ids = [r.get('commit') for r in data['audit']['members']]
    if len(ids)!=len(set(ids)):
        raise RecordError('contradictory duplicate own-lines member')
    return data


def validate_baseline_carriage(roster, reports, audit):
    frozen = _source_json('baseline-carriage/baseline-carriage-roster.json')
    findings = []
    if roster.get('target') != frozen['target'] or audit.get('commit')!=B:
        findings.append('rehearsal-target-substituted baseline must be '+B)
    if roster.get('tool')!=frozen['tool']:
        findings.append('carriage tool binding')
    parents = [r['parent'] for r in frozen['parents']]
    findings += _inventory('baseline reports',list(reports),parents)
    findings += _inventory('baseline roster',[r['parent'] for r in roster.get('parents',[])],parents)
    findings += _inventory('baseline witnesses',[m['commit'] for m in audit.get('audit',{}).get('members',[])],parents)
    if audit.get('parent_count')!=37:
        findings.append('baseline verify parent_count')
    members = {m['commit']:m for m in audit.get('audit',{}).get('members',[])}
    by_parent = {r['parent']:r for r in roster.get('parents',[])}
    for row in frozen['parents']:
        parent = row['parent']
        actual = by_parent.get(parent,{})
        for field in ('verdict','exit'):
            if actual.get('carries',{}).get(field)!=row['carries'][field]:
                findings.append(parent+' frozen '+field)
        report = reports.get(parent)
        if not isinstance(report,dict) or not isinstance(report.get('text'),str):
            findings.append('parent-report-unreadable '+parent)
            continue
        cls,errors = native_carriage_verdict(report['text'],report.get('exit'),parent,B,frozen['target']['name'])
        findings += ['parent-report-unreadable '+parent+' '+f for f in errors]
        if cls!=row['class']:
            findings.append(parent+' frozen carriage classification')
        if sha256(report['text'].encode())!=row['carries']['report_sha256']:
            findings.append(parent+' frozen report witness/diagnostic hash')
        native = _json(report['text']) if not errors else {}
        if report.get('exit')!=row['carries']['exit']:
            findings.append(parent+' exit')
        if native.get('checks') and native['checks'][0].get('verdict')!=row['carries']['verdict']:
            findings.append(parent+' verdict')
        member = members.get(parent)
        if member is None:
            findings.append(parent+' missing witness')
            continue
        witnesses = {k:member[k] for k in ('lost','held_by_words')}
        if sha256(json.dumps(witnesses,sort_keys=True,separators=(',',':')).encode())!=row['verify']['witnesses_sha256']:
            findings.append(parent+' witness hash')
        for field in ('reading','fork_point','word_step_skipped'):
            if member.get(field)!=row['verify'].get(field):
                findings.append(parent+' witness '+field)
    return findings


def inherited_witness_verdict(b_member, c_member, disposition, context):
    parent = context['parent']
    findings = []
    witnesses = {k:b_member[k] for k in ('lost','held_by_words')}
    if any(c_member.get(k)!=v for k,v in witnesses.items()):
        findings.append(parent+' changed witnesses')
    if not isinstance(disposition,dict):
        return False,[parent+' inherited disposition missing']
    for key,value in context.items():
        if disposition.get(key)!=value:
            findings.append(parent+' disposition '+key)
    if disposition.get('kind')!='inherited-content' or disposition.get('verdict')!='pass' or disposition.get('witnesses')!=witnesses:
        findings.append(parent+' disposition witnesses/verdict')
    review = disposition.get('review',{})
    for field,value in (('head',context['H']),('target',context['C']),('source',context['source']),
                        ('verdict','pass'),('witnesses',witnesses)):
        if review.get(field)!=value:
            findings.append(parent+' review '+field)
    return not findings,findings


def provenance_note_findings(notch, subject, anchor):
    found = [r for r in notch.get('entries',[]) if r.get('subject')==subject and r.get('kind')=='note'
             and r.get('anchor')==anchor and anchor in r.get('evidence',[])]
    return [] if found else ['note missing anchored evidence '+subject+' '+anchor]


def fold_requirements(notch, subject):
    result = []
    for row in notch.get('entries',[]):
        if row.get('subject')!=subject:
            continue
        statement = row.get('statement',{})
        value = statement.get('value')
        if statement.get('kind')=='depends' and value not in result:
            result.append(value)
        elif statement.get('kind') in ('undepends','remove-dependency') and value in result:
            result.remove(value)
    return result


def review_result_findings(result, head, session):
    findings = []
    for field,value in (('commit_sha',head),('session',session),('verdict','pass')):
        if result.get(field)!=value:
            findings.append(('head' if field=='commit_sha' else field)+' mismatch')
    return findings


def audit_historical_entries(raw_bytes, pinned_sha256):
    if raw_bytes is None:
        raise RecordError('missing audit historical source')
    if not raw_bytes:
        raise RecordError('empty audit historical source')
    if pinned_sha256 != AUDIT_SHA256 or sha256(raw_bytes)!=pinned_sha256:
        raise RecordError('audit historical source authentication')
    report = _json(raw_bytes,'audit historical source')
    problems = report.get('problems',[])
    drift = [f for f in report.get('findings',[]) if f.get('kind')=='release-drift']
    if len(problems)!=39 or len(drift)!=39 or len(set(problems))!=39:
        raise RecordError('audit historical population')
    encoded = [json.dumps(f,sort_keys=True) for f in drift]
    if len(set(encoded))!=39:
        raise RecordError('audit historical duplicate finding')
    entries = []
    for problem in problems:
        match = re.fullmatch(r"could not compare publish remote (\S+) at ([0-9a-f]{12}) with its recorded writes: could not resolve revision `([0-9a-f]{40})`: Revision `\3` doesn't exist",problem)
        if not match:
            raise RecordError('audit historical malformed problem '+problem)
        branch,published,missing = match.groups()
        subject = {'bookmark':{'Remote':{'branch':branch,'remote':'release'}}}
        matches = [f for f in drift if f.get('subject')==subject and re.fullmatch(
            re.escape('publish remote %s is at %s but its newest recorded ' % (branch,published))+
            r'(?:cut|edit)'+re.escape(' names '+missing[:12]),f.get('detail',''))]
        if len(matches)!=1:
            raise RecordError('audit historical unmatched '+problem)
        entries.append(dict(branch=branch,published_identifier=published,missing_sha=missing,problem=problem,finding=matches[0]))
    if len({json.dumps(e['finding'],sort_keys=True) for e in entries})!=39:
        raise RecordError('audit historical associations not one-to-one')
    return entries


def pinned_audit_entries():
    """The exact 39 associations derived from the pinned v32 historical source."""
    return audit_historical_entries(_bytes(FIXTURES/'audit/historical-object-gap-v1.json'),AUDIT_SHA256)


def audit_expectation(bindings):
    """Derive the live audit allowance and protected subjects from independent bindings."""
    for key in ('B','H','C'):
        if not _identity_type_ok(key,bindings.get(key)) or (key=='B' and bindings[key]!=B):
            raise RecordError('missing protected commit '+key)
    port=bindings.get('port_pr',{})
    if not isinstance(port,dict) or port.get('branch')!='legion/BET-2522' or type(port.get('number')) is not int or port['number']<=0:
        raise RecordError('missing protected port branch/PR binding')
    release_branch=bindings.get('release_branch')
    if type(release_branch) is not str or not release_branch.startswith('release/9.2/'):
        raise RecordError('missing protected release branch')
    return dict(historical_source_sha256=AUDIT_SHA256,historical_entries=pinned_audit_entries(),
        tool_sha256=KNIVES_SHA256,protected=dict(
            branches=[_source_json('baseline-carriage/baseline-carriage-roster.json')['target']['name'],
                      'bet-2522/base',port['branch'],release_branch],
            commits=[B,bindings['H'],bindings['C']],pull_requests=[port['number']]))


def audit_item_verdict(facts, expected):
    findings = []
    state = facts.get('read_state','missing')
    if state!='ok' or facts.get('completed') is not True or facts.get('operational_errors'):
        findings.append('audit-unreadable '+state+' '+('incomplete' if facts.get('completed') is not True else '')+
                        ' '+str(facts.get('operational_errors')))
    if '--no-github' in facts.get('argv',[]) or facts.get('github_reconciliation')!='complete':
        findings.append('audit-no-github')
    if facts.get('tool_sha256')!=KNIVES_SHA256 or expected.get('tool_sha256')!=KNIVES_SHA256:
        findings.append('audit-unreadable tool authentication')
    if facts.get('native_exit')!=3:
        findings.append('audit-new-problem native exit '+str(facts.get('native_exit'))+' expected retained 3')
    if expected.get('historical_source_sha256')!=AUDIT_SHA256:
        findings.append('audit-unreadable historical source authentication')
    report = facts.get('report')
    if not isinstance(report,dict) or any(not isinstance(report.get(k),list) for k in ('problems','findings','notes','branches')):
        return False,findings+['audit-unreadable malformed report'],[]
    # The allowance is the pinned source's derivation. A caller list never redefines it.
    expected_entries = pinned_audit_entries()
    if 'historical_entries' in expected and expected['historical_entries']!=expected_entries:
        findings.append('audit-unreadable supplied historical entries differ from the pinned source derivation')
    problems = report['problems']
    drift = [f for f in report['findings'] if f.get('kind')=='release-drift']
    findings += ['audit-new-problem '+f for f in _inventory('historical problem',problems,[e['problem'] for e in expected_entries])]
    findings += ['audit-new-problem '+f for f in _inventory('historical finding',
        [json.dumps(f,sort_keys=True) for f in drift],[json.dumps(e['finding'],sort_keys=True) for e in expected_entries])]
    protected = expected['protected']
    tokens = protected['branches']+protected['commits']+['#'+str(pr) for pr in protected['pull_requests']]+['8.1.4']
    for problem in problems:
        if any(t in problem for t in tokens):
            findings.append('audit-bet2522-finding '+problem)
    for row in report['findings']:
        encoded = json.dumps(row,sort_keys=True)
        subject = row.get('subject',{})
        protected_pr = subject.get('pull-request') in protected['pull_requests']
        if protected_pr or any(t in encoded for t in tokens):
            findings.append('audit-bet2522-finding '+encoded)
        if row.get('kind') not in ('release-drift','zombie-branch','remote-drift'):
            findings.append('audit structural '+str(row.get('kind'))+' '+encoded)
        if row.get('kind')=='remote-drift' and not isinstance(subject.get('pull-request'),int):
            findings.append('audit structural remote-drift is not an upstream PR '+encoded)
    for row in report['branches']:
        if row.get('forbidden'):
            findings.append('audit forbidden '+json.dumps(row,sort_keys=True))
    lines = ['known historical problems: 39']+['problem: '+p for p in problems]
    lines += ['finding: '+json.dumps(f,sort_keys=True) for f in report['findings']]
    lines += ['note: '+n for n in report['notes']]
    lines += ['branch: '+json.dumps(b,sort_keys=True) for b in report['branches']]
    return not findings,findings,lines


def audit_verdict(text, exit, argv):
    try:
        data = _json(text)
    except RecordError as exc:
        return False,[exc.reason]
    findings = []
    if '--no-github' in argv:
        findings.append('audit-no-github')
    if exit!=0 or data.get('problems') or data.get('findings'):
        findings.append('audit problems/findings/native exit '+str(exit))
    return not findings,findings


# k2 items 1 and 3: BET-2469's O..F and BET-2483's O..G source censuses, in that order, with B's direct reads.
ORIGINAL_SOURCES = ((F,'derived/o-f-hunks.json','baseline-content/source-ls-tree.txt'),
                    (G,'derived/o-g-hunks.json','baseline-content/source-g-ls-tree.txt'))
# BET-2483 plan-md@v28 "The release resolution" items 1-6 (plan v40 inputs A31).
RESOLUTION_PLAN_SHA256 = 'f16405e908077ac9700d3129e22b81de60b9896369653f4690666130d521ec41'
# O's typing-switch files that F and G inherit and the port excludes (k2 item 5 keeps them absent).
LEGACY_SWITCH_PATHS = ('kernel/indmerge.ml','kernel/indmerge.mli')
# The sole-active-member disposition leaves both originals' branches and tips untouched.
PROVENANCE_UNTOUCHED = ('bet-2469/base',F,'bet-2483/base',G)
DEPENDENCY_HISTORY = (('dependency-old-release',('release/',O[:12])),
                      ('dependency-pr26-history',(F[:12],'bet-2469','sjawhar/rocq#26')),
                      ('dependency-pr27-history',(G[:12],'bet-2483','sjawhar/rocq#27')))
# Every (original, path) -> disposition of the provenance notch's hunk_maps, generated from its block by
# the notch work's gen_constants.py (decision dispatch://BET-2522/comment/9d9ef322-23c4-41d4-9d32-
# 1075603bf1f2 item 4). test_provenance_notch_capture reads both copies: the captured notch and this one.
PROVENANCE_DISPOSITIONS = {
 F:{'checker/analyze.ml':'adapted',
    'checker/analyze.mli':'adapted',
    'checker/checkLibrary.ml':'ported',
    'checker/checkLibrary.mli':'ported',
    'checker/checkWorkers.ml':'ported',
    'checker/checkWorkers.mli':'ported',
    'checker/check_closure.ml':'ported',
    'checker/check_compare.ml':'adapted',
    'checker/coqchk_main.ml':'adapted',
    'checker/marshalScan.ml':'ported',
    'checker/marshalScan.mli':'ported',
    'checker/mod_checking.ml':'ported',
    'checker/scanPool.ml':'ported',
    'checker/scanPool.mli':'ported',
    'checker/votour.ml':'ported',
    'doc/changelog/09-cli-tools/XXXXX-rocqchk-cyclic-values-Fixed.rst':'adapted',
    'doc/sphinx/practical-tools/coq-commands.rst':'adapted',
    'lib/system.mli':'ported',
    'test-suite/misc/rocqchk_cyclic.sh':'adapted',
    'test-suite/misc/rocqchk_cyclic/cases.py':'adapted',
    'test-suite/misc/rocqchk_cyclic/chaldep/ClC4.v':'ported',
    'test-suite/misc/rocqchk_cyclic/compare-config.json':'ported',
    'test-suite/misc/rocqchk_cyclic/diff.ml':'ported',
    'test-suite/misc/rocqchk_cyclic/forge.ml':'ported',
    'test-suite/misc/rocqchk_cyclic/judges.py':'adapted',
    'test-suite/misc/rocqchk_cyclic/lazyu/Dep.v':'ported',
    'test-suite/misc/rocqchk_cyclic/run.py':'adapted',
    'test-suite/misc/rocqchk_cyclic/src/C2.v':'ported',
    'test-suite/misc/rocqchk_cyclic/src/C4.v':'ported',
    'test-suite/misc/rocqchk_cyclic/src/C5.v':'ported',
    'test-suite/misc/rocqchk_cyclic/src/C5s.v':'ported',
    'test-suite/misc/rocqchk_cyclic/src/ClC2.v':'ported',
    'test-suite/misc/rocqchk_cyclic/src/ClC4.v':'ported',
    'test-suite/misc/rocqchk_cyclic/src/ClC5.v':'ported',
    'test-suite/misc/rocqchk_cyclic/src/ClC5s.v':'ported',
    'test-suite/misc/rocqchk_cyclic/src/ClX.v':'ported',
    'test-suite/misc/rocqchk_cyclic/src/Swap.v':'ported',
    'test-suite/misc/rocqchk_cyclic/src/UseSwap.v':'ported',
    'test-suite/misc/rocqchk_cyclic/src/X.v':'ported',
    'test-suite/misc/rocqchk_cyclic/swapj/Swap.v':'ported',
    'test-suite/misc/rocqchk_cyclic/test_judges.py':'adapted',
    'test-suite/misc/rocqchk_cyclic/vobytes.py':'ported',
    'test-suite/misc/rocqchk_lazyopaque.sh':'adapted',
    'test-suite/unit-tests/checker/marshalScan_test.ml':'adapted'},
 G:{'.gitignore':'ported',
    'checker/checkLibrary.ml':'adapted',
    'checker/checkLibrary.mli':'adapted',
    'checker/checkNames.ml':'adapted',
    'checker/checkNames.mli':'adapted',
    'checker/check_closure.ml':'adapted',
    'checker/check_closure.mli':'adapted',
    'checker/check_compare.mli':'ported',
    'checker/coqchk_main.ml':'adapted',
    'checker/loadRefusal.ml':'dropped-by-resolution',
    'checker/loadRefusal.mli':'dropped-by-resolution',
    'checker/mod_checking.ml':'ported',
    'checker/mod_checking.mli':'ported',
    'doc/changelog/09-cli-tools/XXXXX-rocqchk-crafted-vo-Fixed.rst':'ported',
    'doc/sphinx/practical-tools/coq-commands.rst':'adapted',
    'lib/objFile.ml':'ported',
    'lib/objFile.mli':'ported',
    'lib/system.ml':'ported',
    'lib/system.mli':'adapted',
    'test-suite/misc/rocqchk_crafted.sh':'adapted',
    'test-suite/misc/rocqchk_crafted/cases.tsv':'adapted',
    'test-suite/misc/rocqchk_crafted/edit.ml':'adapted',
    'test-suite/misc/rocqchk_crafted/repro/make_inputs.py':'ported',
    'test-suite/misc/rocqchk_crafted/repro/recdep.ml':'ported',
    'test-suite/misc/rocqchk_crafted/repro/src/ClX.v':'ported',
    'test-suite/misc/rocqchk_crafted/repro/src/X.v':'ported',
    'test-suite/misc/rocqchk_crafted/runner.py':'adapted',
    'test-suite/misc/rocqchk_crafted/src/c3/Client.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c3/ORDER':'ported',
    'test-suite/misc/rocqchk_crafted/src/c3/X.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5/Client.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5/ORDER':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5/X.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5a/Client.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5a/ORDER':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5a/X.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5as/Client.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5as/ORDER':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5as/X.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5d/Client.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5d/Holder.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5d/ORDER':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5d/Target.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5s/Client.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5s/ORDER':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5s/X.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5u/Client.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5u/ORDER':'ported',
    'test-suite/misc/rocqchk_crafted/src/c5u/X.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/chain/A.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/chain/B.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/chain/C.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/chain/D.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/chain/ORDER':'ported',
    'test-suite/misc/rocqchk_crafted/src/diamond/A.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/diamond/B.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/diamond/C.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/diamond/D.v':'ported',
    'test-suite/misc/rocqchk_crafted/src/diamond/ORDER':'ported',
    'test-suite/misc/rocqchk_crafted/src/use/Use.v':'ported',
    'test-suite/misc/rocqchk_crafted/vot.py':'ported',
    'test-suite/misc/rocqchk_lazyopaque.sh':'adapted',
    'test-suite/unit-tests/lib/objFile_test.ml':'adapted'}}
# k1's targets of the three hunks the crafted v2 bytes change: the recorded collection's O..H hunks
# (dispatch://BET-2522/artifact/k2-hunk-collection-crafted-v2-v1-tgz@v1 records/v2/diff/030-032), each
# adapted (decision dispatch://BET-2522/comment/9d9ef322-23c4-41d4-9d32-1075603bf1f2 item 4).
CRAFTED_PORT_TARGETS = {
    'G:test-suite/misc/rocqchk_crafted.sh#h1':dict(path='test-suite/misc/rocqchk_crafted.sh',start=1,count=494,
        body_sha256='d72441cf53be4de86ea55c4368e6a1737dec0b641728e7c1dd00adfebbc0df2d'),
    'G:test-suite/misc/rocqchk_crafted/cases.tsv#h1':dict(path='test-suite/misc/rocqchk_crafted/cases.tsv',start=1,count=428,
        body_sha256='d9cdaa16dcd152c566d57c7c807110bf247e27c50bdf83ae488627d95d8af14e'),
    'G:test-suite/misc/rocqchk_crafted/edit.ml#h1':dict(path='test-suite/misc/rocqchk_crafted/edit.ml',start=1,count=372,
        body_sha256='f173f605685b1454b72c157a0c03422284e976567802c75e89e346813b1ade69')}


def original_source_paths(hunks_source):
    """One original's complete ordered O..tip source paths from its authenticated hunk source."""
    return [row['path'] for row in _source_json(hunks_source)['paths']]


def validate_baseline_content(facts, expected):
    """k2 item 1: direct published-B censuses of both complete O..F (44) and O..G (63; 2 dropped) paths."""
    row = facts.get('baseline_content',{})
    findings = []
    if row.get('B')!=expected['B'] or row.get('comparison_base')!=O or row.get('direct_read') is not True:
        findings.append('baseline content binding')
    censuses = row.get('censuses')
    if (type(censuses) is not list or
            [census.get('original') if type(census) is dict else None for census in censuses]!=[F,G]):
        return findings+['content-original-missing censuses must be exactly O..F then O..G']
    for census,(original,hunks_source,blob_source) in zip(censuses,ORIGINAL_SOURCES):
        paths = original_source_paths(hunks_source)
        findings += ['content-path-missing '+original+' '+f for f in
                     _map_strings(census.get('source_paths'),'content paths',paths)]
        if census.get('dropped_paths')!=[path for path in paths if path in DROPPED_SOURCE_PATHS]:
            findings.append('content-dropped-paths '+original)
        blobs = {line.split('\t')[1]:line.split()[2] for line in _frozen(blob_source).splitlines()}
        observed = census.get('blob_census')
        if type(observed) is not dict:
            findings.append('content-hunk-missing malformed blob census '+original)
            continue
        findings += ['content-hunk-missing '+path for path,blob in blobs.items() if observed.get(path)!=blob]
        if set(observed)!=set(blobs):
            findings.append('content-hunk-missing blob population '+original)
    return findings


def validate_dependencies(facts, expected):
    """k2 item 2: exact compatible flat branches; no old release, PR26 or PR27 history."""
    row = facts.get('dependencies',{})
    findings = []
    wanted = expected['required_dependencies']
    actual = row.get('requirements',[])
    findings += ['dependency-missing '+f for f in _map_strings(actual,'dependencies',wanted)]
    for requirement in actual if type(actual) is list else ():
        text = str(requirement).lower()
        findings += [code+' '+str(requirement) for code,tokens in DEPENDENCY_HISTORY if any(t in text for t in tokens)]
    if row.get('subject')!='legion/BET-2522':
        findings.append('dependency subject')
    return findings


def validate_provenance(facts, expected):
    """k2 item 3: one H notch binding F and G, both hunk maps, plan28 items 1-6, legacy exclusions,
    the sole-active disposition and its review. Each hunk map disposition is the pinned PROVENANCE_DISPOSITIONS one."""
    row = facts.get('provenance',{})
    findings = []
    if row.get('subject')!='legion/BET-2522':
        findings.append('provenance-wrong-subject')
    if row.get('kind')!='note' or row.get('anchor')!=expected['H']:
        findings.append('provenance note identity')
    evidence = row.get('evidence')
    if row.get('originals')!=[F,G] or type(evidence) is not list or any(x not in evidence for x in (expected['H'],F,G)):
        findings.append('provenance-original-missing note must bind H, F and G')
    maps,legacy = row.get('hunk_maps'),row.get('legacy_exclusions')
    if type(maps) is not dict or set(maps)!={F,G}:
        findings.append('provenance-hunk-missing both hunk maps')
        maps = {}
    if type(legacy) is not dict or set(legacy)!={F,G}:
        findings.append('provenance-legacy-exclusion both originals')
        legacy = {}
    for original,hunks_source,_ in ORIGINAL_SOURCES:
        paths = original_source_paths(hunks_source)
        hunks = maps.get(original,{})
        if type(hunks) is not dict:
            findings.append('provenance-hunk-missing malformed map '+original)
            hunks = {}
        findings += ['provenance-hunk-missing '+original+' '+f for f in _inventory('hunk map',list(hunks),paths)]
        for path,hunk in hunks.items():
            dropped = path in DROPPED_SOURCE_PATHS
            if (type(hunk) is not dict or hunk.get('original')!=original or hunk.get('comparison_base')!=O or
                    hunk.get('target')!=(None if dropped else path) or not hunk.get('evidence') or
                    hunk.get('disposition') not in (('dropped-by-resolution',) if dropped else ('ported','adapted','already-present'))):
                findings.append('provenance-hunk-missing '+original+' '+path)
            want = PROVENANCE_DISPOSITIONS[original].get(path)
            if type(hunk) is dict and want is not None and hunk.get('disposition')!=want:
                findings.append('provenance-hunk-disposition %s %s %s, required %s' % (
                    original,path,hunk.get('disposition'),want))
        entry = legacy.get(original)
        excluded = entry.get('paths') if type(entry) is dict else None
        if (type(excluded) is not list or any(type(path) is not str for path in excluded) or entry.get('base')!=O or
                any(path not in excluded for path in LEGACY_SWITCH_PATHS) or
                set(excluded)&{path for path in paths if path not in DROPPED_SOURCE_PATHS}):
            findings.append('provenance-legacy-exclusion '+original)
    resolution = row.get('release_resolution')
    if (type(resolution) is not list or any(type(item) is not dict for item in resolution) or
            [item.get('item') for item in resolution]!=list(range(1,7)) or
            any(item.get('plan_sha256')!=RESOLUTION_PLAN_SHA256 or not item.get('evidence') for item in resolution)):
        findings.append('provenance-resolution-missing BET-2483 plan v28 items 1-6')
    if (row.get('sole_active_member')!=expected['H'] or row.get('exclusions')!=[F,G] or
            row.get('untouched')!=list(PROVENANCE_UNTOUCHED)):
        findings.append('provenance sole active member/exclusions')
    review = row.get('review')
    if type(review) is not dict or review.get('head')!=expected['H'] or review.get('verdict')!='pass':
        findings.append('provenance-review-missing')
    return findings


def _names_vm_member(value):
    """Whether a normalized value names VM_MEMBER anywhere: as a key, a string or a nested member."""
    if type(value) is str:
        return value==VM_MEMBER
    if type(value) is dict:
        return any(_names_vm_member(key) or _names_vm_member(item) for key,item in value.items())
    if type(value) in (list,tuple):
        return any(_names_vm_member(item) for item in value)
    return False


def _vm_parent_findings(actual, wanted):
    """Name the BET-2571 member fault of a C parent vector that differs from wanted, release_parents(H)."""
    if type(actual) is not list:
        return ['vm-parent-missing malformed parent vector']
    findings = []
    if VM_MEMBER not in actual:
        findings.append(('vm-parent-missing ' if len(actual)<len(wanted) else 'vm-tip ')+
                        'no exact BET-2571 member %s at parent index %d' % (VM_MEMBER,VM_PARENT_INDEX))
    elif actual.index(VM_MEMBER)!=VM_PARENT_INDEX:
        findings.append('vm-order BET-2571 member at parent index %d, not %d' % (actual.index(VM_MEMBER),VM_PARENT_INDEX))
    if len(actual)>len(wanted):
        findings.append('vm-parent-extra %d parents; exactly %d are B37, H and the BET-2571 member' %
                        (len(actual),len(wanted)))
    return findings


def validate_flat_parents(facts, expected):
    """k2 item 4: C's parents are exactly release_parents(H): B's 37 ordered parents, the one combined H, then the
    required BET-2571 member VM_MEMBER. F, G, B and O are never direct parents. new_ports stays exactly [H]; the
    member is the separate required_vm, checked apart from it, and never a new port or an optional-port field."""
    row = facts.get('flat_parents',{})
    actual = row.get('candidate',[])
    wanted = release_parents(expected['H'])
    findings = [] if expected['C_parents']==wanted else ['binding fixed ordered release composition']
    if row.get('baseline')!=expected['B_parents']:
        findings.append('baseline parent binding')
    if actual!=wanted:
        findings += ['parent-missing '+f for f in _map_strings(actual,'parents',wanted)]
        findings.append('parent-reordered')
        findings += _vm_parent_findings(actual,wanted)
    for sha,code in ((F,'original-fix-direct-parent original-fix-direct-parent-pr26'),
                     (G,'original-fix-direct-parent original-fix-direct-parent-pr27'),
                     (B,'old-release-direct-parent'),(O,'old-release-direct-parent')):
        if type(actual) is list and sha in actual:
            findings.append(code+' '+sha)
    if row.get('new_ports')!=[expected['H']]:
        findings.append('new-port-missing')
    findings += ['vm-as-new-port flat_parents.'+str(key)
                 for key in sorted(set(row)-{'baseline','candidate','required_vm'},key=str) if _names_vm_member(row[key])]
    if row.get('required_vm')!=VM_MEMBER:
        findings.append('vm-tip flat_parents.required_vm is not the exact BET-2571 member '+VM_MEMBER)
    return findings


VM_REPORT_FIELDS = frozenset(('member','text','exit','ancestry','content_review'))
VM_ANCESTRY_FIELDS = frozenset(('argv','exit','stdout'))
VM_REVIEW_FIELDS = frozenset(('member','target','tree','parents','report_sha256','session','verdict'))


def vm_ancestry_verdict(ancestry, target):
    """Judge one actual `git merge-base --is-ancestor VM_MEMBER <target>` run: (is_ancestor, findings).

    ancestry is the normalized raw.vm_member_ancestry execution capture {argv, exit, stdout}. Its argv is git
    itself with exactly that argument order: the member, then C. Only the native integer exit decides: 0 true,
    1 false, any other exit or a non-integer status an operational failure. Empty stdout is git's normal output
    and is never required. A wrapper (a shell or an echo), a producer Boolean or any other field is not
    ancestry evidence. is_ancestor is True, False, or None when the capture is no valid evidence.
    """
    if type(ancestry) is not dict:
        return None,['vm-ancestry missing native git merge-base --is-ancestor capture']
    findings = ['vm-ancestry producer field '+str(field)+' is not ancestry evidence'
                for field in sorted(set(ancestry)-VM_ANCESTRY_FIELDS,key=str)]
    argv = ancestry.get('argv')
    if (type(argv) is not list or any(type(arg) is not str for arg in argv) or len(argv)!=5 or
            Path(argv[0]).name!='git' or os.path.normpath(argv[0])!=argv[0] or
            argv[1:]!=['merge-base','--is-ancestor',VM_MEMBER,target]):
        findings.append('vm-ancestry expected the exact argv git merge-base --is-ancestor '+VM_MEMBER+' '+str(target))
    if type(ancestry.get('stdout')) is not str:
        findings.append('vm-ancestry missing native stdout')
    code = ancestry.get('exit')
    if type(code) is not int or code not in (0,1):
        findings.append('vm-ancestry operational failure native exit '+repr(code))
    if findings:
        return None,findings
    if code==1:
        return False,['vm-ancestry '+VM_MEMBER+' is not an ancestor of '+str(target)+' (native exit 1)']
    return True,[]


def _vm_content_review_findings(row, authority, expected):
    """The bound independent content judgment that a non-positive or conflicted VM member report needs at C.

    authority is the collector's derived vm_content_authority {author}: the native author of the Dispatch comment
    read that holds the rocq-release-vm-content-review block (authenticate_vm_content_review). The block's own
    `session` field is never trusted alone (plan v56; BET-790's approval): a judgment whose comment has no native
    session author, or whose author is not the session the block names, is refused with vm-content-review-author,
    and that session must be outside producer_sessions (vm-content-review-producer)."""
    review = row.get('content_review')
    if type(review) is not dict or not review:
        return ['vm-content-review-missing no independent C content judgment of the edited BET-2571 member']
    findings = ['vm-content-review-stale unknown field '+str(field)
                for field in sorted(set(review)-VM_REVIEW_FIELDS,key=str)]
    if review.get('target')==VM_MEMBER:
        findings.append('vm-edited-old-r3 the judgment compares the exact member tip, not its edited content at C')
    text = row.get('text')
    for field,value in (('member',VM_MEMBER),('target',expected['C']),('tree',expected['C_tree']),
                        ('parents',expected['C_parents']),
                        ('report_sha256',sha256(text.encode()) if type(text) is str else None)):
        if value is None or not _same(review.get(field),value):
            findings.append('vm-content-review-stale '+field)
    if review.get('verdict')!='pass':
        findings.append('vm-content-review-missing negative/partial judgment')
    producers = expected.get('producer_sessions')
    if (type(producers) is not list or not producers or
            any(type(session) is not str or not session for session in producers)):
        findings.append('vm-content-review-producer missing independent producer_sessions')
        producers = []
    if type(review.get('session')) is not str or not review['session'] or review['session'] in producers:
        findings.append('vm-content-review-producer the judgment is not independent of the producer sessions')
    author = authority.get('author') if type(authority) is dict else None
    if (type(author) is not dict or author.get('kind')!='session' or type(author.get('id')) is not str or
            not author['id']):
        findings.append('vm-content-review-author the content judgment comment has no native session author')
    elif author['id']!=review.get('session'):
        findings.append('vm-content-review-author the block names session %r but its native comment author is %r' %
                        (review.get('session'),author['id']))
    return findings


def validate_required_vm_member(facts, expected):
    """k2 item 6: the one owner of the required BET-2571 member, carriage.required_vm, apart from H's new port.

    carriage.required_vm is {member, text, exit, ancestry[, content_review]}: the C-only native --carries report
    of VM_MEMBER at C (raw.vm_member_report, read through native_carriage_capture), the actual Git ancestry run
    (raw.vm_member_ancestry) and, for a report that is not positive, the bound independent content judgment, whose
    native comment author (facts.vm_content_authority, derived by authenticate_vm_content_review) is its session.
    native_carriage_verdict classifies the report and its native classification is kept: a positive needs no
    judgment; merged-then-edited/3 and conflicted/1 continue as non-positive/diagnostic only with a complete
    C-bound judgment, never as positive; not-carried/1 and every operational report fail. vm_ancestry_verdict
    judges the ancestry. The member is never a new port and never a 38th paired-original report. Item 6 also runs
    validate_vm_integration, the one owner of k2's C-only VM review and applicability evidence.
    """
    data = facts.get('carriage',{})
    row = data.get('required_vm') if type(data) is dict else None
    if type(row) is not dict:
        return ['vm-carriage-status missing carriage.required_vm report of '+VM_MEMBER,
                'vm-ancestry missing native git merge-base --is-ancestor capture']+validate_vm_integration(facts,expected)
    findings = ['vm-carriage-status unknown field '+str(field) for field in sorted(set(row)-VM_REPORT_FIELDS,key=str)]
    if row.get('member')!=VM_MEMBER:
        findings.append('vm-tip carriage.required_vm member '+str(row.get('member')))
    cls,problems = native_carriage_verdict(row.get('text'),row.get('exit'),VM_MEMBER,expected['C'],
                                           expected.get('release_branch'))
    findings += ['vm-carriage-status '+problem for problem in problems]
    if cls!='operational':
        if _json(row['text'],'VM member report')['checks'][0]['verdict']=='not-carried':
            findings.append('vm-not-carried '+VM_MEMBER+' not-carried/1 at '+str(expected['C']))
        elif cls!='positive':
            findings += _vm_content_review_findings(row,facts.get('vm_content_authority'),expected)
    findings += vm_ancestry_verdict(row.get('ancestry'),expected['C'])[1]
    findings += validate_vm_integration(facts,expected)
    return findings


def _vm_time(value):
    """A native timezone-aware ISO-8601 instant; None for an absent, malformed or naive time, which orders nothing."""
    if type(value) is not str:
        return None
    try:
        moment = datetime.fromisoformat(value.replace('Z','+00:00'))
    except ValueError:
        return None
    return moment if moment.tzinfo is not None else None


def vm_dependency_findings(code, inputs, started, pins, dependency):
    """The one pre-runtime dependency rule of a C run whose selection reaches the six VM paths (plan v53).

    It applies to raw.vm_runtime (the run raw.vm_judge reads; code vm-runtime-before-audit) and to the
    full_suite_run of S_impl, S_acc and any rerun (code full-suite-before-vm-audit). inputs is the run's native
    record.inputs {original path: SHA-256}, started its record.started, and pins maps each input named
    vm-audit-review.pin to its retained bytes (None when unreadable). dependency is the derived
    facts.vm_integration dependency {source_sha256, controls_sha256, source_finished, controls_finished, pin,
    review_created_at}: k1 knows the raw.vm_source/raw.vm_source_controls output hashes and finished times, k2 the
    standing k1 output hashes, the review pin and the comment's created_at (None where a check cannot know one).
    The run must hold both output hashes and exactly one well-formed pin among its pre-command inputs, equal to the
    review's pin when that is known, and start after the source captures finished and the review was created. A
    producer ordering flag or a later-created review is no substitute.
    """
    if type(dependency) is not dict:
        return [code+' no authenticated VM source/audit dependency for this C run']
    if type(inputs) is not dict:
        return [code+' the C run has no native pre-command inputs']
    findings = []
    digests = {digest for digest in inputs.values() if type(digest) is str}
    for field,label in (('source_sha256','raw.vm_source'),('controls_sha256','raw.vm_source_controls')):
        if not _identity_type_ok('source_sha256',dependency.get(field)) or dependency[field] not in digests:
            findings.append(code+' the C run lacks the positive '+label+' output hash among its pre-command inputs')
    if type(pins) is not dict or len(pins)!=1:
        findings.append(code+' the C run has %d %s inputs, not exactly one' %
                        (len(pins) if type(pins) is dict else 0,VM_REVIEW_PIN))
    else:
        raw = next(iter(pins.values()))
        if type(raw) is not bytes or not VM_REVIEW_PIN_GRAMMAR.fullmatch(raw):
            findings.append(code+' malformed '+VM_REVIEW_PIN+': not "<comment id> <raw-body sha256>" and LF')
        elif type(dependency.get('pin')) is str and raw!=dependency['pin'].encode():
            findings.append('vm-audit-review-body the C run pins another comment or body than raw.vm_audit_review')
    start = _vm_time(started)
    for field,label in (('source_finished','raw.vm_source finished'),
                        ('controls_finished','raw.vm_source_controls finished'),
                        ('review_created_at','the audit review comment was created')):
        if dependency.get(field) is None:
            continue
        moment = _vm_time(dependency[field])
        if start is None or moment is None or not start>moment:
            findings.append('%s the C run started %s, not after %s at %s' % (code,started,label,dependency[field]))
    return findings


def vm_config_findings(text):
    """The measured `ocamlopt -config` stdout of raw.vm_runtime's profile runtime-command (plan v53).

    Exactly one line each of version 4.14.2, word_size 64, flambda true and naked_pointers false. A line whose key
    names one of the four in another spelling (case, spaces or '-') or whose value is not ': <value>' is an alias;
    a missing, duplicate, aliased or contrary line fails. Every finding is a setup failure: the unchanged runtime
    identity alone proves no naked-pointer configuration, and no other record substitutes for this stdout.
    """
    if type(text) is not str or not text.strip():
        return ['vm-config-missing empty measured ocamlopt -config output']
    seen = {key:[] for key,_ in VM_CONFIG_LINES}
    findings = []
    for line in text.splitlines():
        if ':' not in line:
            continue
        key,value = line.split(':',1)
        canonical = re.sub(r'[\s-]+','_',key.strip().lower())
        if canonical not in seen:
            continue
        if key!=canonical or value!=' '+value.strip():
            findings.append('vm-config-aliased configuration line %r' % line)
            continue
        seen[canonical].append(value.strip())
    codes = {'version':'vm-config-version','word_size':'vm-config-word-size','flambda':'vm-config-flambda',
             'naked_pointers':'vm-config-nnp'}
    for key,want in VM_CONFIG_LINES:
        got = seen[key]
        if not got:
            findings.append('vm-config-missing '+key)
        elif len(got)>1:
            findings.append('vm-config-duplicate %s (%d lines)' % (key,len(got)))
        elif got[0]!=want:
            findings.append('%s %s is %r, not %r' % (codes[key],key,got[0],want))
    return findings


def _vm_identities(observed, wanted):
    """(missing, unexpected, repeated, reordered) of observed identities against one exact ordered roster."""
    counts = collections.Counter(observed)
    known = set(wanted)
    missing = [key for key in wanted if key not in counts]
    unexpected = [key for key in counts if key not in known]
    repeated = [key for key,count in counts.items() if count>1]
    reordered = not missing and not unexpected and not repeated and list(observed)!=list(wanted)
    return missing,unexpected,repeated,reordered


VM_SITE_LINE = re.compile(r'(ok|FAIL) ((?:<prologue>|[A-Z0-9_]+)#\d+:\w+)(?: (.*))?')
# The sealed auditor's classification and failure lines, by the control that owns them (first prefix wins). A refused
# OM-1 gate (`OM1-GATE refused:` and `FAIL om1-gate:`, rule 15) leaves any lift unbound (plan v58). Rule 9's
# closure gate (every kernel/byterun file, the generator, its opcodes and derived headers, the Instruct labels) and
# rule 11's helper closure are the header/helper closure; any other FAIL line is a source violation, including
# `FAIL closure-unchecked` and the `FAIL <block>#end` lines.
VM_AUDIT_CLASSES = (
    (('OM1-GATE ','FAIL om1-gate:'),'vm-om1-lift-unbound'),
    (('UNCLASSIFIED ','UNKNOWN-CALL ','OPEN-METHOD ','FAIL unclassified:','FAIL unknown-call:','FAIL open-method:'),
     'vm-source-unclassified'),
    (('MACRO-BODY ','MACRO-GC ','FAIL macro-body:','FAIL macro-gc:'),'vm-source-stale-macro'),
    (('HELPER ','FAIL helper-closure:','FAIL macro table stale:','FAIL helper stale:','FAIL source closure:',
      'FAIL source closure extra:','FAIL source closure stale:','FAIL generator missing:','FAIL generator stale:',
      'FAIL generator parse:','FAIL generator opcodes:','FAIL generated header:','FAIL opcode-labels:'),
     'vm-source-stale-header'),
    (('FAIL inventory-missing:',),'vm-inventory-absent'),
    (('FAIL inventory-empty:',),'vm-inventory-empty'),
    (('FAIL inventory-target:',),'vm-old-source'),
    (('FAIL inventory-',),'vm-old-inventory'))


def parse_vm_audit(text):
    """The sealed C auditor's stdout (audit_gc_roots_c.py main, outside fixture mode), bounded to its own grammar.

    Returns {sites: [(ok|FAIL, site ID, detail)] in output order, classified: [(owning control, line)] for its
    classification, header/helper, macro, inventory, OM-1 gate and other FAIL lines, required/passed/r4: the integers of
    its `cases required:`, `cases passed:` and `R4 paths:` lines, equal: its `inventory: equal (` lines, r4_rows: the
    number of `R4 path` rows, lifted: its `OM1-LIFTED ` lines, unknown: every other nonblank line}. Nothing is inferred
    from a line it lacks.
    """
    report = dict(sites=[],classified=[],required=[],passed=[],r4=[],equal=[],r4_rows=0,lifted=[],unknown=[])
    names = {'cases required':'required','cases passed':'passed','R4 paths':'r4'}
    for line in text.splitlines():
        site = VM_SITE_LINE.fullmatch(line)
        count = re.fullmatch(r'(cases required|cases passed|R4 paths): (\d+)',line)
        if site:
            report['sites'].append((site[1],site[2],site[3] or ''))
        elif count:
            report[names[count[1]]].append(int(count[2]))
        elif line.startswith('inventory: equal ('):
            report['equal'].append(line)
        elif line.startswith('R4 path '):
            report['r4_rows'] += 1
        elif line.startswith('OM1-LIFTED '):
            report['lifted'].append(line)
        elif line.strip():
            code = next((code for prefixes,code in VM_AUDIT_CLASSES if line.startswith(prefixes)),
                        'vm-source-violation' if line.startswith('FAIL ') else None)
            if code is None:
                report['unknown'].append(line)
            else:
                report['classified'].append((code,line))
    return report


def load_vm_om1_gate(path, expected_sha256=VM_OM1_GATE['sha256']):
    """{gate_options, direct_runs} of the OM-1 gate pin om1-gate.json at path, read-only: the two fields this module
    holds no copy of (BET-790's decision dispatch://BET-2522/comment/07eb541d-f082-4c50-85d4-58661b0c36de; plan v67
    "Authenticated runtime pin for public readers"). It reads the file's bytes once and refuses a missing or unreadable
    file, and bytes whose SHA-256 is not expected_sha256 (an empty file included), before it parses anything. Only then
    does it parse them and take the two fields, in the representation VM_OM1_LOADED_FIELDS' comment names. Each refusal
    is a RecordError, a READ ERROR of the CLI. expected_sha256 defaults to VM_OM1_GATE['sha256'], the production pin's
    hash, bound when this module loads, so no later replacement of VM_OM1_GATE moves it; main passes no other value, and
    only a test injects its own synthetic pin's hash. The argument selects what this loader accepts and nothing else:
    the native checks that a record read the sealed pin (raw.vm_source's in _authenticate_vm_gate, raw.vm_judge's in
    _authenticate_vm_k1 and the full-suite collector's) compare with VM_OM1_GATE['sha256'] itself."""
    try:
        raw = _bytes(path)
    except RecordError as exc:
        raise RecordError('OM-1 gate pin '+exc.reason) from exc
    digest = sha256(raw)
    if digest!=expected_sha256:
        raise RecordError('OM-1 gate pin %s has SHA-256 %s, not %s' % (path,digest,expected_sha256))
    doc = _json(raw,'OM-1 gate pin '+str(path))
    modes = tuple(VM_OM1_GATE['run_records'])
    def strings(value):
        return type(value) is list and all(type(item) is str for item in value)
    options = doc.get('gate_options') if type(doc) is dict else None
    if type(options) is not list or not all(
            type(item) is str or (type(item) is dict and set(item)=={'mode','options'} and item['mode'] in modes and
                                  strings(item['options'])) for item in options):
        raise RecordError('OM-1 gate pin %s holds no well-formed gate_options' % path)
    direct = doc.get('direct_runs')
    if (type(direct) is not dict or any(type(direct.get(name)) is not str for name in ('record','dir','cwd_line')) or
            type(direct.get('cwd_physical_line')) not in (str,type(None)) or not strings(direct.get('record_lines')) or
            not all(strings(direct.get(mode)) for mode in modes)):
        raise RecordError('OM-1 gate pin %s holds no well-formed direct_runs' % path)
    return MappingProxyType({name:_consumer_profile_pins(doc[name]) for name in VM_OM1_LOADED_FIELDS})


def vm_om1_loaded():
    """VM_OM1_LOADED, the authenticated pin's {gate_options, direct_runs}. No embedded default or other input stands in
    for it: every reader of the two fields refuses while no pin is loaded."""
    if VM_OM1_LOADED is None:
        raise RecordError('OM-1 gate pin not loaded: gate_options and direct_runs come only from the om1-gate.json that '
                          '--om1-gate-pin names, after load_vm_om1_gate checks its SHA-256')
    return VM_OM1_LOADED


def vm_om1_lifted_lines():
    """The exact OM1-LIFTED line the sealed auditor prints for each form om1-gate.json lifts (rule 15), in its order."""
    gate = VM_OM1_GATE
    return tuple('OM1-LIFTED line %d %s %s %s by OM-1 table %s row %s (om1-table.md sha256=%s; %s sha256=%s); gate: '
                 'check_pins.py exit 0, %d of %d pins equal, table valid' %
                 (line,block,slot,form,gate['table_version'],gate['row'],gate['members']['om1-table.md'],
                  gate['artifact'],gate['bundle']['sha256'],gate['pin_count'],gate['pin_count'])
                 for line,block,slot,form in gate['lifted_forms'])


def vm_om1_options(mode, src, gate, om1):
    """The pinned check_pins.py options of one Job mode, as the sealed auditor's om1_options expands om1-gate.json's
    gate_options, here the authenticated pin's (vm_om1_loaded): a string is an option of both modes, a {mode, options}
    element gives its options in that mode only, and the placeholders are C's checkout {src}, the record directory
    {gate}, the unpacked bundle directory {om1} and the mode's count of make-invocation records {make_runs}."""
    pin = VM_OM1_GATE
    def expand(option):
        return option.format(src=src,gate=gate,om1=om1,make_runs=pin['make_runs'][mode])
    options = []
    for option in vm_om1_loaded()['gate_options']:
        if isinstance(option,str):
            options.append(expand(option))
        elif option['mode']==mode:
            options += [expand(item) for item in option['options']]
    return options


def vm_gate_image_file(mode):
    """The retained image file selected by the mode's pinned --image-digest argument. Gate/runtime use run-gate;
    full_suite uses run-direct and has no extra run-gate (Q-FS frozen call interface)."""
    options = vm_om1_options(mode,'{src}','{gate}','{om1}')
    return options[options.index('--image-digest')+1].removeprefix('{gate}/')


def vm_gate_files(mode):
    """The files one retained OM-1 gate record of a Job mode must hold, as paths under its om1-gate/ directory: 'gate'
    for the gate-only capture, 'runtime' for raw.vm_runtime's own gate and 'full_suite' for a complete suite's own gate
    (Q-FS, dispatch://BET-2522/comment/70fc25b4-8554-4981-b040-6a86c51079bf). They are the files the sealed auditor's
    rule 15 and the judge read: VM_OM1_RECORD and om1-gate.json's gate_record_files, its run_record_files in each run
    record directory of the mode, the gate run record's image-digest.txt (the record's image-digest.txt is its copy;
    every VM-selecting Job makes that record too) and, for the authenticated pin's direct_runs record (vm_om1_loaded),
    one run-env.txt per direct label of the mode (direct_runs[mode], Q-GO)."""
    pin = VM_OM1_GATE
    files = list(VM_OM1_RECORD)+list(pin['gate_record_files'])
    for directory in pin['run_records'][mode]:
        files += [directory+'/'+name for name in pin['run_record_files']]
    own = vm_gate_image_file(mode)
    if own not in files:
        files.append(own)
    direct = vm_om1_loaded()['direct_runs']
    if direct['record'] in pin['run_records'][mode]:
        files += ['%s/%s/%s/run-env.txt' % (direct['record'],direct['dir'],label) for label in direct[mode]]
    return tuple(files)


def vm_gate_directory_problems(directory, mode):
    """Rule 15's directory checks on the retained native tree, before flattening its files into record text.
    Each mode's run directories and the direct record directories must exist and not be symlinks. The direct/
    directory has exactly the mode's labels of the authenticated pin (direct_runs[mode]), including no extra empty
    directory. File hashes alone cannot tell directories from symlinks, so native readers derive these problems beside
    the text; no recipe supplies them."""
    gate = Path(directory)
    problems = []
    resolved = set()
    for name in VM_OM1_GATE['run_records'][mode]:
        run = gate/name
        if run.is_symlink() or not run.is_dir():
            problems.append('run record directory %s is missing or a symlink' % name)
        elif run.resolve() in resolved:
            problems.append('run record directory %s aliases another run record' % name)
        else:
            resolved.add(run.resolve())
    direct = vm_om1_loaded()['direct_runs']
    if direct['record'] not in VM_OM1_GATE['run_records'][mode]:
        return problems
    directory = gate/direct['record']/direct['dir']
    if directory.is_symlink() or not directory.is_dir():
        return problems+['run record %s: no non-symlink %s/ directory (Q-GO)' % (direct['record'],direct['dir'])]
    for label in direct[mode]:
        path = directory/label
        if path.is_symlink() or not path.is_dir():
            problems.append('run record %s: direct record %s is missing or a symlink (Q-GO)' % (direct['record'],label))
    extra = sorted(path.name for path in directory.iterdir() if path.name not in direct[mode])
    if extra:
        problems.append("run record %s: direct records %s are not the Job's direct runs (Q-GO)" % (direct['record'],extra))
    return problems


def _vm_direct_run_problems(text, names, directory, src, mode):
    """Rule 15's om1_direct_run_problems (Q-GO 0a389322, Q-CW 6c44a5e7) on one record's text: the authenticated pin's
    direct_runs record (vm_om1_loaded) has a run-env.txt that holds each of its record lines once, its CWD line names
    C's checkout src or a directory under it, each direct record of the mode's labels (direct_runs[mode]) has a
    run-env.txt equal to it, and its direct/ directory holds no other entry (names: every path the record retains). A
    direct record that is absent is a missing record file."""
    direct = vm_om1_loaded()['direct_runs']
    labels = direct[mode]
    want = text[directory+'/run-env.txt']
    lines = want.split('\n')
    problems = []
    tags = {direct['cwd_line']:'Q-CW',direct['cwd_physical_line']:'Q-CP'}
    for name in direct['record_lines']:
        count = len([line for line in lines if line.startswith(name+'\t')])
        if count!=1:
            problems.append('run record %s: run-env.txt records %s %d time(s), not once (%s)' %
                            (directory,name,count,tags.get(name,'Q-GO')))
    cwd = [line.split('\t',1)[1] for line in lines if direct['cwd_line'] and line.startswith(direct['cwd_line']+'\t')]
    if src is not None and len(cwd)==1:
        root,where = os.path.normpath(src),os.path.normpath(cwd[0])
        if not cwd[0].startswith('/') or (where!=root and not where.startswith(root.rstrip('/')+'/')):
            problems.append("run record %s: %s %s is not C's checkout %s or under it (Q-CW)" %
                            (directory,direct['cwd_line'],cwd[0],src))
    # Only the Job can compare pwd -P with the real path of its checkout. Here rule 15 requires the named physical
    # line once (record_lines above) and absolute; check_pins.py enforces containment in the Job.
    physical = direct['cwd_physical_line']
    real = [line.split('\t',1)[1] for line in lines if physical and line.startswith(physical+'\t')]
    if len(real)==1 and not real[0].startswith('/'):
        problems.append('run record %s: %s %s is not an absolute directory (Q-CP)' % (directory,physical,real[0]))
    prefix = '%s/%s/' % (directory,direct['dir'])
    for label in labels:
        got = text.get(prefix+label+'/run-env.txt')
        if got is not None and got!=want:
            problems.append("run record %s: direct record %s: run-env.txt differs from %s/run-env.txt, so that direct "
                            "run's environment is not the recorded one (Q-GO)" % (directory,label,directory))
    extra = sorted({name[len(prefix):].split('/')[0] for name in names if name.startswith(prefix)}-set(labels))
    if extra:
        problems.append("run record %s: direct records %s are not the Job's direct runs (Q-GO)" % (directory,extra))
    return problems


def vm_source_archive(capture):
    """Q-TS (6edebcdd; Q-FS contract): the SHA-256 of the exact clean-clone tar that one gate, runtime or full-suite
    capture consumed, read only at om1-gate.json's source_archive_input through _native_input_bytes, so record.inputs,
    inputs_after and the authenticated retained bytes agree. None when that input is missing or changed. Another input
    with the same digest never stands in, and source_export's tracked-blob archive (no .git) is a different file."""
    try:
        return _native_input_bytes(capture,VM_OM1_GATE['source_archive_input'],'Q-TS clone tar')[1]
    except RecordError:
        return None


def vm_gate_problems(record, mode, commit=None, tree=None, topology=(), archive=None):
    """One retained OM-1 gate record against om1-gate.json (VM_OM1_GATE and the authenticated pin's gate_options and
    direct_runs, vm_om1_loaded), as the sealed auditor's rule 15 (om1_gate_problems) reads it, in the Job mode the
    record must have: 'gate' for the gate-only capture (J1: --gate-run alone), 'runtime' for raw.vm_runtime's own gate
    and 'full_suite' for a complete suite's own gate (each --shell-run with the mode's --run records and --runs count,
    Q-GN, Q-FS). record is {path under om1-gate/: text or None} for every file the record retains; commit and tree are
    C's commit and tree, each compared when given (Q-TS); archive is vm_source_archive of the same capture, None
    (refused) when its native clone tar input is missing or changed. Returns (problems, head, checkout_tree).

    problems is {uncertified: [om1-gate.json names no certified table: every record is refused], missing:
    [vm_gate_files(mode) the record lacks], exit: [check_pins.py exit not 0, a non-empty stderr or an empty
    check_pins.py input], counts: [the final verdict line, the ok lines and no FAIL/UNFILLED/SKIP/fill line for the pin
    and check counts], bundle: [the argv shape <python3> <abs>/<bundle_dir>/check_pins.py <abs src> and exactly the
    mode's pinned options, and bundle.sha256 equal to the pinned bundle and member hashes], build: [build-identity.txt
    naming the checked src and build, C's kernel/byterun/ closure as its src files, the table's build pins as its build
    files, a source-archive equal to archive, the SHA-256 of the Job's exact native clone tar input, and a checkout-head
    and checkout-tree (Q-TS, 6edebcdd) whose HEAD is the build identity's head and, when given, C, and whose tree is,
    when given, C's tree], image:
    [image-digest.txt not one line sha256:<64 hex>, or not equal to the gate run record's], runs: [in each run record
    directory of the mode, an empty file other than git-status.txt, a git-status.txt that is not empty (the checkout
    was not clean before the build), a git-head.txt that is not the checkout's HEAD, any run_record_unset variable not
    recorded once as unset or C_ROOT not once as the checked src; _vm_direct_run_problems for the direct_runs record;
    and topology, the directory problems native readers derive with vm_gate_directory_problems]}. head is the commit
    the build identity names and checkout_tree its valid checkout-tree, each None when absent.
    """
    gate = VM_OM1_GATE
    record = record if type(record) is dict else {}
    problems = dict(uncertified=[],missing=[],exit=[],counts=[],bundle=[],build=[],image=[],runs=list(topology))
    if gate.get('certified') is not True or not gate['bundle'].get('sha256') or not gate.get('artifact'):
        problems['uncertified'].append('om1-gate.json names OM-1 table %s, which is not certified (certified %s, '
                                       'certified bundle sha256 %s)' % (gate['table_version'],gate.get('certified'),
                                                                         gate['bundle'].get('sha256')))
    text = {name:value for name,value in record.items() if type(name) is str and type(value) is str}
    problems['missing'] = [name for name in vm_gate_files(mode) if name not in text]
    for name in gate['gate_record_files']:
        if text.get(name)=='':
            problems['exit'].append('check_pins.py input om1-gate/%s is empty' % name)
    if 'exit.txt' in text and text['exit.txt']!='0\n':
        problems['exit'].append('check_pins.py exit %r, not 0' % text['exit.txt'].strip())
    if 'stderr.txt' in text and text['stderr.txt']!='':
        problems['exit'].append('check_pins.py stderr is not empty')
    src = None
    if 'argv.txt' in text:
        argv = text['argv.txt'].split('\n')
        if argv[-1]!='':
            problems['bundle'].append('argv.txt does not end with a newline')
        else:
            argv.pop()
        if len(argv)<3:
            problems['bundle'].append('check_pins.py argv has %d element(s)' % len(argv))
        else:
            if not re.fullmatch(VM_PYTHON,Path(argv[0]).name):
                problems['bundle'].append('argv[0] %r is not python3' % argv[0])
            script = Path(argv[1])
            if script.name!='check_pins.py' or script.parent.name!=gate['bundle_dir'] or not argv[1].startswith('/'):
                problems['bundle'].append('argv[1] %r is not <unpacked bundle>/%s/check_pins.py' % (argv[1],gate['bundle_dir']))
            src = argv[2]
            if not src.startswith('/'):
                problems['bundle'].append('argv[2] %r is not an absolute source root' % src)
            directory = str(Path(argv[argv.index('--toolchain')+1]).parent) if '--toolchain' in argv[:-1] else '<none>'
            want = vm_om1_options(mode,src,directory,str(script.parent))
            if argv[3:]!=want:
                problems['bundle'].append('check_pins.py options %r are not the pinned %s-mode %r' % (argv[3:],mode,want))
    if 'stdout.txt' in text:
        pins,checks = gate['pin_count'],gate['check_count']
        lines = text['stdout.txt'].splitlines()
        final = next((line for line in reversed(lines) if line.strip()),'')
        want = '%d of %d pins equal; %d of %d checks made; table valid' % (pins,pins,checks,checks)
        if final!=want:
            problems['counts'].append('the verdict line is %r, not %r' % (final,want))
        bad = [line for line in lines if line.startswith(('FAIL','UNFILLED','SKIP','fill:'))]
        if bad:
            problems['counts'].append('%d FAIL/UNFILLED/SKIP/fill line(s), first %r' % (len(bad),bad[0]))
        oks = sum(line.startswith('ok ') for line in lines)
        if oks!=pins+checks:
            problems['counts'].append('%d ok line(s), not %d pins + %d checks' % (oks,pins,checks))
    if 'bundle.sha256' in text:
        got = {}
        for line in text['bundle.sha256'].splitlines():
            match = re.fullmatch(r'([0-9a-f]{64})  (\S+)',line)
            if not match or match[2] in got:
                problems['bundle'].append('bundle.sha256 line %r is not one "<sha256>  <name>"' % line)
                continue
            got[match[2]] = match[1]
        want = {gate['staged_name']:gate['bundle']['sha256']}
        want.update({gate['bundle_dir']+'/'+name:digest for name,digest in gate['members'].items()})
        if got!=want:
            problems['bundle'].append('bundle hashes differ from the pinned table %s at %s' %
                                      (gate['table_version'],sorted(name for name in set(got)|set(want)
                                                                    if got.get(name)!=want.get(name))))
    head = checkout = checkout_tree = None
    if 'build-identity.txt' in text:
        single,src_files,build_files = {},{},{}
        for line in text['build-identity.txt'].splitlines():
            match = re.fullmatch(r'(src-file|build-file) ([0-9a-f]{64})  (\S+)',line)
            files = (src_files if match[1]=='src-file' else build_files) if match else None
            if match and match[3] not in files:
                files[match[3]] = match[2]
                continue
            match = re.fullmatch(r'(head|source-archive|src|build|checkout-head|checkout-tree) (\S+)',line)
            if match and match[1] not in single:
                single[match[1]] = match[2]
            else:
                problems['build'].append('build-identity.txt line %r is not understood or repeated' % line)
        head = single.get('head')
        if src is not None and (single.get('src')!=src or single.get('build')!=src+'/_build/default'):
            problems['build'].append('the gate checked %s; its build identity names %s and %s' %
                                     (src,single.get('src'),single.get('build')))
        closure = {path:digest for path,digest in VM_C_SOURCE_SHA256.items() if path.startswith('kernel/byterun/')}
        if src_files!=closure:
            problems['build'].append("the gate's build tree is not C's kernel/byterun/ closure at %s" %
                                     sorted(path for path in set(src_files)|set(closure)
                                            if src_files.get(path)!=closure.get(path))[:6])
        if build_files!=dict(gate['build_pins']):
            problems['build'].append("the gate's build files differ from the table's build pins at %s" %
                                     sorted(path for path in set(build_files)|set(gate['build_pins'])
                                            if build_files.get(path)!=gate['build_pins'].get(path)))
        # Q-TS (6edebcdd): the Job's C input is a tar of a clean single-commit clone. Its build identity records the
        # SHA-256 of the exact native tar input at source_archive_input; a well-formed but different hash, or a missing
        # or changed tar input, binds nothing.
        if not re.fullmatch(r'[0-9a-f]{64}',single.get('source-archive') or ''):
            problems['build'].append("build-identity.txt records no source-archive SHA-256 of the Job's C input: %s" %
                                     single.get('source-archive'))
        if archive is None:
            problems['build'].append('the native clone tar input %s is missing or changed (Q-TS)' %
                                     gate['source_archive_input'])
        elif single.get('source-archive')!=archive:
            problems['build'].append('build-identity.txt source-archive %s is not the SHA-256 %s of the native clone tar '
                                     'input %s (Q-TS)' % (single.get('source-archive'),archive,gate['source_archive_input']))
        checkout,checkout_tree = single.get('checkout-head'),single.get('checkout-tree')
        if not (checkout and VM_SHA40.fullmatch(checkout) and checkout_tree and VM_SHA40.fullmatch(checkout_tree)):
            problems['build'].append("build-identity.txt has no checkout-head and checkout-tree of the Job's checkout "
                                     '(git rev-parse HEAD and HEAD^{tree}): %s, %s' % (checkout,checkout_tree))
            checkout = checkout_tree = None
        elif checkout!=head:
            problems['build'].append("the checkout's HEAD %s is not the build identity's head %s" % (checkout,head))
        if commit is not None and head!=commit:
            problems['build'].append('gate record names head %s, not %s' % (head,commit))
        if tree is not None and checkout_tree is not None and checkout_tree!=tree:
            problems['build'].append("the checkout's HEAD tree %s is not C's tree %s" % (checkout_tree,tree))
    own = vm_gate_image_file(mode)
    if 'image-digest.txt' in text:
        if not VM_IMAGE_DIGEST.fullmatch(text['image-digest.txt']):
            problems['image'].append('image-digest.txt is not one line sha256:<64 hex>')
        elif own in text and text[own]!=text['image-digest.txt']:
            problems['image'].append('image-digest.txt differs from %s' % own)
    for directory in gate['run_records'][mode]:
        for name in gate['run_record_files']:
            if name!='git-status.txt' and text.get(directory+'/'+name)=='':
                problems['runs'].append('run record %s/%s is empty' % (directory,name))
        if text.get(directory+'/git-status.txt'):
            problems['runs'].append('run record %s: git-status.txt is not empty: the checkout was not clean before '
                                    'the build (Q-RA, Q-TS)' % directory)
        heads = text.get(directory+'/git-head.txt')
        if checkout is not None and heads and heads.splitlines()!=[checkout]:
            problems['runs'].append("run record %s: git-head.txt %s is not the checkout's HEAD %s (H3)" %
                                    (directory,heads.splitlines(),checkout))
        env = text.get(directory+'/run-env.txt')
        if env is None:
            continue
        fields = [line.split('\t') for line in env.splitlines()]
        for name,tag in gate['run_record_unset'].items():
            values = [field[2:] for field in fields if field[:2]==['VAR',name]]
            if values!=[['unset']]:
                problems['runs'].append('run record %s: %s is recorded as %s, not once as unset (%s)' %
                                        (directory,name,values,tag))
        roots = [field[2] for field in fields if field[:2]==['ROOT','C_ROOT'] and len(field)==3]
        if src is not None and (len(roots)!=1 or os.path.normpath(roots[0])!=os.path.normpath(src)):
            problems['runs'].append('run record %s: C_ROOT %s is not --b-src %s (H1)' % (directory,roots,src))
        if directory==vm_om1_loaded()['direct_runs']['record']:
            problems['runs'] += _vm_direct_run_problems(text,[name for name in record if type(name) is str],
                                                        directory,src,mode)
    return problems,head,checkout_tree


def vm_runtime_gate_findings(record, mode, head, tree, label, topology=(), archive=None):
    """A VM-selecting C run's own OM-1 gate record (plan v58; Q-GO 0a389322; Q-FS 70fc25b4): raw.vm_runtime, the run
    raw.vm_judge reads, in the runtime mode, and each full_suite_run (S_impl, S_acc, a rerun) in the full_suite mode run
    the gate again in their own Job on their own build after the VM-selecting command, and no output is accepted until
    it passes; the source-audit and review dependency still precedes execution. vm_gate_problems judges the record in
    its mode against om1-gate.json; head and tree are the commit and checkout tree its build identity must name (the
    gate capture's for raw.vm_runtime, C and C_tree for a full suite; None skips that comparison), and archive the
    run's own authenticated clone tar digest. A record that lacks a file is vm-runtime-gate-missing; any other refusal,
    an uncertified table included, is vm-runtime-gate-mismatch. The two builds' binary hashes are never compared."""
    problems,_,_ = vm_gate_problems(record,mode,head,tree,topology,archive)
    if problems['missing']:
        return ['vm-runtime-gate-missing %s has no own om1-gate/ record file %s' % (label,', '.join(problems['missing']))]
    return ['vm-runtime-gate-mismatch %s %s' % (label,problem)
            for kind in ('uncertified','exit','counts','bundle','build','image','runs') for problem in problems[kind]]


def _vm_source_pin_findings(sources, label, code=None):
    """The C source closure a sealed tool read (every retained file under its C root's kernel/byterun/ and the
    generator) against VM_C_SOURCE_SHA256: each closure file with its pin, and no other file of kernel/byterun/."""
    sources = sources if type(sources) is dict else {}
    findings = []
    for path,digest in VM_C_SOURCE_SHA256.items():
        if sources.get(path)!=digest:
            owner = code or ('vm-old-source' if path==VM_INTERP_PATH else 'vm-source-stale-header')
            findings.append("%s %s read %s %s, not C's %s" % (owner,label,path,sources.get(path) or 'no retained file',
                                                             digest))
    for path in sorted(set(sources)-set(VM_C_SOURCE_SHA256),key=str):
        findings.append("%s %s read %s, which is outside C's %d-file source closure" %
                        (code or 'vm-source-stale-header',label,path,len(VM_C_SOURCE_SHA256)))
    return findings


def _vm_inventory_findings(inventory, sites):
    """The frozen C inventory's own facts (c-inventory.json of preparation v2) against the measured C counts: its
    VM_SITE_COUNT ordered sites (sites, a nonempty list of IDs) in VM_BLOCK_COUNT blocks with the per-class counts
    VM_SITE_CLASSES, C's 14 kernel/byterun files and the generator of VM_C_SOURCE_SHA256 with its VM_OPCODES, the
    three VM_DERIVED_HEADER_SHA256 headers, and VM_ROOT_WRITES root writes, each one {line, block, slot, class}."""
    code = 'vm-old-inventory'
    findings = []
    if inventory.get('site_count')!=len(sites) or len(sites)!=VM_SITE_COUNT:
        findings.append(code+' the C inventory lists %d sites (site_count %r), not the measured %d' %
                        (len(sites),inventory.get('site_count'),VM_SITE_COUNT))
    blocks = dict(collections.Counter(site.split('#',1)[0] for site in sites))
    if inventory.get('per_block')!=blocks or len(blocks)!=VM_BLOCK_COUNT:
        findings.append(code+' the C inventory per_block counts are not its %d sites in %d blocks' %
                        (len(sites),VM_BLOCK_COUNT))
    if inventory.get('per_class')!=dict(VM_SITE_CLASSES):
        findings.append(code+' the C inventory per_class counts %r are not the measured %r' %
                        (inventory.get('per_class'),dict(VM_SITE_CLASSES)))
    files = {path:digest for path,digest in VM_C_SOURCE_SHA256.items() if path!=VM_GENERATOR}
    if inventory.get('files')!=files:
        findings.append(code+" the C inventory's kernel/byterun files are not C's %d pinned files" % len(files))
    if inventory.get('generator')!=dict(path=VM_GENERATOR,sha256=VM_C_SOURCE_SHA256[VM_GENERATOR],
                                        opcode_count=VM_OPCODES[0],last_opcode=VM_OPCODES[1]):
        findings.append(code+' the C inventory generator is not the pinned %s with %d opcodes ending %s' %
                        (VM_GENERATOR,VM_OPCODES[0],VM_OPCODES[1]))
    if inventory.get('generated_headers')!=dict(VM_DERIVED_HEADER_SHA256):
        findings.append(code+' the C inventory derived headers are not the pinned %s' %
                        ', '.join(VM_DERIVED_HEADER_SHA256))
    writes = inventory.get('root_writes') if type(inventory.get('root_writes')) is dict else {}
    rows = writes.get('rows')
    if (type(rows) is not list or writes.get('count')!=len(rows) or len(rows)!=VM_ROOT_WRITES or
            any(type(row) is not dict or set(row)!={'line','block','slot','class'} or type(row['line']) is not int or
                any(type(row[field]) is not str or not row[field] for field in ('block','slot','class'))
                for row in rows)):
        findings.append(code+' the C inventory does not hold %d root writes by line, block, slot and class '
                        '(count %r, %s rows)' % (VM_ROOT_WRITES,writes.get('count'),
                                                 len(rows) if type(rows) is list else 'no'))
    return findings


def _vm_source_findings(source):
    """raw.vm_source: the sealed C auditor on C's exact retained source closure against the frozen C inventory.

    The auditor, its R4 map/rows, the inventory and C's 15-file source closure are the retained pre-command inputs;
    the inventory holds the measured C facts (_vm_inventory_findings); the ordered audited site IDs must equal its
    VM_SITE_COUNT sites and the auditor must print the one full VM_INVENTORY_EQUAL line (sites, blocks, classes,
    root writes by line/block/slot/class, the source closure, the generator and the derived headers). Every
    classification error, closure failure, source violation and count line is judged as printed; the required count is
    declared once, canonically, on stdout and nowhere on stderr. OM-1 (plan v58): exactly the vm_om1_lifted_lines
    that om1-gate.json names, two forms of row RO.30, and no OPEN-METHOD line (vm-om1-lift-count, vm-om1-lift-form);
    a refused gate's lines are vm-om1-lift-unbound, and validate_vm_integration binds the lift to the gate capture."""
    if type(source) is not dict or type(source.get('stdout')) is not str or type(source.get('stderr')) is not str:
        return ['vm-source-violation malformed raw.vm_source evidence']
    findings = []
    tools = source.get('tools') if type(source.get('tools')) is dict else {}
    auditor = tools.get('audit_gc_roots_c.py')
    if auditor!=VM_TOOL_SHA256['audit_gc_roots_c.py']:
        findings.append('vm-old-source raw.vm_source ran '+("the kit's 120-site auditor" if auditor==VM_KIT_AUDITOR_SHA256
                        else 'auditor '+str(auditor))+', not the sealed C auditor audit_gc_roots_c.py')
    for name in ('r4_map.tsv','rows_c.txt'):
        if tools.get(name)!=VM_TOOL_SHA256[name]:
            findings.append('vm-old-source raw.vm_source read '+name+' '+str(tools.get(name))+', not the sealed one')
    findings += _vm_source_pin_findings(source.get('sources'),'raw.vm_source')
    sites = None
    inventory = source.get('inventory')
    if tools.get('c-inventory.json') is None or type(inventory) is not dict:
        findings.append('vm-inventory-absent raw.vm_source read no retained C inventory c-inventory.json')
    else:
        if tools['c-inventory.json']!=VM_TOOL_SHA256['c-inventory.json']:
            findings.append('vm-old-inventory c-inventory.json '+str(tools['c-inventory.json'])+
                            ' is not the frozen C inventory')
        sites = inventory.get('sites')
        if type(sites) is not list or not sites or any(type(site) is not str for site in sites):
            findings.append('vm-inventory-empty the C inventory lists no site IDs')
            sites = None
        else:
            findings += _vm_inventory_findings(inventory,sites)
    report = parse_vm_audit(source['stdout'])
    observed = [site for _,site,_ in report['sites']]
    if not observed:
        findings.append('vm-summary-only raw.vm_source reports counts without its per-site lines'
                        if report['required'] or report['passed'] else 'vm-source-violation raw.vm_source has no site line')
    elif sites is not None:
        missing,unexpected,repeated,reordered = _vm_identities(observed,sites)
        findings += ['vm-inventory-missing-site '+site+' is in the C inventory but not audited' for site in missing]
        findings += ['vm-inventory-extra-site '+site+' is audited but not in the C inventory' for site in unexpected]
        findings += ['vm-inventory-extra-site %s is audited %d times' % (site,observed.count(site)) for site in repeated]
        if reordered:
            findings.append('vm-inventory-moved-site the audited site order differs from the C inventory')
    findings += ['vm-source-violation FAIL %s %s' % (site,detail) for status,site,detail in report['sites']
                 if status=='FAIL']
    findings += [code+' '+line for code,line in report['classified']]
    findings += ['vm-source-violation unexpected auditor line %r' % line for line in report['unknown']]
    if report['required']!=[VM_SITE_COUNT]:
        findings.append(('vm-old-source' if report['required']==[120] else 'vm-source-violation')+
                        ' cases required lines %r, not one %d' % (report['required'],VM_SITE_COUNT))
    declared = [line for stream in (source['stdout'],source['stderr']) for line in stream.split('\n')
                if VM_COUNT_DECLARATION.match(line.rstrip('\r').lstrip('*_`> '))]
    if len(declared)!=1:
        findings.append('vm-source-violation %d count declarations on stdout and stderr, not the one canonical '
                        'cases required line' % len(declared))
    passed = sum(status=='ok' for status,_,_ in report['sites'])
    if report['passed']!=[VM_SITE_COUNT] or passed!=VM_SITE_COUNT:
        findings.append('vm-source-violation cases passed lines %r with %d ok site lines, not %d' %
                        (report['passed'],passed,VM_SITE_COUNT))
    if report['equal']!=[VM_INVENTORY_EQUAL]:
        findings.append('vm-old-inventory the auditor does not report its sites, blocks, classes, root writes, source '
                        'closure, generator and derived headers equal to the C inventory')
    if report['r4']!=[VM_R4_PATHS] or report['r4_rows']!=VM_R4_PATHS:
        findings.append('vm-source-violation R4 paths lines %r with %d path rows, not %d' %
                        (report['r4'],report['r4_rows'],VM_R4_PATHS))
    lifted,want = report['lifted'],vm_om1_lifted_lines()
    if len(lifted)!=len(want):
        findings.append('vm-om1-lift-count raw.vm_source prints %d OM1-LIFTED lines, not the %d forms om1-gate.json '
                        'lifts' % (len(lifted),len(want)))
    findings += ['vm-om1-lift-form unexpected OM1-LIFTED line %r' % line for line in lifted if line not in want]
    findings += ['vm-om1-lift-form raw.vm_source does not lift line %d %s %s %s of row %s' %
                 (tuple(form)+(VM_OM1_GATE['row'],)) for form,line in zip(VM_OM1_GATE['lifted_forms'],want)
                 if line not in lifted]
    opened = [line for _,line in report['classified'] if line.startswith('OPEN-METHOD ')]
    if opened:
        findings.append('vm-om1-lift-form raw.vm_source still prints %d OPEN-METHOD line(s)' % len(opened))
    if source.get('exit')!=0:
        findings.append('vm-source-violation the sealed auditor exits %r, not 0' % (source.get('exit'),))
    return findings


def _vm_controls_findings(controls):
    """raw.vm_source_controls: the sealed text-only control battery over the sealed registry on C's source closure.

    run_controls.py prints `ok <id>` only for a control that has its independently specified outcome in
    controls.json (for a real-text control, also the one canonical count declaration of the kit's rule),
    `FAIL <id> <problems>` otherwise, then `controls required/passed`. Each of the registry's VM_SOURCE_CONTROL_COUNT
    controls needs exactly one `ok` row, in registry order, and the battery reads C's 15-file source closure. It
    takes no OM-1 gate record (plan v58): gate_inputs, its pre-command inputs under an om1-gate/ directory, is empty."""
    code = 'vm-source-controls'
    if type(controls) is not dict or type(controls.get('stdout')) is not str:
        return [code+' malformed raw.vm_source_controls evidence']
    findings = []
    tools = controls.get('tools') if type(controls.get('tools')) is dict else {}
    for name in VM_CONTROLS_TOOLS:
        if tools.get(name)!=VM_TOOL_SHA256[name]:
            findings.append(code+' the battery read '+name+' '+str(tools.get(name))+', not the sealed one')
    findings += _vm_source_pin_findings(controls.get('sources'),'raw.vm_source_controls',code)
    registry = controls.get('registry')
    if type(registry) is not list or not registry or any(type(cid) is not str or not cid for cid in registry):
        findings.append(code+' the sealed control registry lists no control IDs')
        registry = None
    elif len(registry)!=VM_SOURCE_CONTROL_COUNT or len(set(registry))!=len(registry):
        findings.append(code+' the control registry lists %d controls (%d distinct), not %d' %
                        (len(registry),len(set(registry)),VM_SOURCE_CONTROL_COUNT))
    rows,required,passed,unknown = [],[],[],[]
    for line in controls['stdout'].splitlines():
        row = re.fullmatch(r'(ok|FAIL) (\S+)(?: (.*))?',line)
        count = re.fullmatch(r'controls (required|passed): (\d+)',line)
        if row:
            rows.append((row[1],row[2],row[3] or ''))
        elif count:
            (required if count[1]=='required' else passed).append(int(count[2]))
        elif line.strip():
            unknown.append(line)
    observed = [cid for _,cid,_ in rows]
    if not rows:
        findings.append('vm-summary-only raw.vm_source_controls reports counts without per-control rows'
                        if required or passed else code+' the battery printed no control row')
    elif registry is not None:
        missing,unexpected,repeated,reordered = _vm_identities(observed,registry)
        findings += [code+' registry control '+cid+' has no result' for cid in missing]
        findings += [code+' unexpected control result '+cid for cid in unexpected]
        findings += [code+' control %s has %d results' % (cid,observed.count(cid)) for cid in repeated]
        if reordered:
            findings.append(code+' the control results are not in registry order')
    findings += [code+' '+cid+' did not have its specified outcome: '+detail for status,cid,detail in rows
                 if status!='ok']
    findings += [code+' unexpected battery line %r' % line for line in unknown]
    ok = sum(status=='ok' for status,_,_ in rows)
    if required!=[VM_SOURCE_CONTROL_COUNT] or passed!=[VM_SOURCE_CONTROL_COUNT] or ok!=VM_SOURCE_CONTROL_COUNT:
        findings.append(code+' controls required %r passed %r with %d ok rows, not %d' %
                        (required,passed,ok,VM_SOURCE_CONTROL_COUNT))
    if controls.get('exit')!=0:
        findings.append(code+' the battery exits %r, not 0' % (controls.get('exit'),))
    gate = controls.get('gate_inputs')
    if type(gate) is not list or gate:
        findings.append('vm-om1-gate-controls raw.vm_source_controls reads gate record files %r: the controls are '
                        'text-only' % (gate,))
    return findings


def parse_vm_judge(text):
    """The sealed C judge's stdout (r1judge_c.py judge_results), bounded to its own grammar: `cases required: N`,
    one `ok <id>` or `FAIL <id> <detail>` line per manifest case, `cases passed: N`, `cases skipped: N`, then one
    `control ok <id>` or `control FAIL <id> <detail>` line per arithmetic control. Returns {required, passed,
    skipped: the integers of those lines, cases/controls: [(ok|FAIL, id, detail)], unknown: other nonblank lines}."""
    report = dict(required=[],passed=[],skipped=[],cases=[],controls=[],unknown=[])
    for line in text.splitlines():
        count = re.fullmatch(r'cases (required|passed|skipped): (\d+)',line)
        control = re.fullmatch(r'control (ok|FAIL) (\S+)(?: (.*))?',line)
        case = re.fullmatch(r'(ok|FAIL) (\S+)(?: (.*))?',line)
        if count:
            report[count[1]].append(int(count[2]))
        elif control:
            report['controls'].append((control[1],control[2],control[3] or ''))
        elif case:
            report['cases'].append((case[1],case[2],case[3] or ''))
        elif line.strip():
            report['unknown'].append(line)
    return report


def _vm_judge_findings(judge):
    """raw.vm_judge: the sealed C judge over raw.vm_runtime's own log tree. Exactly the 40 case_ids.txt cases in
    order, each `ok`, none skipped, and the 12 ordered `control ok` arithmetic controls, at native exit 0; R1
    counts never mix in. An empty, silent, partial or count-only report is no case evidence."""
    if type(judge) is not dict or type(judge.get('stdout')) is not str:
        return ['vm-cases-exit-only malformed raw.vm_judge evidence']
    exit = judge.get('exit')
    if not judge['stdout'].strip():
        return ['vm-cases-exit-only raw.vm_judge exits %r without a case report' % (exit,)]
    report = parse_vm_judge(judge['stdout'])
    if not report['cases'] and not report['controls']:
        if report['required'] or report['passed'] or report['skipped']:
            return ['vm-summary-only raw.vm_judge reports counts without its %d case and %d control lines' %
                    (len(VM_CASE_IDS),len(VM_ARITH_CONTROLS))]
        return ['vm-cases-silent raw.vm_judge printed no case, control or count line']
    findings = []
    size = len(VM_CASE_IDS)
    ids = [cid for _,cid,_ in report['cases']]
    missing,unexpected,repeated,reordered = _vm_identities(ids,VM_CASE_IDS)
    if report['required']!=[size]:
        required = report['required'][0] if len(report['required'])==1 else None
        findings.append(('vm-cases-partial' if required is None else 'vm-cases-39' if required<size else 'vm-cases-41')+
                        ' cases required lines %r, not one %d' % (report['required'],size))
    if not report['passed'] or not report['skipped'] or not report['controls']:
        findings.append('vm-cases-partial raw.vm_judge report ends after %d case and %d control lines without its '
                        'summary' % (len(ids),len(report['controls'])))
    else:
        findings += ['vm-cases-omitted '+cid+' has no case line' for cid in missing]
    findings += ['vm-cases-unexpected '+cid+' is not a case_ids.txt identity' for cid in unexpected]
    findings += ['vm-cases-duplicate %s has %d case lines' % (cid,ids.count(cid)) for cid in repeated]
    if reordered:
        findings.append('vm-cases-unexpected the case lines are not in case_ids.txt order')
    findings += ['vm-cases-failed %s %s' % (cid,detail) for status,cid,detail in report['cases'] if status=='FAIL']
    if report['skipped'] and report['skipped']!=[0]:
        findings.append('vm-cases-skip cases skipped lines %r, not one 0' % (report['skipped'],))
    ok = sum(status=='ok' for status,_,_ in report['cases'])
    if report['passed'] and (report['passed']!=[ok] or ok!=size):
        findings.append('vm-cases-failed cases passed lines %r with %d ok case lines, not %d' %
                        (report['passed'],ok,size))
    controls = [cid for _,cid,_ in report['controls']]
    passing = sum(status=='ok' for status,_,_ in report['controls'])
    if controls!=list(VM_ARITH_CONTROLS) or passing!=len(VM_ARITH_CONTROLS):
        findings.append('vm-cases-controls %d arithmetic control lines, %d ok, not the %d ordered control ok lines' %
                        (len(controls),passing,len(VM_ARITH_CONTROLS)))
    findings += ['vm-cases-unexpected judge line %r' % line for line in report['unknown']]
    if exit!=0 and not findings:
        findings.append('vm-cases-failed raw.vm_judge exits %r, not 0' % (exit,))
    return findings


def _vm_review_findings(review, expected):
    """raw.vm_audit_review: the independently authored pre-runtime approval, read from its native comment fields.

    created_at present and timezone-aware; edited_at, deleted_at and deleted_by present and null (a native comment
    has no updated_at); an author outside the producer sessions; a comment ID and raw body to derive the pin from.
    An edit at any time, even after the run, fails: the pin then no longer proves the approving body existed."""
    if type(review) is not dict or type(review.get('comment')) is not dict:
        return ['vm-audit-review-edit-fields-missing malformed raw.vm_audit_review evidence']
    comment = review['comment']
    findings = []
    missing = [field for field in ('created_at','edited_at','deleted_at','deleted_by') if field not in comment]
    if missing:
        findings.append('vm-audit-review-edit-fields-missing the native review comment lacks '+', '.join(missing))
    if 'created_at' in comment and _vm_time(comment['created_at']) is None:
        findings.append('vm-audit-review-edit-fields-missing malformed or naive created_at %r' % (comment['created_at'],))
    if comment.get('edited_at') is not None:
        findings.append('vm-audit-review-edited native edited_at %r: the reviewed body is not the pinned one' %
                        (comment['edited_at'],))
    if comment.get('deleted_at') is not None or comment.get('deleted_by') is not None:
        findings.append('vm-audit-review-deleted native deleted_at %r deleted_by %r' %
                        (comment.get('deleted_at'),comment.get('deleted_by')))
    identifier = comment.get('id')
    if (type(identifier) is not str or review.get('body_sha256') is None or
            not VM_REVIEW_PIN_GRAMMAR.fullmatch((identifier+' '+str(review['body_sha256'])+'\n').encode())):
        findings.append('vm-audit-review-body no comment ID and raw body SHA-256 to pin')
    producers = expected.get('producer_sessions') if type(expected) is dict else None
    if type(producers) is not list or not producers or any(type(session) is not str or not session for session in producers):
        findings.append('vm-audit-review-producer missing independent producer_sessions')
        producers = []
    author = comment.get('author')
    if (type(author) is not dict or author.get('kind')!='session' or type(author.get('id')) is not str or
            not author['id'] or author['id'] in producers):
        findings.append('vm-audit-review-producer the review author %r is not outside the producer sessions' % (author,))
    return findings


def _vm_applicability_findings(vm, expected):
    """raw.vm_applicability against raw.standing_k1's bundle header and the sealed expectations.

    The independent record names the standing k1 result ID and check_sha256, each k1 VM capture ID with its output
    SHA-256, the sealed inventory/auditor/runner/judge hashes, the six-path contribution map and H/C, with a
    positive verdict; its native author is outside the producer sessions. Each VM-selecting capture of the standing
    k1 bundle header holds exactly one vm-audit-review.pin input whose files hash is that of the review's pin. k2
    binds the k1 proof only through raw.standing_k1 and this record; it re-carries no runtime capture."""
    applicability,standing = vm.get('applicability'),vm.get('standing_k1')
    code = 'vm-applicability-stale-k1'
    if type(applicability) is not dict or type(applicability.get('record')) is not dict:
        return [code+' malformed raw.vm_applicability evidence']
    if type(standing) is not dict or type(standing.get('captures')) is not dict:
        return [code+' no standing k1 bundle header with the VM roots']
    record = applicability['record']
    findings = []
    unknown,absent = set(record)-VM_APPLICABILITY_FIELDS,VM_APPLICABILITY_FIELDS-set(record)
    if unknown or absent:
        findings.append(code+' closed record fields: unknown %s, missing %s' % (sorted(unknown,key=str),sorted(absent)))
    if record.get('schema_version')!=1 or record.get('verdict')!='pass':
        findings.append(code+' the record is not a positive schema-1 applicability judgment')
    if applicability.get('deleted_at') is not None:
        findings.append(code+' the applicability comment is deleted')
    producers = expected.get('producer_sessions') if type(expected) is dict else None
    producers = producers if type(producers) is list else []
    author = applicability.get('author')
    if (type(author) is not dict or author.get('kind')!='session' or type(author.get('id')) is not str or
            not author['id'] or author['id'] in producers):
        findings.append('vm-applicability-producer the record author %r is not outside the producer sessions' % (author,))
    if record.get('k1_result_id')!=standing.get('result_id') or record.get('k1_check_sha256')!=standing.get('check_sha256'):
        findings.append(code+' names k1 result %r/%r, not the standing %r/%r' %
                        (record.get('k1_result_id'),record.get('k1_check_sha256'),standing.get('result_id'),
                         standing.get('check_sha256')))
    captures = standing['captures']
    for key in VM_K1_ROOTS:
        if type(captures.get(key)) is not dict or not _identity_type_ok('source_sha256',captures[key].get('output_sha256')):
            findings.append(code+' the standing k1 bundle header has no authenticated raw.'+key)
    if not _same(record.get('captures'),captures):
        findings.append(code+' names other VM capture IDs or output hashes than the standing k1 bundle header')
    for field,name in (('inventory_sha256','c-inventory.json'),('auditor_sha256','audit_gc_roots_c.py'),
                       ('runner_sha256','r1job_c.sh'),('judge_sha256','r1judge_c.py')):
        if record.get(field)!=VM_TOOL_SHA256[name]:
            findings.append(code+' '+field+' is not the sealed '+name)
    if record.get('contribution_map')!=list(VM_MEMBER_PATHS):
        findings.append(code+' contribution_map is not the six VM member paths')
    for field in ('H','C'):
        if record.get(field)!=(expected.get(field) if type(expected) is dict else None):
            findings.append(code+' names another '+field)
    dependency = vm.get('dependency') if type(vm.get('dependency')) is dict else {}
    pin = dependency.get('pin')
    pins = standing.get('pins')
    if type(pins) is not dict or not pins:
        findings.append('vm-audit-review-body the standing k1 bundle header has no VM-selecting capture')
        pins = {}
    for identifier,entries in pins.items():
        if type(entries) is not list or len(entries)!=1 or type(entries[0]) is not dict:
            findings.append('vm-audit-review-body standing k1 capture %s has %d %s inputs, not one' %
                            (identifier,len(entries) if type(entries) is list else 0,VM_REVIEW_PIN))
        elif (type(pin) is not str or entries[0].get('sha256')!=sha256(pin.encode()) or
              entries[0].get('bytes')!=len(pin.encode())):
            findings.append('vm-audit-review-body standing k1 capture %s pins another comment or body than '
                            'raw.vm_audit_review' % identifier)
    return findings


def _vm_gate_findings(gate, source):
    """The gate-only capture (plan v58 "OM-1 gate record and the gate-only capture"): one builds-bet Job that built
    exact C and ran om1-gate.json's check_pins.py in the gate mode (J1) before raw.vm_source, and ran no test. Its
    record is judged by vm_gate_problems in the gate mode. Returns (findings, setups, (head, checkout_tree)). Setup
    failures: its native exit, and its record's check_pins.py exit, stderr and empty inputs (vm-om1-gate-exit) and
    pin-count and check-count lines (vm-om1-gate-counts). Findings: a table that is not certified
    (vm-om1-gate-uncertified); a missing record file (vm-om1-gate-missing); its argv, bundle and build identity, which
    authenticate_vm_integration already bound (vm-om1-gate-bundle, vm-om1-gate-binding), and its gate run record
    (vm-om1-gate-binding: the run is not bound to C's clean checkout and its recorded environment); an image-digest.txt
    that is not one digest line or not the gate run record's (vm-om1-gate-image); a finished not earlier than
    raw.vm_source's started (vm-om1-gate-late); a selection that is not the sealed Job body's gate mode or that wrote a
    VM test output (vm-om1-gate-selects-test; a test output also makes it a VM-selecting run before the audit,
    vm-runtime-before-audit). head and checkout_tree are the commit its build identity names and its checkout's
    tree; authenticate_vm_integration bound them to C and C_tree, and each VM-selecting run's own gate must name them."""
    if type(gate) is not dict or type(gate.get('record')) is not dict:
        return ['vm-om1-gate-missing malformed gate capture evidence'],[],(None,None)
    problems,head,tree = vm_gate_problems(gate['record'],'gate',topology=gate.get('topology',()),
                                         archive=gate.get('source_archive'))
    findings = ['vm-om1-gate-uncertified '+problem for problem in problems['uncertified']]
    findings += ['vm-om1-gate-missing the gate capture has no om1-gate/'+name for name in problems['missing']]
    setups = [] if gate.get('exit')==0 else ['vm-om1-gate-exit the gate capture exits %r, not 0' % (gate.get('exit'),)]
    setups += ['vm-om1-gate-exit the gate capture '+problem for problem in problems['exit']]
    setups += ['vm-om1-gate-counts the gate capture '+problem for problem in problems['counts']]
    findings += ['vm-om1-gate-bundle the gate capture '+problem for problem in problems['bundle']]
    findings += ['vm-om1-gate-binding the gate capture '+problem for problem in problems['build']+problems['runs']]
    findings += ['vm-om1-gate-image the gate capture '+problem for problem in problems['image']]
    started = source.get('started') if type(source) is dict else None
    finished,start = _vm_time(gate.get('finished')),_vm_time(started)
    if finished is None or start is None or not finished<start:
        findings.append('vm-om1-gate-late the gate capture finished %s, not before raw.vm_source started %s' %
                        (gate.get('finished'),started))
    tests = gate.get('tests')
    if type(tests) is not list or tests or gate.get('mode')!=['gate']:
        findings.append('vm-om1-gate-selects-test the gate capture runs Job modes %r with VM test outputs %r, not a '
                        'gate-only selection' % (gate.get('mode'),tests))
        if type(tests) is not list or tests:
            findings.append('vm-runtime-before-audit the gate capture %s runs VM tests before raw.vm_source' %
                            (gate.get('capture'),))
    return findings,setups,(head,tree)


VM_K1_EVIDENCE = frozenset(('source','controls','runtime','config','judge','dependency','gate'))
VM_K2_EVIDENCE = frozenset(('review','applicability','standing_k1','dependency'))


def validate_vm_integration(facts, expected, setup_errors=None):
    """The one internal semantic owner of the C-only BET-2571 VM proof (plan v53, root record types v4, plan v58).

    facts.vm_integration is derived by authenticate_vm_integration from the raw.vm_* roots and is never a recipe
    field. k1's object is {source, controls, runtime, config, judge, dependency, gate}: the sealed source audit of C's
    whole source closure, its two OM1-LIFTED lines bound to a valid gate-only capture (_vm_gate_findings;
    vm-om1-lift-unbound otherwise) and its control battery, the C runtime's pre-command dependency
    (vm_dependency_findings, vm-runtime-before-audit), its own OM-1 gate record in the runtime mode, naming the gate
    capture's head and checkout tree (vm_runtime_gate_findings), and its
    three built headers against the derived VM_DERIVED_HEADER_SHA256, the measured ocamlopt -config of its profile
    (vm_config_findings) and the sealed judge's 40 cases and 12 controls, whose INV-rocq-interp-sites case makes the
    same header comparison. k2's object is {review, applicability, standing_k1, dependency}: the pre-runtime audit
    review comment, the independent applicability record and the standing k1 bundle header's VM captures and pins. A
    missing object, unknown fields or mere root presence never pass. vm-config-*, vm-om1-gate-exit,
    vm-om1-gate-counts and vm-runtime-gate-* findings are setup failures: they also go to setup_errors, which the k1
    native-root gate raises as a READ ERROR.

    Derived k1 members: source and controls {capture, profile, exit, output_sha256, finished, stdout, tools {sealed
    file name: recorded input SHA-256 or None}, sources {each retained C closure path (under kernel/byterun/, and the
    generator): SHA-256}} plus source.started, source.stderr (text), source.inventory {sites, site_count, per_block,
    per_class, files {path: SHA-256}, generator {path, sha256, opcode_count, last_opcode}, generated_headers {name:
    SHA-256}, root_writes {count, rows [{line, block, slot, class}]}} or None, controls.registry [control IDs] or None
    and controls.gate_inputs [its pre-command input paths in an om1-gate/ directory or below it]; runtime {capture,
    profile, started, inputs, pins {vm-audit-review.pin path: bytes}, outputs {log name: SHA-256}, gate {path under
    om1-gate/: its retained text} for every om1-gate/ file it retains, gate_topology [derived directory problems],
    source_archive [vm_source_archive's authenticated native clone tar SHA-256 or None]};
    config {capture, profile, stdout}; judge {capture,
    profile, exit, stdout}; dependency {source_sha256, controls_sha256, source_finished, controls_finished, pin None,
    review_created_at None}; gate {capture, profile, exit, finished, record {path under om1-gate/: text} for each of
    vm_gate_files('gate'), topology [derived directory problems], source_archive [the authenticated native clone tar
    SHA-256 or None], mode [the values of its stdout's `job mode:` lines], tests [the VM_TEST_OUTPUTS it retains]}.
    Derived k2 members: review {capture, comment {the present native
    fields of id, author, created_at, edited_at, deleted_at, deleted_by}, body_sha256}; applicability {capture, author,
    deleted_at, record}; standing_k1 {result_id, check_sha256, captures {raw.vm_* key: {id, output_sha256} or None},
    pins {VM-selecting capture ID: [{original, bytes, sha256}]}}; dependency {source_sha256, controls_sha256, None,
    None, pin '<comment id> <raw-body sha256>' and LF or None, review_created_at}.
    """
    findings = []
    _,setup = _setup_channel(setup_errors,findings)
    vm = facts.get('vm_integration') if type(facts) is dict else None
    if type(vm) is not dict:
        return ['vm-root-missing no authenticated C-only VM evidence (facts.vm_integration)']
    if set(vm)==VM_K1_EVIDENCE:
        findings += _vm_source_findings(vm['source'])
        gate_findings,gate_setups,(head,tree) = _vm_gate_findings(vm['gate'],vm['source'])
        findings += gate_findings
        for problem in gate_setups:
            setup(problem)
        source = vm['source'] if type(vm['source']) is dict else {}
        lifted = parse_vm_audit(source['stdout'])['lifted'] if type(source.get('stdout')) is str else []
        if lifted and (gate_findings or gate_setups):
            findings.append('vm-om1-lift-unbound raw.vm_source prints %d OM1-LIFTED line(s) without a valid gate '
                            'capture' % len(lifted))
        findings += _vm_controls_findings(vm['controls'])
        config = vm['config'] if type(vm['config']) is dict else {}
        for problem in vm_config_findings(config.get('stdout')):
            setup(problem)
        findings += _vm_judge_findings(vm['judge'])
        runtime = vm['runtime'] if type(vm['runtime']) is dict else {}
        outputs = runtime.get('outputs') if type(runtime.get('outputs')) is dict else {}
        for name,digest in VM_DERIVED_HEADER_SHA256.items():
            if outputs.get('built-'+name)!=digest:
                findings.append('vm-source-stale-header raw.vm_runtime built %s %s, not the %s that the pinned %s '
                                'derives' % (name,outputs.get('built-'+name) or 'is absent',digest,VM_GENERATOR))
        findings += vm_dependency_findings('vm-runtime-before-audit',runtime.get('inputs'),runtime.get('started'),
                                           runtime.get('pins'),vm['dependency'])
        for problem in vm_runtime_gate_findings(runtime.get('gate'),'runtime',head,tree,'raw.vm_runtime',
                                                runtime.get('gate_topology',()),runtime.get('source_archive')):
            setup(problem)
    elif set(vm)==VM_K2_EVIDENCE:
        findings += _vm_review_findings(vm['review'],expected)
        findings += _vm_applicability_findings(vm,expected)
    else:
        findings.append('vm-root-undeclared-purpose unknown VM evidence fields %s' % sorted(vm,key=str))
    return findings


def validate_switch_exclusion(facts, expected):
    row = facts.get('switch_exclusion',{})
    findings = []
    for path in ('kernel/indmerge.ml','kernel/indmerge.mli'):
        if path not in row.get('files',{}) or row['files'][path] is not None:
            findings.append(('indmerge-interface-present ' if path.endswith('.mli') else 'indmerge-present ')+path)
    if row.get('restored_calls'):
        findings.append('indmerge-call-restored')
    return findings


# The port's one additive checker/analyze.mli seek seam (dispatch://BET-2522/comment/b5b5c4e7-3171-4b61-9296-8924b0c5aa8c,
# item 1). Outside test-suite/, only its definition file and its documented declaration may name it.
SEEK_SEAM_NAME = 'regular_file_end_with'
SEEK_SEAM_ALLOWED = ('checker/analyze.ml','checker/analyze.mli')
_SEEK_SEAM_IDENTIFIER = re.compile(rb"(?<![A-Za-z0-9_'])"+SEEK_SEAM_NAME.encode()+rb"(?![A-Za-z0-9_'])")


def seek_seam_names(data):
    """The row's listing rule: bytes name the seam as a whole OCaml identifier, qualified or not.

    A longer identifier that only starts with the name, such as regular_file_end_with_x or
    regular_file_end_with', is not a naming.
    """
    return _SEEK_SEAM_IDENTIFIER.search(data) is not None


class _SeekSeamScan:
    """Stream seek_seam_names with bounded memory and both OCaml identifier boundaries intact.

    Keep the name's length plus its preceding byte across chunks. An underscore is an identifier
    character in _SEEK_SEAM_IDENTIFIER: prefix it when the tail has lost its left context, and append
    it while the following byte is unknown. This prevents a truncated identifier from matching.
    done() removes the trailing sentinel at EOF, where an identifier may end.
    """
    def __init__(self):
        self.tail = self.prefix = b''
        self.found = False

    def feed(self, chunk):
        if self.found:
            return
        window = self.tail+chunk
        self.found = seek_seam_names(self.prefix+window+b'_')
        keep = len(SEEK_SEAM_NAME)+1
        if len(window)>keep:
            self.prefix = b'_'
        self.tail = window[-keep:]

    def done(self):
        return self.found or seek_seam_names(self.prefix+self.tail)


def validate_seek_seam_exclusion(facts, expected):
    """k2 source check: no production file outside test-suite/ names regular_file_end_with.

    facts['seek_seam'] is {'paths': [...]}: every relative path of H's tree whose bytes satisfy
    seek_seam_names. Like switch_exclusion it is a typed evidence row; it carries no head of its own.
    The full-suite source reader independently scans the authenticated C bytes and reuses this rule on
    the derived paths, then cross-checks the row's outside-test-suite paths against those bytes.
    A test-suite/ path is allowed. checker/analyze.mli must name it (the documented declaration).
    """
    if 'seek_seam' not in facts:
        return ['seek-seam-row-missing']
    row = facts['seek_seam']
    paths = row.get('paths') if type(row) is dict and set(row)=={'paths'} else None
    if (type(paths) is not list or
            any(type(path) is not str or not path or path.startswith('/') or '\0' in path or
                any(part in ('','.','..') for part in path.split('/')) for path in paths)):
        return ['seek-seam-row-malformed']
    findings = ['seek-seam-row-duplicate'] if len(set(paths))!=len(paths) else []
    for path in sorted(set(paths)):
        if not path.startswith('test-suite/') and path not in SEEK_SEAM_ALLOWED:
            findings.append('seek-seam-production-caller '+path)
    if 'checker/analyze.mli' not in paths:
        findings.append('seek-seam-declaration-missing')
    return findings


def validate_parent_carriage(facts, expected):
    data = facts.get('carriage',{})
    findings = validate_switch_exclusion(facts,expected)
    baseline = data.get('baseline',{})
    frozen = _source_json('baseline-carriage/baseline-carriage-roster.json')
    if baseline.get('target')!=B:
        findings.append('rehearsal-target-substituted')
    if data.get('tool')!=frozen['tool']:
        findings.append('parent-report-misbound tool')
    findings += validate_baseline_carriage(baseline.get('roster',{}),baseline.get('reports',{}),baseline.get('audit',{}))
    for parent in set(expected['B_parents'])-set(baseline.get('reports',{})):
        findings.append('parent-report-missing-baseline '+parent)
    candidate = data.get('candidate',{})
    rows = candidate.get('reports',[])
    ids = [r.get('member') for r in rows]
    for f in _inventory('candidate reports',ids,expected['B_parents']):
        code = 'parent-report-missing-candidate' if 'missing' in f else 'parent-report-duplicate' if 'duplicate' in f else 'parent-report-extra parent-substituted'
        findings.append(code+' '+f)
    audits = candidate.get('verify_audits',[])
    findings += validate_inventory('verify-candidate',[r.get('id') for r in audits])
    if candidate.get('target')!=expected['C'] or any(r.get('target')!=expected['C'] for r in audits):
        findings.append('parent-report-misbound candidate')
    base_rows = {r['parent']:r for r in frozen['parents']}
    members = {r['commit']:r for r in baseline.get('audit',{}).get('audit',{}).get('members',[])}
    for row in rows:
        parent = row.get('member')
        if parent not in base_rows:
            continue
        original = base_rows[parent]
        member = members.get(parent,{})
        if row.get('target')!=expected['C'] or row.get('target_tree')!=expected['C_tree'] or row.get('ordered_parents')!=expected['C_parents'] or row.get('fork_point')!=member.get('fork_point'):
            findings.append('parent-report-misbound '+str(parent))
        cls,problems = native_carriage_verdict(row.get('text'),row.get('exit'),parent,expected['C'],expected.get('release_branch'))
        findings += ['unknown-carriage-shape '+str(parent)+' '+problem for problem in problems]
        if original['class']=='positive' and cls!='positive':
            findings.append('positive-without-baseline-positive-candidate '+str(parent))
        witnesses = {k:member.get(k) for k in ('lost','held_by_words')}
        if row.get('witnesses')!=witnesses:
            findings.append('hidden-new-lost-hunk-same-exit3 '+str(parent))
        disposition = row.get('disposition')
        if not isinstance(disposition,dict) or not disposition:
            findings.append('inherited-disposition-missing adapted-disposition-missing '+str(parent))
            continue
        for field,value in (('parent',parent),('baseline',B),('head',expected['H']),('candidate',expected['C']),
                            ('tree',expected['C_tree']),('parents',expected['C_parents']),('verdict','pass')):
            if disposition.get(field)!=value:
                findings.append(('disposition-review-other-head' if field=='head' else
                                 'inherited-disposition-wrong-baseline' if field=='baseline' else
                                 'accepted-resolution-changed-unreviewed')+' '+str(parent)+' '+field)
        if disposition.get('witnesses')!=member:
            findings.append('disposition-review-other-diagnostic adapted-disposition-wrong-hunks '+str(parent))
    # H's own report at C: the inherited-disposition rule never applies to a new port.
    new = data.get('new_ports',[])
    findings += _inventory('new ports',[r.get('member') for r in new],[expected['H']])
    for row in new:
        cls,problems = native_carriage_verdict(row.get('text'),row.get('exit'),expected['H'],expected['C'],
                                               expected.get('release_branch'))
        if cls!='positive':
            findings.append('port-not-carried '+str(row.get('member'))+' '+cls+''.join(' '+p for p in problems))
    # Optional diagnostic --carries F/G probes stay separate: never paired reports, never H's positive.
    probes = data.get('original_probes',[])
    probe_members = ([row.get('member') if type(row) is dict else None for row in probes]
                     if type(probes) is list else [None])
    if len(probe_members)!=len(set(probe_members)) or any(member not in (F,G) for member in probe_members):
        findings.append('original-probe-binding '+repr(probe_members))
    else:
        if set(probe_members)&(set(ids)|{row.get('member') for row in new}):
            findings.append('original-probe-not-separate')
        for row in probes:
            cls,problems = native_carriage_verdict(row.get('text'),row.get('exit'),row['member'],expected['C'],
                                                   expected.get('release_branch'))
            findings += ['original-probe-unreadable '+row['member']+' '+problem for problem in problems]
    # The required BET-2571 member is carriage.required_vm only: never a new port or an optional-port field.
    findings += ['vm-as-new-port carriage.'+str(key)
                 for key in sorted(set(data)-{'tool','baseline','candidate','original_probes','required_vm'},key=str)
                 if _names_vm_member(data[key])]
    findings += validate_required_vm_member(facts,expected)
    guard = facts.get('no_restored_defect',{})
    if guard.get('forge_candidate')!=guard.get('forge_baseline'):
        findings.append('d2-comment-restored')
    for path,value in guard.get('indmerge_files',{}).items():
        if value is not None:
            findings.append('indmerge-present indmerge-interface-present '+path)
    return findings


def validate_audit_and_resolution(facts, expected):
    data = facts.get('audit',{})
    _,findings,_ = audit_item_verdict(data,expected['audit'])
    if data.get('resolution_guard',{}).get('unconflicted_edits')!=[]:
        findings.append('resolution-unconflicted-edit')
    if data.get('false_parent_lines')!=[]:
        findings.append('false-parent-lines')
    if data.get('unexplained')!=[]:
        findings.append('audit unexplained')
    return findings


def validate_cross_family_review(facts, expected):
    """k2 item 8: the actual served-model cross-family review of H (both ports, plan28 items 1-6) at the exact
    C composition, with the source/test/build/binary identities, the selected whole-suite receipt and both
    complete mappings the independent applicability judgment covers."""
    row = facts.get('cross_family_review')
    if not isinstance(row,dict):
        return ['review missing']
    findings = []
    family = expected['implementer_family']
    if row.get('author_family')==family or not row.get('author_family'):
        findings.append('review-same-family')
    # The completion envelope reports the actual serving; a requested model or session label is no evidence.
    envelope = row.get('completion_envelope')
    served = envelope.get('served') if type(envelope) is dict else None
    if (type(served) is not str or not served or row.get('served_model')!=served or
            type(envelope.get('requested')) is not str or type(envelope.get('fallback')) is not bool):
        findings.append('review-model-missing actual served model')
    elif served.split('/',1)[0]==family:
        findings.append('review-same-family served '+served)
    for field,want,code in (('head',expected['H'],'review-wrong-head'),
                            ('candidate',expected['C'],'review-wrong-candidate-tree'),
                            ('tree',expected['C_tree'],'review-wrong-candidate-tree'),
                            ('parents',expected['C_parents'],'review-wrong-parents')):
        if row.get(field)!=want:
            findings.append(code)
    if row.get('ports')!=[F,G]:
        findings.append('review-wrong-ports')
    if row.get('release_resolution')!=list(range(1,7)):
        findings.append('review-release-resolution')
    for field in ('source_sha256','tests_sha256','tests_generation','binary_sha256','whole_suite_receipt'):
        if field not in expected or not _same(row.get(field),expected[field]):
            findings.append('review-wrong-composition '+field)
    judgment = facts.get('composition_applicability')
    judgment = judgment if type(judgment) is dict else {}
    for field in ('assertion_mapping','expanded_rosters'):
        if field not in row or not _same(row[field],judgment.get(field)):
            findings.append('review-wrong-mapping '+field)
    if row.get('verdict')!='pass' or type(row.get('open_blockers')) is not int or row['open_blockers']!=0:
        findings.append('review-blocking')
    findings += validate_composition_applicability(facts,expected)
    return findings


def validate_ledger_comparison(facts, expected):
    row = facts.get('comparison')
    if not isinstance(row,dict) or not row:
        return ['comparison-missing']
    findings = []
    for field,value,code in (('owner_session',expected['ledger_owner_session'],'comparison-wrong-owner'),
        ('head',expected['H'],'comparison-wrong-head'),('candidate',expected['C'],'comparison-wrong-head'),
        ('tree',expected['C_tree'],'comparison-wrong-head'),('parents',expected['C_parents'],'comparison-wrong-head'),
        ('consumer_head',expected['consumer_head'],'comparison-wrong-head'),
        ('consumer_binary_sha256',expected['consumer_binary_sha256'],'comparison-wrong-consumer-binary')):
        if row.get(field)!=value:
            findings.append(code)
    if (row.get('verdict')!='pass' or type(row.get('open_blockers')) is not int or row['open_blockers']!=0 or
            not row.get('decisions')):
        findings.append('comparison-blocking')
    decisions = row.get('decisions')
    if (type(decisions) is not list or any(type(d) is not str or not d for d in decisions) or
            len(set(decisions))!=len(decisions)):
        findings.append('comparison-decisions malformed/duplicate grading decisions')
    # The repaired consumer binary is one the consumer evidence reader actually bound at its repair stage.
    repair = expected.get('consumer',{}).get('repair')
    if repair is not None and row.get('consumer_binary_sha256') not in {
            digest for names in repair['binary_sha256_by_group'].values() for digest in names.values()}:
        findings.append('comparison-wrong-consumer-binary not a repaired consumer evidence binary')
    return findings


def reader_labels():
    """Section labels the active pinned readers read: v60 k1/k2/k4/k5 and v61 root k3 (the same R3 labels)."""
    return list(PARENT_LABELS[:20])+['R1 carried']


def parent_record_labels(text):
    labels = []
    inside = False
    fence = None
    for line in text.splitlines():
        if line=='## BET-790 records':
            inside = True
            continue
        if not inside:
            continue
        if line.startswith('```') or line.startswith('~~~'):
            marker = line[:3]
            fence = None if fence==marker else marker if fence is None else fence
            continue
        if fence:
            continue
        if line.startswith('## '):
            break
        match = re.match(r'^(R\d+(?: [^:]+)?):',line)
        if match:
            labels.append(match[1])
    return labels


def _argv_value(argv, flag):
    """The one value of flag in a recorded argv; None when it is absent, repeated or has no value."""
    if type(argv) is not list or argv.count(flag)!=1 or argv.index(flag)+1==len(argv):
        return None
    return argv[argv.index(flag)+1]


def reader_invocation_index(argv):
    """Locate the executed script in the supported direct/python3/capped-python3 reader commands.

    A recognized basename elsewhere in argv or the retained input list is not an invocation.
    """
    if type(argv) is not list or not argv or any(type(arg) is not str or not arg for arg in argv):
        raise RecordError('unsupported reader invocation')
    first = Path(argv[0]).name
    if first=='prlimit':
        if len(argv)<5 or argv[1]!='--as=2147483648' or Path(argv[2]).name not in ('python','python3'):
            raise RecordError('unsupported reader invocation: expected capped python3 SCRIPT COMMAND')
        index = 3
    else:
        index = 1 if first in ('python','python3') else 0
    if index+1>=len(argv) or Path(argv[index]).name not in READER_FILES:
        raise RecordError('unsupported reader invocation: expected a staged reader SCRIPT COMMAND')
    return index


def parent_reader_identity_findings(name, facts):
    """The one active-pin rule of a parent reader run: its staged file, digest, command and owner inputs.

    v60 keeps k1, k2, k4 and k5. Separately staged v61 serves root k3 only, with the pinned
    r3-provenance-owner-sessions input, distinct from the ledger --owner-sessions file that k2 and k3 read.
    A historical v60 k3 output keeps its form but has no current R3 authority.
    """
    if name not in PARENT_READERS:
        return ['unknown parent reader '+str(name)]
    filename,digest = PARENT_READERS[name]
    findings = []
    if facts.get('reader_sha256')!=digest:
        code = ('parent-reader-k3-v60' if name=='k3' and facts.get('reader_sha256')==V60_SHA256 else
                'parent-reader-v61-outside-k3' if name!='k3' and facts.get('reader_sha256')==V61_SHA256 else
                'parent-reader')
        findings.append('%s reader digest %s requires %s' % (code,name,'v61' if name=='k3' else 'v60'))
    argv = facts.get('argv')
    try:
        index = reader_invocation_index(argv)
    except RecordError as exc:
        findings.append(exc.reason)
        argv = []
    else:
        if Path(argv[index]).name!=filename:
            findings.append('reader file %s requires %s' % (name,filename))
        if argv[index+1]!=name:
            findings.append('reader command %s' % name)
    if name in ('k2','k3') and _argv_value(argv,'--owner-sessions') is None:
        findings.append('ledger owner-sessions missing or repeated %s' % name)
    if name=='k3':
        owners = _argv_value(argv,'--provenance-owner-sessions')
        if owners is None:
            findings.append('parent-reader-provenance-owners-missing provenance-owner-sessions missing or repeated k3')
        elif owners==_argv_value(argv,'--owner-sessions'):
            findings.append('provenance-owner-sessions conflated with owner-sessions k3')
        if facts.get('provenance_owners_sha256')!=R3_OWNERS_SHA256:
            code = ('parent-reader-provenance-owners-missing' if facts.get('provenance_owners_sha256') is None else
                    'parent-reader-provenance-owners-wrong')
            findings.append(code+' provenance-owner-sessions digest k3 is not the pinned input')
    return findings


def parent_reader_verdict(name, facts, expected_head, carry=None):
    findings = []
    if not isinstance(facts,dict) or not facts:
        return 'fail',['missing reader '+name]
    if facts.get('head')!=expected_head:
        findings.append('reader head '+str(facts.get('head')))
    findings += parent_reader_identity_findings(name,facts)
    stdout = facts.get('stdout')
    if not isinstance(stdout,str) or not stdout.strip():
        return 'fail',findings+['empty reader output']
    last = stdout.splitlines()[-1]
    if facts.get('exit')==0 and last=='PASS':
        return ('fail' if findings else 'pass'),findings
    if name=='k1' and facts.get('exit')==3 and last.startswith('CARRIED '):
        if (isinstance(carry,dict) and carry.get('to')==expected_head and carry.get('from')!=expected_head
            and carry.get('verdict')=='carried' and carry.get('reader_sha256')==V60_SHA256
            and carry.get('paths') and carry.get('change_kinds')==['comments-only']
            and (carry['from']+' -> '+expected_head) in stdout):
            return ('fail' if findings else 'carried'),findings
        findings.append('carry missing or invalid '+last)
    else:
        findings.append(last if last.startswith(('FAIL','READ ERROR')) else 'PASS missing: '+last)
    return 'fail',findings


def validate_parent_reader_runs(facts, expected):
    rows = facts.get('parent_readers',[])
    findings = ['parent-reader-missing '+f for f in _inventory('parent readers',[r['name'] for r in rows],['k%d'%n for n in range(1,6)])]
    for row in rows:
        name = row.get('name')
        if row.get('head')!=expected['H']:
            findings.append('parent-reader-wrong-head '+str(name))
        if row.get('owner_session')!=expected['ledger_owner_session']:
            findings.append('parent-reader-wrong-owner-session '+str(name))
        findings += parent_reader_identity_findings(name,row)
        if row.get('exit')!=0 or row.get('verdict')!='PASS':
            findings.append('parent-reader failed '+str(name))
    return findings


def _observations_match(observed, expected):
    """Consumer-owned v1 observations are objects with recursively exact types."""
    return type(observed) is dict and type(expected) is dict and _same(observed,expected)


def _scanner_observation_identity_findings(record, expected):
    """Validate the seven-key schema and independent identities, not observation values."""
    keys = ('schema_version','case_id','producer_sha','consumer_sha','harness_sha256','binary_sha256','observations')
    if not isinstance(record,dict):
        return ['scanner_observed malformed object']
    findings = _inventory('scanner_observed keys',list(record),keys)
    if type(record.get('schema_version')) is not int or record['schema_version']!=1:
        findings.append('schema_version')
    for key,width in (('producer_sha',40),('consumer_sha',40),('harness_sha256',64)):
        value = record.get(key)
        if type(value) is not str or not re.fullmatch('[0-9a-f]{%d}'%width,value) or value!=expected[key]:
            findings.append(key)
    if type(record.get('case_id')) is not str or record['case_id']!=expected['case_id']:
        findings.append('case_id')
    binaries = record.get('binary_sha256')
    if (not isinstance(binaries,dict) or not _same(binaries,expected['binary_sha256']) or
        any(type(k) is not str or type(v) is not str or not re.fullmatch('[0-9a-f]{64}',v) for k,v in (binaries.items() if isinstance(binaries,dict) else []))):
        findings.append('binary_sha256')
    if type(record.get('observations')) is not dict:
        findings.append('observations')
    return findings


def scanner_observation_findings(record, expected):
    findings = _scanner_observation_identity_findings(record,expected)
    if (isinstance(record,dict) and type(record.get('observations')) is dict and
        not _observations_match(record['observations'],expected['observations'])):
        findings.append('observations')
    return findings


def validate_consumer_observations(facts, expected, stage):
    findings = []
    if facts.get('stage')!=stage or expected.get('stage')!=stage or stage not in ('baseline','repair'):
        findings.append('consumer stage')
    keys = consumer_keys(expected['proposed_roster'],expected['existing_roster'])
    rows = facts.get('rows',[])
    findings += _inventory('consumer execution',[r['case_id'] for r in rows],keys['proposed']+keys['existing'])
    findings += _inventory('consumer groups',facts.get('groups',[]),list(expected['groups']))
    source = {r['node']+'['+r['case']+']':r for r in expected['proposed_roster']['cases']}
    for row in rows:
        key = row['case_id']
        if key in expected['cases']:
            want = expected['cases'][key]
            if row.get('group')!=want['group']:
                findings.append(key+' group')
            if 'scanner_observed' not in row:
                findings.append('consumer-observation-missing '+key)
            else:
                findings += [key+' '+f for f in scanner_observation_findings(row['scanner_observed'],want)]
            changed = _consumer_changed(source[key],expected.get('typed_rows',{}).get(key),
                                        expected.get('resolver'),expected.get('reader'))
            status = 'failed' if stage=='baseline' and changed else 'passed'
            if row.get('status')!=status:
                findings.append(('consumer-baseline-all-pass-no-change' if stage=='baseline' else 'consumer-repair-behavior-failure')+' '+key)
        elif row.get('status')!='passed':
            findings.append('consumer-required-skip '+key)
        if row.get('status') in ('skipped','not run'):
            findings.append('consumer-required-skip '+key)
    return findings


def _consumer_digest(raw, size, digest, label):
    if not raw:
        raise RecordError('empty '+label)
    if len(raw)!=size:
        raise RecordError('wrong size '+label)
    if sha256(raw)!=digest:
        raise RecordError('wrong hash '+label)


def _consumer_archive(raw, label, pins=None, select=None):
    """Read selected regular members without extracting any archive-supplied path."""
    try:
        with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
            names, originals = {}, {}
            for member in archive:
                path = Path(member.name)
                if (not member.name or path.is_absolute() or '..' in path.parts or
                    '\\' in member.name or not (member.isfile() or member.isdir())):
                    raise RecordError('unsafe tar member '+label+': '+member.name)
                name = path.as_posix()
                if name in names:
                    raise RecordError('duplicate tar member '+label+': '+name)
                names[name] = member
                originals[member.name] = member
            result = {}
            if pins is not None:
                chosen = []
                for name in pins:
                    if name not in originals or not originals[name].isfile():
                        raise RecordError('missing tar member '+label+': '+name)
                    chosen.append((name,originals[name]))
            else:
                chosen = [(name,m) for name,m in names.items() if m.isfile() and select(name)]
            total = 0
            for name,member in chosen:
                with archive.extractfile(member) as stream:
                    cap = min(CONSUMER_ARCHIVE_MEMBER_CAP,CONSUMER_ARCHIVE_TOTAL_CAP-total)
                    data = stream.read(cap+1)
                if len(data)>CONSUMER_ARCHIVE_MEMBER_CAP:
                    raise RecordError('oversize tar member '+label+': '+name)
                total += len(data)
                if total>CONSUMER_ARCHIVE_TOTAL_CAP:
                    raise RecordError('oversize selected tar members '+label)
                if not data:
                    raise RecordError('empty tar member '+label+': '+name)
                if pins is not None:
                    _consumer_digest(data,*pins[name],label+'/'+name)
                result[name] = data
            return result
    except (tarfile.TarError,OSError,EOFError,zlib.error) as exc:
        raise RecordError('unreadable tarball '+label+': '+str(exc)) from exc


def authenticate_consumer_authorities(rosters_path, supplement_path, bundle_path):
    """Authenticate the complete v4/v6 byte tuple before parsing data or loading code."""
    archives = {}
    for name,path in (('rosters-v4',rosters_path),('supplement-v4',supplement_path),('bundle-v6',bundle_path)):
        raw = _bytes(path)
        pin = CONSUMER_AUTHORITIES[name]
        _consumer_digest(raw,pin['bytes'],pin['sha256'],name)
        archives[name] = raw
    members = {}
    for name,raw in archives.items():
        members.update(_consumer_archive(raw,name,CONSUMER_AUTHORITIES[name]['members']))
    if members['./source-authorities/proof-supplement-rosters-v4.tgz']!=archives['supplement-v4']:
        raise RecordError('embedded supplement archive differs')
    # Parse only after every archive and every required member has passed its byte pin.
    parsed = {name:_json(raw,name) for name,raw in members.items() if name.endswith('.json')}
    proposed = parsed['proposed-cases-roster.json']
    existing = parsed['existing-controls-roster.json']
    execution = parsed['execution-plan.json']
    supplement = parsed['proof-supplement-v4/supplement-roster.json']
    symbols = parsed['./checker/symbols.json']
    table = parsed['./expectations/expectations.json']
    if any(type(value) is not dict for value in parsed.values()):
        raise RecordError('consumer authority JSON must be an object')
    if type(supplement.get('version')) is not int or supplement['version']!=4:
        raise RecordError('supplement version must be integer 4')
    if (type(symbols.get('_doc')) is not dict or
        type(symbols['_doc'].get('schema_version')) is not int or symbols['_doc']['schema_version']!=1):
        raise RecordError('symbols schema_version must be integer 1')
    if type(table.get('schema_version')) is not int or table['schema_version']!=1:
        raise RecordError('expectations schema_version must be integer 1')
    if type(table.get('table_version')) is not int or table['table_version']!=5:
        raise RecordError('expectations table_version must be integer 5')
    if (type(table.get('rows')) is not list or len(table['rows'])!=CONSUMER_TYPED_ROWS or
        any(type(r) is not dict or type(r.get('fields')) is not list for r in table['rows']) or
        sum(len(r['fields']) for r in table['rows'])!=CONSUMER_TYPED_FIELDS):
        raise RecordError('expectations population must be 359 rows / 3682 fields')
    result = dict(members=members,proposed=proposed,existing=existing,execution=execution,
                  supplement=supplement,symbols=symbols,table=table,
                  authority_hashes={name:sha256(raw) for name,raw in archives.items()})
    _consumer_population(result)
    return result


def _consumer_junit_id(node, parameter=None):
    filename,function = node.split('::',1)
    if not filename.endswith('.py'):
        raise RecordError('unknown consumer node '+node)
    name = filename[:-3].replace('/','.')+'::'+function
    return name+('['+parameter+']' if parameter else '')


def _consumer_control_id(selector, case, index):
    """Resolve the roster's nonliteral pytest parameter descriptors, never wildcard them."""
    parameter = case['id']
    if not case['id_printable']:
        parts,descriptors = [],[]
        for name,spec in case['inputs'].items():
            try:
                value = ast.literal_eval(spec['source'])
            except (SyntaxError,ValueError):
                parts.append(name+str(index))
                descriptors.append('?')
                continue
            if value is not None and type(value) not in (str,int,float,bool):
                raise RecordError('unsupported control parameter '+selector['function'])
            text = str(value)
            if type(value) is str:
                text = value.encode('unicode_escape').decode('ascii')
            parts.append(text)
            descriptors.append(str(value))
        if '-'.join(descriptors)!=parameter:
            raise RecordError('unresolved control descriptor '+selector['function']+'['+parameter+']')
        parameter = '-'.join(parts)
    return _consumer_junit_id(selector['function'],parameter)


def _consumer_population(authorities):
    groups = authorities['execution']['groups']
    if set(groups)!=set(CONSUMER_PROPOSED_COUNTS):
        raise RecordError('consumer execution environments')
    node_groups = {}
    for group,nodes in groups.items():
        for node in nodes:
            if node in node_groups:
                raise RecordError('colliding consumer environment node '+node)
            node_groups[node] = group
    rows,cohorts,sections,environments = {},{},{},{}
    for cohort,roster in (('frozen-v4',authorities['proposed']),('supplement-v4',authorities['supplement'])):
        sections[cohort],environments[cohort] = collections.Counter(),collections.Counter()
        for row in roster['cases']:
            cid = row['node']+'['+row['case']+']'
            if cid in rows:
                raise RecordError('duplicate or colliding proposed ID '+cid)
            if row['node'] not in node_groups:
                raise RecordError('unknown consumer node '+row['node'])
            rows[cid],cohorts[cid] = row,cohort
            sections[cohort][row['section']] += 1
            environments[cohort][node_groups[row['node']]] += 1
        if dict(sections[cohort])!=CONSUMER_SECTIONS[cohort]:
            raise RecordError('consumer section population '+cohort)
        if dict(environments[cohort])!=CONSUMER_ENVIRONMENTS[cohort]:
            raise RecordError('consumer environment population '+cohort)
    controls = {}
    for selector in authorities['existing']['selectors']:
        for index,case in enumerate(selector['cases']):
            native = _consumer_control_id(selector,case,index)
            cid = selector['function']+'['+case['id']+']'
            if native in controls:
                raise RecordError('duplicate or colliding control ID '+cid)
            controls[native] = cid
    if len(controls)!=sum(CONSUMER_CONTROL_COUNTS.values()):
        raise RecordError('consumer existing-control population')
    if set(controls)&{_consumer_junit_id(r['node'],r['case']) for r in rows.values()}:
        raise RecordError('proposed/control ID collision')
    return dict(rows=rows,cohorts=cohorts,node_groups=node_groups,controls=controls)


def _consumer_hex(value, width):
    return type(value) is str and re.fullmatch('[0-9a-f]{%d}'%width,value) is not None


def _consumer_stage_identity(params, stage, before_base, after_head, profile=CONSUMER_PROFILES['seal8']):
    commit = params['commit']
    if (params['stage']!=stage or not _consumer_hex(commit,40) or
        (stage=='before' and commit!=before_base) or
        (stage=='after' and (commit==before_base or (after_head is not None and commit!=after_head)))):
        raise RecordError('consumer '+stage+' commit/stage binding')
    binaries = {}
    for name in ('oracle_main','bet_grade','rocq_check'):
        provenance = params['binary_provenance'][name]
        if profile['binary_provenance']=='stage-commit':
            if provenance['commit']!=commit:
                raise RecordError('consumer '+stage+' binary provenance '+name)
        else:
            label = 'consumer '+profile['seal_checker']+' '+stage+' '
            if not _consumer_hex(params.get('tree'),40):
                raise RecordError(label+'tree binding')
            # seal9 AFTER binaries come from its reviewed build source; seal10 binaries, like every
            # BEFORE binary, are built at the stage's own execution commit and tree.
            source = (profile['seal']['binary_source_binding']['build_source']
                      if stage=='after' and profile['binary_provenance']=='reviewed-build-source' else
                      {'commit':commit,'tree':params['tree']})
            for key in ('commit','tree'):
                if provenance.get(key)!=source[key]:
                    raise RecordError(label+'binary provenance '+key+' '+name)
            record = provenance.get('build_record')
            if type(record) is not dict:
                raise RecordError(label+'build record '+name)
            if type(record.get('url')) is not str or not record['url']:
                raise RecordError(label+'build record url '+name)
            if type(record.get('generation')) is not str or re.fullmatch('[0-9]+',record['generation']) is None:
                raise RecordError(label+'build record generation '+name)
            if not _consumer_hex(record.get('sha256'),64):
                raise RecordError(label+'build record sha256 '+name)
            if stage=='after':
                _consumer_profile_binding(record,profile['after_build_records'][name],'after build_record '+name,
                                          profile['seal_checker'])
        digest = params['binaries'][name]['sha256']
        if not _consumer_hex(digest,64):
            raise RecordError('consumer '+stage+' binary sha256 '+name)
        binaries[name] = digest
    return commit,binaries


def _consumer_profile_binding(value, pin, path, checker):
    """Compare immutable profile pins with typed JSON, naming the profile and the mismatched field."""
    if isinstance(pin,MappingProxyType):
        if type(value) is not dict or value.keys()!=pin.keys():
            raise RecordError('consumer '+checker+' '+path+' keys')
        for key,child in pin.items():
            _consumer_profile_binding(value[key],child,path+'.'+key,checker)
    elif type(pin) is tuple:
        if type(value) is not list or len(value)!=len(pin):
            raise RecordError('consumer '+checker+' '+path+' list')
        for index,child in enumerate(pin):
            _consumer_profile_binding(value[index],child,path+'['+str(index)+']',checker)
    elif not _same(value,pin):
        raise RecordError('consumer '+checker+' '+path+' binding')


def _consumer_seal9(seal, before, after, profile):
    """Bind a seal9-pattern seal (seal9 to seal13) to its profile pins and both stage descriptors."""
    checker = profile['seal_checker']
    _consumer_profile_binding(seal,profile['seal'],'seal',checker)
    for key,params,field in (('consumer_head',after,'commit'),('consumer_tree',after,'tree'),
                             ('before_base',before,'commit'),('before_tree',before,'tree')):
        if not _same(seal[key],params.get(field)):
            raise RecordError('consumer '+checker+' '+key+' params binding')
    for stage,params in (('before',before),('after',after)):
        if not _same(seal['overlay'],params.get('overlay')):
            raise RecordError('consumer '+checker+' '+stage+' overlay binding')


def _consumer_seal11(seal, before, after, profile):
    """The seal9 bindings plus each stage's sealed binary provenance and digests, equal to its descriptor's."""
    _consumer_seal9(seal,before,after,profile)
    for stage,params in (('before',before),('after',after)):
        if not _same(seal['binary_provenance'][stage],params.get('binary_provenance')):
            raise RecordError('consumer seal11 '+stage+' binary provenance seal binding')
        binaries = params.get('binaries')
        digests = ({name:entry.get('sha256') if type(entry) is dict else None for name,entry in binaries.items()}
                   if type(binaries) is dict else None)
        if not _same(seal['binaries'][stage],digests):
            raise RecordError('consumer seal11 '+stage+' binaries seal binding')


def _consumer_seal12(seal, before, after, profile):
    """The seal9 bindings plus each stage's sealed provenance, binary objects, sources and run label, equal to
    its descriptor's. A seal-12 or seal-13 provenance also states its binary's object, which is the descriptor's
    binary; seal 13's sources also state each stage's commit and tree."""
    _consumer_seal9(seal,before,after,profile)
    for stage,params in (('before',before),('after',after)):
        label = 'consumer '+profile['seal_checker']+' '+stage+' '
        sealed = seal['binary_provenance'][stage]
        if not _same({name:{key:value for key,value in pin.items() if key!='binary'} for name,pin in sealed.items()},
                     params.get('binary_provenance')):
            raise RecordError(label+'binary provenance seal binding')
        if not _same({name:pin['binary'] for name,pin in sealed.items()},params.get('binaries')):
            raise RecordError(label+'binaries seal binding')
        if not _same(seal['sources'][stage],{key:params.get(key) for key in seal['sources'][stage]}):
            raise RecordError(label+'sources seal binding')
        if not _same(seal['run_labels'][stage],params.get('run_label')):
            raise RecordError(label+'run_label seal binding')


def _consumer_build_records(sealed, before, after, records, checker):
    """Bind each stage's binaries to the seal archive's build records: each record is the one its binary's
    provenance pins by SHA-256, was built at that stage's own commit and tree, and records the digest that the
    stage's observations name. records maps stage and binary to (record member, the record's binary name)."""
    for stage,params in (('before',before),('after',after)):
        for name,(member,binary) in records[stage].items():
            label = 'consumer '+checker+' '+stage+' build record '+name
            raw = _consumer_member(sealed,member,'seal archive')
            if sha256(raw)!=params['binary_provenance'][name]['build_record']['sha256']:
                raise RecordError(label+' sha256 binding')
            record = _json(raw,member)
            if type(record) is not dict:
                raise RecordError(label+' object')
            for key,field in (('base_commit','commit'),('base_tree','tree')):
                if not _same(record.get(key),params[field]):
                    raise RecordError(label+' '+key+' binding')
            built = record.get('binaries')
            entry = built.get(binary) if type(built) is dict else None
            if type(entry) is not dict or not _same(entry.get('sha256'),params['binaries'][name]['sha256']):
                raise RecordError(label+' '+binary+' binding')


def _consumer_seal_archive_summary(summary, digest, seal, before, after, profile):
    """Bind the packet's runtime summary to the authenticated seal archive and the descriptors it holds."""
    label = 'consumer '+profile['seal_checker']+' runtime summary'
    if type(summary) is not dict:
        raise RecordError(label+' object')
    for key,value in (('seal',profile['seal_archive']['ref']),('seal_archive_sha256',digest),
                      ('harness_sha256',seal['harness_sha256'])):
        if not _same(summary.get(key),value):
            raise RecordError(label+' '+key+' binding')
    for stage,params in (('before',before),('after',after)):
        named = summary.get(stage)
        for key in ('commit','tree'):
            if type(named) is not dict or not _same(named.get(key),params[key]):
                raise RecordError(label+' '+stage+' '+key+' binding')


def _consumer_member(members, name, source, prefix=''):
    """Read a selected member, keeping packet/seal-archive missing-member diagnostics consistent."""
    if name not in members:
        raise RecordError('missing consumer '+source+' '+prefix+name)
    return members[name]


def _consumer_paired_evidence(paired):
    """The packet's paired-run listings in reading order: the Job listings, then each stage's object records.
    seal11 lists all Jobs in one jobs.tsv and indexes objects in JSON; seal12 and seal13 list each stage's Jobs in
    that stage's own run directory and its objects as one gs:// URL per line, and seal13 also indexes each stage's
    downloaded objects in JSON, each by its gs:// URL."""
    jobs = (paired['jobs'],) if 'jobs' in paired else tuple(paired['stage_jobs'].values())
    objects = paired['object_indexes'] if 'object_indexes' in paired else paired['object_listings']
    urls = paired['object_url_indexes'].values() if 'object_url_indexes' in paired else ()
    return (*jobs,*objects.values(),*urls)


def _consumer_paired_run(members, sealed, summary, before, after, stage_dirs, paired, seal):
    """Apply the seal11/seal12/seal13 paired-run rules in order: stage runs, rendered Jobs, location coverage."""
    for name in _consumer_paired_evidence(paired):
        _consumer_member(members,name,'packet')
    validation = _consumer_member(sealed,paired['manifests'],'seal archive')
    collected = {'before':stage_dirs['baseline'],'after':stage_dirs['repair']}
    records = {stage:{name:_json(raw,name) for name,raw in sorted(members.items())
                      if name.startswith(prefix) and Path(name).name==paired['run_record']}
               for stage,prefix in collected.items()}
    listed = 'object_listings' in paired
    for stage,params in (('before',before),('after',after)):
        index = (paired['object_listings'] if listed else paired['object_indexes'])[stage]
        objects = [_text(members[index],index).splitlines() if listed else _json(members[index],index)]
        if 'object_url_indexes' in paired:
            index = paired['object_url_indexes'][stage]
            entries = _json(members[index],index)
            objects.append([entry.get('url') if type(entry) is dict else None for entry in entries]
                           if type(entries) is list else entries)
        _consumer_paired_stage_run(stage,params,summary,objects,records[stage],paired)
    listings = paired['stage_jobs'].items() if 'stage_jobs' in paired else ((None,paired['jobs']),)
    # A seal-12 or seal-13 seal states no rendered-Job count: its profile pins the packet rules' 17 Jobs.
    rendered_jobs = paired['rendered_jobs'] if 'rendered_jobs' in paired else seal['rendered_jobs']
    folders = _consumer_paired_jobs([(stage,name,members[name]) for stage,name in listings],
                                    _json(validation,paired['manifests']),sealed,records,paired,rendered_jobs)
    _consumer_location_coverage(members,sealed,folders,paired,seal)


def _consumer_paired_stage_run(stage, params, summary, objects, records, paired):
    """A stage's evidence is its own run's: its prefix is its params run_label's, and its downloaded
    objects and run records belong to that prefix, run_label and stage. objects holds each of the stage's
    object records, none empty: a seal11 index names each object relative to the bucket; a seal12 or seal13
    listing, and a seal13 downloaded-object index, name each by its gs:// URL."""
    checker = 'consumer '+paired['checker']
    label = checker+' '+stage+' run'
    prefix = paired['stage_prefixes'][stage]
    run_label = params.get('run_label')
    if type(run_label) is not str or not prefix.endswith('/'+run_label+'/'):
        raise RecordError(label+' label prefix binding')
    if not _same(summary[stage].get('prefix'),prefix):
        raise RecordError(checker+' runtime summary '+stage+' prefix binding')
    listed = 'object_listings' in paired
    stored = prefix if listed else prefix.split('/',3)[3]
    for entries in objects:
        if type(entries) is not list or not entries:
            raise RecordError(label+' object index')
        for entry in entries:
            name = entry if listed else (entry.get('name') if type(entry) is dict else None)
            if type(name) is not str or not name.startswith(stored) or '..' in name.split('/'):
                raise RecordError(label+' object outside prefix '+str(name))
    for name,record in records.items():
        for key,value in (('run_label',run_label),('stage',stage)):
            if type(record) is not dict or not _same(record.get(key),value):
                raise RecordError(label+' record '+key+' '+name)


def _consumer_paired_jobs(listings, validation, sealed, records, paired, rendered_jobs):
    """Require rendered_jobs manifest/Job pairs, each manifest named once, with distinct stage/job_slug
    folders. Each Job's run record has its manifest's stage and job_slug. Return those folders.

    A seal11 manifest is keyed by the stage directory and file name of its listed path, a seal12 manifest
    by its listed stage and file name, a seal13 manifest by its listed stage/file path; its job_slug is the
    one its rendered run-record literal states. Each seal13 manifest is also bound to the seal's own SHA-256
    and slug statements of it (_consumer_manifest_indexes). listings holds (stage, name, bytes) per Job
    listing: seal11's one jobs.tsv has stage None, and each seal12 or seal13 stage's jobs.tsv names only that
    stage's manifests. A Job's run record is the one run by a pod of that Job.
    """
    label = 'consumer '+paired['checker']+' jobs'
    staged = 'stage_jobs' in paired
    indexed = 'manifest_indexes' in paired
    entries = validation.get('jobs' if staged else 'manifests') if type(validation) is dict else None
    if type(entries) is not list:
        raise RecordError(label+' manifests')
    slugs = {}
    for entry in entries:
        if indexed:
            path = entry.get('file') if type(entry) is dict else None
            key = tuple(path.split('/')) if type(path) is str else ()
            if len(key)!=2 or not all(key):
                raise RecordError(label+' manifest entry')
        elif staged:
            key = (entry.get('stage'),entry.get('file')) if type(entry) is dict else (None,None)
            if type(key[0]) is not str or type(key[1]) is not str or '/' in key[1]:
                raise RecordError(label+' manifest entry')
        else:
            path = entry.get('file') if type(entry) is dict else None
            if type(path) is not str:
                raise RecordError(label+' manifest entry')
            key = (Path(path).parent.name,Path(path).name)
        if key[0] not in ('before','after') or key in slugs:
            raise RecordError(label+' manifest '+'/'.join(key))
        member = paired['manifest_dir']+'/'+'/'.join(key)
        rendered = _consumer_member(sealed,member,'seal archive')
        found = re.findall(r'"job_slug": "([^"\n]+)"',_text(rendered,member))
        if len(found)!=1:
            raise RecordError(label+' manifest job_slug '+member)
        slugs[key] = found[0]
    if indexed:
        _consumer_manifest_indexes(validation,sealed,slugs,paired,label)
    named = {}
    for stage,name,listing in listings:
        where = label+('' if stage is None else ' '+stage)+' line '
        for number,line in enumerate(_text(listing,name).splitlines(),1):
            fields = line.split('\t')
            if len(fields)!=2 or not fields[1]:
                raise RecordError(where+str(number))
            key = (Path(fields[0]).parent.name,Path(fields[0]).name)
            if stage is not None and key[0]!=stage:
                raise RecordError(where+str(number)+' manifest '+'/'.join(key))
            if key not in slugs:
                raise RecordError(label+' unknown manifest '+'/'.join(key))
            if key in named:
                raise RecordError(label+' duplicate manifest '+'/'.join(key))
            named[key] = fields[1]
    for key in slugs:
        if key not in named:
            raise RecordError(label+' missing manifest '+'/'.join(key))
    if len(slugs)!=rendered_jobs or len(named)!=rendered_jobs:
        raise RecordError(label+' rendered_jobs binding')
    pods = [(name,record) for stage in records.values() for name,record in stage.items()]
    folders = {}
    for key,job in named.items():
        runs = [(name,record) for name,record in pods
                if type(record.get('pod')) is str and re.fullmatch(re.escape(job)+'-[a-z0-9]+',record['pod'])]
        if len(runs)!=1:
            raise RecordError(label+' run record '+job)
        name,record = runs[0]
        for field,value in (('stage',key[0]),('job_slug',slugs[key])):
            if not _same(record.get(field),value):
                raise RecordError(label+' run record '+field+' '+job)
        folder_key = (key[0],slugs[key])
        if folder_key in folders:
            raise RecordError(label+' duplicate job_slug '+'/'.join(folder_key))
        folders[folder_key] = name[:-len(paired['run_record'])]
    return folders


def _consumer_manifest_indexes(validation, sealed, slugs, paired, label):
    """Bind each rendered manifest to the seal's own statements of it: the static validation states its
    SHA-256, and its one sealed-index entry states its SHA-256 and the slug of its job_slug literal. Each
    index entry names one of these manifests by its path. A rendered-manifest index holds its entries under
    'manifests', each with its 'sha256'; the path-wrapper index is a list of entries, each stating its Job's
    files' SHA-256 by file name under 'files'."""
    stated = validation.get('profile_sha256')
    if type(stated) is not dict:
        raise RecordError(label+' manifest sha256')
    indexed = {}
    for name in paired['manifest_indexes']:
        index = _json(_consumer_member(sealed,name,'seal archive'),name)
        entries = index.get('manifests') if type(index) is dict else index
        if type(entries) is not list:
            raise RecordError(label+' index '+name)
        for entry in entries:
            path = entry.get('file') if type(entry) is dict else None
            if type(path) is not str:
                raise RecordError(label+' index '+name+' entry')
            key = (Path(path).parent.name,Path(path).name)
            if key not in slugs or key in indexed:
                raise RecordError(label+' index '+name+' manifest '+'/'.join(key))
            files = entry.get('files')
            indexed[key] = (entry.get('slug'),entry.get('sha256') if 'sha256' in entry else
                            (files.get(key[1]) if type(files) is dict else None))
    for key,slug in slugs.items():
        member = paired['manifest_dir']+'/'+'/'.join(key)
        digest = sha256(sealed[member])
        if not _same(stated.get('/'.join(key)),digest):
            raise RecordError(label+' manifest sha256 '+member)
        if key not in indexed:
            raise RecordError(label+' index missing manifest '+'/'.join(key))
        if not _same(indexed[key][0],slug):
            raise RecordError(label+' index slug '+member)
        if not _same(indexed[key][1],digest):
            raise RecordError(label+' index sha256 '+member)


def _consumer_failure_frame(native):
    """Return the last JUnit failure frame only when its declared exception type agrees."""
    frames = re.findall(r'^([^\n :]+\.py):(\d+): ([^\n]+)$',native['failure_traceback'],re.M)
    if not frames:
        return None
    frame = frames[-1]
    declared = native.get('failure_type')
    if declared is not None and (type(declared) is not str or declared.split('.')[-1]!=frame[2]):
        return None
    return frame


def _consumer_location_overlay(sealed, location, seal, label):
    """The sealed overlay's real-beta TSV, and the BEFORE frame's test source where the profile states that
    source (seal13), once the overlay is the one whose SHA-256 the seal states."""
    overlay = location['overlay']
    raw = _consumer_member(sealed,overlay,'seal archive')
    if sha256(raw)!=seal['overlay']['tar']['sha256']:
        raise RecordError(label+' overlay sha256 binding')
    names = (location['tsv'],location['before_frame'][0]) if 'before_source' in location else (location['tsv'],)
    return _consumer_archive(raw,'consumer seal archive '+overlay,select=lambda n:n in names)


def _consumer_location_coverage(members, sealed, folders, paired, seal):
    """location-coverage fails at BEFORE as stated and passes at AFTER, where the real-beta path
    wrapper's positive command also passes the node that its TSV's stated line names. A profile that
    states its BEFORE frame's before_source (seal13) read that line from one blob of the frame's file:
    first the sealed overlay must hold that blob, else a new line read is needed."""
    location = paired['location']
    identity = _consumer_junit_id(location['node'])
    checker = 'consumer '+paired['checker']
    sources = None
    if 'before_source' in location:
        label = checker+' before location-coverage'
        sources = _consumer_location_overlay(sealed,location,seal,label)
        path,pin = location['before_frame'][0],location['before_source']
        raw = _consumer_member(sources,path,'seal archive',location['overlay']+'/')
        blob = hashlib.sha1(b'blob '+str(len(raw)).encode('ascii')+b'\0'+raw).hexdigest()
        if blob!=pin['blob'] or sha256(raw)!=pin['sha256']:
            raise RecordError(label+' harness blob '+blob+' of '+path+' is not '+pin['blob']+': a new line read is needed')
    for stage in ('before','after'):
        label = checker+' '+stage+' location-coverage'
        if (stage,location['job_slug']) not in folders:
            raise RecordError(label+' job')
        name = folders[(stage,location['job_slug'])]+location['junit']
        raw = _consumer_member(members,name,'packet')
        try:
            tree = ET.fromstring(_text(raw,name))
        except ET.ParseError as exc:
            raise RecordError('malformed JUnit '+name) from exc
        suites = [tree] if tree.tag=='testsuite' else tree.findall('testsuite')
        wanted = dict(tests='1',failures='1' if stage=='before' else '0',errors='0',skipped='0')
        if len(suites)!=1 or any(suites[0].get(key)!=value for key,value in wanted.items()):
            raise RecordError(label+' counts')
        if next(tree.iter('error'),None) is not None:
            raise RecordError(label+' error element')
        rows = _consumer_junit(raw,name)
        if len(rows)!=1 or rows[0]['collected_id']!=identity:
            raise RecordError(label+' node')
        row = rows[0]
        if stage=='before':
            if (row['status']!='failed' or _consumer_failure_frame(row)!=location['before_frame'] or
                location['before_message'] not in row['failure_message']):
                raise RecordError(label+' failure')
        elif row['status']!='passed':
            raise RecordError(label+' status')
    tsv,number = location['tsv'],location['tsv_line']
    label = checker+' after location-coverage'
    if sources is None:
        sources = _consumer_location_overlay(sealed,location,seal,label)
    lines = _text(_consumer_member(sources,tsv,'seal archive',location['overlay']+'/'),tsv).splitlines()
    if len(lines)<number or lines[number-1].split('\t')[1:]!=[location['node']]:
        raise RecordError(label+' tsv line '+str(number))
    if ('after',location['wrapper_slug']) not in folders:
        raise RecordError(label+' wrapper job')
    name = folders[('after',location['wrapper_slug'])]+location['wrapper_junit']
    raw = _consumer_member(members,name,'packet')
    rows = [row for row in _consumer_junit(raw,name) if row['collected_id']==identity]
    if len(rows)!=1 or rows[0]['status']!='passed':
        raise RecordError(label+' wrapper')


def _consumer_seal(seal, before, after, profile=CONSUMER_PROFILES['seal8']):
    if profile['seal_checker'] in ('seal9','seal10'):
        return _consumer_seal9(seal,before,after,profile)
    if profile['seal_checker']=='seal11':
        return _consumer_seal11(seal,before,after,profile)
    if profile['seal_checker'] in ('seal12','seal13'):
        return _consumer_seal12(seal,before,after,profile)
    if (not isinstance(before['overlay'],dict) or not before['overlay'] or
        not _same(before['overlay'],after['overlay']) or not _same(seal['overlay'],before['overlay'])):
        raise RecordError('consumer sealed harness overlay mismatch')
    if seal['overlay']['tar']['sha256']!=CONSUMER_OVERLAY_SHA256:
        raise RecordError('consumer assertion-source overlay binding')
    if not _consumer_hex(seal['harness_sha256'],64):
        raise RecordError('consumer harness_sha256')
    if type(seal['plan_version']) is not int or seal['plan_version']!=23 or seal['plan_sha256']!=CONSUMER_PLAN_SHA256:
        raise RecordError('consumer plan v23 binding')
    members = CONSUMER_AUTHORITIES['bundle-v6']['members']
    pins = {
     'supplement_archive_sha256':CONSUMER_AUTHORITIES['supplement-v4']['sha256'],
     'supplement_member_sha256':CONSUMER_AUTHORITIES['supplement-v4']['members']['proof-supplement-v4/supplement-roster.json'][1],
     'symbols_sha256':members['./checker/symbols.json'][1],
     'unchanged_table_v5_sha256':members['./expectations/expectations.json'][1],
     'checker_sha256':members['./checker/resolve_check.py'][1],
     'leaves_sha256':members['./checker/leaves.json'][1]}
    for key,value in pins.items():
        if seal[key]!=value:
            raise RecordError('consumer seal '+key)


def _consumer_binaries(row, group, binaries):
    node = row['node'].split('::')[-1]
    if group=='C':
        if node=='test_scanner_table_uses_all_three_readers':
            return {'bet-grade':binaries['bet_grade'],'formal-oracle':binaries['oracle_main']}
        if node=='test_scanner_table_rejects_what_it_cannot_prove':
            return {}
        raise RecordError('unknown C consumer node '+row['node'])
    if group=='real-beta':
        if (node=='test_scanner_scaffold_recheck_obeys_selected_caller_policy' and
            row['case'].startswith('PY-SCAFFOLD-')):
            return {}
        return {'bet-grade':binaries['bet_grade']}
    if group=='rocq-check':
        return {'rocq-check':binaries['rocq_check']}
    if group=='isolated':
        return {}
    raise RecordError('unknown consumer environment '+group)


def _consumer_intended_failure(row, native, profile=CONSUMER_PROFILES['seal8']):
    """A profile's assertion_sites override whole CONSUMER_AFTER_ASSERTIONS function entries;
    its helper_sites are the record-change assertion lines of the shared case helper."""
    filename,function = row['node'].split('::',1)
    sites = profile['assertion_sites'].get(filename,{}).get(function)
    if sites is None:
        sites = CONSUMER_AFTER_ASSERTIONS.get(filename,{}).get(function,())
    frame = _consumer_failure_frame(native)
    if frame is None:
        return False
    path,line,kind = frame
    line = int(line)
    if kind=='EvidenceError':
        if (filename!='formal/tests/test_scanner_refusal_readers.py' or
            function!='test_scanner_table_uses_all_three_readers' or path!=filename or
            line!=profile['aggregation_site'] or line not in sites):
            return False
        # The aggregation site also handles setup failures. Only reader differences
        # and missing AFTER location fields are defect-sensitive failures there.
        message = re.sub(r'^[\w.]*EvidenceError: ','',native['failure_message'])
        allowed = (
         r'the (?:Python|Rocq|Lean|python|rocq|lean) reader does not read the frozen row: .+',
         r'the Lean parse_coqchk answer has no fatal_(?:library|constant)(?: or fatal_constant)?: .+',
         r"the oracle's answer is not the answer the registry encodes for Python's report")
        return bool(message) and all(any(re.fullmatch(pattern,part) for pattern in allowed) for part in message.splitlines())
    if kind!='AssertionError':
        return False
    if path==filename and line in sites:
        return True
    return (path=='grading-tools/tests/scanner_refusal_cases.py' and line in profile['helper_sites'] and
            bool(row.get('record_change')) and function in CONSUMER_RECORD_CHANGE_TESTS and bool(sites))


def _consumer_junit(raw, label):
    try:
        tree = ET.fromstring(_text(raw,label))
    except ET.ParseError as exc:
        raise RecordError('malformed JUnit '+label) from exc
    rows = []
    for node in tree.iter('testcase'):
        properties = [p.get('value') for p in node.findall('./properties/property') if p.get('name')=='scanner_observed']
        if len(properties)>1:
            raise RecordError('contradictory duplicate scanner_observed')
        if properties and type(properties[0]) is not str:
            raise RecordError('missing scanner_observed JSON value '+label)
        observation = _json(properties[0],label) if properties else None
        states = [s for s in ('error','failure','skipped') for _ in node.findall(s)]
        if len(states)>1:
            raise RecordError('contradictory JUnit outcomes '+label)
        status = {'failure':'failed','error':'error','skipped':'skipped'}[states[0]] if states else 'passed'
        failure = node.find('failure')
        rows.append(dict(collected_id=node.get('classname','')+'::'+node.get('name',''),
                         status=status,scanner_observed=observation,
                         failure_type=failure.get('type') if failure is not None else None,
                         failure_message=failure.get('message','') if failure is not None else '',
                         failure_traceback=(failure.text or '') if failure is not None else ''))
    if not rows:
        raise RecordError('empty JUnit execution '+label)
    return rows


@contextlib.contextmanager
def _consumer_checker(authorities, root):
    """Load pinned modules under their required import names, restoring the caller on exit."""
    root = Path(root)
    for name,raw in authorities['members'].items():
        destination = root/Path(name).name
        destination.write_bytes(raw)
    saved_modules = {name:sys.modules.get(name) for name in ('build_symbols','inventory_gate','resolve_check')}
    saved_path,saved_argv,saved_bytecode = sys.path[:],sys.argv,sys.dont_write_bytecode
    modules = {}
    try:
        sys.path.insert(0,str(root))
        sys.dont_write_bytecode = True
        for name in saved_modules:
            spec = importlib.util.spec_from_file_location(name,root/(name+'.py'))
            module = importlib.util.module_from_spec(spec)
            sys.modules[name] = module
            spec.loader.exec_module(module)
            modules[name] = module
            if name=='build_symbols':
                module.FROZEN = root/'proposed-cases-roster.json'
                module.SUPPLEMENT = root/'supplement-roster.json'
                module.OUT = root
                module.FIX = root
                module.all_rows.cache_clear()
                module.read_json = lambda path:_json(_bytes(path),str(path))
        checker,builder = modules['resolve_check'],modules['build_symbols']
        checker.OUT,checker.FIX,checker.DEFAULT_TABLE = root,root,root/'expectations.json'
        checker.read_json = builder.read_json
        yield checker,builder
    finally:
        for name,previous in saved_modules.items():
            if previous is None:
                sys.modules.pop(name,None)
            else:
                sys.modules[name] = previous
        sys.path[:] = saved_path
        sys.argv = saved_argv
        sys.dont_write_bytecode = saved_bytecode


_CONSUMER_MISSING = object()


def _consumer_predicate_use(value):
    return (type(value) is dict and type(value.get('predicate')) is str and
            set(value)<= {'predicate','operands'})


def _consumer_field_path(typed, field):
    """Use the declared pointer base, or one literal emitted key; dots never create a path."""
    if 'pointer' not in field:
        return (field['name'],)
    pointer = field['pointer']
    if type(pointer) is not str or not pointer.startswith('/') or re.search(r'~(?![01])',pointer):
        raise RecordError('malformed consumer field pointer '+str(pointer))
    parts = tuple(_pointer_parts(pointer))
    if typed.get('part') in ('engine','callers'):
        if not parts or parts[0]!='observations':
            raise RecordError('consumer field pointer outside observations '+pointer)
        parts = parts[1:]
    if not parts:
        raise RecordError('empty consumer field pointer')
    return parts


def _consumer_source_at(value, path):
    for key in path:
        if _same(value,{'$absent':True}):
            return value
        if type(value) is dict and key in value:
            value = value[key]
        elif type(value) is list and type(key) is str and re.fullmatch(r'0|[1-9][0-9]*',key) and int(key)<len(value):
            value = value[int(key)]
        else:
            return _CONSUMER_MISSING
    return value


@contextlib.contextmanager
def _consumer_source_errors(row):
    """Give pinned reader and resolver failures the same row-bound read-error contract."""
    try:
        yield
    except (AssertionError,KeyError,ValueError,TypeError) as exc:
        cid = str(row.get('node','?'))+'['+str(row.get('case','?'))+']'
        raise RecordError('consumer source error '+cid+': '+str(exc)) from exc


def _consumer_raw_source_at(value, path, row, resolver, stage):
    """Follow a resolved pointer through raw source keys, retaining raw resolver prefixes."""
    if row.get('section')=='E' or resolver is None or not hasattr(resolver,'key'):
        return _consumer_source_at(value,path)
    prefix = ()
    for token in path:
        if _same(value,{'$absent':True}):
            return value
        if type(value) is dict:
            with _consumer_source_errors(row):
                names = [name for name in value if resolver.key(name,row,prefix,stage.upper())==token]
            if len(names)!=1:
                return _CONSUMER_MISSING
            key = names[0]
        elif (type(value) is list and type(token) is str and
              re.fullmatch(r'0|[1-9][0-9]*',token) and int(token)<len(value)):
            key = int(token)
        else:
            return _CONSUMER_MISSING
        value = value[key]
        prefix += (key,)
    return value


def _consumer_asserted_projection(source, bound):
    """Project asserted dict keys, preserving whole typed bindings for prose descriptions."""
    if (type(source) is dict and source and '$absent' not in source and
        not _consumer_predicate_use(source) and type(bound) is dict and source.keys()<=bound.keys()):
        return {key:_consumer_asserted_projection(child,bound[key]) for key,child in source.items()}
    if type(source) is list and type(bound) is list and len(source)==len(bound):
        return [_consumer_asserted_projection(child,value) for child,value in zip(source,bound)]
    return bound


def _consumer_source_overlap(raw, resolved, bound, row, reader, resolver, stage, payload, path=()):
    """Compare source assertions; E binds literal keys and authenticated templates without context selection."""
    engine = row.get('section')=='E'
    if engine and type(raw) is str:
        if raw not in getattr(reader,'SYMBOLS',()):
            return _same(resolved,bound)
        if type(bound) is not str:
            return False
        table = getattr(resolver,'table',{})
        entries = table.get(raw,()) if type(table) is dict else ()
        if type(entries) not in (list,tuple):
            return False
        for entry in entries:
            if type(entry) is not dict or type(entry.get('text')) is not str:
                continue
            text = entry['text']
            if bound==text:
                return True
            applies = entry.get('applies_to')
            source_path = applies.get('path') if type(applies) is dict else None
            if type(source_path) is str and source_path:
                quoted = '"'+source_path+'"'
                if quoted in text:
                    prefix,suffix = text.split(quoted,1)
                    if re.fullmatch(re.escape(prefix)+r'"[^"]+"'+re.escape(suffix),bound):
                        return True
        return False
    if not engine and reader is not None and type(raw) is str:
        with _consumer_source_errors(row):
            if reader.classify(row['section'],path,raw)[0] in ('prose','compound'):
                return True
    if not engine and _consumer_predicate_use(raw) and not _same(resolved,bound):
        if reader is None:
            raise RecordError('unresolved consumer predicate source '+row['case'])
        with _consumer_source_errors(row):
            return not list(reader.compare(resolved,bound,payload))
    if type(raw) is dict and raw and '$absent' not in raw and not _consumer_predicate_use(raw):
        if type(resolved) is not dict or type(bound) is not dict:
            return False
        for name,child in raw.items():
            with _consumer_source_errors(row):
                key = (resolver.key(name,row,path,stage.upper())
                       if not engine and resolver is not None and hasattr(resolver,'key') else name)
            if key not in resolved:
                raise RecordError('ambiguous consumer source key '+row['case']+' '+name)
            if not _consumer_source_overlap(child,resolved[key],bound.get(key,_CONSUMER_MISSING),
                                             row,reader,resolver,stage,payload,path+(name,)):
                return False
        return True
    if type(raw) is list:
        if not engine and raw==['E']:
            return _same(resolved,bound)
        return (type(resolved) is list and type(bound) is list and len(raw)==len(resolved)==len(bound) and
                all(_consumer_source_overlap(child,value,binding,row,reader,resolver,stage,payload,path+(index,))
                    for index,(child,value,binding) in enumerate(zip(raw,resolved,bound))))
    return _same(resolved,bound)


def _consumer_changed(row, typed=None, resolver=None, reader=None):
    """Classify ordinary AFTER assertions from independent declarations and resolved source values.

    Typed fields supplement source values, not the ordinary assertion population. Their changed/why_changed
    annotations never select a pytest outcome. The pinned reader still compares every bound observation.
    Every assertion leaf is visited. Any definite change decides the row; otherwise an undecidable predicate
    relation requires review, and all-definitely-unchanged rows are preserved. Missing keys and contradictory
    sources remain errors regardless of other changed leaves.
    """
    cid = str(row.get('node','?'))+'['+str(row.get('case','?'))+']'
    observations = row.get('observations')
    if (type(observations) is not dict or
        any(stage not in observations for stage in ('before','after'))):
        raise RecordError('missing consumer assertion source '+cid)
    declaration = observations.get('changed_fields',_CONSUMER_MISSING)
    if declaration is not _CONSUMER_MISSING and (
        type(declaration) is not list or any(type(name) is not str or not name for name in declaration) or
        len(set(declaration))!=len(declaration)):
        raise RecordError('malformed consumer changed_fields '+cid)
    fields = []
    if typed is not None:
        if type(typed) is not dict or type(typed.get('changed')) is not bool:
            raise RecordError('non-Boolean typed changed binding '+cid)
        fields = typed.get('fields')
        if (type(fields) is not list or not fields or
            any(type(field) is not dict or type(field.get('name')) is not str or not field['name'] or
                'before' not in field or 'after' not in field for field in fields)):
            raise RecordError('malformed consumer typed fields '+cid)
    ordinary,raw_stages = {},{}
    for stage in ('before','after'):
        raw = observations[stage]
        if type(raw) is not dict:
            if type(raw) is not str or not raw or not fields or declaration is not _CONSUMER_MISSING:
                raise RecordError('unresolved consumer '+stage+' assertions '+cid)
            # A whole-projection prose binding uses the table's actual fields, never the prose or its flag.
            ordinary[stage] = {}
            for field in fields:
                path = _consumer_field_path(typed,field)
                parent = ordinary[stage]
                for key in path[:-1]:
                    parent = parent.setdefault(key,{})
                parent[path[-1]] = copy.deepcopy(field[stage])
            raw_stages[stage] = ordinary[stage]
            continue
        if not raw:
            raise RecordError('empty consumer '+stage+' assertions '+cid)
        with _consumer_source_errors(row):
            resolved = (resolver.value(raw,row,stage=stage.upper())
                        if row.get('section')!='E' and resolver is not None else raw)
        if type(resolved) is not dict or not resolved:
            raise RecordError('unresolved consumer '+stage+' assertions '+cid)
        raw_stages[stage] = resolved
        ordinary[stage] = copy.deepcopy(resolved)
        for field in fields:
            path = _consumer_field_path(typed,field)
            have = _consumer_source_at(resolved,path)
            if have is _CONSUMER_MISSING:
                continue  # An emitted-only typed field creates no ordinary assertion.
            original = _consumer_raw_source_at(raw,path,row,resolver,stage)
            if original is _CONSUMER_MISSING:
                raise RecordError('ambiguous consumer source binding '+cid+' '+stage+' '+field['name'])
            if not _consumer_source_overlap(original,have,field[stage],row,reader,resolver,stage,
                                            {'observations':resolved},path):
                raise RecordError('consumer source conflict '+cid+' '+stage+' '+field['name'])
            if not _same(_consumer_source_at(ordinary[stage],path[:-1]),{'$absent':True}):
                _replace_pointer(ordinary[stage],path,_consumer_asserted_projection(have,field[stage]))

    def contains_predicate(value):
        if type(value) is dict:
            return _consumer_predicate_use(value) or any(contains_predicate(child) for child in value.values())
        return type(value) is list and any(contains_predicate(child) for child in value)

    undecidable = []

    def unresolved(path, reason):
        undecidable.append((path,reason))
        return False

    def finish(changed):
        if not changed and undecidable:
            path,reason = undecidable[0]
            raise RecordError('ambiguous consumer '+reason+' '+cid+' '+repr(path))
        return changed

    def changed_after(before, after, path=()):
        if _same(before,after):
            return False
        if (type(before) is dict and type(after) is dict and before and after and
            '$absent' not in before and '$absent' not in after and
            not _consumer_predicate_use(before) and not _consumer_predicate_use(after)):
            changed = False
            for key,value in after.items():
                if key not in before:
                    raise RecordError('missing consumer BEFORE assertion '+cid+' '+repr(path+(key,)))
                changed = changed_after(before[key],value,path+(key,)) or changed
            return changed
        if type(before) is list and type(after) is list and len(before)==len(after):
            changed = False
            for index,(old,new) in enumerate(zip(before,after)):
                changed = changed_after(old,new,path+(index,)) or changed
            return changed
        before_predicate,after_predicate = _consumer_predicate_use(before),_consumer_predicate_use(after)
        if before_predicate or after_predicate:
            if reader is None or (before_predicate and after_predicate):
                return unresolved(path,'predicate assertions')
            predicate,literal = (before,after) if before_predicate else (after,before)
            if type(literal) in (dict,list) and not _same(literal,{'$absent':True}):
                return unresolved(path,'predicate subtree')
            source_stage = 'after' if before_predicate else 'before'
            with _consumer_source_errors(row):
                differences = list(reader.compare(predicate,literal,{'observations':ordinary[source_stage]}))
            if after_predicate or differences:
                return bool(differences)
            return unresolved(path,'predicate assertions')
        if contains_predicate(before) or contains_predicate(after):
            return unresolved(path,'predicate subtree')
        return True

    if declaration is not _CONSUMER_MISSING:
        changed = False
        for name in declaration:
            if name not in ordinary['after'] or name not in ordinary['before']:
                raise RecordError('unresolved consumer changed_fields '+cid+' '+name)
            pending = len(undecidable)
            field_changed = changed_after(ordinary['before'][name],ordinary['after'][name],(name,))
            if not field_changed and len(undecidable)==pending:
                raise RecordError('unchanged consumer changed_fields '+cid+' '+name)
            changed = field_changed or changed
        if not declaration and changed_after(raw_stages['before'],raw_stages['after']):
            raise RecordError('consumer source conflict '+cid+' empty changed_fields')
        return finish(changed)
    return finish(changed_after(ordinary['before'],ordinary['after']))


def _consumer_resolve(authorities, stage, junits=None):
    """Resolve captured values, or return (None, changes) for a source-only census without JUnit."""
    with tempfile.TemporaryDirectory(prefix='rocqchk-consumer-') as directory:
        root = Path(directory)
        with _consumer_checker(authorities,root) as (checker,builder):
            def source_changes():
                resolver = checker.Resolver(authorities['symbols'])
                typed = {r['case_id']:r for r in authorities['table']['rows']}
                changes = {}
                for row in authorities['proposed']['cases']+authorities['supplement']['cases']:
                    cid = row['node']+'['+row['case']+']'
                    changes[cid] = _consumer_changed(row,typed.get(cid),resolver,checker)
                return changes
            if junits is None:
                return None,source_changes()
            paths = []
            for group,raw in junits.items():
                path = root/(group+'.xml')
                path.write_bytes(raw)
                paths.append((group,path))
            checker.select_junits = builder.select_junits = lambda:paths
            builder.all_rows.cache_clear()
            # The strict reader above owns XML/JSON parsing, including duplicate keys and NaN.
            def emitted(path):
                for row in _consumer_junit(_bytes(path),str(path)):
                    yield None,row['scanner_observed'],row['status']
            checker.emitted_records = builder.emitted_records = emitted
            sys.argv = ['resolve_check.py','--expectations',str(root/'expectations.json'),
                        '--inventory',str(root/'leaves.json'),'--output-dir',str(root),'--stage',stage]
            stdout,stderr = io.StringIO(),io.StringIO()
            with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
                status = checker.main()
            result = _json(_bytes(root/'resolve-results.json'),'fresh resolve-results.json')
            result['reader_exit_status'] = status
            result['reader_stdout'],result['reader_stderr'] = stdout.getvalue(),stderr.getvalue()
            return result,source_changes()


def _consumer_resolution_findings(result):
    findings = []
    for key in ('reader_exit_status','exit_status'):
        if type(result[key]) is not int or result[key]!=0:
            findings.append('consumer checker '+key+' '+str(result[key]))
    binding = result['binding']
    for key in ('failures','unbound'):
        if type(binding[key]) is not list:
            raise RecordError('malformed consumer binding '+key)
        if binding[key]:
            findings.append('consumer binding '+key+' '+str(len(binding[key])))
    if type(result['table_lint']) is not dict:
        raise RecordError('malformed consumer table_lint')
    if any(result['table_lint'].values()):
        findings.append('consumer table_lint')
    for key in ('mismatch_groups','not_emitted_at_seal3','unbound_emitted_keys'):
        if type(result[key]) is not list:
            raise RecordError('malformed consumer checker '+key)
        if result[key]:
            findings.append('consumer '+key+' '+str(len(result[key])))
    if result['unobserved_rows']!={}:
        findings.append('consumer unobserved_rows')
    totals = collections.Counter()
    for counts in result['per_section'].values():
        totals.update({key:counts.get(key,0) for key in
                       ('typed_fields_equal','typed_fields_mismatching','typed_fields_not_emitted')})
    if totals['typed_fields_equal']!=CONSUMER_TYPED_FIELDS:
        findings.append('consumer typed_fields_equal '+str(totals['typed_fields_equal']))
    for key in ('typed_fields_mismatching','typed_fields_not_emitted'):
        if totals[key]!=0:
            findings.append('consumer '+key+' '+str(totals[key]))
    return findings


def _consumer_packet_stage(authorities, population, stage, commit, binaries, harness, producer, files,
                           profile=CONSUMER_PROFILES['seal8']):
    findings,proposed_ids,control_ids = [],[],[]
    counts = dict(proposed={},existing={},sections={},cohorts={},statuses={})
    status_counts,section_counts,cohort_counts = collections.Counter(),collections.Counter(),collections.Counter()
    pending = []
    for group in CONSUMER_PROPOSED_COUNTS:
        rows = _consumer_junit(files[group],group+'.xml')
        counts['proposed'][group] = len(rows)
        if len(rows)!=CONSUMER_PROPOSED_COUNTS[group]:
            findings.append('consumer environment count '+group)
        for native in rows:
            payload = native['scanner_observed']
            cid = payload.get('case_id') if isinstance(payload,dict) else None
            if type(cid) is not str:
                findings.append('consumer-observation-missing '+native['collected_id'])
                continue
            proposed_ids.append(cid)
            row = population['rows'].get(cid)
            if row is None:
                continue
            section_counts[row['section']] += 1
            cohort_counts[population['cohorts'][cid]] += 1
            status_counts[native['status']] += 1
            if population['node_groups'][row['node']]!=group:
                findings.append(cid+' group')
            if native['collected_id']!=_consumer_junit_id(row['node'],row['case']):
                findings.append(cid+' JUnit identity')
            expected = dict(case_id=cid,producer_sha=producer,consumer_sha=commit,harness_sha256=harness,
                            binary_sha256=_consumer_binaries(row,group,binaries))
            findings += [cid+' '+f for f in _scanner_observation_identity_findings(payload,expected)]
            pending.append((cid,native))
    findings += _inventory('consumer proposed',proposed_ids,list(population['rows']))
    for group,required in CONSUMER_CONTROL_COUNTS.items():
        rows = _consumer_junit(files[group],group+'.xml')
        counts['existing'][group] = len(rows)
        if len(rows)!=required:
            findings.append('consumer existing environment count '+group)
        for native in rows:
            control_ids.append(native['collected_id'])
            if native['status']!='passed':
                findings.append('consumer control '+native['collected_id']+' '+native['status'])
    findings += _inventory('consumer existing controls',control_ids,list(population['controls']))
    counts.update(sections=dict(section_counts),cohorts=dict(cohort_counts),statuses=dict(status_counts))
    if findings:
        return dict(verdict='FAIL',commit=commit,counts=counts,findings=findings,resolution=None)
    result,changes = _consumer_resolve(authorities,'before' if stage=='baseline' else 'after',
                                     {g:files[g] for g in CONSUMER_PROPOSED_COUNTS})
    findings += _consumer_resolution_findings(result)
    for cid,native in pending:
        status = native['status']
        wanted = 'failed' if stage=='baseline' and changes[cid] else 'passed'
        if status!=wanted:
            findings.append('consumer '+stage+' status '+cid+': expected '+wanted+', observed '+status)
        elif (stage=='baseline' and wanted=='failed' and
              not _consumer_intended_failure(population['rows'][cid],native,profile)):
            findings.append('consumer baseline unintended failure '+cid)
    counts.update(sections=dict(section_counts),cohorts=dict(cohort_counts),statuses=dict(status_counts),
                  changed=sum(changes.values()),preserved=len(changes)-sum(changes.values()),
                  typed_fields_equal=sum(s.get('typed_fields_equal',0) for s in result['per_section'].values()))
    return dict(verdict='FAIL' if findings else 'PASS',commit=commit,counts=counts,findings=findings,
                resolution=result)


def _consumer_descriptors(pins):
    """Member names of the seal and the BEFORE/AFTER descriptors: seal12 and seal13 keep their stage parameters at
    execution-profile/<stage>/params.json of their seal archive; every other profile uses the legacy names."""
    archive = pins['seal_archive']
    return archive['descriptors'] if archive is not None and 'descriptors' in archive else CONSUMER_PACKET_DESCRIPTORS


def _consumer_packet_members(raw, pins, sealed_raw=None):
    """Return (members, sealed, summary, paired), deciding the paired-run rules once for this packet.

    Legacy profiles keep their descriptors inside the packet: sealed is members; summary and paired are None.
    seal11, seal12 and seal13 read their descriptors, seal12 and seal13 their build records and seal13 its sealed
    manifest indexes, only from the seal archive. Their summary is returned as bytes so parsing still follows
    identity/seal validation, preserving error precedence. Both raw archives have already been authenticated by
    the caller.
    """
    archive = pins['seal_archive']
    paired = None if archive is None else pins['paired_run']
    required = CONSUMER_PACKET_DESCRIPTORS if archive is None else (archive['packet_summary'],)
    filenames = {g+'.xml' for g in (*CONSUMER_PROPOSED_COUNTS,*CONSUMER_CONTROL_COUNTS)}
    evidence = () if paired is None else _consumer_paired_evidence(paired)
    if paired is not None:
        filenames |= {paired['run_record'],paired['location']['junit'],paired['location']['wrapper_junit']}
    selected = lambda n:(n in required or n in evidence or
                         (any(n.startswith(p) for p in pins['stage_dirs'].values()) and Path(n).name in filenames))
    members = _consumer_archive(raw,'consumer packet',select=selected)
    for name in required:
        _consumer_member(members,name,'packet')
    if archive is None:
        return members,members,None,paired
    descriptors = _consumer_descriptors(pins)
    records = ({member for stage in archive['build_records'].values() for member,_ in stage.values()}
               if 'build_records' in archive else set())
    indexes = paired['manifest_indexes'] if 'manifest_indexes' in paired else ()
    sealed = _consumer_archive(sealed_raw,'consumer seal archive',select=lambda n:(
        n in descriptors or n in records or n in indexes or n in (paired['manifests'],paired['location']['overlay']) or
        (Path(n).parent.parent.as_posix()==paired['manifest_dir'] and n.endswith('.yaml'))))
    for name in descriptors:
        _consumer_member(sealed,name,'seal archive')
    return members,sealed,members[archive['packet_summary']],paired


def validate_consumer_packet(packet_path, rosters_path, supplement_path, bundle_path,
                             before_base=_CONSUMER_MISSING, after_head=_CONSUMER_MISSING,
                             producer_sha=F, out_dir=None, packet_sha256=_CONSUMER_MISSING,
                             packet_bytes=_CONSUMER_MISSING, profile='seal8', seal_path=None,
                             seal_sha256=_CONSUMER_MISSING, seal_bytes=_CONSUMER_MISSING, carry_path=None,
                             carry_sha256=_CONSUMER_MISSING, carry_bytes=_CONSUMER_MISSING):
    """Read the explicitly selected consumer profile, defaulting to historical seal8.

    Return one report with an exit_code: 0 accepted pair, 1 semantic findings,
    2 read/authentication/setup error. Packet summaries never supply a deciding value.
    seal11, seal12 and seal13 read their seal and stage parameters from the pinned seal archive at seal_path;
    every other profile reads them from the packet and refuses a seal archive. A profile with a carry
    pin (seal12) refuses the carried final head as after_head, and only that profile reads carry_path:
    the carry record, authenticated by its pinned bytes and SHA-256 and never parsed. Only an
    accepted report with that record names the final consumer head, beside the record it was
    authenticated as; every other report of that profile names none.
    """
    report = dict(profile=profile,authority_hashes={},packet_sha256=None,full_c_comparison='separate-awaiting-candidate-C',
                  baseline=dict(verdict='FAIL',commit=None,counts={},findings=[]),
                  repair=dict(verdict='FAIL',commit=None,counts={},findings=[]),findings=[],exit_code=2)
    try:
        if type(profile) is not str or profile not in CONSUMER_PROFILES:
            raise RecordError('unknown consumer profile '+str(profile))
        pins = CONSUMER_PROFILES[profile]
        if before_base is _CONSUMER_MISSING:
            before_base = pins['before_base']
        if after_head is _CONSUMER_MISSING:
            after_head = pins['after_head']
        if packet_sha256 is _CONSUMER_MISSING:
            packet_sha256 = pins['packet_sha256']
        if packet_bytes is _CONSUMER_MISSING:
            packet_bytes = pins['packet_bytes']
        archive = pins['seal_archive']
        carry = pins['carry'] if 'carry' in pins else None
        if carry is None:
            if carry_path is not None or carry_sha256 is not _CONSUMER_MISSING or carry_bytes is not _CONSUMER_MISSING:
                raise RecordError('consumer '+profile+' reads no carry record')
        else:
            report.update(final_consumer_head=None,carry=None)
            if carry_path is None and (carry_sha256 is not _CONSUMER_MISSING or carry_bytes is not _CONSUMER_MISSING):
                raise RecordError('consumer '+profile+' carry pin overrides need a carry record')
            if carry_sha256 is _CONSUMER_MISSING:
                carry_sha256 = carry['sha256']
            if carry_bytes is _CONSUMER_MISSING:
                carry_bytes = carry['bytes']
        if archive is None:
            if seal_path is not None or seal_sha256 is not _CONSUMER_MISSING or seal_bytes is not _CONSUMER_MISSING:
                raise RecordError('consumer '+profile+' reads no seal archive')
        else:
            if seal_path is None:
                raise RecordError('consumer '+profile+' requires a seal archive')
            if seal_sha256 is _CONSUMER_MISSING:
                seal_sha256 = archive['sha256']
            if seal_bytes is _CONSUMER_MISSING:
                seal_bytes = archive['bytes']
        if (not _consumer_hex(before_base,40) or not _consumer_hex(producer_sha,40) or
            not _consumer_hex(after_head,40)):
            raise RecordError('consumer expected commit must be 40 lowercase hex')
        if carry is not None and after_head==carry['final_head']:
            raise RecordError('consumer '+profile+' after head '+after_head+' is the carried final head, not an execution head')
        authorities = authenticate_consumer_authorities(rosters_path,supplement_path,bundle_path)
        report['authority_hashes'] = authorities['authority_hashes']
        population = _consumer_population(authorities)
        raw = _bytes(packet_path)
        if type(packet_bytes) is not int or packet_bytes<=0 or not _consumer_hex(packet_sha256,64):
            raise RecordError('consumer expected packet descriptor')
        _consumer_digest(raw,packet_bytes,packet_sha256,'consumer packet')
        report['packet_sha256'] = sha256(raw)
        sealed_raw = None
        if archive is not None:
            sealed_raw = _bytes(seal_path)
            if type(seal_bytes) is not int or seal_bytes<=0 or not _consumer_hex(seal_sha256,64):
                raise RecordError('consumer expected seal archive descriptor')
            _consumer_digest(sealed_raw,seal_bytes,seal_sha256,'consumer seal archive')
            report['seal_archive_sha256'] = sha256(sealed_raw)
        carried = None
        if carry is not None and carry_path is not None:
            carry_raw = _bytes(carry_path)
            if type(carry_bytes) is not int or carry_bytes<=0 or not _consumer_hex(carry_sha256,64):
                raise RecordError('consumer expected carry record descriptor')
            _consumer_digest(carry_raw,carry_bytes,carry_sha256,'consumer carry record')
            carried = dict(ref=carry['ref'],bytes=len(carry_raw),sha256=sha256(carry_raw),from_head=carry['from_head'])
        members,sealed,summary,paired = _consumer_packet_members(raw,pins,sealed_raw)
        seal,before,after = (_json(sealed[n],n) for n in _consumer_descriptors(pins))
        identities = {
         'baseline':_consumer_stage_identity(before,'before',before_base,after_head,pins),
         'repair':_consumer_stage_identity(after,'after',before_base,after_head,pins)}
        _consumer_seal(seal,before,after,pins)
        if seal['consumer_head']!=after['commit']:
            raise RecordError('consumer seal AFTER head mismatch')
        if archive is not None and 'build_records' in archive:
            _consumer_build_records(sealed,before,after,archive['build_records'],pins['seal_checker'])
        if summary is not None:
            summary = _json(summary,archive['packet_summary'])
            _consumer_seal_archive_summary(summary,report['seal_archive_sha256'],seal,before,after,pins)
        stage_files = {}
        stage_dirs = pins['stage_dirs']
        for stage,prefix in stage_dirs.items():
            stage_files[stage] = {}
            for group in (*CONSUMER_PROPOSED_COUNTS,*CONSUMER_CONTROL_COUNTS):
                matches = [raw for name,raw in members.items() if name.startswith(prefix) and Path(name).name==group+'.xml']
                if len(matches)!=1:
                    raise RecordError('consumer '+stage+' requires exactly one '+group+'.xml')
                stage_files[stage][group] = matches[0]
        if paired is not None:
            # After the stage files, so that a missing stage file is reported before the run evidence.
            _consumer_paired_run(members,sealed,summary,before,after,stage_dirs,paired,seal)
        for stage,(commit,binaries) in identities.items():
            report[stage]['commit'] = commit
            try:
                report[stage] = _consumer_packet_stage(authorities,population,stage,commit,binaries,
                                                      seal['harness_sha256'],producer_sha,stage_files[stage],pins)
            except READ_ERRORS as exc:
                report[stage]['findings'].append('READ ERROR '+str(exc))
        read_error = any(f.startswith('READ ERROR ') for s in stage_dirs for f in report[s]['findings'])
        report['exit_code'] = 2 if read_error else (0 if all(report[s]['verdict']=='PASS' for s in stage_dirs) else 1)
        if carried is not None and report['exit_code']==0:
            # The carry names the final head only; every observation above bound a18dc6a9's own captures.
            report.update(final_consumer_head=carry['final_head'],carry=carried)
    except READ_ERRORS as exc:
        report['findings'].append('READ ERROR '+str(exc))
    if out_dir is not None:
        try:
            destination = Path(out_dir)
            destination.mkdir(parents=True,exist_ok=True)
            with tempfile.NamedTemporaryFile(mode='w',dir=destination,prefix='.consumer-packet-',delete=False) as stream:
                temporary = Path(stream.name)
                try:
                    json.dump(report,stream,indent=2,sort_keys=True)
                    stream.write('\n')
                except BaseException:
                    temporary.unlink()
                    raise
            try:
                temporary.replace(destination/'consumer-packet-report.json')
            finally:
                temporary.unlink(missing_ok=True)
        except OSError as exc:
            report['findings'].append('READ ERROR report output '+str(exc))
            report['exit_code'] = 2
            if report.get('final_consumer_head') is not None:
                report.update(final_consumer_head=None,carry=None)
    return report


def published_identity_findings(commit, tag, tag_refs, branch_ref, expected):
    findings = []
    if commit.get('sha')!=expected['A'] or commit.get('verification',{}).get('verified') is not True:
        findings.append('commit-unverified')
    if commit.get('tree',{}).get('sha')!=expected['tree']:
        findings.append('tree-mismatch')
    if [r.get('sha') for r in commit.get('parents',[])]!=expected['parents']:
        findings.append('parent-reordered')
    refs = [r for r in tag_refs if r.get('ref')=='refs/tags/'+expected['tag']]
    if len(refs)!=1 or refs[0].get('object',{}).get('type')!='tag':
        findings.append('lightweight-tag')
    elif refs[0]['object'].get('sha')!=tag.get('sha'):
        findings.append('tag-object')
    if tag.get('object',{}).get('sha')!=expected['A'] or tag.get('object',{}).get('type')!='commit':
        findings.append('tag-wrong-target')
    if tag.get('verification',{}).get('verified') is not False or tag.get('verification',{}).get('reason')!='unsigned':
        findings.append('signed-tag')
    if branch_ref.get('ref')!='refs/heads/'+expected['branch'] or branch_ref.get('object',{}).get('sha')!=expected['A']:
        findings.append('branch-wrong-target')
    return findings


ACCEPTED_C_FIELDS = frozenset(('C','C_tree','C_parents','whole_suite_receipt'))


def validate_published_identity(facts, expected):
    """Published A: verified, branch=A, unsigned annotated tag on A, tree/ordered parents of the ACCEPTED C.

    accepted_c is the C/tree/parents evidence that the selected S_acc receipt binds. It must name the
    independently expected whole_suite_receipt and C identities; neither a caller's tree nor S_impl decides.
    A's parents must also be release_parents(H): its direct parent 38 is the true merge edge to the required
    BET-2571 member, so a 38-parent, fork-merge or cherry-pick vector fails even where every record agrees.
    """
    row = facts.get('published_identity',{})
    findings = []
    if row.get('commit')!=expected['A'] or row.get('verification',{}).get('verified') is not True:
        findings.append('commit-unverified')
    accepted = facts.get('accepted_c')
    receipt = expected.get('whole_suite_receipt')
    if (type(accepted) is not dict or set(accepted)!=ACCEPTED_C_FIELDS or not _immutable_descriptor(receipt) or
            not _same(accepted['whole_suite_receipt'],receipt) or
            any(not _same(accepted[key],expected.get(key)) for key in ('C','C_tree','C_parents'))):
        findings.append('published-accepted-c-evidence: no accepted C bound to the selected S_acc receipt')
        accepted = {}
    if row.get('tree') is None or row.get('tree')!=accepted.get('C_tree'):
        findings.append('published-tree-not-accepted-c')
    if row.get('parents') is None or row.get('parents')!=accepted.get('C_parents'):
        findings.append('published-parents-not-accepted-c')
    if row.get('parents')!=release_parents(expected['H']):
        findings.append('vm-published-ancestry published A parents are not release_parents(H) with the direct '
                        'BET-2571 member edge')
    if row.get('branch_target')!=expected['A']:
        findings.append('branch-wrong-target')
    if row.get('tag_target')!=expected['A'] or row.get('tag_type')!='tag' or row.get('tag_signature')!='unsigned':
        findings.append('tag-wrong-target')
    return findings


def validate_pointer_boundary(facts, expected):
    row = facts.get('pointer',{})
    findings = []
    if row.get('child_writes')!=[]:
        findings.append('pointer-written-by-child')
    for write in row.get('later_writes',[]):
        if write.get('owner')!='BET-2240' or write.get('target')!=expected['A']:
            findings.append('pointer-writer-missing')
    return findings


def validate_adoption_handoff(facts, expected):
    row = facts.get('handoff')
    if not isinstance(row,dict):
        return ['handoff-missing']
    findings = []
    if row.get('issue')!='BET-2240' or not all(row.get(k) for k in ('A','H','C','tag','diff','carriage','provenance')):
        findings.append('handoff-missing')
    if row.get('mentions')!=['BET-2240:architect','BET-790:architect']:
        findings.append('handoff-mention-missing')
    if any(row.get(k)!=expected[k] for k in ('A','H','C')):
        findings.append('handoff-release-misbound')
    return findings


# Plan v40 lines 1432-1462: one completed four-link notice per original child, each its own receipt.
RECONCILIATION_NOTICES = {
    'BET-2469':dict(letter='F',member=F,pr=26,
                    roles=('role:legion-bet-bet-2469-architect','role:legion-bet-bet-790-architect')),
    'BET-2483':dict(letter='G',member=G,pr=27,
                    roles=('role:legion-bet-bet-2483-architect','role:legion-bet-bet-790-architect'))}
RECONCILIATION_CONTROLS = ('reconciliation-missing-bet2469','reconciliation-missing-bet2483',
    'reconciliation-port-labelled-pr26','reconciliation-port-labelled-pr27','reconciliation-second-notice-changed',
    'reconciliation-second-notice-deleted','reconciliation-wrong-child','reconciliation-wrong-notice',
    'reconciliation-second-semantic-missing')
NOTICE_INPUT_CONTROLS = ('notice-self-judged','notice-image-input-missing','notice-image-input-late',
                         'notice-image-input-wrong')
NOTICE_FIELDS = frozenset(('comment','body_sha256','comment_sha256','original_pr','port_pr','publication',
                           'image_observation','semantic_check'))
NOTICE_OBSERVATION_FIELDS = frozenset(('sha256','status','digest','built_from','authoritative_branch'))
NOTICE_JUDGMENT_FIELDS = frozenset(('issue','member_tip','comment_id','body_sha256','writer',
                                    'image_observation_sha256','H','A','I','session','author','verdict'))
PROVENANCE_BLOCK = re.compile(r'```rocq-release-provenance\n(.*?)\n```',re.S)


def _rebind_notice(notice, body=None):
    """Mutation helper: refresh a receipt's transport digests to its current native comment.

    With body, the completed body is replaced and every binding of that body (the completion command's
    body input and the judgment) follows it, so the planted content, not a stale digest, decides.
    """
    comment = notice['comment']['comment']
    if body is not None:
        old,new = sha256(comment['body'].encode()),sha256(body.encode())
        comment['body'] = body
        inputs = notice['publication']['inputs']
        for path,digest in list(inputs.items()):
            if digest==old:
                inputs[path] = new
        notice['semantic_check']['body_sha256'] = new
    notice['body_sha256'] = sha256(comment['body'].encode())
    notice['comment_sha256'] = sha256(json.dumps(notice['comment'],sort_keys=True).encode())


def notice_publication_findings(child, publication, comment):
    """Bind a completed body to its actual Dispatch create/edit command and returned comment identity."""
    def failed(detail, code='reconciliation-publication'):
        return ['%s %s: %s' % (code,child,detail)]
    if type(publication) is not dict:
        return failed('no successful native Dispatch completion command record')
    argv,inputs,cwd = publication.get('argv'),publication.get('inputs'),publication.get('cwd')
    if (type(argv) is not list or len(argv)<2 or any(type(arg) is not str for arg in argv) or
            Path(argv[0]).name!='dispatch' or type(publication.get('exit')) is not int or publication['exit']!=0 or
            type(publication.get('stdout')) is not str or type(inputs) is not dict or
            any(type(k) is not str or not _identity_type_ok('source_sha256',v) for k,v in inputs.items()) or
            type(cwd) is not str or not cwd):
        return failed('no successful native Dispatch completion command record')
    operation = argv[1]
    if operation not in ('comment','edit-comment'):
        return failed('the captured Dispatch operation does not publish a comment body')
    # The recorder retains a body file (not stdin). Inline --body is also unambiguous and binds its own bytes.
    target_flag = '--issue' if operation=='comment' else '--comment'
    options = argv[2:]
    if (len(options)%2 or any(options[i] not in (target_flag,'--body-file','--body') for i in range(0,len(options),2)) or
            options.count(target_flag)!=1 or options.count('--body-file')+options.count('--body')!=1):
        return failed('ambiguous/unsupported completion target or body arguments')
    target = _argv_value(argv,target_flag)
    identifier = comment.get('id')
    if type(identifier) is not str or not identifier:
        return failed('the receipt has no current comment ID')
    if operation=='comment':
        if target not in (child,'dispatch://'+child):
            return failed('the publication targets another issue')
        returned = re.findall(r'^Posted comment ([A-Za-z0-9_-]+)(?=[. \n]|$)',publication.get('stdout',''),re.M)
        if returned!=[identifier]:
            return failed('the publication did not return this comment ID')
    else:
        if target not in (identifier,'dispatch://%s/comment/%s' % (child,identifier)):
            return failed('the publication targets another issue/comment')
        returned = re.findall(r'^Edited comment (\S+) on (BET-[0-9]+)\.$',publication.get('stdout',''),re.M)
        if returned!=[(identifier,child)]:
            return failed('the publication did not return this issue and comment ID')
    body = comment.get('body')
    digest = sha256(body.encode()) if type(body) is str else None
    body_file = _argv_value(argv,'--body-file')
    if body_file=='-':
        return failed('stdin has no retained selected body file')
    selected = (inputs.get(_recorded_path(cwd,body_file)) if body_file is not None else
                sha256(_argv_value(argv,'--body').encode()))
    if selected!=digest:
        return failed('the selected publication body is not this current body','reconciliation-notice-changed')
    return []


def reconciliation_notice_findings(child, notice, expected):
    """One original child's completed four-link notice receipt. Each finding is '<code> <child>: <detail>'.

    The receipt binds the CURRENT native comment (body, /comment/author, role mentions, deletion), its one
    provenance block, the actual original and port pull request records, the completion command's record.py
    argv/exit/pre-command inputs (that exact body and a positive current-image observation of the same I)
    and the independent k3 tester judgment of that exact body. A later edit or deletion invalidates only
    this receipt. No after_image flag or timestamp is ordering proof; a correct original-PR mention is legal.
    """
    want = RECONCILIATION_NOTICES[child]
    member = want['member']
    H,A,I = expected['H'],expected['A'],expected['I']
    findings = []
    def fail(code, detail):
        findings.append('%s %s: %s' % (code,child,detail))
    if type(notice) is not dict:
        fail('reconciliation-missing','no completed four-link notice receipt')
        return findings
    if set(notice)!=NOTICE_FIELDS:
        fail('reconciliation-malformed','receipt fields '+', '.join(sorted(set(notice)^NOTICE_FIELDS)))
    response = notice.get('comment')
    comment = response.get('comment') if type(response) is dict else None
    if type(comment) is not dict:
        fail('reconciliation-missing','no native Dispatch comment response')
        return findings
    body = comment.get('body')
    if type(body) is not str:
        fail('reconciliation-malformed','comment body')
        body = ''
    current = sha256(body.encode())
    if (notice.get('body_sha256')!=current or
            notice.get('comment_sha256')!=sha256(json.dumps(response,sort_keys=True).encode())):
        fail('reconciliation-body-authentication','transport digests are not the current native comment')
    if comment.get('issue_key')!=child:
        fail('reconciliation-wrong-child','the notice is on '+str(comment.get('issue_key')))
    if comment.get('deleted_at') is not None or comment.get('deleted_by') is not None:
        fail('reconciliation-notice-deleted','comment %s was deleted' % comment.get('id'))
    author = comment.get('author')
    writer = (type(author) is dict and author.get('kind')=='session' and type(author.get('id')) is str and
              bool(author['id']))
    if not writer:
        fail('reconciliation-writer','native /comment/author is not a session')
    mentions = comment.get('mentions')
    targets = ([m['target'] for m in mentions if type(m) is dict and type(m.get('target')) is str]
               if type(mentions) is list else [])
    if type(mentions) is not list or len(targets)!=len(mentions) or sorted(targets)!=sorted(want['roles']):
        fail('reconciliation-mentions','role mentions %s, required %s' % (targets,list(want['roles'])))
    blocks = PROVENANCE_BLOCK.findall(body)
    block = None
    if len(blocks)!=1:
        fail('reconciliation-provenance','%d rocq-release-provenance blocks, required 1' % len(blocks))
    else:
        try:
            block = _json(blocks[0],'rocq-release-provenance')
        except RecordError as exc:
            fail('reconciliation-provenance',exc.reason)
    if block is not None and type(block) is not dict:
        fail('reconciliation-provenance','the block is not an object')
        block = None
    if block is not None:
        fields = {'schema_version',want['letter'],'H','A','I','claims','links','separate_original_acceptance_required'}
        if set(block)!=fields:
            fail('reconciliation-provenance','block fields '+', '.join(sorted(set(block)^fields)))
        if type(block.get('schema_version')) is not int or block['schema_version']!=1:
            fail('reconciliation-provenance','unknown schema_version '+repr(block.get('schema_version')))
        if block.get(want['letter'])!=member:
            fail('reconciliation-wrong-child','original member %s, required %s' % (block.get(want['letter']),member))
        if H in (F,G):
            fail('reconciliation-chain','port H %s is an original member tip' % H)
        for key,value in (('H',H),('A',A)):
            if block.get(key)!=value:
                fail('reconciliation-chain','%s %s' % (key,block.get(key)))
        if block.get('I') is None:
            fail('reconciliation-wrong-notice','a source-only notice without the promoted image I')
        elif block.get('I')!=I:
            fail('reconciliation-chain','I %s' % block.get('I'))
        if block.get('links')!=[[member,H],[H,A],[A,I]]:
            fail('reconciliation-chain','links are not %s->H->A->I' % want['letter'])
        claims = block.get('claims')
        if type(claims) is not list or any(type(claim) is not dict for claim in claims):
            fail('reconciliation-provenance','claims are not a list of objects')
            claims = []
        forbidden = [claim for claim in claims if claim.get('subject')==H and claim.get('relation')=='is_commit_of'
                     and claim.get('object') in ('sjawhar/rocq#26','sjawhar/rocq#27')]
        for claim in forbidden:
            fail('port-labelled-original-pr','H is claimed as a commit of '+claim['object'])
        number = expected['port_pr']['number']
        wanted = [{'subject':member,'relation':'is_commit_of','object':'sjawhar/rocq#%d' % want['pr']},
                  {'subject':H,'relation':'is_commit_of','object':'sjawhar/rocq#'+str(number)},
                  {'subject':H,'relation':'ports','object':member}]
        problems = _inventory('claims',[json.dumps(claim,sort_keys=True) for claim in claims if claim not in forbidden],
                              [json.dumps(claim,sort_keys=True) for claim in wanted])
        if problems:
            fail('reconciliation-claims','; '.join(problems))
        if block.get('separate_original_acceptance_required') is not True:
            fail('original-reconciliation-waived','the closure limit is not retained')
    original = notice.get('original_pr')
    if (type(original) is not dict or original.get('number')!=want['pr'] or original.get('headRefOid')!=member or
            original.get('state')!='MERGED'):
        fail('reconciliation-original-pr','sjawhar/rocq#%d must be the merged pull request at %s' % (want['pr'],member))
    port,bound = notice.get('port_pr'),expected['port_pr']
    if (type(port) is not dict or port.get('number')!=bound['number'] or port.get('number') in (26,27) or
            port.get('headRefOid')!=H or port.get('headRefName')!=bound['branch']):
        fail('reconciliation-port-pr','the actual port PR record must be #%s at H on %s' % (bound['number'],bound['branch']))
    publication = notice.get('publication')
    inputs = publication.get('inputs') if type(publication) is dict else None
    findings += notice_publication_findings(child,publication,comment)
    inputs = inputs if type(inputs) is dict else {}
    digests = {digest for digest in inputs.values() if type(digest) is str}
    observation = notice.get('image_observation')
    if (type(observation) is not dict or set(observation)!=NOTICE_OBSERVATION_FIELDS or
            not _identity_type_ok('source_sha256',observation.get('sha256'))):
        fail('notice-image-input-missing','no authenticated current-image observation record')
        observation = None
    elif observation['sha256'] not in digests:
        fail('notice-image-input-missing','observation %s is not a pre-command input of the completion'
             % observation['sha256'])
    if observation is not None:
        if observation.get('status')!='current':
            fail('notice-image-input-late','the completion consumed image status %s, before a positive current I'
                 % observation.get('status'))
        elif observation.get('digest')!=I or observation.get('authoritative_branch')!='main':
            fail('notice-image-input-wrong','the completion consumed %s on %s, not current I on main'
                 % (observation.get('digest'),observation.get('authoritative_branch')))
    judgment = notice.get('semantic_check')
    if type(judgment) is not dict:
        fail('reconciliation-semantic-missing','no independent current-body judgment of this notice')
        return findings
    if set(judgment)!=NOTICE_JUDGMENT_FIELDS:
        fail('reconciliation-semantic-malformed','judgment fields '+', '.join(sorted(set(judgment)^NOTICE_JUDGMENT_FIELDS)))
    if judgment.get('issue')!=child or judgment.get('member_tip')!=member:
        fail('reconciliation-wrong-child','the judgment names %s at %s' % (judgment.get('issue'),judgment.get('member_tip')))
    if judgment.get('comment_id')!=comment.get('id'):
        fail('reconciliation-wrong-notice','the judgment names comment %s, the receipt %s'
             % (judgment.get('comment_id'),comment.get('id')))
    elif judgment.get('body_sha256')!=current:
        fail('reconciliation-notice-changed','the judged body %s is not the current body %s'
             % (judgment.get('body_sha256'),current))
    if not writer or not _same(judgment.get('writer'),{'kind':'session','id':author['id']}):
        fail('reconciliation-writer','the judgment does not repeat the native comment author')
    if observation is not None and judgment.get('image_observation_sha256')!=observation['sha256']:
        fail('notice-image-input-wrong','the judgment binds another image observation')
    for key,value in (('H',H),('A',A),('I',I)):
        if judgment.get(key)!=value:
            fail('reconciliation-chain','judgment %s %s' % (key,judgment.get(key)))
    tester = expected.get('k3_tester_session')
    session,judge = judgment.get('session'),judgment.get('author')
    if (type(tester) is not str or not tester or session!=tester or type(judge) is not dict or
            judge.get('kind')!='session' or judge.get('id')!=tester):
        fail('reconciliation-tester','the judgment is not the native k3 tester session %s' % tester)
    if writer and author['id'] in (session,tester):
        fail('notice-self-judged','the k3 tester %s wrote the judged body' % author['id'])
    if judgment.get('verdict')!='pass':
        fail('reconciliation-semantic-verdict','judgment verdict %s' % judgment.get('verdict'))
    return findings


def validate_original_issue_reconciliation(facts, expected):
    """Two child-keyed completed notice receipts (BET-2469 F/PR26, BET-2483 G/PR27), never one scalar record."""
    notices = facts.get('reconciliation')
    if type(notices) is not dict:
        return ['reconciliation-missing %s: no child-keyed notice receipts' % child for child in RECONCILIATION_NOTICES]
    findings = ['reconciliation-unexpected %s: not an original child of this release' % key
                for key in notices if key not in RECONCILIATION_NOTICES]
    seen = {}
    for child in RECONCILIATION_NOTICES:
        notice = notices.get(child)
        findings += reconciliation_notice_findings(child,notice,expected)
        response = notice.get('comment') if type(notice) is dict else None
        comment = response.get('comment') if type(response) is dict else None
        identifier = comment.get('id') if type(comment) is dict else None
        if type(identifier) is str:
            if identifier in seen:
                findings.append('reconciliation-wrong-notice %s: the receipt names the same comment as %s'
                                % (child,seen[identifier]))
            seen.setdefault(identifier,child)
    return findings


def plant_notice_fault(case, notices):
    """Plant one reconciliation or notice-input control in a private copy of the two child-keyed receipts.

    Second-notice controls change BET-2483 only and keep BET-2469's notice; notice-input controls change
    BET-2469 only. Bindings follow the planted value wherever the fault is a wrong binding, not a stale digest.
    """
    def reblock(child, edit, rebind=True):
        entry = notices[child]
        comment = entry['comment']['comment']
        match = PROVENANCE_BLOCK.search(comment['body'])
        block = _json(match[1],'rocq-release-provenance')
        edit(block)
        body = comment['body'][:match.start(1)]+json.dumps(block,sort_keys=True)+comment['body'][match.end(1):]
        if rebind:
            _rebind_notice(entry,body)
        else:
            comment['body'] = body
            _rebind_notice(entry)
    def observe(child, **changes):
        """The completion consumed ANOTHER observation record: its input and the judgment name that record."""
        entry = notices[child]
        observation = entry['image_observation']
        old = observation['sha256']
        new = sha256((old+json.dumps(changes,sort_keys=True)).encode())
        observation.update(changes,sha256=new)
        entry['publication']['inputs'] = {path:(new if digest==old else digest)
                                          for path,digest in entry['publication']['inputs'].items()}
        entry['semantic_check']['image_observation_sha256'] = new
    if case in ('reconciliation-missing-bet2469','reconciliation-missing-bet2483'):
        del notices['BET-'+case[-4:]]
    elif case in ('reconciliation-port-labelled-pr26','reconciliation-port-labelled-pr27'):
        reblock('BET-2469' if case.endswith('26') else 'BET-2483',lambda block: block['claims'].append(
            {'subject':block['H'],'relation':'is_commit_of','object':'sjawhar/rocq#'+case[-2:]}))
    elif case=='reconciliation-second-notice-changed':
        comment = notices['BET-2483']['comment']['comment']
        comment.update(body=comment['body']+'INERT later edit of the judged body.\n',edited_at='2099-01-02T00:00:00Z')
        _rebind_notice(notices['BET-2483'])
    elif case=='reconciliation-second-notice-deleted':
        comment = notices['BET-2483']['comment']['comment']
        comment.update(deleted_at='2099-01-02T00:00:00Z',deleted_by=copy.deepcopy(comment.get('author')))
        _rebind_notice(notices['BET-2483'])
    elif case=='reconciliation-wrong-child':
        notices['BET-2483'] = copy.deepcopy(notices['BET-2469'])
    elif case=='reconciliation-wrong-notice':
        # The receipt reads the preliminary source-only notice, not the completed notice that was judged.
        comment = notices['BET-2483']['comment']['comment']
        comment['id'] = str(comment['id'])+'-source-only'
        reblock('BET-2483',lambda block: block.update(I=None,links=block['links'][:2]),rebind=False)
    elif case=='reconciliation-second-semantic-missing':
        del notices['BET-2483']['semantic_check']
    elif case=='notice-self-judged':
        entry = notices['BET-2469']
        tester = {'kind':'session','id':entry['semantic_check']['session']}
        entry['comment']['comment']['author'] = dict(tester)
        entry['semantic_check']['writer'] = dict(tester)
        _rebind_notice(entry)
    elif case=='notice-image-input-missing':
        entry = notices['BET-2469']
        observed = entry['image_observation']['sha256']
        entry['publication']['inputs'] = {path:digest for path,digest in entry['publication']['inputs'].items()
                                          if digest!=observed}
    elif case=='notice-image-input-late':
        observe('BET-2469',status='trial')
    elif case=='notice-image-input-wrong':
        observe('BET-2469',digest='sha256:'+'0'*64)
    else:
        raise ValueError('unknown k3 case '+case)


def current_image_findings(entry_path, A, H):
    text = _text(_bytes(entry_path),entry_path)
    source = re.search(r'rocq:\s*([0-9a-f]{40})',text)
    status = re.search(r'^status:\s*(\S+)',text,re.M)
    digest = re.search(r'^digest:\s*(sha256:[0-9a-f]{64})',text,re.M)
    findings = []
    if not status or status[1]!='current' or not digest:
        findings.append('image-not-current')
    if not source or source[1] not in (A,H) or A!=H:
        findings.append('ancestry '+(source[1] if source else 'missing'))
    return findings


def validate_current_image(facts, expected):
    """The authoritative current image: built from A, with observed ancestry pairs [ancestor, built] from A, H and
    the required BET-2571 member (the third pair)."""
    row = facts.get('image',{})
    findings = []
    if row.get('status')!='current' or row.get('digest')!=expected['I'] or row.get('authoritative_branch')!='main':
        findings.append('image-not-current')
    built = row.get('built_from',{}).get('rocq')
    ancestry = row.get('ancestry',[])
    ancestry = ancestry if type(ancestry) is list else []
    if [expected['A'],built] not in ancestry or [expected['H'],built] not in ancestry:
        findings.append('image-wrong-ancestry '+str(built))
    if [VM_MEMBER,built] not in ancestry:
        findings.append('vm-image-ancestry '+str(built)+' has no observed ancestry from the BET-2571 member '+VM_MEMBER)
    return findings


def validate_regrade(facts, expected):
    row = facts.get('regrade',{})
    findings = []
    if not row.get('assessment'):
        findings.append('assessment-missing')
    if not row.get('source') or not row.get('limits'):
        findings.append('assessment-limits-missing')
    if type(row.get('affected')) is not bool:
        findings.append('assessment-missing affected')
    elif row['affected'] and (not row.get('lane') or not row.get('answer') or row.get('answer')=='in progress'):
        findings.append('affected-lane-answer-missing')
    return findings


def proposed_k11_findings(reader_facts, expected):
    """The current k11 preflight: a plain --closed/--results-file PASS/0, never --pending.

    Its command invokes the staged bet790_reads_k11_v66.py (reader_invocation_index), the authenticated input
    digest of that invoked script is K11_V66_SHA256, and the bound expectation pins the same digest. A v60 run,
    or a v60 expectation that agrees with one, is never current k11 evidence (plan v52 lines 725-729).
    """
    argv = reader_facts.get('argv',[])
    findings = []
    if '--pending' in argv or reader_facts.get('pending'):
        findings.append('pending not accepted')
    if '--closed' not in argv or '--results-file' not in argv:
        findings.append('plain --closed/--results-file required')
    try:
        index = reader_invocation_index(argv)
    except RecordError as exc:
        findings.append(exc.reason)
    else:
        if Path(argv[index]).name!='bet790_reads_k11_v66.py':
            findings.append('reader file requires bet790_reads_k11_v66.py')
    if reader_facts.get('reader_sha256')!=K11_V66_SHA256 or expected['reader_sha256']!=K11_V66_SHA256:
        findings.append('reader digest')
    text = reader_facts.get('stdout','')
    if reader_facts.get('exit')!=0 or not text or text.splitlines()[-1]!='PASS':
        findings.append('proposed k11 PASS/0 required')
    return findings


def validate_proposed_k11(facts, expected):
    row = facts.get('proposed_k11',{})
    findings = proposed_k11_findings(row,expected)
    if row.get('member_tip')!=expected['H']:
        findings.append('member-tip-deleted')
    if row.get('digest')!=expected['I']:
        findings.append('digest-deleted')
    if row.get('children')!=['BET-2522'] or row.get('closed')!=['BET-2522']:
        findings.append('proposed k11 children')
    return findings


def closing_descendant_ok(closing, expected):
    """A native k3 closing result off M qualifies only at a source descendant with explicit M ancestry and
    current branch state. H and the flat published A are never closing commits."""
    commit,ancestry,currency = closing.get('commit'),closing.get('merge_ancestry'),closing.get('branch_currency')
    return (_identity_type_ok('M',commit) and commit not in (expected['M'],expected['H'],expected['A']) and
            _same(ancestry,{'ancestor':expected['M'],'descendant':commit,'is_ancestor':True}) and
            type(currency) is dict and set(currency)=={'branch','head','current'} and
            type(currency['branch']) is str and bool(currency['branch']) and currency['head']==commit and
            currency['current'] is True)


def validate_publication_transition(before, after, expected):
    findings = []
    identity = ('C','H','tree','parents')
    for field in identity:
        if after.get(field)!=before.get(field):
            findings.append('publication-identity-changed '+field)
    original = {k:before.get(k) for k in ('H','tree','parents','member_inclusion','resolution')}
    if after.get('candidate_readback')!=original:
        if after.get('writes') or after.get('revalidation_required') is not True:
            findings.append('candidate-identity-changed')
    preparation = after.get('preparation',{})
    if preparation.get('exit')!=0 and preparation.get('ref_confirmed'):
        findings.append('preparation-unconfirmed')
    api = after.get('api')
    if api:
        if api.get('attempts',1)>1 and api.get('readback_before_retry')!={'object_absent':True,'refs_unchanged':True}:
            findings.append('api-retry-uninspected')
        if api.get('response_status')!='created':
            if after.get('A') is not None:
                findings.append('api-response-unconfirmed')
        else:
            request = api.get('request',{})
            if (request.get('tree')!=before['tree'] or request.get('parents')!=before['parents'] or
                'Review: '+expected['review_link'] not in request.get('message','') or
                'author' in request or 'committer' in request or preparation.get('remote')!='release' or
                preparation.get('ref_confirmed') is not True):
                findings.append('api-creation-inputs')
            if request.get('parents')!=release_parents(before.get('H')):
                findings.append('vm-published-ancestry API request parents are not release_parents(H) with the '
                                'direct BET-2571 member edge')
            if after.get('A')!=api.get('object',{}).get('sha'):
                findings.append('api-identity-changed')
            if api.get('verified') is not True and (after.get('branch') or after.get('tag') or
                any(w.get('kind') in ('branch','tag') for w in after.get('writes',[]))):
                findings.append('api-unverified')
    if before.get('api') and after.get('adopt',{}):
        if any(w.get('kind')=='api-create' for w in after.get('writes',[])):
            findings.append('adopt-recreated-api')
    if before.get('branch') and not before.get('publication_complete'):
        if any(w.get('kind')=='api-create' or (w.get('kind')=='branch' and w.get('target')!=before['branch'])
               for w in after.get('writes',[])):
            findings.append('partial-publication-rewrite')
    if before.get('tag') and before['tag'].get('target')!=expected['A'] and after.get('tag')!=before['tag']:
        findings.append('tag-collision')
    if after.get('publication_complete'):
        rb = after.get('readbacks') or {}
        tag = after.get('tag') or {}
        for field,value in (('branch',expected['A']),('peeled_tag',expected['A']),('tag_object',tag.get('object')),
                            ('signature','unsigned'),('pushed',True)):
            if not value or rb.get(field)!=value:
                findings.append('publication-readback '+field)
    for key,value in before.get('handoffs',{}).items():
        if after.get('handoffs',{}).get(key)!=value:
            findings.append('publication-state-lost '+key)
    closing = after.get('closing_result')
    if closing:
        promotion = after.get('promotion') or {}
        if promotion.get('status')!='current' or promotion.get('digest')!=expected['I'] or promotion.get('built_from',{}).get('rocq')!=expected['A']:
            findings.append('promotion-pending')
        assessment = after.get('assessment') or {}
        if assessment.get('status') in ('absent','unreadable') or type(assessment.get('affected')) is not bool:
            findings.append('assessment-unavailable')
        elif assessment['affected']:
            regrade = after.get('regrade') or {}
            if not regrade.get('lane') or not regrade.get('answer') or regrade['answer']=='in progress':
                findings.append('regrade-incomplete')
        else:
            if not assessment.get('source') or not assessment.get('limits'):
                findings.append('regrade-assessment-incomplete')
            if after.get('regrade'):
                findings.append('fictitious-regrade')
        if ((closing.get('commit')!=expected['M'] and not closing_descendant_ok(closing,expected)) or
                closing.get('verdict')!='pass'):
            findings.append('closing-result-commit')
        # The current k11 preflight and the post-close live run below both require the v66 reader digest.
        preflight = after.get('preflight') or {}
        if (preflight.get('exit')!=0 or preflight.get('verdict')!='PASS' or preflight.get('pending') is not False or
            preflight.get('member_tip')!=expected['H'] or preflight.get('digest')!=expected['I'] or
            preflight.get('reader_sha256')!=K11_V66_SHA256):
            findings.append('preflight-required')
    if after.get('live_k11') and not after.get('closed'):
        findings.append('live-k11-before-close')
    if after.get('post_close_complete'):
        live = after.get('live_k11') or {}
        receipt = after.get('r11_record') or {}
        if (not after.get('closed') or live.get('exit')!=0 or live.get('verdict')!='PASS' or
            live.get('pending') is not False or live.get('reader_sha256')!=K11_V66_SHA256 or
            live.get('children')!=['BET-2522'] or receipt.get('root')!='BET-790' or
            receipt.get('child')!='BET-2522' or receipt.get('live_sha256')!=sha256(json.dumps(live,sort_keys=True).encode())):
            findings.append('post-close-incomplete')
    # Each original child keeps its own requirement: it closes only after its own Verification update.
    required = after.get('original_reconciliation_required')
    if type(required) is not dict:
        findings.append('original-reconciliation-waived: no separate BET-2469 and BET-2483 requirements')
    else:
        for child in sorted(set(required)|set(RECONCILIATION_NOTICES)):
            if child not in RECONCILIATION_NOTICES or required.get(child) is not True:
                findings.append('original-reconciliation-waived '+child)
    return findings


def delivery_snapshot(text, row_bindings):
    lines = [l for l in text.splitlines() if l.startswith('| ')]
    if len(lines)!=len(row_bindings):
        raise RecordError('register selected row population')
    columns = ('Defect','Impact','Owner','Fix','Kind','Found','Fixed')
    result = []
    for line,binding in zip(lines,row_bindings):
        # Canonical Dispatch markdown escapes literal pipes within cell text.
        cells = re.split(r'(?<!\\)\|',line)[1:-1]
        if len(cells)!=7:
            raise RecordError('register malformed seven-column row '+binding[0])
        result.append(dict(zip(('row_id','defect_cell_id','fix_cell_id','primary'),binding),
                           cells=dict(zip(columns,cells))))
    return result


def _fix_primary(fix_cell):
    """The first `Legion child dispatch://BET-<n>` primary of a register Fix cell, or None."""
    match = re.search(r'Legion child dispatch://(BET-\d+)(?![A-Za-z0-9])',fix_cell)
    return match[1] if match else None


def delivery_protected_snapshot():
    """The pure v1268 protected-field snapshot: {row_id: snapshot row}.

    Derived from the pinned public excerpt of the REGISTER_SHA256 document's three
    selected rows through delivery_snapshot and DELIVERY_ROWS. Each row must keep
    its primary child and the exact Kind, Owner and Fixed cells that the plan pins
    (DELIVERY_PINNED_CELLS by row ID, canonical one-space cell padding). A drifted cell
    or a pin population different from the selected rows fails closed.
    """
    rows = delivery_snapshot(_frozen('register/spec-v1268-rows.md'),DELIVERY_ROWS)
    if set(DELIVERY_PINNED_CELLS)!={row['row_id'] for row in rows}:
        raise RecordError('register protected pin population')
    for row in rows:
        pinned = DELIVERY_PINNED_CELLS[row['row_id']]
        if any(row['cells'][column]!=' '+value+' ' for column,value in pinned.items()):
            raise RecordError('register protected snapshot differs from the plan pin '+row['row_id'])
        if _fix_primary(row['cells']['Fix'])!=row['primary']:
            raise RecordError('register protected snapshot primary '+row['row_id'])
    return {row['row_id']:row for row in rows}


DELIVERY_PROTECTED = _source_constant(delivery_protected_snapshot)


def delivery_row_findings(rows):
    """Exact three-row roster, markers and protected cells; protected values come from DELIVERY_PROTECTED only."""
    ids = [r['row_id'] for r in rows]
    findings = _inventory('delivery rows',ids,[r[0] for r in DELIVERY_ROWS])
    for row in rows:
        key = row['row_id']
        before = DELIVERY_PROTECTED.get(key)
        if before is None:
            findings.append(str(key)+' has no pinned protected entry')
            continue
        for field in ('defect_cell_id','fix_cell_id','primary'):
            if row.get(field)!=before[field]:
                findings.append(key+' '+field)
        cells = row.get('cells',{})
        for column in ('Kind','Owner','Fixed'):
            if cells.get(column)!=before['cells'][column]:
                findings.append(key+' '+column)
        if not re.search(re.escape(DELIVERY_MARKER)+r'(?![A-Za-z0-9])',cells.get('Fix','')):
            findings.append(key+' delivery marker missing in Fix')
        if _fix_primary(cells.get('Fix',''))!=before['primary']:
            findings.append(key+' primary missing')
    return findings


def delivery_control_ids():
    """The complete fixed 46-control ID set: 8 row prefixes x 3 stable row IDs + 22 globals."""
    return list(K4_GLOBAL)+[case+'-'+row[0] for row in DELIVERY_ROWS for case in K4_ROW]


# Plan v40 line 1527: children.txt, one LF-terminated key per line in this exact order.
DELIVERY_CHILDREN = ('BET-2469','BET-2483','BET-2522')


def delivery_children_findings(data):
    wanted = list(DELIVERY_CHILDREN)
    if type(data) is not bytes:
        return ['children unreadable bytes']
    try:
        text = data.decode('ascii')
    except UnicodeError:
        return ['children unreadable ASCII']
    findings = _inventory('children',text.splitlines(),wanted)
    if text!=''.join(k+'\n' for k in wanted):
        findings.append('children exact ordered LF file required')
    return findings


def delivery_body_read_findings(stdout, children, pr_lists):
    findings = []
    for child in children:
        lines = [l.lstrip() for l in stdout.splitlines() if l.lstrip().startswith(child+':')]
        if any('no PR yet' in l for l in lines):
            findings.append(child+' body-read-no-pr-yet')
        if any('no PR on legion/' in l or 'closed unmerged' in l for l in lines):
            findings.append(child+' body-read-via-r7-comment')
        reads = [re.fullmatch(re.escape(child)+r': reads the body of rocq#(\d+): .+',l) for l in lines]
        reads = [m for m in reads if m]
        allowed = {r['number'] for r in pr_lists.get(child,[]) if r.get('headRefName')=='legion/'+child}
        if len(reads)!=1 or int(reads[0][1]) not in allowed:
            findings.append(child+' body-read-line-missing or duplicated/misbound')
    return findings


def delivery_reader_verdict(stdout, exit):
    last = stdout.splitlines()[-1] if stdout else 'empty output'
    return (True,'PASS') if exit==0 and last=='PASS' else (False,last)


def delivery_identity_findings(reader_sha256, delivery_sha256, document):
    findings = []
    if reader_sha256!=K7_SHA256:
        findings.append('reader-digest')
    if delivery_sha256!=DELIVERY_SHA256:
        findings.append('input-digest')
    if (document.get('issue')!='BET-783' or document.get('artifact')!='spec' or
        type(document.get('version')) is not int or document['version']<REGISTER_VERSION or
        document.get('snapshot_sha256')!=REGISTER_SHA256):
        findings.append('document-identity')
    return findings


def normal_child_primary_findings(rows, child):
    return [] if any('Legion child dispatch://'+child in r.get('cells',{}).get('Fix','') for r in rows) else [child+' normal-child-delivery-only']


def validate_delivery_rows(facts, expected):
    data = facts.get('delivery',{})
    rows = data.get('rows',[])
    findings = delivery_row_findings(rows)
    # Stable codes annotate the semantic failure, not a mutation marker.
    ids = [r['row_id'] for r in rows]
    wanted = [r[0] for r in DELIVERY_ROWS]
    if set(wanted)-set(ids):
        findings += ['incomplete-roster short-count']
    if len(ids)!=len(set(ids)):
        findings.append('duplicate-row')
    if set(ids)-set(wanted):
        findings.append('unexpected-row')
    for row in rows:
        key = row['row_id']
        protected = DELIVERY_PROTECTED.get(key)
        if protected is None:
            continue  # delivery_row_findings names the row without a pinned protected entry.
        cells = row['cells']
        if not re.search(re.escape(DELIVERY_MARKER)+r'(?![A-Za-z0-9])',cells.get('Fix','')):
            findings += [case+'-'+key for case in ('remove-marker','plain-link','wrong-column','primary-substituted')]
        if _fix_primary(cells.get('Fix',''))!=protected['primary']:
            findings += ['primary-removed-'+key,'primary-substituted-'+key]
        for field in ('Kind','Owner','Fixed'):
            if cells.get(field)!=protected['cells'][field]:
                findings.append('changed-'+field.lower()+'-'+key)
    findings += delivery_identity_findings(data.get('reader_sha256'),data.get('delivery_input_sha256'),data.get('document',{}))
    if data.get('table_id')!=TABLE_ID:
        findings.append('document-identity table')
    raw = data.get('children_bytes','').encode()
    child_findings = delivery_children_findings(raw)
    findings += child_findings
    if child_findings:
        findings += ['children-omits-delivery-child','children-extra-key','children-duplicate-key','children-empty']
    wanted_children = list(DELIVERY_CHILDREN)
    if data.get('children')!=wanted_children:
        findings.append('children population')
    if data.get('sessions_source')!='BET-790 record.architect.session' or data.get('session')!=expected['tree_session']:
        findings.append('sessions source')
    result = data.get('reader_result',{})
    if result.get('exit')!=0 or result.get('verdict')!='PASS':
        findings.append('reader-read-error' if result.get('exit')==2 else 'reader-fail-complete-roster')
    reads = data.get('body_reads',[])
    for child in wanted_children:
        matches = [r for r in reads if r.get('child')==child]
        if len(matches)!=1:
            findings.append(child+' body-read-line-missing')
        elif matches[0].get('repo')!='sjawhar/rocq' or matches[0].get('headRefName')!='legion/'+child or not matches[0].get('number'):
            findings.append(child+' body-read-no-pr-yet body-read-via-r7-comment')
    # Each carried primary keeps its own primary row; a delivery association never replaces it.
    for child in sorted({row[3] for row in DELIVERY_ROWS}):
        findings += normal_child_primary_findings(rows,child)
    return findings


def validate_evidence_facts(check_name, facts, expected):
    if check_name=='k1':
        findings = ['%s binding %s' % (BINDING_CONTROLS.get(f.split('/')[0],'binding'),f)
                    for f in identity_findings('candidate',facts.get('bindings',{}),role_expectation(expected,'candidate'),exact=False)]
        for name,keys in expected['rosters'].items():
            observed = facts.get('inventories',{}).get(name,[])
            counts = collections.Counter(observed)
            findings += ['short-count %s missing %s' % (name,k) for k in keys if k not in counts]
            findings += ['duplicate-case %s duplicate %s' % (name,k) for k,n in counts.items() if n>1]
            findings += ['substituted-case %s unexpected %s' % (name,k) for k in counts if k not in set(keys)]
        profiles = facts.get('profiles',{})
        for role in ('baseline','candidate'):
            verdict = profile_verdict(profiles.get(role,{}))
            if verdict['status']=='setup':
                findings.append('setup-failure %s %s' % (role,verdict['reason']))
        findings += validate_baseline_pair(profiles.get('baseline',{}),profiles.get('candidate',{}),expected)
        unit = facts.get('unit',{})
        findings += validate_inventory('unit-marshalScan',[r['id'] for r in unit.get('cases',[])])
        findings += ['failed-unit-with-zero-make-exit '+r['id'] for r in unit.get('cases',[]) if r.get('status')!='succeeded']
        if unit.get('make_exit')!=0 or unit.get('summary') is not True:
            findings.append('missing-unit-summary')
        findings += validate_support_runs(facts,expected)
        sm = facts.get('source_map',{})
        for owner in (validate_path_map,validate_hunk_map,validate_inherited_resolution,validate_port_hunks):
            findings += owner(sm,expected['source_map'])
        if any('unmapped' in f for f in findings):
            findings.append('unmapped-path')
        findings += validate_original_assertions(facts,role_expectation(expected,'candidate'))
        findings += validate_full_suite(facts,role_expectation(expected,'candidate'))
        # The C-only BET-2571 VM proof: its one semantic owner (k2 calls it through item 6).
        findings += validate_vm_integration(facts,expected)
        return findings
    if check_name=='k2':
        owners = (validate_baseline_content,validate_dependencies,validate_provenance,validate_flat_parents,
                  validate_switch_exclusion,validate_seek_seam_exclusion,validate_parent_carriage,
                  validate_audit_and_resolution,validate_cross_family_review,validate_ledger_comparison,
                  validate_parent_reader_runs)
    elif check_name=='k3':
        owners = (validate_published_identity,validate_pointer_boundary,validate_adoption_handoff,
                  validate_original_issue_reconciliation,validate_current_image,validate_regrade,validate_proposed_k11)
    elif check_name=='k4':
        owners = (validate_delivery_rows,)
    else:
        raise ValueError('unknown check '+check_name)
    findings = []
    if check_name in ('k2','k3'):
        findings += ['short-count '+f for f in validate_inventory(check_name+'-items',[r['id'] for r in facts.get('items',[])])]
    for owner in owners:
        findings += owner(facts,expected)
    if check_name=='k2':
        # The standing tester's same S_acc and its exact content/applicability binding are required here too.
        findings += validate_full_suite(facts,expected)
    if check_name=='k2' and ('consumer' in facts or 'consumer' in expected):
        for stage in ('baseline','repair'):
            problems = validate_consumer_observations(facts.get('consumer',{}).get(stage,{}),expected['consumer'][stage],stage)
            findings += problems
            for problem in problems:
                for token,code in (('producer_sha','consumer-wrong-source'),('consumer_sha','consumer-wrong-source'),
                    ('binary_sha256','consumer-wrong-binary'),('harness_sha256','consumer-wrong-harness'),
                    ('observations','consumer-null-key-omitted consumer-observation-wrong-stage consumer-control-rejection-unobserved')):
                    if token in problem:
                        findings.append(code+' '+problem)
    if check_name=='k3':
        publication = facts.get('publication',{})
        findings += validate_publication_transition(publication.get('before',{}),publication.get('after',{}),expected)
    return findings


def plant_fault(check_name, case, facts, expected=None):
    """Plant one semantic fault; consumer selection requires the independent assertion sources."""
    data = copy.deepcopy(facts)
    def first_nonpositive():
        return next(r for r in data['carriage']['candidate']['reports'] if r['exit']==3)
    def first_positive():
        return next(r for r in data['carriage']['candidate']['reports'] if r['exit']==0)
    def native_report(row, change, exit=None):
        """Rewrite one deciding leaf of a normalized native --carries report; the inverse rebinds its capture."""
        record = _json(row['text'],'planted carriage report')
        change(record)
        row['text'] = json.dumps(record,indent=2)+'\n'
        if exit is not None:
            row['exit'] = exit
    def native_verdict(value):
        return lambda record: record['checks'][0].update(verdict=value)
    if check_name=='r1':
        if case.startswith('without='):
            path = case[len('without='):]
            if not any(r['path']==path for r in data['rows']):
                raise ValueError('unknown without path '+path)
            for row in data['rows']:
                if row['path']==path:
                    row.update(status='fail',reason='without '+path)
        elif case in ('missing-file','empty','silence','partial','skipped'):
            data['rows'][0].update(status='fail',reason=case)
        else:
            raise ValueError('unknown r1 case '+case)
        return data
    if check_name=='parent-reader':
        if case=='FAIL/1':
            data.update(exit=1,stdout='FAIL planted reader refusal\n')
        elif case=='READ ERROR/2':
            data.update(exit=2,stdout='READ ERROR planted reader read\n')
        elif case=='missing-record':
            data.clear()
        elif case=='empty-output':
            data['stdout']=''
        elif case=='zero-without-PASS':
            data.update(exit=0,stdout='no final verdict\n')
        elif case=='another-head':
            data['head']=B
        else:
            raise ValueError('unknown parent-reader case '+case)
        return data
    if check_name=='k1':
        if case=='short-count':
            data['inventories']['behavior'].pop()
        elif case=='unmapped-path':
            data['source_map']['candidate_paths'].append('checker/unmapped.ml')
        elif case=='duplicate-case':
            data['inventories']['cyclic-strict'].append(data['inventories']['cyclic-strict'][0])
        elif case=='substituted-case':
            data['inventories']['cyclic-strict'][-1]='unexpected-row-key'
        elif case=='failed-unit-with-zero-make-exit':
            data['unit']['cases'][3]['status']='failed'
        elif case=='missing-unit-summary':
            data['unit']['summary']=False
        elif case in ('wrong-source','wrong-tests','wrong-runtime'):
            field = {'wrong-source':'source_sha256','wrong-tests':'tests_sha256','wrong-runtime':'ocaml'}[case]
            data['bindings'][field]='5.3.0' if field=='ocaml' else '0'*64
        elif case=='setup-failure':
            next(s for s in data['profiles']['candidate']['stages'] if s['name']=='forge').update(status='setup',reason='inert failed forge')
        elif case in SUPPORT_CONTROLS:
            support = data['support']['candidate']
            script = support['scripts'][0]
            checker = next(r for r in support['assertions'] if r['checker_runs']==1)
            fixed = next(r for r in support['assertions'] if r['checker_runs']==0)
            if case in ('support-log-missing','support-log-empty'):
                script['log_state']='missing' if case.endswith('missing') else 'empty'
            elif case=='support-fail-under-make-zero':
                checker['status']='failed'
            elif case=='support-success-row-missing':
                script['success']=False
            elif case=='support-report-failed':
                support['report_exit']=1
            elif case=='support-count-short':
                support['assertions'].pop()
            elif case=='support-duplicate-case':
                support['assertions'].append(copy.deepcopy(support['assertions'][0]))
            elif case=='support-substituted-case':
                support['assertions'][-1]['id']='unexpected-case'
            elif case=='support-fixed-log-as-run':
                fixed['checker_runs']=1
            elif case=='support-bug-pair-missing':
                support['bugs'][0]['compile']='missing'
            elif case=='support-consumer-short':
                support['units'][0]['cases'].pop()
            elif case=='support-consumer-extra':
                support['units'][0]['cases'].append(copy.deepcopy(support['units'][0]['cases'][0]))
            elif case=='support-consumer-log-missing':
                support['units'][0]['log_state']='missing'
            elif case=='support-votour-refusal':
                support['votour']['status']='loader-refusal'
            elif case=='support-ext-count':
                support['external']['files'].pop()
            elif case=='support-ext-refuse':
                support['external']['files'][0]['refused']=1
            elif case=='support-ext-error':
                support['external']['errors'].append('INERT ERROR protocol state')
            elif case=='support-ext-setup':
                support['external']['compile']='failed'
        elif case=='vm-interp-extra-delta':
            row = next(r for r in data['source_map']['vm_evidence'] if r['path']==VM_INTERP_PATH)
            row['c_delta_sha256'] = sha256(('planted C delta of '+VM_INTERP_PATH+' beyond the carried member delta '+
                                            str(row.get('member_delta_sha256'))).encode())
        else:
            raise ValueError('unknown k1 case '+case)
        return data
    if check_name=='k2':
        if case=='short-count':
            data['items'].pop()
        elif case=='content-path-missing':
            data['baseline_content']['censuses'][0]['source_paths'].pop()
        elif case=='content-hunk-missing':
            census = data['baseline_content']['censuses'][0]['blob_census']
            census.pop(next(iter(census)))
        elif case=='dependency-missing':
            data['dependencies']['requirements'].pop()
        elif case=='dependency-old-release':
            data['dependencies']['requirements'].append('release/old')
        elif case=='dependency-pr26-history':
            data['dependencies']['requirements'].append(F)
        elif case=='dependency-pr27-history':
            data['dependencies']['requirements'].append(G)
        elif case=='provenance-hunk-missing':
            hunks = data['provenance']['hunk_maps'][F]
            hunks.pop(next(iter(hunks)))
        elif case=='provenance-wrong-subject':
            data['provenance']['subject']='another-member'
        elif case in ('original-fix-direct-parent','original-fix-direct-parent-pr26','original-fix-direct-parent-pr27',
                      'old-release-direct-parent','parent-missing','parent-reordered','new-port-missing'):
            parents = data['flat_parents']['candidate']
            if case in ('original-fix-direct-parent','original-fix-direct-parent-pr26'):
                parents.append(F)
            elif case=='original-fix-direct-parent-pr27':
                parents.append(G)
            elif case=='old-release-direct-parent':
                parents.append(B)
            elif case=='parent-missing':
                parents.pop(0)
            elif case=='parent-reordered':
                parents.reverse()
            else:
                data['flat_parents']['new_ports']=[]
        elif case in ('indmerge-present','indmerge-interface-present'):
            path = 'kernel/indmerge.'+('mli' if case=='indmerge-interface-present' else 'ml')
            data['switch_exclusion']['files'][path]='restored'
        elif case=='indmerge-call-restored':
            data['switch_exclusion']['restored_calls'].append('restored switch')
        elif case=='seek-seam-production-caller':
            data['seek_seam']['paths'].append('checker/checker.ml')
        elif case=='seek-seam-declaration-missing':
            data['seek_seam']['paths'].remove('checker/analyze.mli')
        elif case=='port-not-carried':
            native_report(data['carriage']['new_ports'][0],native_verdict('conflicted'),exit=1)
        elif case=='new-port-raw-binding':
            native_report(data['carriage']['new_ports'][0],lambda record: record.update(revision=F+' @ '+F[:12]))
        elif case in NATIVE_CARRIAGE_CONTROLS:
            row = first_nonpositive() if case=='native-diagnostic-status' else first_positive()
            if case=='native-bare-alias':
                native_report(row,native_verdict('rewritten'))
            elif case=='native-positive-nonzero':
                row['exit']=3
            elif case=='native-status-type':
                row['exit']=str(row['exit'])
            elif case=='native-carriage-binding':
                native_report(row,lambda record: record.update(revision=F+' @ '+F[:12]))
            elif case=='native-carriage-checks':
                native_report(row,lambda record: record['checks'].append(copy.deepcopy(record['checks'][0])))
            elif case=='native-carriage-problems':
                native_report(row,lambda record: record.update(problems=['INERT planted native problem']))
            elif case=='native-unknown-verdict':
                native_report(row,native_verdict('inert-unknown-verdict'))
            elif case=='native-nonexistent-missing':
                native_report(row,native_verdict('missing'),exit=1)
            else:
                row['exit']=0
        elif case in ('adapted-disposition-missing','inherited-disposition-missing'):
            first_nonpositive()['disposition']=None
        elif case=='adapted-disposition-wrong-hunks':
            first_nonpositive()['disposition']['witnesses']={}
        elif case=='inherited-disposition-wrong-baseline':
            first_nonpositive()['disposition']['baseline']=O
        elif case=='unknown-carriage-shape':
            native_report(first_nonpositive(),native_verdict('unknown'))
        elif case=='parent-report-unreadable':
            parent = next(iter(data['carriage']['baseline']['reports']))
            data['carriage']['baseline']['reports'][parent]['text']='{'
        elif case=='parent-report-misbound':
            data['carriage']['candidate']['reports'][0]['target']=F
        elif case=='parent-report-missing-baseline':
            data['carriage']['baseline']['reports'].pop(next(iter(data['carriage']['baseline']['reports'])))
        elif case=='parent-report-missing-candidate':
            data['carriage']['candidate']['reports'].pop()
        elif case in ('parent-report-extra','parent-report-duplicate'):
            row = copy.deepcopy(data['carriage']['candidate']['reports'][0])
            if case.endswith('extra'):
                row['member']='0'*40
            data['carriage']['candidate']['reports'].append(row)
        elif case=='parent-substituted':
            data['carriage']['candidate']['reports'][0]['member']='0'*40
        elif case=='rehearsal-target-substituted':
            data['carriage']['baseline']['target']=O
        elif case=='positive-without-baseline-positive-candidate':
            native_report(first_positive(),native_verdict('merged-then-edited'),exit=3)
        elif case=='disposition-review-other-head':
            first_nonpositive()['disposition']['head']=F
        elif case=='disposition-review-other-diagnostic':
            first_nonpositive()['disposition']['witnesses']={}
        elif case=='hidden-new-lost-hunk-same-exit3':
            row = first_nonpositive()
            row['witnesses']=copy.deepcopy(row['witnesses'])
            row['witnesses']['lost'].append({'path':'checker/new-loss.ml'})
        elif case=='accepted-resolution-changed-unreviewed':
            first_nonpositive()['disposition']['verdict']='unreviewed'
        elif case=='d2-comment-restored':
            data['no_restored_defect']['forge_candidate']+='(* restored false D2 comment *)\n'
        elif case=='audit-unreadable':
            data['audit']['read_state']='unreadable'
        elif case=='audit-no-github':
            data['audit']['argv'].append('--no-github')
        elif case=='audit-new-problem':
            data['audit']['report']['problems'].append('unexpected audit problem')
        elif case=='audit-bet2522-finding':
            data['audit']['report']['findings'].append({'kind':'zombie-branch','subject':{'branch':'legion/BET-2522'},'detail':'protected member'})
        elif case=='resolution-unconflicted-edit':
            data['audit']['resolution_guard']['unconflicted_edits'].append('checker/unexplained.ml')
        elif case=='false-parent-lines':
            data['audit']['false_parent_lines'].append('false parent')
        elif case.startswith('review-'):
            review = data['cross_family_review']
            changes = {'review-same-family':('author_family',review['implementer_family']),
                'review-model-missing':('served_model',None),'review-wrong-head':('head',F),
                'review-wrong-candidate-tree':('tree',BT),'review-wrong-parents':('parents',[]),
                'review-blocking':('open_blockers',1)}
            if case not in changes:
                raise ValueError('unknown k2 case '+case)
            key,value = changes[case]
            review[key]=value
        elif case.startswith('comparison-'):
            changes = {'comparison-blocking':('open_blockers',1),'comparison-wrong-owner':('owner_session','other-owner'),
                'comparison-wrong-head':('head',F),'comparison-wrong-consumer-binary':('consumer_binary_sha256','0'*64)}
            if case=='comparison-missing':
                data['comparison']=None
            elif case in changes:
                key,value=changes[case]
                data['comparison'][key]=value
            else:
                raise ValueError('unknown k2 case '+case)
        elif case.startswith('parent-reader-'):
            if case=='parent-reader-missing':
                data['parent_readers'].pop()
            elif case=='parent-reader-wrong-head':
                data['parent_readers'][0]['head']=F
            elif case=='parent-reader-wrong-owner-session':
                data['parent_readers'][0]['owner_session']='other-owner'
            elif case in PARENT_READER_CONTROLS:
                row = next(r for r in data['parent_readers'] if r['name']==('k1' if case.endswith('outside-k3') else 'k3'))
                if case=='parent-reader-k3-v60':
                    row['reader_sha256']=V60_SHA256
                elif case=='parent-reader-v61-outside-k3':
                    row['reader_sha256']=V61_SHA256
                elif case=='parent-reader-provenance-owners-missing':
                    del row['provenance_owners_sha256']
                else:
                    row['provenance_owners_sha256']='0'*64
            else:
                raise ValueError('unknown k2 case '+case)
        elif case in VM_MEMBER_CONTROLS:
            # Each plant reads only the fact it changes: the parent vector, or the required member row.
            parents = (data['flat_parents']['candidate'] if case in ('vm-parent-missing','vm-parent-extra','vm-tip',
                                                                     'vm-order') else None)
            row = data['carriage']['required_vm'] if parents is None and case!='vm-as-new-port' else None
            if case=='vm-parent-missing':
                parents.remove(VM_MEMBER)
            elif case=='vm-parent-extra':
                parents.append('0'*40)
            elif case=='vm-tip':
                parents[parents.index(VM_MEMBER)] = '0'*40
            elif case=='vm-order':
                at = parents.index(VM_MEMBER)
                parents[at-1],parents[at] = parents[at],parents[at-1]
            elif case=='vm-as-new-port':
                data['flat_parents']['new_ports'].append(VM_MEMBER)
            elif case=='vm-ancestry':
                row['ancestry']['exit'] = 1
            elif case=='vm-carriage-status':
                # A positive report at a nonzero status, or a diagnostic report relabelled positive by status 0.
                row['exit'] = 3 if row['exit']==0 else 0
            elif case=='vm-not-carried':
                native_report(row,native_verdict('not-carried'),exit=1)
            else:
                if row['exit']==0:
                    native_report(row,native_verdict('merged-then-edited'),exit=3)
                    row.pop('content_review',None)
                if case=='vm-content-review-missing':
                    # The judgment goes with its native comment, so the authority derived from that comment goes too.
                    row.pop('content_review',None)
                    data.pop('vm_content_authority',None)
                else:
                    review = row.get('content_review')
                    if type(review) is not dict or not review:
                        if expected is None:
                            raise RecordError(case+' needs the independent C bindings of a content judgment')
                        review = row['content_review'] = dict(member=VM_MEMBER,target=expected['C'],
                            tree=expected['C_tree'],parents=copy.deepcopy(expected['C_parents']),
                            report_sha256=sha256(row['text'].encode()),session='planted-independent-vm-reviewer',
                            verdict='pass')
                        # The added judgment's native comment is posted by the session its block names (plan v56).
                        data['vm_content_authority'] = dict(author=dict(kind='session',id=review['session']))
                    if case=='vm-content-review-stale':
                        review['report_sha256'] = sha256(b'planted stale BET-2571 member report')
                    elif case=='vm-content-review-producer':
                        producers = expected.get('producer_sessions') if expected is not None else None
                        if type(producers) is not list or not producers:
                            raise RecordError(case+' needs the independent producer_sessions')
                        # A producer posts the judgment in its own name: block session and native author agree.
                        review['session'] = producers[0]
                        data['vm_content_authority'] = dict(author=dict(kind='session',id=producers[0]))
                    else:
                        review['target'] = VM_MEMBER
        elif case.startswith('consumer-'):
            if expected is None or 'consumer' not in expected:
                raise RecordError('missing independent consumer control sources')
            wanted = expected['consumer']['repair']
            repair = data['consumer']['repair']['rows']
            proposed = [r for r in repair if r['case_id'] in wanted['cases']]
            sources = {r['node']+'['+r['case']+']':r for r in wanted['proposed_roster']['cases']}
            def ordinary_changed(key):
                return _consumer_changed(sources[key],wanted.get('typed_rows',{}).get(key),
                                         wanted.get('resolver'),wanted.get('reader'))
            if case=='consumer-baseline-all-pass-no-change':
                changed = [r for r in data['consumer']['baseline']['rows']
                           if r['case_id'] in sources and ordinary_changed(r['case_id'])]
                if not changed:
                    raise RecordError('no changed ordinary consumer assertion for '+case)
                for row in changed:
                    row['status']='passed'
            elif case=='consumer-repair-behavior-failure':
                repair[0]['status']='failed'
            elif case=='consumer-required-skip':
                repair[-1]['status']='skipped'
            elif case=='consumer-observation-missing':
                del proposed[0]['scanner_observed']
            elif case in ('consumer-wrong-source','consumer-wrong-binary','consumer-wrong-harness'):
                key = {'consumer-wrong-source':'producer_sha','consumer-wrong-binary':'binary_sha256','consumer-wrong-harness':'harness_sha256'}[case]
                row = next(r for r in proposed if r['scanner_observed']['binary_sha256']) if key=='binary_sha256' else proposed[0]
                row['scanner_observed'][key] = {} if key=='binary_sha256' else '0'*(40 if key=='producer_sha' else 64)
            elif case=='consumer-null-key-omitted':
                row = next(r for r in proposed if any(v is None for v in r['scanner_observed']['observations'].values()))
                observations = row['scanner_observed']['observations']
                del observations[next(k for k,v in observations.items() if v is None)]
            elif case=='consumer-observation-wrong-stage':
                row = next((r for r in proposed if ordinary_changed(r['case_id'])),None)
                if row is None:
                    raise RecordError('no changed ordinary consumer assertion for '+case)
                row['scanner_observed']['observations']=copy.deepcopy(
                    expected['consumer']['baseline']['cases'][row['case_id']]['observations'])
            elif case=='consumer-control-rejection-unobserved':
                row = next(r for r in proposed if '::test_scanner_table_rejects_what_it_cannot_prove[' in r['case_id'])
                row['scanner_observed']['observations']['node_result']='pass'
            else:
                raise ValueError('unknown k2 case '+case)
        else:
            raise ValueError('unknown k2 case '+case)
        return data
    if check_name=='k3':
        if case=='short-count':
            data['items'].pop()
        elif case=='commit-unverified':
            data['published_identity']['verification']['verified']=False
        elif case=='tag-wrong-target':
            data['published_identity']['tag_target']=F
        elif case=='published-tree-not-accepted-c':
            data['published_identity']['tree']=BT
        elif case=='published-parents-not-accepted-c':
            data['published_identity']['parents']=list(reversed(data['published_identity']['parents']))
        elif case=='pointer-written-by-child':
            data['pointer']['child_writes'].append({'target':data['A']})
        elif case=='pointer-writer-missing':
            data['pointer']['later_writes'][0].pop('owner')
        elif case=='handoff-missing':
            data['handoff']=None
        elif case=='handoff-mention-missing':
            data['handoff']['mentions'].pop()
        elif case=='handoff-release-misbound':
            data['handoff']['A']=F
        elif case in RECONCILIATION_CONTROLS+NOTICE_INPUT_CONTROLS:
            plant_notice_fault(case,data['reconciliation'])
        elif case=='image-not-current':
            data['image']['status']='trial'
        elif case=='image-wrong-ancestry':
            data['image']['built_from']['rocq']=O
        elif case=='assessment-missing':
            data['regrade']['assessment']=None
        elif case=='assessment-limits-missing':
            data['regrade']['limits']=None
        elif case=='affected-lane-answer-missing':
            data['regrade']['affected']=True
        elif case=='member-tip-deleted':
            del data['proposed_k11']['member_tip']
        elif case=='digest-deleted':
            del data['proposed_k11']['digest']
        elif case=='vm-published-ancestry':
            identity = data['published_identity']
            identity['parents'] = [parent for parent in identity['parents'] if parent!=VM_MEMBER]
        elif case=='vm-image-ancestry':
            data['image']['ancestry'] = [pair for pair in data['image']['ancestry'] if pair[0]!=VM_MEMBER]
        else:
            raise ValueError('unknown k3 case '+case)
        return data
    if check_name=='k4':
        delivery = data['delivery']
        delivery['rows']=copy.deepcopy(delivery['rows'])
        rows = delivery['rows']
        if case in ('short-count','incomplete-roster'):
            rows.pop()
        elif case=='normal-child-delivery-only':
            for row in rows:
                row['cells']['Fix']=row['cells']['Fix'].replace('Legion child dispatch://BET-2469','Release delivery dispatch://BET-2469')
        elif case in ('reader-digest','input-digest'):
            delivery['reader_sha256' if case=='reader-digest' else 'delivery_input_sha256']='0'*64
        elif case=='document-identity':
            delivery['document']['issue']='BET-790'
        elif case in ('duplicate-row','unexpected-row'):
            row = copy.deepcopy(rows[0])
            if case=='unexpected-row':
                row['row_id']='unknown-row'
            rows.append(row)
        elif case.startswith('children-'):
            if case=='children-omits-delivery-child':
                delivery['children_bytes']=delivery['children_bytes'].replace('BET-2522\n','')
            elif case=='children-extra-key':
                delivery['children_bytes']+='BET-9999\n'
            elif case=='children-duplicate-key':
                delivery['children_bytes']+='BET-2469\n'
            elif case=='children-empty':
                delivery['children_bytes']=''
            else:
                raise ValueError('unknown k4 case '+case)
        elif case in ('reader-fail-complete-roster','reader-read-error'):
            delivery['reader_result']={'exit':2 if case=='reader-read-error' else 1,'verdict':'READ ERROR' if case=='reader-read-error' else 'FAIL'}
        elif case=='body-read-line-missing':
            delivery['body_reads'].pop()
        elif case in ('body-read-no-pr-yet','body-read-via-r7-comment'):
            delivery['body_reads'][0]['number']=None
        else:
            row_case = next((p for p in K4_ROW if case.startswith(p+'-')),None)
            row_id = case[len(row_case)+1:] if row_case else None
            row = next((r for r in rows if r['row_id']==row_id),None)
            if not row:
                raise ValueError('unknown k4 case '+case)
            cells = row['cells']
            if row_case=='remove-marker':
                cells['Fix']=cells['Fix'].replace(DELIVERY_MARKER,'')
            elif row_case=='plain-link':
                cells['Fix']=cells['Fix'].replace(DELIVERY_MARKER,'dispatch://BET-2522')
            elif row_case=='wrong-column':
                cells['Fix']=cells['Fix'].replace(DELIVERY_MARKER,'')
                cells['Defect']+=DELIVERY_MARKER
            elif row_case=='primary-removed':
                cells['Fix']=cells['Fix'].replace('Legion child dispatch://'+row['primary'],'')
            elif row_case=='primary-substituted':
                cells['Fix']=cells['Fix'].replace(DELIVERY_MARKER,'Legion child dispatch://BET-2522')
            else:
                cells[row_case[len('changed-'):].capitalize()]+=' '
        return data
    raise ValueError('unknown check/case '+check_name+'/'+case)


RUN_STAGES = ('tool','job','module','compile','forge','readback','reference')
KNIVES_SHA256 = '343e583d4af642f9af819b0311fb40824b51cf03205b114fab3e245c46765a93'
CAPTURE_FIELDS['baseline-build'] = tuple(k for k in CAPTURE_FIELDS['baseline'] if k!='binary_sha256')
CAPTURE_FIELDS['candidate-build'] = tuple(k for k in CAPTURE_FIELDS['candidate'] if k!='binary_sha256')
# The independently frozen primary runtime image (OCaml 4.14.2, 64-bit, tag limit 245): every bundle's image
# identity must equal this digest, whatever baseline and candidate share.
PRIMARY_IMAGE = 'sha256:2106f3c76138bce327972a9941cf35aae1c7ab138bc1e86790bcdf66904f75c5'


COLLECTION_CONTRACT = 'bet2522-release-v2'
COLLECTION_FIELDS = frozenset(('schema_version','collection_contract','check','B','B_tree','scope','identities',
    'expected','records','files','input_paths','evidence','stages','executions','support_captures','mutant_runs',
    'raw','consumer_runs','full_suite_run'))


def _capture_input_paths(header, identifier):
    """Resolve one capture's relocated inputs; only historical/k4 collections retain the flat grammar."""
    paths = header.get('input_paths')
    if type(paths) is not dict:
        raise RecordError('missing input_paths')
    if header.get('collection_contract')==COLLECTION_CONTRACT:
        paths = paths.get(identifier)
        if type(paths) is not dict:
            raise RecordError('collection_contract missing capture input_paths '+str(identifier))
    if any(type(original) is not str or not original or type(relative) is not str or not relative
           for original,relative in paths.items()):
        raise RecordError('collection_contract malformed capture input_paths '+str(identifier))
    return paths


def collection_metadata(header):
    """The closed v2 collection grammar; the marker supplies no observed evidence."""
    if header.get('check') not in ('k1','k2','k3'):
        return
    if type(header.get('collection_contract')) is not str or header['collection_contract']!=COLLECTION_CONTRACT:
        raise RecordError('missing/wrong collection_contract '+COLLECTION_CONTRACT)
    unknown = set(header)-COLLECTION_FIELDS
    if unknown:
        raise RecordError('unknown collection field '+sorted(unknown)[0])
    identities = header.get('identities')
    if type(identities) is not dict or not identities:
        raise RecordError('collection_contract missing phase grammar')
    for phase,identity in identities.items():
        if phase=='mutants':
            continue
        if type(identity) is not dict or type(identity.get('build_profiles')) is not dict:
            raise RecordError('collection_contract missing '+phase+' build_profiles grammar')
    paths,records = header.get('input_paths'),header.get('records')
    if type(paths) is not dict or type(records) is not dict or set(paths)!=set(records):
        raise RecordError('collection_contract input_paths capture population mismatch')
    for identifier in records:
        _capture_input_paths(header,identifier)
    if 'full_suite_run' not in header:
        return
    suite = header['full_suite_run']
    if header.get('scope')=='baseline':
        raise RecordError('full_suite_run forbidden on baseline-only collection')
    if type(suite) is not dict or set(suite)!={'record','receipt','inventory'}:
        raise RecordError('malformed full_suite_run fields')
    if type(suite['record']) is not str or not suite['record'] or suite['record'] not in header.get('records',{}):
        raise RecordError('malformed full_suite_run record selector')
    for name in ('receipt','inventory'):
        if not _immutable_descriptor(suite[name]):
            raise RecordError('malformed full_suite_run '+name+' immutable descriptor')


def _phase_profiles(identity, phase):
    profiles = identity.get('build_profiles')
    if type(profiles) is not dict:
        raise RecordError('collection_contract missing '+phase+' build_profiles grammar')
    records = set()
    for name,entry in profiles.items():
        if name not in BUILD_PROFILES:
            raise RecordError('unknown build profile '+str(name))
        if type(entry) is not dict or set(entry)!={'recipe_source','runtime_identity','build_identity_record','binary_sha256'}:
            raise RecordError('malformed build profile '+name+' fields')
        if not _recipe_source_ok(entry['recipe_source'],name):
            raise RecordError('build profile '+name+' recipe_source')
        if not _runtime_identity_ok(entry['runtime_identity']):
            raise RecordError('build profile '+name+' runtime_identity')
        if not _identity_type_ok('binary_sha256',entry['binary_sha256']):
            raise RecordError('build profile '+name+' binary_sha256')
        selector = entry['build_identity_record']
        if type(selector) is not str or not selector or selector in records:
            raise RecordError('build profile '+name+' missing/duplicate build_identity_record')
        records.add(selector)
    return profiles


def _profile_expectation(identity, purpose, profile):
    """Resolve common identities only from the phase, and binaries only from this actual profile."""
    entry = identity.get('build_profiles',{}).get(profile)
    if entry is None:
        raise RecordError('missing build profile '+str(profile))
    expected = {key:identity[key] for key in CAPTURE_FIELDS[purpose] if key!='binary_sha256'}
    expected.update(build_profile=profile,recipe_source=entry['recipe_source'],runtime_identity=entry['runtime_identity'])
    if 'binary_sha256' in CAPTURE_FIELDS[purpose]:
        expected['binary_sha256']=entry['binary_sha256']
    return expected


def bundle_identities(header):
    """Validate the independent phase-specific request, not captured observations."""
    for key,value in (('B',B),('B_tree',BT)):
        if key not in header:
            raise RecordError('missing '+key)
        if header[key]!=value:
            raise RecordError('binding '+key)
    scope = header.get('scope')
    populations = {'baseline':{'baseline'},'candidate':{'candidate'},'pair':{'baseline','candidate','mutants'},
                   'release':{'release'}}
    if scope not in populations:
        raise RecordError('unknown collection scope '+str(scope))
    identities = header.get('identities')
    reference_only = candidate_reference_layout(header)
    population = populations[scope] | ({'baseline'} if reference_only else set())
    if not isinstance(identities,dict) or set(identities)!=population:
        raise RecordError('contradictory phase identity population for '+scope)
    for role in ('baseline','candidate'):
        if role not in identities:
            continue
        identity = identities[role]
        if header.get('collection_contract')==COLLECTION_CONTRACT:
            _phase_profiles(identity,role)
            identity = {key:value for key,value in identity.items() if key!='build_profiles'}
        errors = identity_findings(role,identity,identity)
        if errors:
            raise RecordError('malformed '+role+' identity '+errors[0])
        if identities[role]['B']!=B or identities[role]['B_tree']!=BT:
            raise RecordError('binding '+role+' baseline')
        if identities[role]['ocaml']!='4.14.2':
            raise RecordError('no reviewed inventory for ocaml '+identities[role]['ocaml'])
        if identities[role]['image']!=PRIMARY_IMAGE:
            raise RecordError('binding '+role+' image')
    if scope=='pair' or reference_only:
        for field in COMMON_RUN_FIELDS:
            if identities['baseline'][field]!=identities['candidate'][field]:
                raise RecordError('binding common '+field)
    if scope=='pair':
        mutants = identities['mutants']
        if not isinstance(mutants,dict):
            raise RecordError('missing mutant identities')
        errors = _inventory('mutant identities',list(mutants),MUTANT_BINDINGS)
        if errors:
            raise RecordError(errors[0])
        for name,observed in mutants.items():
            if not isinstance(observed,dict):
                raise RecordError('malformed mutant identity '+name)
            independent = {k:v for k,v in identities['candidate'].items() if k in CAPTURE_FIELDS['mutant-assertion']}
            independent.update({k:observed.get(k) for k in ('mutant','patch_sha256','binary_sha256')})
            if independent['mutant']!=name:
                raise RecordError('binding mutant name '+name)
            errors = identity_findings('mutant-assertion',observed,independent)
            if errors:
                raise RecordError('binding '+name+' '+errors[0])
    if scope=='release':
        purpose = 'publication-read' if header.get('check')=='k3' else 'release-read'
        identity = identities['release']
        if header.get('collection_contract')==COLLECTION_CONTRACT:
            profiles = _phase_profiles(identity,'release')
            allowed = set(CAPTURE_FIELDS[purpose])|{'build_profiles'}
            if profiles:
                allowed.update(('source_sha256','binary_sha256')+COMMON_RUN_FIELDS)
                for field in ('source_sha256',)+COMMON_RUN_FIELDS:
                    if not _identity_type_ok(field,identity.get(field)):
                        raise RecordError('malformed release identity '+field)
                if 'binary_sha256' in identity and not _identity_type_ok('binary_sha256',identity['binary_sha256']):
                    raise RecordError('malformed release identity binary_sha256')
                if identity['image']!=PRIMARY_IMAGE or identity['ocaml']!='4.14.2':
                    raise RecordError('binding release runtime')
            if set(identity)-allowed:
                raise RecordError('malformed release identity unexpected '+sorted(set(identity)-allowed)[0])
            identity = {key:identity[key] for key in CAPTURE_FIELDS[purpose]}
        errors = identity_findings(purpose,identity,identity)
        if errors:
            raise RecordError('malformed release identity '+errors[0])
        if identities['release']['B']!=B or identities['release']['B_tree']!=BT:
            raise RecordError('binding release baseline')
    return identities


def capture_purposes(header, bindings=None):
    """Derive purpose from the actual execution/stage maps, not a descriptor exemption.

    k1's raw.vm_* roots take their declared purposes before the profiled fallback (_assign_vm_purposes)."""
    identities = bundle_identities(header)
    roles = ('baseline','candidate') if header['scope']=='pair' else (header['scope'],) if header['scope']!='release' else ()
    assigned = {}
    bindings = bindings or {}
    profiled = header.get('collection_contract')==COLLECTION_CONTRACT
    used_profiles = {phase:set() for phase in identities if phase!='mutants'}

    def run_identity(phase, identifier, purpose, allowed=None):
        identity = identities[phase]
        observed = bindings.get(identifier,{})
        profile = observed.get('build_profile') if type(observed) is dict else None
        if not profiled:
            return identity
        # Only an unused historical setup capture may retain its original grammar. It qualifies no profile.
        if profile is None and purpose.endswith('-build') and not identity['build_profiles']:
            return identity
        if not _identity_type_ok('build_profile',profile):
            raise RecordError('missing/unknown build profile '+str(identifier))
        if allowed is not None and profile not in allowed:
            raise RecordError('build profile '+str(identifier)+' contradicts frozen row profile '+repr(allowed))
        used_profiles[phase].add(profile)
        return _profile_expectation(identity,purpose,profile)

    def add(identifier,purpose,expected):
        if not isinstance(identifier,str) or identifier not in header['records']:
            raise RecordError('missing capture '+str(identifier))
        expected = {k:expected[k] for k in _capture_fields(purpose,expected)}
        if identifier in assigned:
            old_purpose,old_expected = assigned[identifier]
            if old_purpose==purpose and old_expected==expected:
                return
            if old_purpose==purpose+'-build' and all(expected.get(k)==v for k,v in old_expected.items()):
                assigned[identifier]=(purpose,expected)
                return
            if purpose==old_purpose+'-build' and all(old_expected.get(k)==v for k,v in expected.items()):
                return
            raise RecordError('contradictory capture purposes '+identifier)
        assigned[identifier]=(purpose,expected)
    for role in roles:
        executions = header.get('executions',{}).get(role)
        stages = header.get('stages',{}).get(role)
        if not isinstance(executions,dict) or not isinstance(stages,dict):
            raise RecordError('missing '+role+' executions/stages')
        source_rows = {row['key']:row for row in expanded_roster(role)} if profiled and executions else {}
        for key,ids in executions.items():
            if not isinstance(ids,list) or not ids or len(ids)!=len(set(ids)):
                raise RecordError('partial execution '+key)
            for identifier in ids:
                allowed = source_rows[key]['allowed_build_profiles'] if key in source_rows else None
                phase = crafted_reference_phase(header,bindings,key,identifier,role)
                add(identifier,phase,run_identity(phase,identifier,phase,allowed))
        if set(stages)!=set(RUN_STAGES):
            raise RecordError('missing '+role+' stage population')
        for identifier in stages.values():
            add(identifier,role+'-build',run_identity(role,identifier,role+'-build'))
        for identifier in header.get('support_captures',{}).get(role,[]):
            add(identifier,role,run_identity(role,identifier,role,('focused-developer','complete-suite-developer')))
    if profiled:
        for phase,identity in identities.items():
            if phase=='mutants':
                continue
            purpose = 'baseline' if phase=='baseline' else 'candidate'
            for profile,entry in identity['build_profiles'].items():
                identifier = entry['build_identity_record']
                actual = bindings.get(identifier,{})
                if type(actual) is not dict or actual.get('build_profile')!=profile:
                    raise RecordError('build profile '+profile+' missing/misbound build_identity_record')
                # The native command must establish a build, not an unused header label.
                add(identifier,purpose+'-build',run_identity(phase,identifier,purpose+'-build'))
        suite = header.get('full_suite_run')
        if suite:
            phase = 'candidate' if 'candidate' in identities else 'release'
            identifier = suite['record']
            add(identifier,'candidate',run_identity(phase,identifier,'candidate',('complete-suite-developer',)))
        for phase,used in used_profiles.items():
            if used!=set(identities[phase]['build_profiles']):
                raise RecordError('build profile population '+phase)
    execution_roles = set(roles) | ({'baseline'} if candidate_reference_requested(header) else set())
    if set(header.get('executions',{}))!=execution_roles:
        raise RecordError('contradictory execution role population')
    if header['scope']=='pair':
        runs = header.get('mutant_runs',{})
        errors = _inventory('mutant runs',list(runs),MUTANT_BINDINGS)
        if errors:
            raise RecordError(errors[0])
        for name,run in runs.items():
            if set(run.get('stages',{}))!={'setup','apply','build'}:
                raise RecordError('mutant setup/apply/build '+name)
            for identifier in run['stages'].values():
                add(identifier,'mutant-build',identities['mutants'][name])
            for identifier in run.get('results',{}).values():
                add(identifier,'mutant-assertion',identities['mutants'][name])
    elif header.get('mutant_runs'):
        raise RecordError('mutants are not part of '+header['scope']+' collection')
    if header.get('check')=='k3' and header['scope']=='release':
        add(header.get('raw',{}).get('api_create'),'publication-create',identities['release'])
    if header.get('check')=='k1':
        _assign_vm_purposes(header,identities,bindings,add,run_identity)
    if profiled:
        for identifier,observed in bindings.items():
            if identifier in assigned or type(observed) is not dict or 'build_profile' not in observed:
                continue
            phase = ('candidate' if 'candidate' in identities else 'release') if 'C' in observed else 'baseline'
            if phase not in identities:
                raise RecordError('build profile capture in wrong phase '+identifier)
            purpose = 'baseline' if phase=='baseline' else 'candidate'
            add(identifier,purpose,run_identity(phase,identifier,purpose))
    if header['scope'] in ('pair','release'):
        identity = identities['candidate'] if header['scope']=='pair' else identities['release']
        purpose = 'publication-read' if header.get('check')=='k3' else 'release-read'
        for identifier in header['records']:
            if identifier not in assigned:
                add(identifier,purpose,identity)
    if set(assigned)!=set(header['records']):
        raise RecordError('unassigned capture purpose '+','.join(sorted(set(header['records'])-set(assigned))))
    return assigned


def _assign_vm_purposes(header, identities, bindings, add, run_identity):
    """capture_purposes' k1 VM branch (root record types v4): each raw.vm_* root takes its one declared purpose.

    raw.vm_source and raw.vm_source_controls are candidate-build under the declared focused-developer C profile;
    raw.vm_runtime is candidate under focused-developer or complete-suite-developer, with the run_identity rule of
    support captures; raw.vm_judge is candidate under raw.vm_runtime's profile. raw.vm_runtime_config names that
    profile's build_identity_record and keeps its existing candidate-build assignment. A raw.vm_* ID that
    support_captures also lists is refused here, so native_support_projection never receives a VM record. A root
    that names no capture is left to authenticate_native_roots, which refuses it. Plan v58: the gate-only capture is
    an ordinary candidate capture that the profiled fallback assigns; a support capture that carries an om1-gate/
    record, or a raw.vm_* root whose om1-gate/ outputs are the gate record raw.vm_source reads (by name and hash in
    header files), is refused (vm-om1-gate-support).
    """
    raw = header.get('raw')
    if raw is None:
        return
    if type(raw) is not dict:
        raise RecordError('vm-root-missing malformed k1 raw VM roots')
    support = _capture_references(header.get('support_captures',{}),header['records'])
    for key in VM_K1_ROOTS:
        if raw.get(key) in support:
            raise RecordError('vm-support-capture raw.'+key+' '+str(raw[key])+' is also listed in support_captures')
    if not any(key in raw for key in VM_K1_ROOTS):
        return
    files = header.get('files') if type(header.get('files')) is dict else {}
    def gate_output(identifier, name):
        descriptor = header['records'].get(identifier)
        path = descriptor.get('path') if type(descriptor) is dict else None
        spec = files.get(path.rstrip('/')+'/om1-gate/'+name) if type(path) is str else None
        return spec.get('sha256') if type(spec) is dict else None
    for identifier in sorted(support,key=str):
        if gate_output(identifier,'argv.txt') is not None:
            raise RecordError('vm-om1-gate-support support capture '+str(identifier)+' carries an om1-gate/ gate record')
    source = raw.get('vm_source')
    paths = (header['input_paths'].get(source) if type(source) is str and type(header.get('input_paths')) is dict
             else None)
    reads = {}
    for original,relative in (paths.items() if type(paths) is dict else ()):
        if type(original) is str and Path(original).parent.name=='om1-gate':
            spec = files.get(relative) if type(relative) is str else None
            reads[Path(original).name] = spec.get('sha256') if type(spec) is dict else None
    for key in VM_K1_ROOTS:
        identifier = raw.get(key)
        if (reads and type(identifier) is str and identifier in header['records'] and
                all(digest is not None and gate_output(identifier,name)==digest for name,digest in reads.items())):
            raise RecordError('vm-om1-gate-support raw.%s %s is the gate capture that raw.vm_source reads' % (key,identifier))
    if 'candidate' not in identities:
        raise RecordError('vm-root-undeclared-purpose the C-only VM roots need the candidate C phase')
    profiles = {}
    developer = ('focused-developer','complete-suite-developer')
    for key,owner,allowed in (('vm_source',None,('focused-developer',)),('vm_source_controls','vm_source',('focused-developer',)),
                              ('vm_runtime',None,developer),('vm_judge','vm_runtime',developer)):
        identifier = raw.get(key)
        if type(identifier) is not str or identifier not in header['records']:
            continue
        if owner in profiles:
            allowed = (profiles[owner],)
        observed = bindings.get(identifier)
        profile = observed.get('build_profile') if type(observed) is dict else None
        if profile not in allowed:
            raise RecordError('vm-profile raw.%s build profile %s, not %s' % (key,profile,' or '.join(allowed)))
        profiles[key] = profile
        purpose = VM_K1_ROOTS[key]
        try:
            expected = run_identity('candidate',identifier,purpose,(profile,))
        except RecordError as exc:
            raise RecordError('vm-profile raw.'+key+' '+exc.reason) from exc
        try:
            add(identifier,purpose,expected)
        except RecordError as exc:
            raise RecordError('vm-root-undeclared-purpose raw.'+key+' '+exc.reason) from exc


def _recorded_path(cwd, argument):
    """A recorded argv path, made absolute under that record's cwd and normalized lexically."""
    return os.path.normpath(os.path.join(cwd,argument))


def _relative(root, name):
    if not isinstance(name,str) or not name or Path(name).is_absolute() or '..' in Path(name).parts:
        raise RecordError('malformed relative path '+repr(name))
    path = (root/name).resolve()
    if not path.is_relative_to(root.resolve()):
        raise RecordError('path escapes bundle '+name)
    return path


def _file_identity(path):
    """{bytes, sha256} of one file, read in 1 MiB blocks."""
    digest=hashlib.sha256()
    size=0
    try:
        with Path(path).open('rb') as stream:
            for block in iter(lambda:stream.read(1024*1024),b''):
                digest.update(block)
                size+=len(block)
    except OSError as exc:
        raise RecordError(('missing ' if isinstance(exc,FileNotFoundError) else 'unreadable ')+str(path)) from exc
    return dict(bytes=size,sha256=digest.hexdigest())


def _digest_file(path, spec):
    if (not isinstance(spec,dict) or set(spec)!={'bytes','sha256'} or type(spec['bytes']) is not int or spec['bytes']<0 or
        type(spec['sha256']) is not str or not re.fullmatch('[0-9a-f]{64}',spec['sha256'])):
        raise RecordError('malformed file identity '+str(path))
    if _file_identity(path)!=spec:
        raise RecordError('contradictory file identity '+str(path))
    return Path(path)


class CaptureBytes(dict):
    """A retained-file index: hash large artifacts in streams, read only parsed values."""
    def __init__(self, paths, digests):
        super().__init__(paths)
        self.digests=digests

    def __getitem__(self, key):
        value=super().__getitem__(key)
        raw=value if isinstance(value,bytes) else _bytes(value)
        if sha256(raw)!=self.digests[key]:
            raise RecordError('contradictory retained bytes '+str(key))
        return raw

    def get(self, key, default=None):
        return self[key] if key in self else default


def load_bundle(path, check_name):
    """Authenticate the one phase-correct v1 wire format, never a facts-only input.

    Each descriptor is {path,kind,bindings,output}; bindings is an observed
    identity retained as an input BEFORE the command. Builds omit not-yet-known
    binary hashes there and retain build-identity.json as an authenticated
    post-build output. Later assertions consume that measured identity.
    output selects a genuine retained sidecar, such as a native .ml.log.
    """
    path = Path(path).resolve()
    header = _json(_bytes(path),path)
    if not isinstance(header,dict):
        raise RecordError('malformed bundle object')
    if 'B' not in header:
        raise RecordError('missing B')
    if type(header.get('schema_version')) is not int or header['schema_version']!=1:
        raise RecordError('unknown version bundle')
    if header.get('check')!=check_name:
        raise RecordError('contradictory check '+str(header.get('check')))
    collection_metadata(header)
    identities = bundle_identities(header)
    for key in ('files','records','input_paths','expected','evidence'):
        if not isinstance(header.get(key),dict) or (key in ('files','records','input_paths') and not header[key]):
            raise RecordError('missing '+key)
    if 'facts' in header or any(k in header for k in ('H','C','C_tree','source_sha256','binary_sha256')):
        raise RecordError('unknown draft wire format: identities must be phase-specific')
    root = path.parent
    blobs = CaptureBytes({name:_digest_file(_relative(root,name),spec) for name,spec in header['files'].items()},
                         {name:spec['sha256'] for name,spec in header['files'].items()})
    bindings = {}
    for name,descriptor in header['records'].items():
        if type(descriptor) is not dict or set(descriptor)!={'path','kind','bindings','output'}:
            raise RecordError('malformed capture descriptor '+name)
        binding = descriptor['bindings']
        if type(binding) is not str or binding not in blobs:
            raise RecordError('missing pre-command identity input '+name)
        bindings[name]=_json(blobs[binding],binding)
    purposes = capture_purposes(header,bindings)
    captures,used_dirs = {},set()
    for name,descriptor in header['records'].items():
        if not isinstance(descriptor,dict) or set(descriptor)!={'path','kind','bindings','output'}:
            raise RecordError('malformed capture descriptor '+name)
        directory = _relative(root,descriptor['path'])
        if directory in used_dirs:
            raise RecordError('contradictory duplicate capture directory '+name)
        used_dirs.add(directory)
        for sidecar in ('record.json','argv.json','stdout.txt','stderr.txt','status.txt'):
            if str((directory/sidecar).relative_to(root)) not in blobs:
                raise RecordError('partial capture '+name+' missing '+sidecar)
        record = read_record(directory,descriptor['kind'])
        for sidecar in record['files']:
            if str((directory/sidecar).relative_to(root)) not in blobs:
                raise RecordError('partial output '+name+' '+sidecar)
        paths = _capture_input_paths(header,name)
        if header.get('collection_contract')==COLLECTION_CONTRACT and set(paths)!=set(record['inputs']):
            raise RecordError('contradictory capture input_paths '+name)
        for original,digest in record['inputs'].items():
            relative = paths.get(original)
            if relative not in blobs or header['files'][relative]['sha256']!=digest:
                raise RecordError('contradictory or missing input '+name+' '+original)
        binding_path = descriptor['bindings']
        if binding_path not in blobs or binding_path not in [paths.get(p) for p in record['inputs']]:
            raise RecordError('missing pre-command identity input '+name)
        observed = bindings[name]
        purpose,independent = purposes[name]
        errors = identity_findings(purpose,observed,independent,argv=record['argv'])
        if errors:
            raise RecordError('binding '+name+' '+errors[0])
        output = descriptor['output']
        if output not in record['files']:
            raise RecordError('missing selected output '+name+' '+str(output))
        outputs = CaptureBytes({n:directory/n for n in record['files']},
                               {n:spec['sha256'] for n,spec in record['files'].items()})
        captures[name]=dict(record=record,stdout=outputs[output],stderr=outputs['stderr.txt'],
            directory=directory,bindings=observed,outputs=outputs,output=output,purpose=purpose,
            inputs=CaptureBytes({p:_relative(root,paths[p]) for p in record['inputs']},record['inputs']))
        if 'build_profile' in independent:
            _profile_inputs(captures[name],purpose,independent)
    if header.get('collection_contract')==COLLECTION_CONTRACT:
        _authenticate_build_profiles(header,captures)
        authenticate_candidate_references(header,captures)
    else:
        for role in ('baseline','candidate'):
            if role in identities:
                _build_measurement(captures[header['stages'][role]['compile']],role,identities[role])
    if header['scope']=='pair':
        for name,run in header['mutant_runs'].items():
            _build_measurement(captures[run['stages']['build']],'mutant-assertion',identities['mutants'][name])
    return header,captures,blobs


def _build_measurement(capture, purpose, expected):
    """A completed build's output, never its pre-build input, binds test binaries."""
    if capture['record']['exit']!=0:
        return
    raw = capture['outputs'].get('build-identity.json')
    if raw is None:
        raise RecordError('missing post-build measurement build-identity.json')
    measured = _json(raw,'build-identity.json')
    errors = identity_findings(purpose,measured,expected)
    if errors:
        raise RecordError('binding post-build measurement '+errors[0])
    if 'build_profile' in expected:
        profile = expected['build_profile']
        argv = capture['record']['argv']
        command = expected['recipe_source']['build']+' "$W/out/build.log"'
        prefix = '. "$1/treebuild.sh"; '
        budget = 'if [ -n "${TB_NJOBS:-}" ]; then tb_cpu_budget || exit 2; fi; '
        if (len(argv)!=5 or Path(argv[0]).name!='bash' or argv[1]!='-c' or argv[3]!='treebuild' or
                argv[2] not in (prefix+command,prefix+budget+command)):
            raise RecordError('build profile '+profile+' actual recipe/command mismatch')
        if 'build_jobs' in capture['bindings'] and not _same(capture['bindings']['build_jobs'],measured.get('build_jobs')):
            raise RecordError('binding post-build measurement build_jobs')
        if 'dependency_manifest' in measured:
            raw = capture['outputs'].get('dependency-manifest.json')
            if raw is None or not _same(_json(raw,'dependency-manifest.json'),measured['dependency_manifest']):
                raise RecordError('binding post-build dependency_manifest')
        _profile_runtime(capture,expected)


def _profile_inputs(capture, purpose, expected):
    """Read kit request/recorder sidecars without turning their labels into observations."""
    for path in capture['inputs']:
        name = Path(path).name
        if name not in ('build-input.json','build-identity.json','request.json','source.json','tests.json','tests-pin.json'):
            continue
        raw = capture['inputs'][path]
        if name in ('build-input.json','build-identity.json'):
            if purpose.endswith('-build') and name=='build-identity.json':
                raise RecordError('build setup cannot consume future build-identity.json')
            errors = identity_findings(purpose,_json(raw,name),expected)
            if errors:
                raise RecordError('build profile input '+name+' '+errors[0])
        elif name=='request.json':
            request = _json(raw,name)
            if type(request) is not dict:
                raise RecordError('malformed build profile request')
            for field in ('build_profile','recipe_source'):
                if not _same(request.get(field),expected[field]):
                    raise RecordError('build profile request '+field)
            commit = expected['B'] if purpose.startswith('baseline') else expected['C']
            if request.get('commit')!=commit:
                raise RecordError('build profile request source commit')
        elif name in ('source.json','tests.json','tests-pin.json'):
            document = _json(raw,name)
            if type(document) is not dict:
                raise RecordError('malformed build profile input '+name)
            if name=='tests-pin.json':
                if document.get('generation')!=expected['tests_generation']:
                    raise RecordError('build profile tests_generation')
            else:
                field = 'source_sha256' if name=='source.json' else 'tests_sha256'
                archive = document.get('archive')
                if type(archive) is not dict or archive.get('sha256')!=expected[field]:
                    raise RecordError('build profile input '+field)
                if name=='source.json':
                    baseline = purpose.startswith('baseline')
                    for key,value in (('commit',expected['B' if baseline else 'C']),
                                      ('tree',expected['B_tree' if baseline else 'C_tree'])):
                        if document.get(key)!=value:
                            raise RecordError('build profile input source '+key)
                    if not baseline and not _same(document.get('parents'),expected['C_parents']):
                        raise RecordError('build profile input source parents')


def _profile_runtime(capture, expected):
    """Read the kit's attached native compiler configuration and compiled-probe records."""
    outputs = capture['outputs']
    raw = outputs.get('runtime.json')
    if raw is None:
        raise RecordError('build profile missing native runtime.json')
    measured = _json(raw,'runtime.json')
    runtime = expected['runtime_identity']
    if type(measured) is not dict or set(measured)!=set(runtime)-{'id'}:
        raise RecordError('build profile malformed native runtime')
    image = measured.get('image')
    if type(image) is not str or image.rsplit('@',1)[-1]!=runtime['image']:
        raise RecordError('build profile native runtime image')
    for field in ('ocaml','word_size','last_non_constant_constructor_tag'):
        if not _same(measured.get(field),runtime[field]):
            raise RecordError('build profile native runtime '+field)
    records = {}
    source_hashes = {}
    for source in ('source.json','tests.json','tests-pin.json'):
        matches = [digest for path,digest in capture['record']['inputs'].items() if Path(path).name==source]
        if len(matches)!=1:
            raise RecordError('build profile missing/duplicate runtime '+source)
        source_hashes[source]=matches[0]
    for name in ('runtime-command','runtime-compile','runtime-run'):
        required = [name+'/'+leaf for leaf in ('record.json','argv.json','stdout.txt','stderr.txt','status.txt')]
        if any(leaf not in outputs for leaf in required):
            raise RecordError('build profile missing native '+name)
        record = read_record(capture['directory']/name,'execution')
        if record['exit']!=0:
            raise RecordError('setup build profile '+name)
        for source,digest in source_hashes.items():
            matches = [value for path,value in record['inputs'].items() if Path(path).name==source]
            if matches!=[digest]:
                raise RecordError('build profile native runtime '+source+' source binding')
        if any(Path(path).name=='build-identity.json' for path in record['inputs']):
            raise RecordError('setup native runtime consumes future build-identity.json')
        records[name]=record
    if records['runtime-command']['argv']!=['ocamlfind','ocamlopt','-config']:
        raise RecordError('build profile runtime configuration command')
    text = _text(outputs['runtime-command/stdout.txt'],'runtime configuration')
    # The C-only VM rule judges these same measured lines (vm_config_findings). Where this generic rule refuses
    # them first, its refusal names the vm-config-* finding of the same line, so that control stays attributable.
    vm_config = vm_config_findings(text)
    def refused(reason, *prefixes):
        named = next((finding for finding in vm_config if finding.startswith(prefixes)),None)
        return RecordError(reason if named is None else reason+' ('+named+')')
    config = {}
    for line in text.splitlines():
        key,separator,value = line.partition(': ')
        if not separator or not key:
            raise refused('build profile malformed runtime configuration','vm-config-aliased configuration line %r' % line)
        if key in config:
            raise refused('build profile malformed runtime configuration','vm-config-duplicate %s ' % key)
        config[key]=value
    for key,code,want in (('version','vm-config-version',runtime['ocaml']),
                          ('word_size','vm-config-word-size',str(runtime['word_size']))):
        if config.get(key)!=want:
            raise refused('build profile runtime configuration mismatch','vm-config-missing '+key,
                          'vm-config-missing empty','%s %s is ' % (code,key))
    compiled,ran = records['runtime-compile']['argv'],records['runtime-run']['argv']
    if (len(compiled)!=5 or compiled[:3]!=['ocamlfind','ocamlopt','-o'] or
            Path(compiled[3]).name!='runtime-probe.exe' or Path(compiled[4]).name!='runtime-probe.ml'):
        raise RecordError('build profile runtime compile command')
    if ran!=[compiled[3]]:
        raise RecordError('build profile runtime probe command')
    probe = _json(outputs['runtime-run/stdout.txt'],'runtime probe')
    want = dict(schema_version=1,**{key:runtime[key] for key in ('ocaml','word_size','last_non_constant_constructor_tag')})
    if not _same(probe,want):
        raise RecordError('build profile native runtime probe mismatch')


def _authenticate_build_profiles(header, captures):
    """Authenticate each used build separately, including release-install; no primary-binary fallback."""
    for phase,identity in header['identities'].items():
        if phase=='mutants':
            continue
        purpose = 'baseline' if phase=='baseline' else 'candidate'
        for profile,entry in identity['build_profiles'].items():
            identifier = entry['build_identity_record']
            build = captures[identifier]
            expected = _profile_expectation(identity,purpose,profile)
            consumed = any(capture['purpose']==purpose and capture['bindings'].get('build_profile')==profile and
                           capture['bindings'].get('source_sha256')==identity['source_sha256']
                           for capture in captures.values())
            if build['record']['exit']!=0 and consumed:
                raise RecordError('setup build profile '+phase+'/'+profile)
            _build_measurement(build,purpose,expected)
    complete = any(capture['purpose']=='candidate' and Path(capture['record']['argv'][0]).name=='make' and
                   'all' in capture['record']['argv'] and
                   ('test-suite' in capture['record']['argv'] or Path(capture['record']['cwd']).name=='test-suite')
                   for capture in captures.values())
    if complete and 'full_suite_run' not in header:
        raise RecordError('missing full_suite_run metadata for native complete suite')



def _pointer(value, pointer):
    if pointer=='':
        return value
    if not isinstance(pointer,str) or not pointer.startswith('/'):
        raise RecordError('malformed JSON pointer '+str(pointer))
    for part in pointer[1:].split('/'):
        key = part.replace('~1','/').replace('~0','~')
        try:
            value = value[int(key)] if isinstance(value,list) else value[key]
        except (KeyError,IndexError,ValueError,TypeError) as exc:
            raise RecordError('partial JSON pointer '+pointer) from exc
    return value


def capture_from_record(path, output='stdout.txt', input_paths=None):
    """Authenticate one raw transport for a native leaf predicate, not a release pass."""
    # input_paths is this record's original -> local-file index, not a collection-wide input_paths object.
    directory = Path(path)
    record = read_record(directory,'execution')
    if output not in record['files']:
        raise RecordError('missing selected output '+output)
    outputs = {name:_bytes(directory/name) for name in record['files']}
    inputs={}
    for original,actual in (input_paths or {}).items():
        raw=_bytes(actual)
        if sha256(raw)!=record['inputs'].get(original):
            raise RecordError('contradictory captured input '+original)
        inputs[original]=raw
    return dict(record=record,stdout=outputs[output],stderr=outputs['stderr.txt'],directory=directory,
                outputs=outputs,output=output,bindings={},inputs=inputs,
                input_files={name:Path(actual) for name,actual in (input_paths or {}).items()})


# The provenance notch (dispatch://BET-2522/comment/9d9ef322-23c4-41d4-9d32-1075603bf1f2): one fenced machine block in
# the -m text of a knives note on legion/BET-2522, holding validate_provenance's structured fields. The note's own
# subject, kind, anchor and evidence are the knives entry's, never the block's.
KNIVES_NOTE_SUBJECT = 'legion/BET-2522'
KNIVES_NOTE_READ = ('notch',KNIVES_NOTE_SUBJECT,'--repo','rocq','--json')
KNIVES_NOTE_ENTRY_FIELDS = ('subject','kind','anchor','evidence')
KNIVES_NOTE_BLOCKS = {'rocq-release-provenance-notch':('originals','hunk_maps','legacy_exclusions','release_resolution',
                                                       'sole_active_member','exclusions','untouched')}


def _knives_note_entry(pointer):
    """A knives-note-block leaf pointer: (the selected /entries/<n> index, the rest of the pointer into its value)."""
    match = re.fullmatch(r'/entries/(0|[1-9][0-9]*)(/.*)?',pointer) if type(pointer) is str else None
    if match is None:
        raise RecordError('knives note block pointer must select /entries/<n>: '+repr(pointer))
    return int(match[1]),match[2] or ''


def knives_note_block(capture, parser, pointer):
    """parser knives-note-block:<block>: the one fenced <block> JSON of the knives note that pointer /entries/<n> selects.

    Only the exact native `knives notch legion/BET-2522 --repo rocq --json` read at exit 0 is accepted: no other
    subject or repository, no filter (--events, --dispositions, --verify, --pr), no write and no --jq. Its entries are
    complete (matched equals their number). The selected entry is a note on that subject whose text holds exactly
    one such block with exactly the block's fields. The value is the block plus the entry's own subject, kind, anchor
    and evidence; a block naming one of them is refused, never merged over the entry. The rest of the pointer selects
    within that value.
    """
    name = parser.partition(':')[2]
    if name not in KNIVES_NOTE_BLOCKS:
        raise RecordError('unknown knives note block '+name)
    index,rest = _knives_note_entry(pointer)
    record = capture['record']
    argv = record['argv']
    if Path(argv[0]).name!='knives' or tuple(argv[1:])!=KNIVES_NOTE_READ:
        raise RecordError('unsupported knives note read '+' '.join(argv[1:]))
    if record['exit']!=0:
        raise RecordError('failed native knives note read exit '+str(record['exit']))
    native = _capture_value(capture,'json')
    entries = native.get('entries') if type(native) is dict else None
    if type(entries) is not list or native.get('repo')!='rocq' or native.get('matched')!=len(entries):
        raise RecordError('malformed or truncated knives note read')
    if index>=len(entries) or type(entries[index]) is not dict:
        raise RecordError('missing knives note entry /entries/'+str(index))
    entry = entries[index]
    if entry.get('subject')!=KNIVES_NOTE_SUBJECT:
        raise RecordError('knives note entry subject %r, required %s' % (entry.get('subject'),KNIVES_NOTE_SUBJECT))
    if entry.get('kind')!='note':
        raise RecordError('knives note entry kind %r, required note' % (entry.get('kind'),))
    text = entry.get('text')
    blocks = re.findall(r'```'+re.escape(name)+r'\n(.*?)\n```',text,re.S) if type(text) is str else []
    if len(blocks)!=1:
        raise RecordError('%d %s blocks in the knives note, required 1' % (len(blocks),name))
    block = _json(blocks[0],name)
    if type(block) is not dict:
        raise RecordError(name+' block is not an object')
    named = [field for field in KNIVES_NOTE_ENTRY_FIELDS if field in block]
    if named:
        raise RecordError(name+' block names knives entry field '+', '.join(named))
    fields = set(KNIVES_NOTE_BLOCKS[name])
    if set(block)!=fields:
        raise RecordError(name+' block fields '+', '.join(sorted(set(block)^fields)))
    return _pointer(dict(block,**{field:entry.get(field) for field in KNIVES_NOTE_ENTRY_FIELDS}),rest)


def _leaf_value(capture, parser, pointer):
    """One evidence leaf: the parser's value at pointer. A knives note block is read at the entry its pointer selects."""
    if parser.startswith('knives-note-block:'):
        return knives_note_block(capture,parser,pointer)
    return _pointer(_capture_value(capture,parser),pointer)


def capture_leaf(capture, parser, pointer=''):
    return copy.deepcopy(_leaf_value(capture,parser,pointer))


def _write_capture(capture):
    directory,record = capture['directory'],capture['record']
    _save_json(directory/'argv.json',record['argv'])
    (directory/'status.txt').write_text(str(record['exit'])+'\n')
    for name in record['files']:
        raw = _bytes(directory/name)
        record['files'][name]=dict(path=str(directory/name),bytes=len(raw),sha256=sha256(raw))
    _save_json(directory/'record.json',record)
    capture['outputs']={n:_bytes(directory/n) for n in record['files']}
    capture['stdout']=capture['outputs'][capture['output']]
    capture['stderr']=capture['outputs']['stderr.txt']


def plant_capture_leaf(capture, parser, pointer, replacement):
    """Plant one parsed deciding value in a PRIVATE capture, then rebind its transport.

    This is the inverse of capture_leaf, used by mutate and native-leaf
    regressions. It never writes a replacement captured-positive execution.
    """
    value = capture_leaf(capture,parser)
    wanted = _replace_pointer(value,_pointer_parts(pointer),replacement)
    directory,record = capture['directory'],capture['record']
    output = directory/capture['output']
    original = _text(capture['stdout'],'selected output')
    if parser=='cyclic-placements':
        path,_ = _cyclic_index(capture)
        _save_json(directory/path,wanted)
        root = path[:-len('cyclic-placements.json')]
        if type(wanted) is dict:
            for field,subdir,filename in (('placements','runs','placement.json'),('references','refs','reference.json')):
                entries = wanted.get(field)
                if type(entries) is not list:
                    continue
                for row in entries:
                    if type(row) is not dict or type(row.get('name')) is not str:
                        continue
                    name = root+subdir+'/'+row['name']+'/'+filename
                    if name in record['files']:
                        _save_json(directory/name,row)
        _write_capture(capture)
        return
    if parser.endswith('-ids') or parser.startswith('unit-ids:'):
        if parser.startswith('unit-ids:'):
            base = 'unit:'+parser.partition(':')[2]
        else:
            base = {'cyclic-ids':'cyclic','forge-ids':'forge','compare-ids':'compare',
                    'lazy-ids':'lazy-ids','judge-ids':'judge-ids'}[parser]
        if base in ('cyclic',) or base.startswith('unit:'):
            old = _capture_value(capture,base)
            lookup = {row['id']:row for row in old}
            first = old[0] if old else None
            if first is None and wanted:
                raise RecordError('cannot extend an empty native assertion list')
            rows = [dict(copy.deepcopy(lookup.get(key,first)),id=key) for key in wanted]
            plant_capture_leaf(capture,base,'',rows)
            return
        if base=='compare':
            state = _capture_value(capture,'compare')
            state['keys']=wanted
            plant_capture_leaf(capture,'compare','',state)
            return
        if base=='forge':
            old = parse_forge_rows(original)
            if not old and wanted:
                raise RecordError('cannot extend an empty native forge list')
            template = next(iter(old.values()),{})
            lines = ['forge %s: %s exit=%d%s' % (name,assertion,code,' error='+error if error is not None else '')
                     for name in wanted for assertion,(code,error) in old.get(name,template).items()]
            keep = [l for l in original.splitlines() if not re.search(r'forge [\w-]+: .* exit=',l)]
        elif base=='lazy-ids':
            existing = {m[1]:m[0] for m in re.finditer(r'^LAZY (\S+) .+$',original,re.M)}
            lines = [existing.get(key,'LAZY '+key+' ok') for key in wanted]
            keep = [l for l in original.splitlines() if not l.startswith('LAZY ')]
        else:
            existing = {key:line for line in original.splitlines() for key in parse_judges_methods(line)}
            lines = [existing.get(key,key+' (__main__.C6LinearRule.'+key+') ... ok') for key in wanted]
            keep = [l for l in original.splitlines() if not parse_judges_methods(l)]
        output.write_text('\n'.join(lines+keep)+'\n')
        _write_capture(capture)
        return
    if parser.startswith('input-json:') or parser in ('case-id','case','bindings'):
        if parser=='bindings':
            basename = capture.get('binding_file')
            paths = [p for p in record['inputs'] if p==basename]
        else:
            basename = parser.partition(':')[2] if ':' in parser else 'release-case.json'
            paths = [p for p in record['inputs'] if Path(p).name==basename]
        if len(paths)!=1 or paths[0] not in capture.get('input_files',{}):
            raise RecordError('missing writable captured input '+str(basename))
        target = capture['input_files'][paths[0]]
        native = _json(_bytes(target))
        if parser=='case-id':
            native['key']=wanted
        elif parser=='case':
            native['key']=native['key'].split('/',1)[0]+'/'+wanted
        else:
            native=wanted
        _save_json(target,native)
        record['inputs'][paths[0]]=sha256(_bytes(target))
        record['inputs_after'][paths[0]]=record['inputs'][paths[0]]
        capture.setdefault('inputs',{})[paths[0]]=_bytes(target)
        if parser=='bindings':
            capture['bindings']=native
        _write_capture(capture)
        return
    if parser=='request-json':
        argv=record['argv']
        inputs=[argv[i+1] if arg=='--input' else arg.partition('=')[2]
                for i,arg in enumerate(argv) if arg=='--input' or arg.startswith('--input=')]
        if inputs:
            argument=inputs[0]
            original_path=_recorded_path(record['cwd'],argument)
            if original_path not in capture.get('input_files',{}):
                raise RecordError('missing writable publisher input '+original_path)
            target=capture['input_files'][original_path]
        else:
            target=directory/'publisher-request.mutation.json'
            original_path=str(target)
            kept=argv[:2]
            index=2
            while index<len(argv):
                if argv[index] in ('-f','--raw-field','-F','--field'):
                    index+=2
                elif argv[index].startswith(('--raw-field=','--field=')):
                    index+=1
                else:
                    kept.append(argv[index])
                    index+=1
            record['argv']=kept+['--input',original_path]
            capture.setdefault('input_files',{})[original_path]=target
            if 'bundle_context' in capture:
                root,header,identifier=capture['bundle_context']
                relative=str(target.relative_to(root))
                _capture_input_paths(header,identifier)[original_path]=relative
                header['files'][relative]={}
        _save_json(target,wanted)
        raw=_bytes(target)
        record['inputs'][original_path]=sha256(raw)
        record['inputs_after'][original_path]=sha256(raw)
        capture.setdefault('inputs',{})[original_path]=raw
        _write_capture(capture)
        return
    if parser=='record':
        capture['record']=wanted
    elif parser in ('status','exit-status','exit-zero'):
        if parser in ('status','exit-status') and wanted=='missing':
            (directory/'record.json').unlink()
            return
        allowed=('ok','setup') if parser=='status' else ('ok','failed')
        if parser in ('status','exit-status') and wanted not in allowed:
            raise RecordError('invalid native status inverse '+str(wanted))
        if parser=='exit-zero' and type(wanted) is not bool:
            raise RecordError('invalid exit-zero inverse')
        record['exit']=0 if wanted in ('ok',True) else 1
    elif parser=='reason':
        (directory/'stderr.txt').write_text(wanted+('\n' if wanted else ''))
    elif parser=='text':
        output.write_text(wanted)
    elif parser=='unit-summary':
        if wanted is not False:
            raise RecordError('unit-summary inverse only removes an existing summary')
        output.write_text(UNIT_SUMMARY.sub('',original))
    elif parser=='unit' or parser.startswith('unit:'):
        suite = parser.partition(':')[2] if ':' in parser else 'marshalScan_test'
        labels = {_unit_identity(suite,label):label for label,_ in parse_native_unit_log(original,
                    manifest('consumer:'+suite) if suite!='marshalScan_test' else ())}
        rows = []
        for row in wanted:
            key,status = row['id'],row['status']
            label = labels.get(key,key)
            if status not in ('succeeded','failed','did-not-succeed'):
                raise RecordError('invalid unit status inverse '+str(status))
            word = {'succeeded':'SUCCEEDED','failed':'FAILED','did-not-succeed':'DID NOT SUCCEED'}[status]
            rows.append('TEST '+word+': '+label+(' (planted assertion failure)' if status!='succeeded' else ''))
        keep = [l for l in original.splitlines() if not re.match(r'^TEST (SUCCEEDED|FAILED|DID NOT SUCCEED): ',l)]
        output.write_text('\n'.join(rows+keep)+'\n')
    elif parser=='notice-judgment':
        if not _same(wanted.get('author'),value.get('author')):
            raise RecordError('notice judgment author is native metadata; mutate the native comment author')
        block = {key:item for key,item in wanted.items() if key!='author'}
        plant_capture_leaf(capture,'dispatch-block:rocq-release-notice-judgment','',block)
        return
    elif parser=='notice-publication':
        if wanted['inputs']!=record['inputs']:
            root,header,identifier = capture['bundle_context']
            paths = _capture_input_paths(header,identifier)
            for path,digest in wanted['inputs'].items():
                if path not in record['inputs']:
                    raise RecordError('publication inverse cannot invent a captured input '+path)
                if digest==record['inputs'][path]:
                    continue
                # The notice body was changed first in the same mutation; bind the actual selected file bytes.
                bodies = []
                for node in header['evidence'].get('reconciliation',{}).values():
                    if type(node) is not dict or 'comment' not in node:
                        continue
                    native = _resolve_recipe_leaf(root,header,node['comment'])
                    body = native.get('comment',{}).get('body') if type(native) is dict else None
                    if type(body) is str and sha256(body.encode())==digest:
                        bodies.append(body.encode())
                if not bodies or any(body!=bodies[0] for body in bodies):
                    raise RecordError('publication inverse has no exact retained replacement input '+path)
                capture['input_files'][path].write_bytes(bodies[0])
            for path in set(record['inputs'])-set(wanted['inputs']):
                paths.pop(path)
            record['inputs'] = copy.deepcopy(wanted['inputs'])
            record['inputs_after'] = dict(record['inputs'])
        for field in ('argv','cwd','exit'):
            record[field] = copy.deepcopy(wanted[field])
        output.write_text(wanted['stdout'])
    elif parser=='json' or parser.startswith('dispatch-block:'):
        native = _json(original)
        if parser=='json':
            native = wanted
        else:
            comment = native.get('comment',native)
            match = re.search(r'```'+re.escape(parser.partition(':')[2])+r'\n(.*?)\n```',comment['body'],re.S)
            if not match:
                raise RecordError('missing native block inverse')
            comment['body']=comment['body'][:match.start(1)]+json.dumps(wanted,sort_keys=True)+comment['body'][match.end(1):]
        _save_json(output,native)
    elif parser.startswith('argv:') or parser=='reader-name':
        if parser=='reader-name':
            at = reader_invocation_index(record['argv'])+1
        else:
            at = record['argv'].index(parser.partition(':')[2])+1
        record['argv'][at]=wanted
    elif parser in ('reader','reader-verdict'):
        if parser=='reader':
            record['argv']=wanted['argv']
            record['exit']=wanted['exit']
            output.write_text(wanted['stdout'])
            (directory/'stderr.txt').write_text(wanted['stderr'])
            if wanted.get('head')!=value.get('head'):
                if '--head' not in record['argv']:
                    raise RecordError('head inverse requires the captured --head command')
                record['argv'][record['argv'].index('--head')+1]=wanted['head']
            if (wanted.get('reader_sha256')!=value.get('reader_sha256') or
                    wanted.get('provenance_owners_sha256')!=value.get('provenance_owners_sha256')):
                raise RecordError('reader and provenance-owner digests are captured inputs; mutate that file leaf')
        else:
            record['exit']=wanted['exit']
            lines = original.splitlines()
            if lines:
                lines[-1]=wanted['verdict']
            else:
                lines=[wanted['verdict']]
            output.write_text('\n'.join(lines)+'\n')
    elif parser=='cyclic':
        rows = [('ok '+r['id'] if r['status']=='ok' else 'FAIL %s (path %s): %s' % (r['id'],r['paths'],r['reason']))
                for r in wanted]
        keep = [l for l in original.splitlines() if not re.match(r'^(ok |FAIL \S+ \(path )',l)]
        output.write_text('\n'.join(rows+keep)+'\n')
    elif parser=='forge':
        rows = ['forge %s: %s exit=%d%s' % (name,assertion,code,' error='+error if error is not None else '')
                for name,assertions in wanted.items() for assertion,(code,error) in assertions.items()]
        keep = [l for l in original.splitlines() if not re.search(r'forge [\w-]+: .* exit=',l)]
        output.write_text('\n'.join(rows+keep)+'\n')
    elif parser=='compare':
        old_rows = _compare_rows(original)
        if wanted['keys']!=value['keys']:
            details = {k:l for l in original.splitlines() for k,_ in _compare_rows(l)}
            rows = [details.get(k,'ok '+k) for k in wanted['keys']]
            keep = [l for l in original.splitlines() if not _compare_rows(l)]
            output.write_text('\n'.join(rows+keep)+'\n')
        elif wanted['summary']!=value['summary']:
            counts = wanted['summary']
            output.write_text(re.sub(r'compare.sh: \d+ ok, \d+ skipped, \d+ held',
                'compare.sh: {ok} ok, {skipped} skipped, {held} held'.format(**counts),original))
        elif wanted['kinds']!=value['kinds']:
            lines = []
            for line in original.splitlines():
                rows = _compare_rows(line)
                if rows and wanted['kinds'].get(rows[0][0])!=dict(old_rows)[rows[0][0]]:
                    line = 'ok '+rows[0][0]+(': the challenge does not compile' if wanted['kinds'][rows[0][0]]=='challenge-compile-guard' else '')
                lines.append(line)
            output.write_text('\n'.join(lines)+'\n')
    elif parser=='outcome':
        record['exit']=wanted['exit']
        if wanted['timed_out']:
            record['exit']=124
        elif wanted['signal']:
            try:
                record['exit']=-abs(int(wanted['signal']))
            except (TypeError,ValueError) as exc:
                raise RecordError('outcome signal inverse requires its numeric signal') from exc
        if wanted['output']!=value['output']:
            output.write_text(wanted['output'])
            (directory/'stderr.txt').write_text('')
        if wanted['compare_out']!=value['compare_out']:
            if '-compare-out' not in record['argv']:
                raise RecordError('missing compare-out capture to mutate')
            filename = Path(record['argv'][record['argv'].index('-compare-out')+1]).name
            target = directory/filename
            if wanted['compare_out'] is None:
                target.unlink(missing_ok=True)
                record['files'].pop(filename,None)
            else:
                target.write_text(wanted['compare_out'])
                record['files'][filename]={}
    elif parser=='junit' or parser.startswith('junit:'):
        filename = parser.partition(':')[2] if ':' in parser else capture['output']
        target = directory/filename
        tree = ET.fromstring(_text(capture['outputs'][filename],filename))
        nodes = list(tree.iter('testcase'))
        existing = {n.get('classname','')+'::'+n.get('name',''):n for n in nodes}
        for parent in tree.iter():
            for node in list(parent):
                if node.tag=='testcase':
                    parent.remove(node)
        parent = next(tree.iter('testsuite'),tree)
        for row in wanted:
            if row['collected_id'] not in existing:
                raise RecordError('new JUnit identity inverse requires an actual collected case')
            node = copy.deepcopy(existing[row['collected_id']])
            failure = node.find('failure')
            for element in list(node):
                if element.tag in ('failure','error','skipped'):
                    node.remove(element)
            if row['status']!='passed':
                if row['status']=='failed' and failure is not None:
                    node.append(copy.deepcopy(failure))
                else:
                    ET.SubElement(node,{'failed':'failure','error':'error','skipped':'skipped'}[row['status']])
            props = [p for p in node.findall('./properties/property') if p.get('name')=='scanner_observed']
            if row['scanner_observed'] is not None:
                if not props:
                    properties = node.find('properties')
                    if properties is None:
                        properties = ET.SubElement(node,'properties')
                    props=[ET.SubElement(properties,'property',{'name':'scanner_observed'})]
                props[0].set('value',json.dumps(row['scanner_observed'],sort_keys=True))
            elif props:
                node.find('properties').remove(props[0])
            parent.append(node)
        target.write_bytes(ET.tostring(tree,encoding='utf-8'))
    else:
        raise RecordError('unknown native inverse '+parser)
    _write_capture(capture)


def _captured_input(capture, argument):
    original=_recorded_path(capture['record']['cwd'],argument)
    if original not in capture.get('inputs',{}):
        raise RecordError('missing authenticated request input '+original)
    raw=capture['inputs'][original]
    if sha256(raw)!=capture['record']['inputs'].get(original):
        raise RecordError('contradictory request input '+original)
    return raw


def publisher_request(capture):
    """Read the actual gh api commit request from captured --input or native field flags."""
    argv=capture['record']['argv']
    if Path(argv[0]).name!='gh' or len(argv)<3 or argv[1]!='api':
        raise RecordError('publisher request is not a native gh api command')
    options,endpoint=[],None
    index=2
    value_flags={'--method','-X','--input','--field','-F','--raw-field','-f','--header','-H','--hostname'}
    while index<len(argv):
        token=argv[index]
        if token in value_flags:
            if index+1==len(argv):
                raise RecordError('partial gh api request '+token)
            options.append((token,argv[index+1]))
            index+=2
        elif any(token.startswith(flag+'=') for flag in value_flags if flag.startswith('--')):
            flag,value=token.split('=',1)
            options.append((flag,value))
            index+=1
        elif token in ('--silent','--verbose'):
            index+=1
        elif token.startswith('-'):
            raise RecordError('unreadable publisher request option '+token)
        elif endpoint is None:
            endpoint=token
            index+=1
        else:
            raise RecordError('duplicate publisher endpoint')
    if endpoint is None or not re.fullmatch(r'/?repos/[^/]+/[^/]+/git/commits',endpoint):
        raise RecordError('publisher request is not the commit-creation endpoint')
    if '{' in endpoint or '}' in endpoint:
        raise RecordError('unresolved gh publisher endpoint')
    inputs=[value for flag,value in options if flag=='--input']
    fields=[(flag,value) for flag,value in options if flag in ('--field','-F','--raw-field','-f')]
    methods=[value for flag,value in options if flag in ('--method','-X')]
    if len(methods)>1 or (methods[0] if methods else 'POST' if fields or inputs else 'GET')!='POST':
        raise RecordError('publisher request must be one POST')
    if inputs:
        if len(inputs)!=1 or fields:
            raise RecordError('ambiguous publisher body/query input')
        if inputs[0]=='-':
            raise RecordError('publisher stdin was not retained as an authenticated --input file')
        request=_json(_captured_input(capture,inputs[0]),'publisher request')
        if not isinstance(request,dict):
            raise RecordError('publisher request must be a JSON object')
        return request
    request={}
    for flag,entry in fields:
        key,equals,value=entry.partition('=')
        if flag in ('--field','-F') and any(token in value for token in ('{owner}','{repo}','{branch}')):
            raise RecordError('unresolved gh request placeholder')
        if flag in ('--field','-F'):
            if value.startswith('@'):
                if value=='@-':
                    raise RecordError('unretained gh field stdin')
                value=_text(_captured_input(capture,value[1:]),'gh field')
            elif value in ('true','false','null'):
                value={'true':True,'false':False,'null':None}[value]
            elif re.fullmatch(r'-?(0|[1-9][0-9]*)',value):
                number=int(value)
                value=number if -(2**63)<=number<2**63 else value
        match=re.fullmatch(r'([A-Za-z_][A-Za-z_0-9]*)(\[[A-Za-z_][A-Za-z_0-9]*\]|\[\])?',key)
        if not match:
            raise RecordError('unreadable gh publisher field '+key)
        name,suffix=match.groups()
        if suffix=='[]':
            if name in request and not isinstance(request[name],list):
                raise RecordError('contradictory gh field '+key)
            request.setdefault(name,[])
            if equals:
                request[name].append(value)
        elif suffix:
            child=suffix[1:-1]
            if name in request and not isinstance(request[name],dict):
                raise RecordError('contradictory gh field '+key)
            if child in request.setdefault(name,{}):
                raise RecordError('duplicate gh field '+key)
            request[name][child]=value
        else:
            if not equals or name in request:
                raise RecordError('missing/duplicate gh field '+key)
            request[name]=value
    return request


def _capture_value(capture, parser):
    record = capture['record']
    stdout = _text(capture['stdout'],'stdout')
    stderr = _text(capture['stderr'],'stderr')
    argv = record['argv']
    if parser=='cyclic-placements':
        return _cyclic_index(capture)[1]
    tool = Path(argv[0]).name
    if parser=='record':
        return record
    if parser=='request-json':
        return publisher_request(capture)
    if parser=='bindings':
        return capture['bindings']
    if parser.startswith('input-json:'):
        basename = parser.partition(':')[2]
        if basename!='release-case.json':
            raise RecordError('arbitrary retained JSON is not a native observation; use request-json for an actual API request')
        matching = [path for path in capture.get('inputs',{}) if Path(path).name==basename]
        if len(matching)!=1:
            raise RecordError('missing/duplicate captured input '+basename)
        value=_json(capture['inputs'][matching[0]],basename)
        if type(value) is not dict or set(value)!={'key'} or type(value['key']) is not str:
            raise RecordError('malformed captured release case')
        return value
    if parser=='case-id':
        value = _capture_value(capture,'input-json:release-case.json')
        if not isinstance(value,dict) or set(value)!={'key'} or type(value['key']) is not str:
            raise RecordError('malformed captured release case')
        return value['key']
    if parser=='case':
        return _capture_value(capture,'case-id').split('/',1)[1]
    if parser=='cyclic-ids':
        return [r[0] for r in parse_cyclic_log(stdout)]
    if parser=='lazy-ids':
        return parse_lazy_rows(stdout)
    if parser=='judge-ids':
        return parse_judges_methods(stdout)
    if parser=='forge-ids':
        return list(parse_forge_rows(stdout))
    if parser=='compare-ids':
        return compare_run_keys(stdout)
    if parser.startswith('unit-ids:'):
        return [key for key,_ in unit_suite_records(parser.partition(':')[2],stdout)]
    if parser=='status':
        return 'ok' if record['exit']==0 else 'setup'
    if parser=='exit-status':
        return 'ok' if record['exit']==0 else 'failed'
    if parser=='reason':
        return stderr.rstrip('\n')
    if parser=='unit-summary':
        return len(UNIT_SUMMARY.findall(stdout))==1
    if parser=='exit-zero':
        return record['exit']==0
    if parser.startswith('argv:'):
        flag = parser.partition(':')[2]
        if argv.count(flag)!=1 or argv.index(flag)+1==len(argv):
            raise RecordError('missing/duplicate argv flag '+flag)
        return argv[argv.index(flag)+1]
    if parser=='reader-name':
        return argv[reader_invocation_index(argv)+1]
    if parser=='reader-verdict':
        return dict(exit=record['exit'],verdict=stdout.splitlines()[-1] if stdout.splitlines() else '')
    if parser=='notice-publication':
        return dict(argv=copy.deepcopy(argv),cwd=record['cwd'],exit=record['exit'],
                    inputs=copy.deepcopy(record['inputs']),stdout=stdout)
    if parser=='notice-judgment':
        native = _capture_value(capture,'json')
        comment = native.get('comment')
        if (type(comment) is not dict or comment.get('issue_key')!='BET-2522' or
                comment.get('deleted_at') is not None):
            raise RecordError('missing/deleted native notice judgment on BET-2522')
        judgment = _capture_value(capture,'dispatch-block:rocq-release-notice-judgment')
        if type(judgment) is not dict or 'author' in judgment:
            raise RecordError('notice judgment author is native metadata, not a body field')
        # Never read an author claim from the machine block. Dispatch's current API metadata owns it.
        return dict(judgment,author=copy.deepcopy(comment.get('author')))
    if parser.startswith('knives-note-block:'):
        raise RecordError('knives-note-block reads the note entry its leaf pointer selects, never the whole read')
    if parser.startswith('dispatch-block:'):
        native = _capture_value(capture,'json')
        comment = native.get('comment',native)
        block_name = parser.partition(':')[2]
        matches = re.findall(r'```'+re.escape(block_name)+r'\n(.*?)\n```',comment.get('body',''),re.S)
        if len(matches)!=1:
            raise RecordError('missing/duplicate Dispatch machine block '+block_name)
        return _json(matches[0],block_name)
    if parser=='text':
        return stdout
    if parser=='json':
        # JSON evidence is read from native read-only API/tool commands. Echo,
        # cat, arbitrary scripts and normalized facts emitters are not readers.
        allowed = ((tool=='gh' and len(argv)>1 and (argv[1]=='api' or
                    (argv[1]=='pr' and any(a in argv[2:] for a in ('view','list'))))) or
                   (tool=='knives' and any(a in argv[1:] for a in ('audit','notch','members'))) or
                   (tool=='dispatch' and len(argv)>1 and (argv[1] in ('read','results','doc-read','handoff-read') or
                    (argv[1]=='api' and sum(arg=='--path' or arg.startswith('--path=') for arg in argv)==1 and
                     not any(arg.startswith(flag) for arg in argv[2:]
                             for flag in ('--method','--body','--path-file','--dry-run'))))))
        if any(arg in ('--jq','-q','--template','-t') or arg.startswith(('--jq=','--template=')) for arg in argv):
            raise RecordError('transformed API output is not a native JSON capture')
        if not allowed:
            raise RecordError('unsupported native JSON reader '+tool)
        return _json(stdout,'native '+tool)
    if parser=='reader':
        index = reader_invocation_index(argv)
        invoked = _recorded_path(record['cwd'],argv[index])
        if invoked not in record['inputs']:
            raise RecordError('missing invoked reader input '+invoked)
        head = _argv_value(argv,'--head')
        # Root R3's pinned provenance-owner input is read from the authenticated pre-command input index.
        owners = _argv_value(argv,'--provenance-owner-sessions')
        owners = record['inputs'].get(_recorded_path(record['cwd'],owners)) if owners is not None else None
        return dict(head=head,argv=argv,exit=record['exit'],stdout=stdout,stderr=stderr,
                    reader_sha256=record['inputs'][invoked],provenance_owners_sha256=owners)
    if parser=='cyclic':
        return [dict(id=k,status=s,paths=p,reason=r) for k,s,p,r in parse_cyclic_log(stdout)]
    if parser=='unit' or parser.startswith('unit:'):
        suite = parser.partition(':')[2] if ':' in parser else 'marshalScan_test'
        return [dict(id=k,status=s) for k,s in unit_suite_records(suite,stdout)]
    if parser=='forge':
        return parse_forge_rows(stdout)
    if parser=='compare':
        return dict(summary=parse_compare_log(stdout),keys=compare_run_keys(stdout),kinds=compare_run_kinds(stdout))
    if parser=='outcome':
        compare_out = None
        if '-compare-out' in argv:
            index = argv.index('-compare-out')
            if index+1==len(argv):
                raise RecordError('partial -compare-out argv')
            name = Path(argv[index+1]).name
            if name in capture['outputs']:
                compare_out = _text(capture['outputs'][name],name)
        return dict(exit=record['exit'],signal=str(-record['exit']) if record['exit']<0 else None,
                    timed_out=record['exit']==124,output=stdout+stderr,compare_out=compare_out)
    if parser=='junit' or parser.startswith('junit:'):
        if parser.startswith('junit:'):
            name = parser.partition(':')[2]
            if name not in capture['outputs']:
                raise RecordError('missing authenticated JUnit '+name)
            stdout = _text(capture['outputs'][name],name)
        try:
            tree = ET.fromstring(stdout)
        except ET.ParseError as exc:
            raise RecordError('malformed JUnit') from exc
        rows = []
        for node in tree.iter('testcase'):
            properties = [p.attrib.get('value') for p in node.findall('./properties/property') if p.attrib.get('name')=='scanner_observed']
            if len(properties)>1:
                raise RecordError('contradictory duplicate scanner_observed')
            observation = _json(properties[0]) if properties else None
            status = ('skipped' if node.find('skipped') is not None else
                      'failed' if node.find('failure') is not None else
                      'error' if node.find('error') is not None else 'passed')
            rows.append(dict(collected_id=node.get('classname','')+'::'+node.get('name',''),status=status,
                             scanner_observed=observation))
        if not rows:
            raise RecordError('empty JUnit execution')
        return rows
    raise RecordError('unknown capture parser '+parser)


def _standing_k1(header, captures):
    """k2's raw.standing_k1: the attributed standing independent tester k1 result and its authenticated bundle.

    The native result must match the independent expected k1_result_id, k1_check_sha256 and H with current words,
    and name exactly the expected k1_bundle locator, whose exact bytes are one authenticated pre-command input of
    the result capture. Returns (result, the parsed k1 bundle header). authenticate_composition_applicability and
    authenticate_vm_integration share this one read.
    """
    selector = header.get('raw',{}).get('standing_k1')
    if selector not in captures:
        raise RecordError('missing standing independent tester k1 selection')
    native = _capture_value(captures[selector],'json')
    result = native.get('result',native)
    expected = header['expected']
    actor = result.get('actor')
    if (type(actor) is not dict or actor.get('kind')!='session' or actor.get('id')!=result.get('session') or
            type(result.get('session')) is not str or not result['session'] or
            type(result.get('id')) is not str or not result['id'] or result['id']!=expected.get('k1_result_id') or
            not _identity_type_ok('source_sha256',result.get('check_sha256')) or
            result['check_sha256']!=expected.get('k1_check_sha256') or
            result.get('session') in expected.get('producer_sessions',[]) or
            result.get('role')!='tester' or result.get('issue_key')!='BET-2522' or
            result.get('check_issue_key')!='BET-2522' or result.get('check_block_id')!='k1' or
            result.get('commit_sha')!=header['identities']['release']['H'] or
            result.get('verdict')!='pass' or result.get('currency')!='current' or
            result.get('check_words_moved') is not False or
            type(result.get('failed')) is not int or result['failed']!=0 or
            type(result.get('skipped')) is not int or result['skipped']!=0):
        raise RecordError('invalid standing independent tester k1 selection')
    descriptor = expected.get('k1_bundle')
    if not _immutable_descriptor(descriptor):
        raise RecordError('missing immutable standing k1 bundle binding')
    locators = re.findall(r'^rocq release bundle (\S+) sha256:([0-9a-f]{64})$',
                          str(result.get('run',''))+'\n'+str(result.get('observed','')),re.M)
    if locators!=[(descriptor['ref'],descriptor['sha256'])]:
        raise RecordError('standing k1 native bundle locator mismatch')
    inputs = captures[selector]['inputs']
    # Read by key, never .items(): a load_bundle CaptureBytes stores paths and authenticates bytes on read.
    matches = [original for original in inputs
               if captures[selector]['record']['inputs'][original]==descriptor['sha256']]
    if len(matches)!=1:
        raise RecordError('missing/duplicate authenticated standing k1 bundle')
    return result,_json(inputs[matches[0]],'standing k1 bundle')


def authenticate_composition_applicability(header, captures, facts):
    """Bind the independent record to its native Dispatch comment author and preexisting receipt bytes.

    The reviewer writes a rocq-release-applicability machine block in an ordinary attributed comment.
    Its API read and pre-command inputs travel through the existing capture graph. A record's self-reported
    authenticated flag or session never substitutes for the native comment author.
    """
    if header['check'] not in ('k1','k2') or (header['check']=='k1' and header['scope']!='pair'):
        return
    if 'composition_authority' in facts:
        raise RecordError('composition_authority is derived from native metadata, not a second recipe')
    node = header['evidence'].get('composition_applicability')
    if (type(node) is not dict or set(node)!={'capture','parser','pointer'} or node.get('capture') not in captures or
            node.get('parser')!='dispatch-block:rocq-release-applicability' or node.get('pointer')!=''):
        raise RecordError('missing native composition applicability judgment')
    capture = captures[node['capture']]
    if capture['record']['exit']!=0:
        raise RecordError('failed native applicability comment read')
    native = _capture_value(capture,'json')
    comment = native.get('comment',native)
    if type(comment) is not dict or comment.get('issue_key')!='BET-2522':
        raise RecordError('malformed native applicability comment')
    suite = header.get('full_suite_run')
    if type(suite) is not dict or suite.get('record') not in captures:
        raise RecordError('missing accepted full_suite_run for applicability')
    selected = suite['receipt']
    if selected['sha256'] not in capture['record']['inputs'].values():
        raise RecordError('applicability missing completed exact-hash receipt input')
    if not _same(_capture_value(capture,node['parser']),facts.get('composition_applicability')):
        raise RecordError('contradictory native applicability judgment')
    # A native Dispatch comment always carries created_at, edited_at and deleted_at; it has no updated_at.
    if any(field not in comment for field in ('created_at','edited_at','deleted_at')):
        raise RecordError('missing native applicability comment created_at/edited_at/deleted_at')
    if comment['deleted_at'] is not None:
        raise RecordError('deleted native applicability comment')
    judged_at = comment['created_at']
    if comment['edited_at'] is not None:
        try:
            created,edited = (datetime.fromisoformat(comment[field].replace('Z','+00:00'))
                              for field in ('created_at','edited_at'))
            if created.tzinfo is None or edited.tzinfo is None or edited<created:
                raise ValueError('contradictory native edit chronology')
        except (ValueError,TypeError,KeyError,AttributeError) as exc:
            raise RecordError('contradictory native applicability timestamps') from exc
        judged_at = comment['edited_at']
    facts['composition_authority'] = dict(author=copy.deepcopy(comment.get('author')),
        created_at=judged_at,receipt_finished=captures[suite['record']]['record']['finished'])
    if header['check']=='k2':
        _,bundle = _standing_k1(header,captures)
        if (bundle.get('check')!='k1' or bundle.get('collection_contract')!=COLLECTION_CONTRACT or
                bundle.get('identities',{}).get('candidate',{}).get('H')!=header['identities']['release']['H'] or
                not _same(bundle.get('full_suite_run',{}).get('receipt'),selected)):
            raise RecordError('full-suite-selected-receipt-mismatch standing k1 bundle')
        candidate = bundle.get('identities',{}).get('candidate',{})
        for field in ('H','C','C_tree','C_parents','source_sha256','tests_sha256','tests_generation','image','ocaml'):
            if not _same(candidate.get(field),header['identities']['release'].get(field)):
                raise RecordError('standing k1 wrong source/build/test composition '+field)
        if not _same(bundle.get('full_suite_run',{}).get('inventory'),suite['inventory']):
            raise RecordError('standing k1 whole-suite inventory mismatch')


def authenticate_vm_content_review(header, captures, facts):
    """Derive facts.vm_content_authority {author}: the native author of the Dispatch comment read that holds the
    rocq-release-vm-content-review block of carriage.required_vm.content_review (plan v56 writer/reader inventory;
    BET-790's approval), as authenticate_composition_applicability derives composition_authority. The block's own
    `session` field never substitutes for it; _vm_content_review_findings binds the two. A positive member report
    has no judgment and no authority. A supplied vm_content_authority, a judgment that is not exactly one such
    native comment block, or a failed comment read is refused here."""
    if header['check']!='k2':
        return
    if 'vm_content_authority' in facts:
        raise RecordError('vm-content-review-author vm_content_authority is derived from the native comment author, '
                          'not a recipe')
    carriage = header['evidence'].get('carriage')
    required = carriage.get('required_vm') if type(carriage) is dict else None
    node = required.get('content_review') if type(required) is dict else None
    if node is None:
        return
    if (type(node) is not dict or set(node)!={'capture','parser','pointer'} or node.get('capture') not in captures or
            node.get('parser')!='dispatch-block:'+VM_CONTENT_REVIEW_BLOCK or node.get('pointer')!=''):
        raise RecordError('vm-content-review-author carriage.required_vm.content_review is not one native '
                          +VM_CONTENT_REVIEW_BLOCK+' comment block')
    capture = captures[node['capture']]
    if capture['record']['exit']!=0:
        raise RecordError('vm-content-review-author failed native content judgment comment read')
    native = _capture_value(capture,'json')
    comment = native.get('comment',native) if type(native) is dict else None
    if type(comment) is not dict:
        raise RecordError('vm-content-review-author malformed native content judgment comment')
    facts['vm_content_authority'] = dict(author=copy.deepcopy(comment.get('author')))


def authenticate_notice_captures(header, captures, facts):
    """Require each judgment/publication to select its own native capture, with no claimed author recipe."""
    if header['check']!='k3':
        return
    notices = facts.get('reconciliation')
    if type(notices) is not dict:
        return  # The semantic owner reports the absent two-notice population.
    recipe = header['evidence'].get('reconciliation',{})
    seen = set()
    for child in RECONCILIATION_NOTICES:
        notice = notices.get(child)
        if type(notice) is not dict:
            continue
        node = recipe.get(child) if type(recipe) is dict else None
        if type(node) is not dict:
            raise RecordError('missing native notice capture selectors '+child)
        for field,parser in (('semantic_check','notice-judgment'),('publication','notice-publication')):
            if field not in notice:
                continue  # Missing judgment controls must reach reconciliation-semantic-missing for this child.
            selector = node.get(field)
            if (type(selector) is not dict or set(selector)!={'capture','parser','pointer'} or
                    selector.get('parser')!=parser or selector.get('pointer')!='' or
                    selector.get('capture') not in captures):
                raise RecordError('missing native %s capture %s' % (field,child))
            capture = captures[selector['capture']]
            if not _same(_capture_value(capture,parser),notice[field]):
                raise RecordError('contradictory native %s %s' % (field,child))
            if field=='semantic_check':
                comment = _capture_value(capture,'json')['comment']
                identifier = comment.get('id')
                if type(identifier) is not str or not identifier or identifier in seen:
                    raise RecordError('missing/duplicate native notice judgment comment '+child)
                seen.add(identifier)


def _capture_references(node, identifiers):
    """The capture IDs a header subtree names: each string leaf that is one of identifiers.

    collect_bundle's consumed-capture check and the notice-judgment control both use this walk, so they
    agree on what still references a capture. Dictionary keys are recipe names, never references.
    """
    if isinstance(node,dict):
        return set().union(*(_capture_references(value,identifiers) for value in node.values()))
    if isinstance(node,list):
        return set().union(*(_capture_references(value,identifiers) for value in node))
    return {node} if isinstance(node,str) and node in identifiers else set()


def collect_bundle(header, captures, blobs):
    """Resolve a capture graph without accepting literal observed facts.

    evidence is a tree of objects/lists. Every scalar/whole native object comes
    from a leaf {capture: ID, parser: NAME, pointer: JSON_POINTER} or
    {file: PATH, parser: text|json}. File leaves must be retained input/output of
    a capture, not standalone asserted facts. Native json, text, record, outcome,
    cyclic, unit, forge, compare, reader, junit and knives-note-block parsers are available.
    Keys/grouping are the runner's recipe, not observations. Pointer is RFC6901.
    The resulting root is the public facts shape, then all semantic owners run.

    For example audit.report = {capture: audit, parser: json, pointer: \"\"}
    reads the actual knives report; audit.native_exit = {capture: audit,
    parser: record, pointer: /exit} reads its retained exit, not an invented 0.
    Runtime per-case facts must additionally satisfy authenticate_executions.
    """
    collection_metadata(header)
    retained = {rel for identifier,capture in captures.items() for original in capture['record']['inputs']
                if (rel := _capture_input_paths(header,identifier).get(original)) is not None}
    for descriptor in header['records'].values():
        for name in ('stdout.txt','stderr.txt','argv.json','status.txt','record.json'):
            retained.add(str(Path(descriptor['path'])/name))
    used = set()
    # Each knives-note-block parser's leaves read one (capture, entry): never a newer notch's fields over an older one's.
    notes = {}
    def resolve(node):
        if isinstance(node,list):
            return [resolve(v) for v in node]
        if not isinstance(node,dict):
            raise RecordError('malformed evidence: literal facts are not captured observations')
        if 'capture' in node:
            if set(node)!={'capture','parser','pointer'} or node['capture'] not in captures:
                raise RecordError('malformed capture reference '+repr(node))
            used.add(node['capture'])
            if node['parser']=='support-native':
                role = 'baseline' if captures[node['capture']].get('purpose')=='baseline' else 'candidate'
                ids = header.get('support_captures',{}).get(role,[])
                if not ids or node['capture'] not in ids:
                    raise RecordError('support-native capture missing from support_captures '+node['capture'])
                used.update(ids)
                projected = native_support_projection([captures[i] for i in ids],role)
                return copy.deepcopy(_pointer(projected,node['pointer']))
            if node['parser'].startswith('knives-note-block:'):
                selected = (node['capture'],_knives_note_entry(node['pointer'])[0])
                if notes.setdefault(node['parser'],selected)!=selected:
                    raise RecordError('knives note block leaves select different note entries: %s /entries/%d and '
                                      '%s /entries/%d' % (notes[node['parser']]+selected))
            return copy.deepcopy(_leaf_value(captures[node['capture']],node['parser'],node['pointer']))
        if set(node)=={'concat'}:
            parts = [resolve(part) for part in node['concat']]
            if any(type(part) is not list for part in parts):
                raise RecordError('concat requires native lists')
            return [value for part in parts for value in part]
        if 'file' in node:
            if set(node)!={'file','parser'} or node['file'] not in blobs or node['file'] not in retained:
                raise RecordError('unbound file evidence '+repr(node))
            raw = blobs[node['file']]
            if node['parser']=='text':
                return _text(raw,node['file'])
            if node['parser']=='json':
                raise RecordError('normalized JSON file cannot replace a native captured response')
            raise RecordError('unknown file parser '+str(node['parser']))
        if set(node) in ({'manifest'},{'manifest','indices'}):
            # Frozen source identities are not observed execution inventories.
            if node['manifest'] not in ('source-paths','source-paths-g','k2-items','k3-items'):
                raise RecordError('manifest cannot stand in for executions')
            keys = manifest(node['manifest'])
            if 'indices' in node:
                indices = node['indices']
                if type(indices) is not list or any(type(i) is not int or i<0 or i>=len(keys) for i in indices):
                    raise RecordError('malformed source-manifest indices')
                keys = [keys[i] for i in indices]
            return [{'id':key} for key in keys] if node['manifest'].endswith('-items') else keys
        return {key:resolve(value) for key,value in node.items()}
    facts = resolve(header['evidence'])
    for field in ('raw','executions','stages','support_captures','mutant_runs','consumer_runs','identities','full_suite_run'):
        used.update(_capture_references(header.get(field,{}),captures))
    # Plan v58: k1's gate-only capture is consumed through raw.vm_source's own om1-gate/ pre-command inputs.
    used.update(_vm_gate_references(header,captures))
    if used!=set(captures):
        raise RecordError('unexpected/unconsumed capture IDs '+repr(sorted(set(captures)-used)))
    if header['check']=='k1':
        if any(key in facts for key in ('profiles','bindings','mutants','original_assertions')):
            raise RecordError('profiles/bindings/mutants/original_assertions are collected from executions, not a second recipe')
        authenticate_executions(header,captures,facts)
    authenticate_notice_captures(header,captures,facts)
    authenticate_composition_applicability(header,captures,facts)
    authenticate_vm_content_review(header,captures,facts)
    authenticate_full_suite(header,captures,facts)
    return facts


def _producer(argv):
    """The one classification of a recorded command: 'make', 'compiler', 'checker' or None."""
    executable=Path(argv[0]).name
    if executable in ('make','gmake'):
        return 'make'
    if executable=='coqc' or (executable=='rocq' and len(argv)>1 and argv[1] in ('c','compile')):
        return 'compiler'
    if executable=='rocqchk':
        return 'checker'
    return None


def _compiler_inputs(argv, filename):
    """A compiler command's non-option arguments that name the source file filename."""
    return [arg for arg in argv[1:] if not arg.startswith('-') and Path(arg).name==filename]


def _invocation(key, records, producer):
    """The record of a row's one invocation of producer in its actual execution map.

    A row bound to one capture names that invocation itself. A row bound to several
    must hold exactly one capture of that producer; any other mapping is ambiguous.
    """
    if len(records)==1:
        return records[0]['record']
    matches=[r['record'] for r in records if _producer(r['record']['argv'])==producer]
    if len(matches)!=1:
        raise RecordError('ambiguous %s invocation %s: %d of %d captures' % (producer,key,len(matches),len(records)))
    return matches[0]


def target_run_findings(key, captures):
    """Compiler/checker proof for a bound source target, not a Make exit-code mirror."""
    suite,case=key.split('/',1)
    if suite not in ('FIXTURE','GUARD','BUG'):
        raise RecordError('unknown target family '+suite)
    source=('bugs/'+case+'.v') if suite in ('BUG','GUARD') else 'misc/rocqchk_cyclic/'+case
    filename=Path(source).name
    library=filename.removesuffix('.v')
    compiled,checked=0,0
    findings=[]
    for capture in captures:
        record=capture['record']
        argv=record['argv']
        kind=_producer(argv)
        if kind=='make':
            target=source+'.log'
            if target not in argv:
                findings.append(key+' Make did not name '+target)
                continue
            compile_name=filename+'.log'
            raw=capture['outputs'].get(compile_name)
            if raw is None:
                findings.append(key+' missing bound compiler log '+compile_name)
            else:
                text=_text(raw,compile_name)
                lines=text.splitlines()
                valid=(lines.count('==========> TESTING '+source+' <==========')==1 and
                       lines.count('==========> SUCCESS <==========')==1 and
                       bool(lines) and lines[-1]=='    '+source+' ... Ok' and
                       '==========> FAILURE <==========' not in lines)
                compiled+=int(valid)
                if not valid:
                    findings.append(key+' compiler log lacks complete native SUCCESS/trailer')
            if suite in ('BUG','GUARD'):
                checker_name=filename.removesuffix('.v')+'.chk.log'
                raw=capture['outputs'].get(checker_name)
                if raw is None:
                    findings.append(key+' missing bound checker log '+checker_name)
                else:
                    text=_text(raw,checker_name)
                    lines=text.rstrip().splitlines()
                    valid=(lines.count('Checking library: '+library)==1 and bool(lines) and
                           lines[-1]=='Modules were successfully checked' and
                           not re.search(r'Fatal Error:|Anomaly:|Error!|==========> FAILURE',text))
                    checked+=int(valid)
                    if not valid:
                        findings.append(key+' checker log lacks bound target/completion')
            if record['exit']!=0:
                findings.append(key+' Make invocation failed '+str(record['exit']))
        elif kind=='compiler':
            inputs=_compiler_inputs(argv,filename)
            if len(inputs)!=1 or record['exit']!=0:
                findings.append(key+' compiler command/target/exit mismatch')
            else:
                compiled+=1
                if suite=='FIXTURE' and _capture_value(capture,'case-id')!=key:
                    findings.append(key+' compiler source coordinate mismatch')
        elif kind=='checker':
            if library not in argv[1:] or record['exit']!=0:
                findings.append(key+' checker command/target/exit mismatch')
            else:
                checked+=1
        else:
            findings.append(key+' unknown compiler/checker producer '+Path(argv[0]).name)
    if compiled!=1:
        findings.append(key+' compiler member count %d, required 1' % compiled)
    if suite in ('BUG','GUARD') and checked!=1:
        findings.append(key+' checker member count %d, required 1' % checked)
    return findings


# B's honest private-include controls, test-suite/misc/rocqchk_private_include.sh:140.
PRIVATE_INCLUDE_HONEST = ('Ctl','Lib','Stay','Univ','Opq','OpqC','KP','Bound')


def honest_include_findings(key, module, captures, text, expected):
    """One honest private-include control from its own process records.

    B (rocqchk_private_include.sh:140-147) runs `rocq c -R $d PI $d/<M>.v`, then
    `rocqchk -o -bytecode-compiler yes -R $d PI -norec PI.<M>`; it prints nothing on
    success and a refusal sentence on failure. The row needs exactly one such compile
    and one such check, each with exit 0. Both invocations must uniquely map -R <d> PI
    to the compiler source's parent. Relative paths are made absolute under each
    record's cwd, then normalized lexically; the validator must not follow local
    symlinks for paths from another machine. Any other record, malformed/ambiguous
    mapping or refusal sentence is a finding. Unknown expectations are refused.
    """
    if module not in PRIVATE_INCLUDE_HONEST or not _same(expected,{'exit':0,'fixture_compiles':True,'occurrences':1}):
        raise RecordError('unknown native support expectation '+key)
    findings,compiled,checked=[],0,0
    compiled_dirs,checked_dirs=[],[]

    def recorded_path(record, value, role, label):
        cwd=record.get('cwd')
        if type(cwd) is not str or not cwd or '\0' in cwd or not os.path.isabs(cwd):
            findings.append(key+' malformed honest '+role+' recorded cwd')
            return None
        if type(value) is not str or not value or '\0' in value:
            findings.append(key+' malformed honest '+role+' '+label)
            return None
        return _recorded_path(cwd,value)

    def pi_directory(record, role):
        argv=record['argv']
        mappings=[]
        for index,arg in enumerate(argv):
            if arg not in ('-R','-Q'):
                continue
            if index+2>=len(argv):
                findings.append(key+' malformed honest '+role+' PI mapping')
                return None
            directory,logical=argv[index+1:index+3]
            if any(type(value) is not str or not value or '\0' in value or value.startswith('-')
                   for value in (directory,logical)):
                findings.append(key+' malformed honest '+role+' PI mapping')
                return None
            if logical=='PI':
                mappings.append((arg,directory))
        if not mappings:
            findings.append(key+' missing honest '+role+' PI mapping')
            return None
        if len(mappings)!=1:
            findings.append(key+' ambiguous honest '+role+' PI mapping')
            return None
        if mappings[0][0]!='-R':
            findings.append(key+' honest '+role+' PI mapping uses -Q, not -R')
            return None
        return recorded_path(record,mappings[0][1],role,'PI mapping')

    for capture in captures:
        record=capture['record']
        argv=record['argv']
        kind=_producer(argv)
        if kind=='compiler' and Path(argv[0]).name=='rocq' and argv[1]=='c':
            inputs=_compiler_inputs(argv,module+'.v')
            directory=pi_directory(record,'compile')
            if len(inputs)==1 and record['exit']==0:
                compiled+=1
                if directory is not None:
                    source=recorded_path(record,inputs[0],'compile','source path')
                    if source is not None and os.path.dirname(source)!=directory:
                        findings.append(key+' source/PI mapping mismatch')
                    compiled_dirs.append(directory)
            else:
                findings.append(key+' honest compile target/exit mismatch')
        elif kind=='checker':
            pairs=list(zip(argv[1:],argv[2:]))
            directory=pi_directory(record,'check')
            if ('-o' in argv[1:] and ('-bytecode-compiler','yes') in pairs and ('-norec','PI.'+module) in pairs and
                    record['exit']==0):
                checked+=1
                if directory is not None:
                    checked_dirs.append(directory)
            else:
                findings.append(key+' honest check target/exit mismatch')
        else:
            findings.append(key+' unexpected honest-control record '+Path(argv[0]).name)
    if len(compiled_dirs)==len(checked_dirs)==1 and compiled_dirs[0]!=checked_dirs[0]:
        findings.append(key+' compile/check directory mismatch')
    if compiled!=1:
        findings.append(key+' honest compile count %d, required 1' % compiled)
    if checked!=1:
        findings.append(key+' honest check count %d, required 1' % checked)
    for sentence in ('rocq c refused the honest '+module+'.v','rocqchk refused the honest '+module+'.vo'):
        if sentence in text:
            findings.append(key+' '+sentence)
    return findings


def name_library_probe_findings(key, probe, captures, text, expected):
    """One both_vm refuse probe of rocqchk_name_library.sh from its native log lines.

    B's probe (misc/rocqchk_names/lib.sh:84-121) prints `--- <id>: rocqchk <args> ;
    exit <rc> ---`, rocqchk's cat -v output, `--- end <id> ---`, then `RESULT <id>:
    <verdict> (exit <rc>, raw line: <yes|no>, expected text: <yes|no>, report
    start/end/stopped: ...)`. The -vmon probe adds -bytecode-compiler yes; -vmoff does
    not. The fixed message must occur in the block, and the one RESULT must be
    PASS-REFUSED with no raw line, the expected text and the block's refusal exit.
    A rocqchk record of the row must have that exit. An unknown expectation is refused.
    """
    if (type(expected) is not dict or set(expected)!={'result','exit','forged_raw_ib_line','message','occurrences'} or
            expected['result']!='PASS-REFUSED' or expected['exit']!='nonzero' or
            expected['forged_raw_ib_line'] is not False or type(expected['message']) is not str or
            not expected['message'] or not _same(expected['occurrences'],1) or not probe.endswith(('-vmoff','-vmon'))):
        raise RecordError('unknown native support expectation '+key)
    findings=[]
    lines=text.splitlines()
    headers=[(i,m) for i,line in enumerate(lines)
             if (m:=re.fullmatch('--- '+re.escape(probe)+r': rocqchk (.*) ; exit (-?\d+) ---',line))]
    ends=[i for i,line in enumerate(lines) if line=='--- end '+probe+' ---']
    rc=None
    if len(headers)!=1 or len(ends)!=1 or ends[0]<headers[0][0]:
        findings.append(key+' probe header/end count or order')
    else:
        (start,header),end=headers[0],ends[0]
        rc=int(header[2])
        tokens=header[1].split(' ')
        if (('-bytecode-compiler','yes') in zip(tokens,tokens[1:]))!=probe.endswith('-vmon'):
            findings.append(key+' probe vm_compute arguments')
        if expected['message'] not in '\n'.join(lines[start+1:end]):
            findings.append(key+' probe expected message missing')
        if rc<=0 or rc in (124,126,127):
            findings.append(key+' probe exit %d is not a refusal' % rc)
    results=[line for line in lines if line.startswith('RESULT '+probe+':')]
    result=(re.fullmatch('RESULT '+re.escape(probe)+r': (\S+) \(exit (-?\d+), raw line: (yes|no), '
                         r'expected text: (yes|no), report start/end/stopped: [^()]*\)',results[0])
            if len(results)==1 else None)
    if result is None:
        findings.append(key+' probe RESULT count/form')
    elif (result[1],result[3],result[4])!=('PASS-REFUSED','no','yes') or rc is None or int(result[2])!=rc:
        findings.append('%s probe RESULT %s exit %s raw line %s expected text %s' % ((key,)+result.groups()))
    for capture in captures:
        if _producer(capture['record']['argv'])=='checker' and capture['record']['exit']!=rc:
            findings.append('%s rocqchk record exit %d differs from probe exit %s' % (key,capture['record']['exit'],rc))
    return findings


CYCLIC_LIMITS = ('ulimit -s 8192 || exit 125; '
                 'ulimit -v 25165824 2>/dev/null || [ "$(ulimit -H -v)" != unlimited ] || exit 125; ')
CYCLIC_OUTCOME_FIELDS = frozenset(('executed','missing_trees','not_run_reason','run_exception','argv','command_argv',
    'cwd','environment','limits','status','main_pid','marks','window_error','verdict','output_file','pid_file',
    'config_file','verdict_file','req_file','hook_files','window_files'))


@contextlib.contextmanager
def _cyclic_oracle():
    """Reuse the native parameterized judges, never a weaker copy of Accept/Refuse.

    Only this checkout's sealed test code is loaded, not code supplied in a capture. Every run must bind
    these exact cases/judges/run bytes. No runner is imported and no process or fixture operation runs.
    """
    root = Path(__file__).resolve().parent.parent/'rocqchk_cyclic'
    names = ('vobytes','judges','cases')
    saved = {name:sys.modules.get(name) for name in names}
    bytecode = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        modules = {}
        for name in names:
            spec = importlib.util.spec_from_file_location(name,root/(name+'.py'))
            module = importlib.util.module_from_spec(spec)
            sys.modules[name] = module
            spec.loader.exec_module(module)
            modules[name] = module
        hashes = {name.replace('.','_')+'_sha256':sha256(_bytes(root/name))
                  for name in ('cases.py','judges.py','run.py')}
        hashes['inventory_tsv_sha256'] = PINS['derived/f-cyclic-inventory.tsv']
        yield modules['cases'],hashes
    finally:
        sys.dont_write_bytecode = bytecode
        for name,previous in saved.items():
            if previous is None:
                sys.modules.pop(name,None)
            else:
                sys.modules[name] = previous


def _cyclic_index(capture):
    names = [name for name in capture.get('outputs',{}) if Path(name).name=='cyclic-placements.json']
    if len(names)!=1:
        raise RecordError('missing/duplicate native cyclic-placements.json')
    argv = capture['record']['argv']
    tool = Path(argv[0]).name
    shell_path = lambda arg: arg=='misc/rocqchk_cyclic.sh' or arg.endswith('/test-suite/misc/rocqchk_cyclic.sh')
    runner_path = lambda arg: arg=='misc/rocqchk_cyclic/run.py' or arg.endswith('/test-suite/misc/rocqchk_cyclic/run.py')
    runner_index = 2 if len(argv)>1 and argv[1]=='-B' else 1
    native = ((tool in ('bash','sh') and len(argv)>1 and shell_path(argv[1])) or shell_path(argv[0]) or
              (tool in ('python3','python') and len(argv)>runner_index and runner_path(argv[runner_index])) or
              (_producer(argv)=='make' and 'misc/rocqchk_cyclic.log' in argv))
    if not native:
        raise RecordError('unsupported native cyclic placement producer')
    value = _json(capture['outputs'][names[0]],names[0])
    fields = {'schema_version','profile','limit','placements','references','aggregates','steps_log',
              'inventory_tsv','selected_inventory_tsv','trees_failed','diff_corpus'}
    if type(value) is not dict or type(value.get('schema_version')) is not int or value['schema_version']!=1:
        raise RecordError('unknown/malformed cyclic placement schema_version')
    if set(value)!=fields or any(type(value[field]) is not list for field in ('placements','references')):
        raise RecordError('partial/malformed native cyclic placement index')
    return names[0],value


def _cyclic_file(capture, root, descriptor, path=None, required=False):
    if descriptor is None and not required:
        return None
    if (type(descriptor) is not dict or set(descriptor)!={'path','bytes','sha256'} or
            type(descriptor.get('path')) is not str or not descriptor['path'] or
            Path(descriptor['path']).is_absolute() or
            any(part in ('','.','..') for part in descriptor['path'].split('/')) or
            (path is not None and descriptor['path']!=path) or
            type(descriptor.get('bytes')) is not int or descriptor['bytes']<0 or
            not _identity_type_ok('source_sha256',descriptor.get('sha256'))):
        raise RecordError('missing/malformed native cyclic file '+str(path))
    name = root+descriptor['path']
    if name not in capture['outputs']:
        raise RecordError('missing native cyclic file '+name)
    raw = capture['outputs'][name]
    if len(raw)!=descriptor['bytes'] or sha256(raw)!=descriptor['sha256']:
        raise RecordError('contradictory native cyclic file '+name)
    return raw


def _cyclic_result(capture, root, row, spec, name, config_template):
    """Reconstruct the native judge's read-only Result from authenticated sidecars and command fields."""
    relative = ('refs/' if spec.id is None else 'runs/')+name
    if CYCLIC_OUTCOME_FIELDS-set(row):
        raise RecordError('partial native outcome '+name+' missing '+sorted(CYCLIC_OUTCOME_FIELDS-set(row))[0])
    if (row.get('executed') is not True or row.get('missing_trees')!=[] or
            row.get('not_run_reason') is not None or row.get('run_exception') is not None or
            row.get('window_error') is not None):
        raise RecordError('missing/failed native execution '+name)
    argv,cwd = row.get('argv'),row.get('cwd')
    if (type(argv) is not list or len(argv)<9 or any(type(arg) is not str for arg in argv) or
            Path(argv[0]).name!='rocqchk' or type(cwd) is not str or not Path(cwd).is_absolute() or
            not cwd.endswith('/'+relative)):
        raise RecordError('malformed native command/cwd '+name)
    tree = argv[7]
    want = [argv[0],'-o','-bytecode-compiler','yes','-d','checker-scan','-Q',tree,'T']
    if not tree or not Path(tree).is_absolute():
        raise RecordError('malformed native tree '+name)
    if spec.j is not None:
        want += ['-j',str(spec.j)]
    if spec.budget:
        want += ['-worker-budget','60']
    if spec.sr:
        want += ['-statement-report',cwd+'/req.txt']
    chal = cwd+'/challenge' if spec.cmp else None
    if spec.cmp:
        want += ['-compare',cwd+'/config.json','-challenge',chal,'-compare-out',cwd+'/out.json']
    want += list(spec.sel)
    command = ['timeout','--foreground','60','bash','-c',
               CYCLIC_LIMITS+'echo $$ > "$0" || exit 125; exec "$@"',cwd+'/pid']+want
    if not _same(argv,want) or not _same(row.get('command_argv'),command):
        raise RecordError('native Spec command mismatch '+name)
    if not _same(row.get('limits'),{'LIMIT':60,'LIMITS':CYCLIC_LIMITS}):
        raise RecordError('native applied limits mismatch '+name)
    env = row.get('environment')
    if (type(env) is not dict or any(type(k) is not str or type(v) is not str for k,v in env.items()) or
            env.get('ROCQCHK_CHECK_AT')!='before:%s:%s/hooks'%(spec.hook,cwd)):
        raise RecordError('native hook/environment mismatch '+name)
    if set(env)-{'ROCQCHK_CHECK_AT','ROCQCHK_OPAQUE_AT','ROCQCHK_INTERN_AT','OCAMLRUNPARAM'}:
        raise RecordError('unknown native hook/environment '+name)
    if spec.window:
        points = 'before,captured,decoded' if spec.window=='T1b' else 'before'
        if env.get('ROCQCHK_OPAQUE_AT')!=points+':T.Swap:'+cwd+'/w' or tree!=cwd+'/tree':
            raise RecordError('native window hook mismatch '+name)
    status,pid = row.get('status'),row.get('main_pid')
    if type(status) is not int or type(pid) is not int or pid<=0:
        raise RecordError('failed/partial native termination/PID '+name)
    output = _cyclic_file(capture,root,row.get('output_file'),relative+'/output.txt',True)
    pid_raw = _cyclic_file(capture,root,row.get('pid_file'),relative+'/pid',True)
    if pid_raw.strip()!=str(pid).encode():
        raise RecordError('contradictory native PID '+name)
    req = _cyclic_file(capture,root,row.get('req_file'),relative+'/req.txt',bool(spec.sr))
    if spec.sr and req!=('req '+spec.sr+' -\n').encode():
        raise RecordError('native statement selection mismatch '+name)
    config_raw = _cyclic_file(capture,root,row.get('config_file'),relative+'/config.json',bool(spec.cmp))
    if not spec.sr and req is not None:
        raise RecordError('unexpected native statement request '+name)
    if not spec.cmp and (config_raw is not None or row.get('verdict_file') is not None or row.get('verdict') is not None):
        raise RecordError('unexpected native comparison state '+name)
    if spec.cmp:
        config = _json(config_raw,'native comparison config '+name)
        if type(config) is not dict or set(config)!=set(config_template):
            raise RecordError('malformed native comparison config '+name)
        for field,value in config_template.items():
            if field not in ('theorems','prechecked','challenge_files') and not _same(config.get(field),value):
                raise RecordError('native comparison configuration mismatch '+name+' '+field)
        prechecked = config.get('prechecked')
        if (not _same(config.get('theorems'),[{'name':spec.cmp[2]}]) or
                type(prechecked) is not list or len(prechecked)!=1 or type(prechecked[0]) is not dict or
                set(prechecked[0])!={'library','sha256'} or prechecked[0]['library']!='Corelib.Init.Prelude' or
                not _identity_type_ok('source_sha256',prechecked[0]['sha256'])):
            raise RecordError('native comparison theorem/prelude mismatch '+name)
        challenge = config.get('challenge_files')
        if type(challenge) is not list or len(challenge)!=len(spec.cmp[1]):
            raise RecordError('native comparison challenge inventory mismatch '+name)
        for entry,filename in zip(challenge,spec.cmp[1]):
            raw = capture['outputs'].get(root+relative+'/challenge/'+filename)
            if (type(entry) is not dict or set(entry)!={'path','sha256'} or entry.get('path')!=filename or
                    raw is None or entry.get('sha256')!=sha256(raw)):
                raise RecordError('native comparison challenge file mismatch '+name)
        for filename in spec.cmp[3]:
            if root+relative+'/challenge/'+filename not in capture['outputs']:
                raise RecordError('missing native comparison extra challenge file '+name)
    verdict_raw = _cyclic_file(capture,root,row.get('verdict_file'),relative+'/out.json')
    verdict = row.get('verdict')
    if verdict_raw is None:
        if verdict is not None:
            raise RecordError('missing native verdict file '+name)
    elif not _same(_json(verdict_raw,'native verdict '+name),verdict):
        raise RecordError('contradictory native verdict '+name)
    hooks = []
    for field,directory in (('hook_files','hooks'),('window_files','w')):
        entries = row.get(field)
        if type(entries) is not list:
            raise RecordError('missing native '+field+' '+name)
        paths = []
        for entry in entries:
            _cyclic_file(capture,root,entry,required=True)
            path = entry['path']
            if str(Path(path).parent)!=relative+'/'+directory or path in paths:
                raise RecordError('duplicate/wrong native '+field+' '+name)
            paths.append(path)
        if field=='hook_files':
            hooks = [Path(path).name for path in paths]
    marks = sorted(name for name in hooks if re.fullmatch(r'before-\d+',name))
    if 'go' not in hooks or not _same(row.get('marks'),marks):
        raise RecordError('contradictory native hook marks '+name)
    return SimpleNamespace(spec=spec,rdir=cwd,tree=tree,chal=chal,status=status,main_pid=pid,marks=marks,
                           lines=output.decode('utf-8','replace').splitlines(),window=row.get('window_error'),verdict=verdict)


def _cyclic_placement_results(capture, path, index):
    """Judge each retained Spec once; grouped rows below bind all their members, including singletons."""
    root = path[:-len('cyclic-placements.json')]
    global_findings = []
    if index.get('profile') is not None or type(index.get('limit')) is not int or index['limit']!=245:
        global_findings.append('wrong native cyclic runtime/profile')
    if index.get('trees_failed')!={}:
        global_findings.append('failed native cyclic fixture/forge/readback')
    for field in ('steps_log','inventory_tsv','selected_inventory_tsv'):
        _cyclic_file(capture,root,index.get(field),required=True)
    inventory = _cyclic_file(capture,root,index['inventory_tsv'])
    if sha256(inventory)!=PINS['derived/f-cyclic-inventory.tsv']:
        global_findings.append('wrong native cyclic inventory source')
    selected = _cyclic_file(capture,root,index['selected_inventory_tsv']).decode('utf-8').splitlines()
    if [line.split('\t')[0] for line in selected]!=[key for key in manifest('cyclic-literal') if key not in ('U1-tag-244','U1-tag-245')]:
        global_findings.append('wrong native cyclic selected inventory')
    table = [row for row in _tsv('derived/f-case-table.tsv') if row['limit']=='245']
    expected_names = [row['name'] for row in table]
    rows = collections.defaultdict(list)
    for row in index['placements']:
        if type(row) is not dict or type(row.get('name')) is not str:
            raise RecordError('malformed native cyclic placement')
        rows[row['name']].append(row)
    global_findings += ['unexpected native cyclic placement '+name for name in rows if name not in expected_names]
    if [row.get('name') for row in index['placements']]!=expected_names:
        global_findings.append('native cyclic placement order/population mismatch')
    findings = {row['name']:[] for row in table}
    with _cyclic_oracle() as (cases,oracle):
        config_template = _json(_bytes(Path(__file__).resolve().parent.parent/'rocqchk_cyclic/compare-config.json'),
                                'cyclic comparison source')
        specs = cases.case_table(245)
        refs_specs = {}
        for spec in specs:
            ref = getattr(spec.judge,'ref',None)
            if ref is not None and ref.key() not in refs_specs:
                ref.name = 'ref-%d'%(len(refs_specs)+1)
                refs_specs[ref.key()] = ref
        refs,ref_rows = {},collections.defaultdict(list)
        for row in index['references']:
            if type(row) is not dict or type(row.get('name')) is not str:
                raise RecordError('malformed native cyclic reference')
            ref_rows[row['name']].append(row)
        global_findings += _inventory('native cyclic references',list(ref_rows),
                                      [spec.name for spec in refs_specs.values()])
        if len(specs)!=len(table):
            raise RecordError('native cyclic case table population mismatch')
        adapted = {row['case_id']:row for row in original_assertion_targets() if row['issue']=='BET-2469'}
        for key,spec in refs_specs.items():
            matching = ref_rows.get(spec.name,[])
            if len(matching)!=1:
                continue
            rr = matching[0]
            if not _same(rr.get('ref_key'),json.loads(json.dumps(key))):
                continue
            raw = capture['outputs'].get(root+'refs/'+spec.name+'/reference.json')
            if (type(rr.get('schema_version')) is not int or rr['schema_version']!=1 or
                    set(rr)!=CYCLIC_OUTCOME_FIELDS|{'schema_version','name','ref_key'}):
                continue
            if raw is None or not _same(_json(raw,'native reference'),rr):
                continue
            try:
                refs[key] = _cyclic_result(capture,root,rr,spec,spec.name,config_template)
            except RecordError:
                continue
        for source,spec in zip(table,specs):
            name = source['name']
            problems = findings[name]
            matching = rows.get(name,[])
            if len(matching)!=1:
                problems.append(('missing' if not matching else 'duplicate')+' native placement '+name)
                continue
            row = matching[0]
            if spec.id=='DIFF-corpus':
                continue  # The separately validated differential program is not a primary checker invocation.
            try:
                raw = capture['outputs'].get(root+'runs/'+name+'/placement.json')
                if raw is None:
                    raise RecordError('missing native placement sidecar '+name)
                if not _same(_json(raw,'native placement '+name),row):
                    raise RecordError('contradictory native placement sidecar '+name)
                expected_judge = source['judge']
                if source['id']=='M4-schema-rec':
                    expected_judge = adapted[source['id']]['candidate_predicate']['native_owner']['symbol']
                    native_problems = adapted_native_judge_findings(source['id'],spec.judge)
                    if native_problems:
                        raise RecordError('; '.join(native_problems))
                native_identity = (spec.id,spec.name,spec.tree,None if spec.j is None else str(spec.j),type(spec.judge).__name__)
                frozen_identity = (source['id'],source['name'],source['tree'],None if source['j']=='-' else source['j'],expected_judge)
                if native_identity!=frozen_identity:
                    raise RecordError('native cyclic oracle changed frozen Spec '+name)
                wanted = dict(schema_version=1,limit=245,index=int(source['index']),id=source['id'],name=name,
                              placement=source['placement'],tree=source['tree'],
                              j=None if source['j']=='-' else int(source['j']),judge=type(spec.judge).__name__,
                              sel=list(spec.sel),budget=spec.budget,sr=spec.sr,
                              cmp=json.loads(json.dumps(spec.cmp)),hook=spec.hook,window=spec.window,oracle_source=oracle)
                for field,value in wanted.items():
                    if not _same(row.get(field),value):
                        raise RecordError('native placement '+name+' '+field+' mismatch')
                allowed = set(wanted)|CYCLIC_OUTCOME_FIELDS|{'judge_ran','judge_exception','judge_reason','judge_verdict'}
                if getattr(spec.judge,'ref',None) is not None:
                    allowed.update(('ref_key','ref_name'))
                if set(row)!=allowed:
                    raise RecordError('unknown/partial native placement fields '+name)
                result = _cyclic_result(capture,root,row,spec,name,config_template)
                if (row.get('judge_ran') is not True or row.get('judge_exception') is not False or
                        row.get('judge_reason') is not None or row.get('judge_verdict')!='ok'):
                    raise RecordError('failed/missing native '+type(spec.judge).__name__+' judgment '+name)
                ref = getattr(spec.judge,'ref',None)
                if ref is not None:
                    expected_ref = refs_specs[ref.key()]
                    if (row.get('ref_name')!=expected_ref.name or
                            not _same(row.get('ref_key'),json.loads(json.dumps(ref.key())))):
                        raise RecordError('wrong native reference binding '+name)
                reason = spec.judge(result,refs)
                if reason is not None:
                    raise RecordError('native '+type(spec.judge).__name__+' predicate '+name+': '+reason)
                if source['id']=='M4-schema-rec':
                    problems += adapted_candidate_findings(source['id'],dict(status=result.status,lines=result.lines))
            except (RecordError,ValueError,TypeError,KeyError,AttributeError) as exc:
                problems.append(exc.reason if isinstance(exc,RecordError) else 'unreadable native judgment '+name+': '+str(exc))
    stdout = collections.defaultdict(list)
    for row in parse_cyclic_log(_text(capture['stdout'],'cyclic stdout')):
        stdout[row[0]].append(row)
    return dict(global_findings=global_findings,findings=findings,rows=table,aggregates=index.get('aggregates'),
                aggregate_ids={row['id'] for row in table if row['id']!='DIFF-corpus'}|{'C6-linear'},stdout=stdout)


def cyclic_placement_findings(key, records, cache=None):
    """The CY row rule used by the actual collector; an aggregate ok line alone supplies no native evidence."""
    label = key.removeprefix('CY/')
    matches = [(capture,name) for capture in records for name in capture.get('outputs',{})
               if Path(name).name=='cyclic-placements.json']
    if len(matches)!=1:
        return [key+' missing/duplicate native placement evidence']
    capture,path = matches[0]
    cache = {} if cache is None else cache
    cache_key = ('cyclic-placements',id(capture))
    if cache_key not in cache:
        _,index = _cyclic_index(capture)
        cache[cache_key] = _cyclic_placement_results(capture,path,index)
    parsed = cache[cache_key]
    problems = [key+' '+finding for finding in parsed['global_findings']]
    aggregate_ids = parsed['aggregate_ids']
    if label=='C6-linear':
        members = ['C6-N','C6-2N','C6-4N']
    elif label in aggregate_ids:
        members = [row['name'] for row in parsed['rows'] if row['id']==label]
    else:
        members = [label] if label in parsed['findings'] else []
    if not members:
        problems.append(key+' unknown native placement')
    for name in members:
        problems += [key+' '+finding for finding in parsed['findings'][name]]
    if label in aggregate_ids:
        matches = parsed['stdout'].get(label,[])
        aggregates = parsed['aggregates']
        if (len(matches)!=1 or matches[0][1]!='ok' or type(aggregates) is not dict or
                label not in aggregates or aggregates[label] is not None):
            problems.append(key+' failed/missing native aggregate')
    return problems


MISC_SUCCESS = '==========> SUCCESS <=========='
MISC_FAILURE = '==========> FAILURE <=========='
B_LAZYOPAQUE_SHA256 = '941fe5306120969696aef0bc3949e2717d0868fc3182b076bd0ba5da7a79084e'


def h1_target_groups(issue):
    """Read the pinned H1 data syntax without importing or executing either historical kit."""
    source = {'BET-2469':'bet2469-kit-v7-geninventory-h1-targets.py.txt',
              'BET-2483':'bet2483-kit-v17-r1judge-h1-targets.py.txt'}
    body = ast.parse(_frozen('catalog/'+source[issue])).body
    if (len(body)!=1 or not isinstance(body[0],ast.Assign) or
            [getattr(t,'id',None) for t in body[0].targets]!=['H1_TARGETS']):
        raise RecordError('malformed H1 source assignment '+issue)
    def data(node, names):
        if isinstance(node,ast.Constant) and type(node.value) is str:
            return node.value
        if isinstance(node,(ast.List,ast.Tuple)):
            values = [data(e,names) for e in node.elts]
            return tuple(values) if isinstance(node,ast.Tuple) else values
        if isinstance(node,ast.Name) and node.id in names:
            return names[node.id]
        if isinstance(node,ast.BinOp) and isinstance(node.op,(ast.Add,ast.Mod)):
            left,right = data(node.left,names),data(node.right,names)
            return left+right if isinstance(node.op,ast.Add) else left%right
        if isinstance(node,ast.ListComp) and len(node.generators)==1:
            gen = node.generators[0]
            if isinstance(gen.target,ast.Name) and not gen.ifs and gen.is_async==0:
                return [data(node.elt,dict(names,**{gen.target.id:value})) for value in data(gen.iter,names)]
        raise RecordError('unexpected H1 source data syntax '+issue)
    return data(body[0].value,{})

def crafted_reference_keys():
    """Only the frozen C stock-comparison and six original H2 judgments may reuse B captures."""
    keys = {row['key'] for row in expanded_roster('candidate') if 'stock_predicate' in row}
    keys.update('crafted/'+row['case_id'] for row in original_assertion_targets()
                if row['issue']=='BET-2483' and row['source_predicate'].get('symbol')=='judge_h2')
    return keys


def candidate_reference_requested(header):
    """Whether a candidate collection carries B reference data. A cheap test that never raises.

    bundle_identities, which every bundle reader runs first, validates that layout once with
    candidate_reference_layout. Later callers only ask whether it is present.
    """
    if header.get('scope')!='candidate':
        return False
    identities,executions = header.get('identities',{}),header.get('executions',{})
    return ((type(identities) is dict and 'baseline' in identities) or
            (type(executions) is dict and 'baseline' in executions))


def candidate_reference_layout(header):
    """Validate the bounded candidate-only exception; False when the collection does not request it.

    Raises RecordError on any deviation. Only bundle_identities calls it. Pair's full-role grammar is unchanged.
    """
    if not candidate_reference_requested(header):
        return False
    identities = header.get('identities',{})
    executions = header.get('executions',{})
    def require(ok, reason):
        if not ok:
            raise RecordError('candidate B reference '+reason)
    require(header.get('collection_contract')==COLLECTION_CONTRACT,'requires v2 collection')
    require(type(identities) is dict and set(identities)=={'candidate','baseline'},'identity population')
    baseline = identities['baseline']
    require(type(baseline) is dict and set(baseline)==set(CAPTURE_FIELDS['baseline'])|{'build_profiles'},
            'independent baseline identity fields')
    # Same phase-field rule as bundle_identities: build_profiles is validated separately below.
    core = {k:v for k,v in baseline.items() if k!='build_profiles'}
    errors = identity_findings('baseline',core,core)
    require(not errors,'malformed baseline identity '+('; '.join(errors)))
    require(baseline.get('B')==B and baseline.get('B_tree')==BT,'baseline source identity')
    profiles = baseline['build_profiles']
    require(type(profiles) is dict and set(profiles)=={'focused-developer'},'baseline build profile population')
    entry = profiles['focused-developer']
    require(type(entry) is dict and entry.get('build_identity_record')=='baseline-build','baseline build selector')
    require(entry.get('binary_sha256')==baseline['binary_sha256'],'baseline binary identity')
    require('mutant_runs' not in header,'mutant fields forbidden')
    require(type(header.get('stages')) is dict and set(header['stages'])=={'candidate'},
            'full baseline profile/stages forbidden')
    require(type(header.get('support_captures',{})) is dict and
            set(header.get('support_captures',{}))<={'candidate'},'baseline support profile forbidden')
    require(type(executions) is dict and set(executions)=={'candidate','baseline'},'execution role population')
    references,heads = executions['baseline'],executions['candidate']
    keys = crafted_reference_keys()
    require(type(references) is dict and set(references)==keys,'baseline execution key population')
    require(type(heads) is dict,'candidate execution map')
    ids = set()
    for key in sorted(keys):
        ref,head = references[key],heads.get(key)
        require(type(ref) is list and len(ref)==1 and type(ref[0]) is str and bool(ref[0]),
                'missing/duplicate baseline execution '+key)
        require(type(head) is list and len(head)==2 and type(head[0]) is str and bool(head[0]) and
                head[0]!=ref[0] and head[1]==ref[0],'ordered native/reference execution '+key)
        require(ref[0] not in ids and ref[0]!='baseline-build','duplicate baseline capture '+key)
        ids.add(ref[0])
    for key,selected in heads.items():
        if key not in keys and type(selected) is list:
            require(not ids.intersection(selected),'reference on another key '+key)
    for identifier in sorted(ids|{'baseline-build'}):
        descriptor = header.get('records',{}).get(identifier)
        paths = header.get('input_paths',{}).get(identifier)
        require(type(descriptor) is dict and type(paths) is dict and bool(paths),'missing import '+identifier)
        binding = descriptor.get('bindings')
        require(binding in header.get('files',{}) and binding in paths.values(),'missing imported identity '+identifier)
    return True


def authenticate_candidate_references(header, captures):
    """All seven imported B inputs must be the exact authenticated post-build bytes."""
    if not candidate_reference_requested(header):
        return
    references = {ids[0] for ids in header['executions']['baseline'].values()}
    unexpected = {identifier for identifier,capture in captures.items()
                  if capture.get('purpose','').startswith('baseline')} - references - {'baseline-build'}
    if unexpected:
        raise RecordError('candidate B reference extra baseline capture '+sorted(unexpected)[0])
    build = captures.get('baseline-build',{})
    measured = build.get('outputs',{}).get('build-identity.json')
    if type(measured) is not bytes:
        raise RecordError('candidate B reference missing imported post-build identity')
    for identifier in sorted(references):
        capture = captures.get(identifier,{})
        paths = [path for path in capture.get('inputs',{}) if Path(path).name=='build-identity.json']
        if len(paths)!=1:
            raise RecordError('candidate B reference missing/duplicate build identity '+identifier)
        path = paths[0]
        if (capture['inputs'][path]!=measured or
                capture.get('record',{}).get('inputs',{}).get(path)!=sha256(measured) or
                capture.get('record',{}).get('exit')!=0):
            raise RecordError('candidate B reference different/changed/failed B build '+identifier)



def crafted_reference_phase(header, bindings, key, identifier, role):
    """Reuse an existing B capture ID, never a relabelled candidate record or a second copy of its bytes."""
    if role!='candidate':
        return role
    baseline = header.get('executions',{}).get('baseline',{})
    baseline_ids = {cid for ids in baseline.values() for cid in ids}
    observed = bindings.get(identifier,{})
    baseline_shape = type(observed) is dict and observed.get('B')==B and 'C' not in observed and 'H' not in observed
    if identifier not in baseline_ids and not baseline_shape:
        return role
    reference_scope = header.get('scope')=='pair' or candidate_reference_requested(header)
    if (key not in crafted_reference_keys() or not reference_scope or
            'baseline' not in header.get('identities',{}) or identifier not in baseline.get(key,[])):
        raise RecordError('unapproved/missing matching B reference capture '+key+' '+identifier)
    expected = header['identities']['baseline']
    if header.get('collection_contract')==COLLECTION_CONTRACT:
        expected = _profile_expectation(expected,'baseline',observed.get('build_profile'))
    errors = identity_findings('baseline',observed,expected)
    if errors:
        raise RecordError('B reference capture binding '+identifier+' '+errors[0])
    return 'baseline'


def original_reference_findings(facts, expected, key, identifier, binding, judgment):
    """None means the ordinary C rule; a B reuse must match the very same baseline binding AND output hash."""
    baseline = facts.get('profiles',{}).get('baseline',{})
    rows = baseline.get('rows',[])
    matching = [row for row in rows if type(row) is dict and row.get('key')==key and
                identifier in row.get('run_bindings',{})]
    shared = any(type(row) is dict and identifier in row.get('run_bindings',{}) for row in rows)
    baseline_shape = type(binding) is dict and binding.get('B')==B and 'C' not in binding and 'H' not in binding
    if not shared and not baseline_shape:
        return None
    if (key not in crafted_reference_keys() or len(matching)!=1 or
            'baseline' not in expected.get('roles',{})):
        return ['missing/unapproved exact baseline reference '+identifier]
    row = matching[0]
    problems = identity_findings('baseline',binding,role_expectation(expected,'baseline'))
    if row.get('status')!='ok' or not _same(binding,row['run_bindings'][identifier]):
        problems.append('baseline reference status/identity '+identifier)
    own = [r for r in judgment.get('raw_outputs',[]) if r.get('capture')==identifier]
    original = [r for r in row.get('raw_outputs',[]) if r.get('capture')==identifier]
    if len(own)!=1 or len(original)!=1 or not _same(own,original):
        problems.append('baseline reference retained bytes/hash '+identifier)
    return problems



def crafted_oracle_rows(role):
    """Derive the exact B common masks/C full predicates from authenticated native source, never run output."""
    originals = {r['case_id']:r for r in original_assertion_targets() if r['issue']=='BET-2483'}
    paths = {r['case_id']:r['requirements'] for r in
             _tsv('catalog/bet2483-kit-v17-inventory.tsv',('case_id','requirements'))}
    result = []
    for row in expanded_roster(role):
        if not row['key'].startswith('crafted/'):
            continue
        cid = row['key'].split('/',1)[1]
        source = originals[cid]
        expect = copy.deepcopy(source['source_predicate'].get('expect'))
        if expect is not None:
            if role=='baseline':
                expect = {k:v for k,v in expect.items() if k not in ('while','contains','notices','output')}
            else:
                expect.update(source.get('candidate_override',{}))
        kind = ('regression' if paths[cid]=='H' else 'behavior') if role=='baseline' else 'regression'
        if row['kind']!=kind:
            raise RecordError('crafted source classification '+cid)
        result.append(dict(key=row['key'],kind=kind,expect=expect))
    return result


def validate_crafted_oracle_rows(role, rows):
    source = crafted_oracle_rows(role)
    problems,entries = _ordered_source_rows('crafted '+role,rows,[r['key'] for r in source],('key',))
    by_key = {row['key']:row for row in source}
    for key,row in entries:
        if key in by_key and not _same(row,by_key[key]):
            problems.append('crafted '+role+' frozen predicate/kind '+key)
    return problems


def validate_baseline_crafted_common_oracle(rows):
    return validate_crafted_oracle_rows('baseline',rows)


@contextlib.contextmanager
def _crafted_oracle():
    """Load only the native judge's read-only helpers; never call its run/setup/process functions."""
    path = Path(__file__).resolve().parent.parent/'rocqchk_crafted/runner.py'
    bytecode = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location('_release_crafted_oracle',path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.dont_write_bytecode = bytecode


def crafted_case_verdict(key, role, expect, data, code, context, setup_errors=(), oracle=None):
    """The one native expectation interpreter, including all original C fields and only B's admitted mask."""
    if setup_errors or type(code) is not int or code in (126,127) or type(data) is not bytes:
        return 'setup',list(setup_errors) or ['missing/malformed crafted execution '+key]
    if role not in ('baseline','candidate') or type(expect) is not dict:
        return 'setup',['missing crafted source predicate '+key]
    if oracle is None:
        with _crafted_oracle() as native:
            return crafted_case_verdict(key,role,expect,data,code,context,oracle=native)
    try:
        reasons = (oracle.judge_baseline if role=='baseline' else oracle.judge)(expect,data,code,context)
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as exc:
        return 'setup',['unreadable crafted predicate '+key+': '+str(exc)]
    return ('fail' if reasons else 'pass'),reasons


def crafted_unit_names(uid):
    return list(CRAFTED_UNIT_ROWS[uid])


def crafted_unit_findings(uid, text, code):
    if uid not in CRAFTED_UNIT_ROWS:
        return ['unknown crafted unit '+str(uid)]
    findings = []
    if type(code) is not int or code!=0:
        findings.append('crafted unit unsuccessful execution '+uid)
    expected = crafted_unit_labels()
    labels = parse_native_unit_log(text,expected)
    findings += _inventory('crafted unit complete '+str(len(expected))+' identities '+uid,
                           [label for label,_ in labels],expected)
    findings += ['crafted unit failed/malformed identity '+label for label,status in labels if status!='succeeded']
    count = str(len(expected))
    if UNIT_SUMMARY.findall(text)!=[(count,count,'0')]:
        findings.append('crafted unit missing/failed complete '+count+'-test summary '+uid)
    if 'TEST FAILED:' in text or 'TEST DID NOT SUCCEED:' in text:
        findings.append('crafted unit failure marker '+uid)
    return findings


def _effective_argv(record):
    argv = list(record.get('argv',[]))
    if argv and Path(argv[0]).name=='env':
        argv.pop(0)
        while argv:
            if argv[0]=='-u' and len(argv)>1:
                del argv[:2]
            elif '=' in argv[0]:
                argv.pop(0)
            else:
                break
    return argv


def _own_log_capture(path, records, role, setup_errors=None):
    """Resolve an exact logical path, or record.attach's basename bound to that exact make/script target."""
    # as_setup only marks a reason as setup and returns it; this function lists it in its own returned problems.
    _,as_setup = _setup_channel(setup_errors)
    if type(records) is not list or role not in ('baseline','candidate'):
        return None,[as_setup('own log malformed stage/records '+path)]
    found = []
    for capture in records:
        if type(capture) is not dict or type(capture.get('record')) is not dict:
            return None,[as_setup('own log malformed execution '+path)]
        if (type(capture.get('outputs')) not in (dict,CaptureBytes) or
                type(capture['record'].get('argv')) is not list or
                any(type(arg) is not str or not arg for arg in capture['record']['argv'])):
            return None,[as_setup('own log malformed argv/sidecars '+path)]
        record = capture['record']
        argv = _effective_argv(record)
        target = path.replace('.stock.log','.log')
        script = target.removesuffix('.log')+'.sh'
        names_script = lambda arg: arg==script or arg.endswith('/test-suite/'+script)
        invoked = bool(argv and ((Path(argv[0]).name in ('make','gmake') and target in argv[1:]) or
                       names_script(argv[0]) or
                       (Path(argv[0]).name in ('bash','sh') and len(argv)>1 and names_script(argv[1]))))
        for name in (path,Path(path).name):
            if name in capture.get('outputs',{}) and (name==path or invoked):
                found.append((capture,name,invoked))
    if len(found)!=1:
        return None,[as_setup('own log missing/duplicate '+path)]
    capture,name,invoked = found[0]
    problems = []
    if not invoked:
        problems.append(as_setup('own log execution target '+path))
    if capture.get('purpose')!=role:
        problems.append(as_setup('own log wrong stage '+path))
    code = capture['record'].get('exit')
    if type(code) is not int or code!=0:
        problems.append(as_setup('own log unsuccessful execution '+path))
    raw = capture['outputs'][name]
    if type(raw) is not bytes:
        return None,problems+[as_setup('own log unreadable '+path)]
    if not raw:
        return None,problems+[as_setup('own log empty '+path)]
    lines = raw.decode('utf-8','replace').splitlines()
    if MISC_SUCCESS not in lines or MISC_FAILURE in lines:
        problems.append('own log missing SUCCESS or FAILURE present '+path)
    return capture,problems


def misc_log_findings(key, records, role):
    rows = {row['key']:row for row in expanded_roster('candidate') if row['key'].startswith('MISC/')}
    if key not in rows:
        return ['unknown own MISC key '+key]
    path = rows[key]['target_log']
    native_paths = {path for _,paths in h1_target_groups('BET-2469') for path in paths}
    if path not in native_paths:
        return ['MISC own log absent from native H1 source '+path]
    _,problems = _own_log_capture(path,records,role)
    return problems


def _baseline_lazyopaque_findings(capture):
    """Historical B source bytes and B-built reference identity, never the staged candidate script."""
    problems = []
    binding = capture.get('bindings',{})
    if (capture.get('purpose')!='baseline' or binding.get('B')!=B or binding.get('B_tree')!=BT or
            'C' in binding or not binding.get('binary_sha256',{}).get('rocqchk')):
        problems.append('crafted B lazyopaque wrong source/binary')
    scripts = [(path,capture['inputs'][path]) for path in capture.get('inputs',{})
               if path.endswith('/test-suite/misc/rocqchk_lazyopaque.sh')]
    if len(scripts)!=1 or sha256(scripts[0][1])!=B_LAZYOPAQUE_SHA256:
        problems.append('crafted B lazyopaque wrong pristine script')
    return problems


def validate_crafted_h1_targets(key, records, role, setup_errors=None):
    problems = []
    setup_errors,setup = _setup_channel(setup_errors,problems)
    rows = {row['key']:row for row in expanded_roster(role) if row['key'].startswith('crafted/H1-')}
    if key not in rows:
        setup('unknown crafted H1 key '+key)
        return problems
    row = rows[key]
    source = next(r for r in original_assertion_targets() if r['issue']=='BET-2483' and
                  'crafted/'+r['case_id']==key)['source_predicate']
    if not _same(row['target_logs'],source['target_logs']) or not _same(
            row['target_logs'],dict(h1_target_groups('BET-2483')).get(key.split('/',1)[1])):
        setup('crafted H1 independent source targets '+key)
        return problems
    for logical_path in row['target_logs']:
        path = row.get('baseline_predicate',{}).get('actual_reference_log',logical_path)
        capture,errors = _own_log_capture(path,records,role,setup_errors)
        problems += errors
        if capture is None:
            continue
        if role=='baseline' and key in ('crafted/H1-lazyopaque','crafted/H1-lazyopaque-stock'):
            for reason in _baseline_lazyopaque_findings(capture):
                setup(reason)
        if key=='crafted/H1-compare':
            raw = capture['outputs'].get(logical_path,capture['outputs'].get(Path(logical_path).name,b''))
            accepted,reason = compare_verdict(raw.decode('utf-8','replace'))
            if not accepted:
                problems.append('crafted H1 strict comparator '+reason)
        if key=='crafted/H1-lazyopaque-stock' and role=='candidate':
            stock = row['stock_predicate']
            scripts = [capture['inputs'][name] for name in capture.get('inputs',{})
                       if name.endswith('/test-suite/misc/rocqchk_lazyopaque.sh')]
            native_script = Path(__file__).resolve().parent.parent/'rocqchk_lazyopaque.sh'
            if len(scripts)!=1 or sha256(scripts[0])!=sha256(_bytes(native_script)):
                setup('crafted H1 missing complete C stock script/R7 predicates '+key)
            argv = capture['record']['argv']
            assignments = [arg.split('=',1)[1] for arg in argv if arg.startswith('ROCQCHK_STOCK=')]
            references = [ref for ref in records if ref.get('purpose')=='baseline']
            if len(assignments)!=1 or not assignments[0] or len(references)!=1:
                setup('crafted H1 missing complete stock/B reference comparison '+key)
            else:
                ref = references[0]
                for reason in _baseline_lazyopaque_findings(ref):
                    setup(reason)
                _,errors = _own_log_capture(stock['native_make_target'],[ref],'baseline',setup_errors)
                problems += errors
                raw = capture.get('inputs',{}).get(assignments[0])
                digest = ref['bindings'].get('binary_sha256',{}).get('rocqchk')
                if type(raw) is not bytes:
                    setup('crafted H1 missing ROCQCHK_STOCK input '+key)
                elif sha256(raw)!=digest:
                    setup('crafted H1 wrong ROCQCHK_STOCK binary '+key)
    return problems


# Plan v40: these source pins and fixed ceilings never come from a measurement's own summary.
H2_CENSUS_PIN = (318440,'1a63dee0477cb3db512495aa3aaa0108b2cc8c69f792e3c8c613622fa57af560')
MEASUREMENT_WRAPPER_SHA256 = '10f7bbd8fa2bcd595639336c94660497435ca67c83a1a64ec2e376ece492aa97'
STD_RSS_CEILINGS = {'p-j1':579222,'p-j16':928019,'h2-j1':902458,'h2-j16':589163}
H2_SEGMENTS = ('summary','library','opaques')
H2_SCAN_LINE = re.compile(
    r'^scan (?P<lib>\S+) (?P<file>.+) (?P<seg>summary|library|opaques) mode=\S+ validated=\S+ '
    r'grammar=\S+ by=(?P<by>main|worker) at=(?P<at>intern|read) bytes=[0-9]+ objects=(?P<objects>[0-9]+) '
    r'edges=[0-9]+ lookups=[0-9]+$')
MEASUREMENT_CONTROLS = (
    'h2-census-wrong-pin','h2-census-invalid-manifest','h2-census-missing-scan','h2-census-wrong-objects',
    'h2-census-extra-scan','h2-census-duplicate-scan','h2-census-helper-mismatch','h2-census-malformed-scan',
    'h2-census-not-run','h2-census-run-failed','h2-census-wrong-image',
    'h2-census-limit-missing','h2-census-limit-type','h2-census-limit-stack-mismatch',
    'h2-census-limit-as-cap','h2-census-limit-time-limit-mismatch',
    'rss-limit-missing','rss-limit-type','rss-stack-mismatch','rss-as-cap','rss-time-limit-mismatch',
    'std-rss-missing-repeat','std-rss-duplicate-repeat','std-rss-invalid-value','std-rss-run-failed',
    'std-rss-wrong-units','std-rss-wrong-recipe','std-rss-wrong-source','std-rss-ceiling-substituted',
    'std-rss-over-ceiling')


class MeasurementSetupError(RecordError):
    """The measured child did not complete; a successful recorder wrapper cannot make it defect evidence."""


def _set_measurement_output(capture, raw):
    """Rebind deliberate complete-output mutations so controls reach their native deciding fault."""
    capture['outputs']['output.txt'] = raw
    digest = sha256(raw)
    capture['record']['files']['output.txt'].update(bytes=len(raw),sha256=digest)
    if isinstance(capture['outputs'],CaptureBytes):
        capture['outputs'].digests['output.txt'] = digest


def _measurement_input(capture, basename):
    matches = [path for path in capture['inputs'] if Path(path).name==basename]
    if len(matches)!=1:
        raise RecordError('measurement missing/duplicate input '+basename)
    return capture['inputs'][matches[0]]


def _measurement_json(capture, name):
    raw = capture['outputs'].get(name)
    if type(raw) is not bytes:
        raise RecordError('measurement missing/unreadable '+name)
    value = _json(raw,name)
    if type(value) is not dict:
        raise RecordError('measurement malformed object '+name)
    return value


def _measurement_census(capture):
    """Read the native manifest only through retained, authenticated inputs; never stage private corpus names."""
    raw = _measurement_input(capture,'h2-census.tsv')
    if type(raw) is not bytes or (len(raw),sha256(raw))!=H2_CENSUS_PIN:
        raise RecordError('h2-census-wrong-pin')
    lines = _text(raw,'h2 census').splitlines()
    if not lines or lines[0]!='file\tsegment\tobjects':
        raise RecordError('h2-census-invalid-manifest header')
    census = {}
    for line in lines[1:]:
        parts = line.split('\t')
        if (len(parts)!=3 or not parts[0] or parts[1] not in H2_SEGMENTS or
                re.fullmatch('[0-9]+',parts[2]) is None):
            raise RecordError('h2-census-invalid-manifest row')
        key = (os.path.normpath(parts[0]),parts[1])
        if key in census:
            raise RecordError('h2-census-invalid-manifest duplicate normalized key')
        census[key] = int(parts[2])
    if len(census)!=3597 or len({file for file,_ in census})!=1199:
        raise RecordError('h2-census-invalid-manifest 3597 keys / 1199 files')
    return census


def _image_corpus_libraries(table, load_path):
    """The pinned primary-image files and native logical names, shared by measurements and crafted H2."""
    expected_libraries,roots = {},set()
    for file,_ in table:
        if file in expected_libraries:
            continue
        root,marker,relative = file.partition('/theories/')
        prefix = 'Corelib.'
        if not marker:
            root,marker,relative = file.partition('/user-contrib/')
            prefix = ''
        if not marker or not relative.endswith('.vo'):
            raise RecordError('measurement census has an unknown image corpus path')
        roots.add(root)
        expected_libraries[file] = prefix+relative[:-3].replace('/','.')
    if len(roots)!=1 or os.path.normpath(load_path[1])!=next(iter(roots)):
        raise RecordError('measurement wrong pinned image corpus/load path')
    return expected_libraries


def _measurement_limits(result, options, limit, census):
    """The single native requested/applied-limit rule, shared by both measurement owners."""
    prefix = 'h2-census-limit-' if census else 'rss-'
    for field in ('stack_kib','as_kib','limit_s'):
        if field not in result:
            raise RecordError(prefix+('missing' if census else 'limit-missing')+' '+field)
    if type(result['stack_kib']) is not int or type(result['limit_s']) is not int:
        raise RecordError(prefix+('type' if census else 'limit-type'))
    if result['stack_kib']!=8192 or options['--stack']!='8192':
        raise RecordError(prefix+'stack-mismatch')
    if result['as_kib'] is not None or options['--as']!='none':
        raise RecordError(prefix+'as-cap')
    if result['limit_s']!=limit or options['--limit']!=str(limit):
        raise RecordError(prefix+'time-limit-mismatch')


def _measurement_run(key, capture, census_rows=None):
    """One fresh wrapper, native outcome, corpus/load path and build binding.

    load_bundle has already authenticated the record with read_record and checked independent C/profile pins.
    result.json is the unmodified v7 runcase result; output.txt is COMPLETE. measurement.json retains the
    plan's units/owner/ceiling/finite Job allocation. corpus.json is a retained pre-command manifest
    {image,load_path,libraries:[{name,file,sha256}],helper_file}; no aggregate verdict substitutes for a member.
    Client0's actual compile transport and both pre-existing hook go files accompany every H2 capture.
    job.json is the retained native Job object: its image and finite memory limit must match the measurement.
    """
    if type(capture) is not dict or type(capture.get('record')) is not dict:
        raise RecordError('measurement missing/malformed required record')
    if capture.get('purpose')!='candidate':
        raise RecordError('measurement wrong stage')
    record,binding = capture['record'],capture.get('bindings')
    if (type(record.get('exit')) is not int or record['exit']!=0 or record.get('skipped') or
            ('status' in record and record['status']!='ok')):
        raise RecordError('measurement wrapper failed/not run')
    if (type(binding) is not dict or binding.get('build_profile')!='release-install' or
            not _recipe_source_ok(binding.get('recipe_source'),'release-install')):
        raise RecordError('std-rss-wrong-recipe release-install')
    recipe = _measurement_input(capture,'treebuild.sh')
    if (type(recipe) is not bytes or sha256(recipe)!=binding['recipe_source']['sha256'] or
            b'export BET2469_NO_FALLBACK=1' not in recipe):
        raise RecordError('std-rss-wrong-recipe missing bound no-fallback release recipe')
    if binding.get('image')!=PRIMARY_IMAGE or not _runtime_identity_ok(binding.get('runtime_identity')):
        raise RecordError('h2-census-wrong-image std-rss-wrong-recipe')
    if any(not _identity_type_ok(field,binding.get(field)) for field in CAPTURE_FIELDS['candidate']):
        raise RecordError('std-rss-wrong-source source/binary identity')
    if not _same(_json(_measurement_input(capture,'build-identity.json')),binding):
        raise RecordError('std-rss-wrong-source build binding')
    census = key.startswith('original2469/H2-corpus-')
    row = key.removeprefix('original2469/STD-rss-')
    h2 = census or row.startswith('h2-')
    limit = 9000 if row=='p-j1' else 3600
    argv = record.get('argv')
    if (type(argv) is not list or any(type(arg) is not str or not arg for arg in argv) or len(argv)<3 or
            Path(argv[0]).name not in ('python','python3') or Path(argv[1]).name!='runcase.py' or '--' not in argv):
        raise RecordError('measurement requires one fresh runcase.py invocation')
    wrapper = capture['inputs'].get(argv[1])
    if type(wrapper) is not bytes or sha256(wrapper)!=MEASUREMENT_WRAPPER_SHA256:
        raise RecordError('measurement wrong applied-limit/RUSAGE_CHILDREN wrapper source')
    split = argv.index('--')
    tokens,options = argv[2:split],{}
    if len(tokens)%2:
        raise RecordError('measurement malformed native limit invocation')
    for option,value in zip(tokens[::2],tokens[1::2]):
        if option in options or option not in ('--dir','--limit','--stack','--as','--hook-lib'):
            raise RecordError('measurement duplicate/unknown native limit '+option)
        options[option] = value
    if set(options)!={'--dir','--limit','--stack','--as','--hook-lib'}:
        raise RecordError('measurement missing native limit invocation')
    directory = _recorded_path(record['cwd'],options['--dir'])
    result = _measurement_json(capture,'result.json')
    _measurement_limits(result,options,limit,census)
    if any(field in result for field in ('not_run','not_run_reason','skipped','status','error','failed')):
        raise RecordError('measurement skipped/failed/contradictory native outcome')
    if any(field not in result for field in ('exit','signal','command','cwd','hook_lib','marks','survivors','output_bytes')):
        raise RecordError('measurement partial outcome')
    if (result['signal'] is not None or
            (type(result['exit']) is int and (result['exit']<0 or result['exit'] in (124,126,127)))):
        reason = 'measurement child setup exit '+str(result['exit'])
        if result['signal'] is not None:
            reason += ' signal '+str(result['signal'])
        raise MeasurementSetupError(reason)
    if type(result['exit']) is not int or result['exit']!=0:
        raise RecordError('h2-census-run-failed std-rss-run-failed')
    if result['survivors']!=[]:
        raise RecordError('measurement incomplete surviving child')
    metadata = _measurement_json(capture,'measurement.json')
    if (set(metadata)!={'schema_version','units','measurement_owner','ceiling_kib','job_memory_kib'} or
            type(metadata.get('schema_version')) is not int or metadata['schema_version']!=1):
        raise RecordError('measurement unknown/partial metadata')
    if metadata['units']!='KiB':
        raise RecordError('std-rss-wrong-units')
    if metadata['measurement_owner']!='resource.getrusage(RUSAGE_CHILDREN).ru_maxrss':
        raise RecordError('std-rss-wrong-source RUSAGE_CHILDREN')
    ceiling = None if census else STD_RSS_CEILINGS[row]
    if not _same(metadata['ceiling_kib'],ceiling):
        raise RecordError('std-rss-ceiling-substituted')
    if type(metadata['job_memory_kib']) is not int or metadata['job_memory_kib']<=0:
        raise RecordError('measurement missing finite external Job memory')
    job = _measurement_json(capture,'job.json')
    containers = job.get('spec',{}).get('template',{}).get('spec',{}).get('containers')
    if (job.get('kind')!='Job' or job.get('apiVersion')!='batch/v1' or
            type(job.get('metadata',{}).get('uid')) is not str or not job['metadata']['uid'] or
            type(job.get('status',{}).get('succeeded')) is not int or job['status']['succeeded']!=1 or
            type(containers) is not list or len(containers)!=1):
        raise RecordError('measurement missing/failed native external Job')
    container = containers[0]
    if type(container) is not dict or container.get('image','').rsplit('@',1)[-1]!=PRIMARY_IMAGE:
        raise RecordError('measurement native Job image mismatch')
    memory = container.get('resources',{}).get('limits',{}).get('memory')
    quantity = re.fullmatch(r'([1-9][0-9]*)(Ki|Mi|Gi|Ti)?',memory) if type(memory) is str else None
    if quantity is None:
        raise RecordError('measurement missing finite native Job memory')
    multiplier = {None:1,'Ki':1024,'Mi':1024**2,'Gi':1024**3,'Ti':1024**4}[quantity[2]]
    if int(quantity[1])*multiplier!=metadata['job_memory_kib']*1024:
        raise RecordError('measurement disconnected native Job memory')
    corpus = _json(_measurement_input(capture,'corpus.json'),'measurement corpus')
    if (type(corpus) is not dict or set(corpus)!={'image','load_path','libraries','helper_file'} or
            corpus['image']!=PRIMARY_IMAGE or type(corpus['load_path']) is not list or
            type(corpus['libraries']) is not list or not corpus['libraries']):
        raise RecordError('measurement wrong image/corpus/load path')
    load_path = corpus['load_path']
    if len(load_path)<2 or load_path[0]!='-coqlib':
        raise RecordError('measurement missing native image load path')
    pos = 2
    while pos<len(load_path):
        if load_path[pos] not in ('-R','-Q') or pos+3>len(load_path):
            raise RecordError('measurement malformed native load path')
        pos += 3
    if any(type(value) is not str or not value for value in load_path):
        raise RecordError('measurement malformed native load path')
    names,files = [],[]
    for lib in corpus['libraries']:
        if (type(lib) is not dict or set(lib)!={'name','file','sha256'} or
                type(lib['name']) is not str or re.fullmatch(r'\S+',lib['name']) is None or
                type(lib['file']) is not str or not lib['file'].endswith('.vo') or
                not _identity_type_ok('source_sha256',lib['sha256'])):
            raise RecordError('measurement malformed per-library corpus identity')
        inputs = capture['inputs']
        digest = inputs.digests.get(lib['file']) if isinstance(inputs,CaptureBytes) else (
            sha256(inputs[lib['file']]) if type(inputs.get(lib['file'])) is bytes else None)
        if digest!=lib['sha256']:
            raise RecordError('measurement missing/changed corpus member '+lib['file'])
        names.append(lib['name'])
        files.append(os.path.normpath(lib['file']))
    if len(set(names))!=len(names) or len(set(files))!=len(files):
        raise RecordError('measurement duplicate corpus identity')
    # The fixed-image census also defines the RSS workload. A smaller manifest AND matching argv is not
    # std_corpus/h2_corpus, even if every retained member and the resulting low RSS are genuine.
    table = _measurement_census(capture) if census_rows is None else census_rows
    expected_libraries = _image_corpus_libraries(table,load_path)
    if not h2:
        expected_libraries = {file:name for file,name in expected_libraries.items() if name.startswith('Stdlib.')}
    if (not expected_libraries or dict(zip(files,names))!=expected_libraries or
            names!=sorted(expected_libraries.values())):
        raise RecordError('measurement source-bound corpus identity/order mismatch')
    checker = argv[split+1:]
    binary = '/w/release-prefix/bin/rocqchk'
    want = [binary]+(['-d','checker-scan'] if census else [])
    want += ['-silent','-o','-bytecode-compiler','yes']+load_path+['-j',key.rsplit('-j',1)[1]]
    helper = corpus['helper_file']
    if h2:
        if type(helper) is not str or not helper.endswith('/Client0.vo') or helper in files:
            raise RecordError('measurement missing/contradictory Client0 file')
        want += ['-R',str(Path(helper).parent),'T']+[arg for name in names for arg in ('-admit',name)]
        want += ['-norec','T.Client0']
        source = helper.removesuffix('.vo')+'.v'
        if capture['inputs'].get(source)!=b'Definition use := Prop.\n' or helper not in capture['inputs']:
            raise RecordError('measurement missing Client0 source/object')
        required = ('record.json','argv.json','stdout.txt','stderr.txt','status.txt','Client0.vo')
        if any('client0-compile/'+name not in capture['outputs'] for name in required):
            raise RecordError('measurement missing native Client0 compile sidecar')
        native = read_record(capture['directory']/'client0-compile','execution')
        if not _same(native,_measurement_json(capture,'client0-compile/record.json')):
            raise RecordError('measurement contradictory Client0 compile record')
        if native['inputs'].get(next(path for path in capture['inputs'] if Path(path).name=='build-identity.json'))!=sha256(
                _measurement_input(capture,'build-identity.json')):
            raise RecordError('measurement Client0 source/build binding')
        compile_argv = ['/w/release-prefix/bin/rocq','c','-q','-noinit','-R','.','T','Client0.v']
        if native['exit']!=0 or native['argv']!=compile_argv or native['cwd']!=str(Path(helper).parent):
            raise RecordError('measurement unsuccessful/wrong Client0 compile')
        for path in (source,compile_argv[0]):
            raw = capture['inputs'].get(path)
            if type(raw) is not bytes or native['inputs'].get(path)!=sha256(raw):
                raise RecordError('measurement Client0 compiler/source binding')
        if native['inputs'].get(compile_argv[0])!=binding['binary_sha256'].get('rocq'):
            raise RecordError('measurement Client0 wrong release compiler')
        helper_output = native['files'].get('Client0.vo')
        if (type(helper_output) is not dict or
                helper_output.get('sha256')!=sha256(capture['inputs'][helper])):
            raise RecordError('measurement Client0 object not produced by bound compiler')
    else:
        if helper is not None or any(not name.startswith('Stdlib.') for name in names):
            raise RecordError('measurement wrong std_corpus / p hook')
        want += ['-worker-budget','20']+[arg for name in names for arg in ('-norec',name)]
    if checker!=want:
        raise RecordError('measurement native command/corpus/instrumentation mismatch')
    raw = capture['inputs'].get(binary)
    if type(raw) is not bytes or sha256(raw)!=binding['binary_sha256'].get('rocqchk'):
        raise RecordError('std-rss-wrong-source installed binary')
    env = ['OCAMLRUNPARAM=b']
    hook = 'T.Client0' if h2 else 'none'
    if h2:
        for kind in ('intern','check'):
            if capture['outputs'].get('hooks/'+kind+'/go')!=b'':
                raise RecordError('measurement missing non-waiting Client0 hook '+kind)
            env.append('ROCQCHK_'+kind.upper()+'_AT=before:T.Client0:'+directory+'/hooks/'+kind)
    full = ['timeout','--foreground',str(limit),'env']+env+[checker[0],'-d','misc']+checker[1:]
    if (result['command']!=full or result['cwd']!=directory or result['hook_lib']!=hook or
            options['--hook-lib']!=hook):
        raise RecordError('measurement disconnected native command/limits/hooks')
    marks = result['marks']
    if type(marks) is not dict or set(marks)!={'intern','check'}:
        raise RecordError('measurement malformed hook marks')
    for kind in ('intern','check'):
        if (type(marks[kind]) is not list or
                any(type(mark) is not str or re.fullmatch('before-[1-9][0-9]*',mark) is None for mark in marks[kind]) or
                (not h2 and marks[kind])):
            raise RecordError('measurement wrong hook marks')
    output = capture['outputs'].get('output.txt')
    if (type(output) is not bytes or not output or type(result['output_bytes']) is not int or
            result['output_bytes']!=len(output) or b'bytes of the output not kept' in output):
        raise RecordError('measurement missing/incomplete whole output')
    identity = record.get('files',{}).get('output.txt')
    if (type(identity) is not dict or type(identity.get('bytes')) is not int or
            identity['bytes']!=len(output) or identity.get('sha256')!=sha256(output)):
        raise RecordError('measurement contradictory whole-output identity')
    return result,corpus,output,directory


def validate_h2_scanner_census(key, records, role='candidate', setup_errors=None):
    """Original judge_h2: pinned per-key objects, main/intern only, plus three separate helper scans.

    setup_errors, when supplied, retains native child setup failures for the profile/CLI setup gate.
    """
    if (role!='candidate' or type(key) is not str or
            re.fullmatch(r'original2469/H2-corpus-j(1|16)',key) is None or
            type(records) is not list or len(records)!=1):
        return ['h2-census-not-run missing/duplicate/wrong-stage execution']
    try:
        census = _measurement_census(records[0])
        _,corpus,raw,_ = _measurement_run(key,records[0],census_rows=census)
        if {os.path.normpath(lib['file']) for lib in corpus['libraries']}!={file for file,_ in census}:
            raise RecordError('h2-census-invalid-manifest bound corpus differs')
        seen,problems = {},[]
        for line in raw.decode('utf-8','replace').splitlines():
            if line.startswith('Fatal Error'):
                problems.append('h2-census-run-failed fatal')
            if not line.startswith('scan '):
                continue
            match = H2_SCAN_LINE.fullmatch(line)
            if match is None:
                problems.append('h2-census-malformed-scan')
            elif match['by']=='main' and match['at']=='intern':
                scan = (os.path.normpath(match['file']),match['seg'])
                seen.setdefault(scan,[]).append((match['lib'],int(match['objects'])))
        for scan,objects in census.items():
            values = seen.get(scan,[])
            if not values:
                problems.append('h2-census-missing-scan '+repr(scan))
            elif len(values)!=1:
                problems.append('h2-census-duplicate-scan '+repr(scan))
            elif values[0][1]!=objects:
                problems.append('h2-census-wrong-objects '+repr(scan))
        helper = os.path.normpath(corpus['helper_file'])
        for scan in seen:
            if scan not in census and scan[0]!=helper:
                problems.append('h2-census-extra-scan '+repr(scan))
        if any(len(seen.get((helper,segment),[]))!=1 or seen[(helper,segment)][0][0]!='T.Client0'
               for segment in H2_SEGMENTS):
            problems.append('h2-census-helper-mismatch')
        return problems
    except (RecordError,OSError,ValueError,TypeError,KeyError,AttributeError,IndexError) as exc:
        if isinstance(exc,MeasurementSetupError) and setup_errors is not None:
            setup_errors.append(exc.reason)
        return ['h2-census-not-run '+(exc.reason if isinstance(exc,RecordError) else str(exc))]


def _rss_median(readings):
    return sorted(readings)[1]


def validate_std_rss(key, records, role='candidate', judgment=None, setup_errors=None):
    """Original judge_std_rss: three successful distinct fresh wrappers; SORTED middle reading <= fixed ceiling.

    setup_errors, when supplied, retains native child setup failures without changing the finding-list API.
    """
    row = key.removeprefix('original2469/STD-rss-') if type(key) is str else None
    if (role!='candidate' or row not in STD_RSS_CEILINGS or type(records) is not list or len(records)!=3):
        return ['std-rss-missing-repeat missing/extra/wrong-stage execution']
    try:
        runs = [_measurement_run(key,capture) for capture in records]
        directories = [str(Path(capture['directory']).resolve()) for capture in records]
        if len(set(directories))!=3 or len({run[3] for run in runs})!=3:
            return ['std-rss-duplicate-repeat reused measurement wrapper']
        if (any(not _same(runs[0][1],run[1]) for run in runs[1:]) or
                any(not _same(records[0]['bindings'],capture['bindings']) for capture in records[1:])):
            return ['std-rss-wrong-source repeat corpus/build mismatch']
        readings = [run[0].get('peak_rss_kib') for run in runs]
        if any(type(value) is not int or value<=0 for value in readings):
            return ['std-rss-invalid-value not run']
        median = _rss_median(readings)
        if judgment is not None:
            judgment.update(readings_kib=readings,median_kib=median,ceiling_kib=STD_RSS_CEILINGS[row],units='KiB',
                            measurement_owner='resource.getrusage(RUSAGE_CHILDREN).ru_maxrss',
                            verdict='pass' if median<=STD_RSS_CEILINGS[row] else 'fail',
                            wrapper_directories=[run[3] for run in runs])
        return ['std-rss-over-ceiling median '+str(median)+' > '+str(STD_RSS_CEILINGS[row])] if median>STD_RSS_CEILINGS[row] else []
    except (RecordError,OSError,ValueError,TypeError,KeyError,AttributeError,IndexError) as exc:
        if isinstance(exc,MeasurementSetupError) and setup_errors is not None:
            setup_errors.append(exc.reason)
        return ['std-rss-invalid-value not run: '+(exc.reason if isinstance(exc,RecordError) else str(exc))]


def measurement_control(case, key, records):
    """Mutate deciding native leaves, not a summary. The CLI and inert table tests share this inverse."""
    if case not in MEASUREMENT_CONTROLS:
        raise RecordError('unknown measurement control '+case)
    result = copy.deepcopy(records)
    if case=='std-rss-missing-repeat':
        return result[:-1]
    if case=='std-rss-duplicate-repeat':
        result[1]['record']['argv'] = list(result[0]['record']['argv'])
        result[1]['outputs']['result.json'] = result[0]['outputs']['result.json']
        _set_measurement_output(result[1],result[0]['outputs']['output.txt'])
        return result
    capture = result[0]
    native = _measurement_json(capture,'result.json')
    metadata = _measurement_json(capture,'measurement.json')
    if case in ('h2-census-wrong-pin','h2-census-invalid-manifest'):
        path = next(path for path in capture['inputs'] if Path(path).name=='h2-census.tsv')
        capture['inputs'][path] = b'wrong pin\n' if case.endswith('wrong-pin') else b'file\tsegment\tobjects\n'
    elif case=='h2-census-not-run':
        _set_measurement_output(capture,b'')
    elif case in ('h2-census-run-failed','std-rss-run-failed'):
        native['exit'] = 1
    elif case=='h2-census-wrong-image':
        capture['bindings']['image'] = 'sha256:'+'0'*64
    elif case=='std-rss-wrong-recipe':
        capture['bindings']['build_profile'] = 'focused-developer'
    elif case=='std-rss-wrong-source':
        metadata['measurement_owner'] = 'cgroup.memory.peak'
    elif case=='std-rss-wrong-units':
        metadata['units'] = 'bytes'
    elif case=='std-rss-ceiling-substituted':
        metadata['ceiling_kib'] += 1
    elif case=='std-rss-invalid-value':
        native['peak_rss_kib'] = True
    elif case=='std-rss-over-ceiling':
        for sample in result:
            value = _measurement_json(sample,'result.json')
            value['peak_rss_kib'] = STD_RSS_CEILINGS[key.removeprefix('original2469/STD-rss-')]+1
            sample['outputs']['result.json'] = json.dumps(value).encode()
        return result
    elif case.startswith('rss-') or case.startswith('h2-census-limit-'):
        fault = case.removeprefix('rss-').removeprefix('h2-census-limit-')
        if fault in ('limit-missing','missing'):
            native.pop('stack_kib')
        elif fault in ('limit-type','type'):
            native['stack_kib'] = True
        elif fault=='stack-mismatch':
            native['stack_kib'] = 8191
        elif fault=='as-cap':
            native['as_kib'] = 8192
        elif fault=='time-limit-mismatch':
            native['limit_s'] -= 1
    else:
        lines = capture['outputs']['output.txt'].decode().splitlines()
        first = next(index for index,line in enumerate(lines) if line.startswith('scan '))
        if case=='h2-census-missing-scan':
            lines.pop(first)
        elif case=='h2-census-wrong-objects':
            scan = H2_SCAN_LINE.fullmatch(lines[first])
            lines[first] = re.sub(r'objects=[0-9]+','objects='+str(int(scan['objects'])+1),lines[first])
        elif case=='h2-census-extra-scan':
            scan = H2_SCAN_LINE.fullmatch(lines[first])
            lines.append(lines[first].replace(scan['file'],scan['file']+'.extra',1))
        elif case=='h2-census-duplicate-scan':
            lines.append(lines[first])
        elif case=='h2-census-helper-mismatch':
            lines = [line for line in lines if not line.startswith('scan T.Client0 ')]
        elif case=='h2-census-malformed-scan':
            lines.append('scan malformed')
        _set_measurement_output(capture,('\n'.join(lines)+'\n').encode())
        native['output_bytes'] = len(capture['outputs']['output.txt'])
    capture['outputs']['result.json'] = json.dumps(native).encode()
    capture['outputs']['measurement.json'] = json.dumps(metadata).encode()
    return result


def _crafted_h2_run(key, capture, reference):
    """Bind the native mode to the complete primary-image inventory, not another submitted selection.

    Only B's reference must exit 0. C's own status is a paired observation compared with B's
    (plan v40 line 670). Candidate exits outside 0/1/2, including signals and missing tools, are setup.
    """
    mode = key.split('/H2-',1)[1].rsplit('-j',1)[0]
    record,binding,inputs = capture['record'],capture['bindings'],capture['inputs']
    code = record.get('exit')
    if (type(code) is not int or (reference and code!=0) or
            type(capture.get('stdout')) is not bytes or type(capture.get('stderr')) is not bytes):
        raise RecordError('crafted H2 unsuccessful/incomplete native reference '+key)
    if not reference and code not in (0,1,2):
        raise RecordError('crafted H2 candidate checker did not run (exit %d) %s' % (code,key))
    if binding.get('image')!=PRIMARY_IMAGE:
        raise RecordError('crafted H2 wrong primary image '+key)
    corpus = _json(_measurement_input(capture,'corpus.json'),'crafted H2 corpus')
    if (type(corpus) is not dict or set(corpus)!={'image','load_path','libraries','helper_file'} or
            corpus['image']!=PRIMARY_IMAGE or type(corpus['load_path']) is not list or
            len(corpus['load_path'])<2 or corpus['load_path'][0]!='-coqlib' or
            any(type(value) is not str or not value for value in corpus['load_path']) or
            type(corpus['libraries']) is not list):
        raise RecordError('crafted H2 malformed primary corpus identity '+key)
    expected = _image_corpus_libraries(_measurement_census(capture),corpus['load_path'])
    if corpus['load_path']!=['-coqlib',corpus['load_path'][1]]:
        raise RecordError('crafted H2 wrong native image load path '+key)
    if mode=='check':
        expected = {file:name for file,name in expected.items() if name.startswith('Stdlib.')}
    names,files = [],[]
    for library in corpus['libraries']:
        if (type(library) is not dict or set(library)!={'name','file','sha256'} or
                type(library['name']) is not str or type(library['file']) is not str or
                not _identity_type_ok('source_sha256',library['sha256'])):
            raise RecordError('crafted H2 malformed corpus member '+key)
        file = library['file']
        digest = inputs.digests.get(file) if isinstance(inputs,CaptureBytes) else (
            sha256(inputs[file]) if type(inputs.get(file)) is bytes else None)
        if digest!=library['sha256']:
            raise RecordError('crafted H2 missing/changed corpus member '+file)
        names.append(library['name'])
        files.append(os.path.normpath(file))
    if (len(set(files))!=len(files) or len(set(names))!=len(names) or not expected or
            dict(zip(files,names))!=expected or names!=sorted(expected.values())):
        raise RecordError('crafted H2 source-bound corpus identity/order mismatch '+key)
    argv = _effective_argv(record)
    if (not argv or not Path(argv[0]).is_absolute() or Path(argv[0]).name!='rocqchk' or
            type(inputs.get(argv[0])) is not bytes or
            sha256(inputs[argv[0]])!=binding.get('binary_sha256',{}).get('rocqchk')):
        raise RecordError('crafted H2 unbound native executable '+key)
    want = [argv[0],'-silent','-o','-bytecode-compiler','yes']+corpus['load_path']+['-j',key.rsplit('-j',1)[1]]
    helper,helper_digest = corpus['helper_file'],None
    if mode=='load':
        if (type(helper) is not str or not Path(helper).is_absolute() or Path(helper).name!='Client0.vo' or
                helper in expected or type(inputs.get(helper)) is not bytes or not inputs[helper] or
                inputs.get(helper.removesuffix('.vo')+'.v')!=b'Definition use := Prop.\n'):
            raise RecordError('crafted H2 missing/contradictory Client0 fixture '+key)
        helper_digest = sha256(inputs[helper])
        want += ['-R',str(Path(helper).parent),'T']+[arg for name in names for arg in ('-admit',name)]
        want += ['-norec','T.Client0']
    else:
        if helper is not None:
            raise RecordError('crafted H2 unexpected Client0 fixture '+key)
        want += ['-worker-budget','20']+[arg for name in names for arg in ('-norec',name)]
    if argv!=want:
        raise RecordError('crafted H2 mode-specific invocation mismatch '+key)
    if b'[... ' in capture['stdout'] and b'bytes of the output not kept' in capture['stdout']:
        raise RecordError('crafted H2 truncated retained output '+key)
    return corpus,helper_digest


def crafted_h2_findings(key, records, role, setup_errors=None):
    """B supplies one real reference. C compares complete outputs after native invocation/fixture setup."""
    problems = []
    setup_errors,setup = _setup_channel(setup_errors,problems)
    if (role not in ('baseline','candidate') or type(key) is not str or
            not re.fullmatch(r'crafted/H2-(load|check|norec)-j(1|16)',key) or
            type(records) is not list or any(type(r) is not dict or type(r.get('record')) is not dict for r in records)):
        setup('crafted H2 malformed identity/records '+str(key))
        return problems
    references = [r for r in records if r.get('purpose')=='baseline']
    heads = [r for r in records if r.get('purpose')=='candidate']
    if len(references)!=1 or (role=='baseline' and (len(records)!=1 or heads)) or (
            role=='candidate' and (len(records)!=2 or len(heads)!=1)):
        setup('crafted H2 missing/duplicate independent reference '+key)
        return problems
    corpora = []
    for capture in records:
        try:
            corpora.append(_crafted_h2_run(key,capture,capture.get('purpose')=='baseline'))
        except READ_ERRORS as exc:
            setup(exc.reason if isinstance(exc,RecordError) else 'crafted H2 unreadable native record '+key+': '+str(exc))
    if setup_errors:
        return problems
    if (references[0].get('bindings',{}).get('B')!=B or references[0].get('bindings',{}).get('B_tree')!=BT or
            'C' in references[0].get('bindings',{})):
        setup('crafted H2 reference is not B '+key)
    if heads:
        head,reference = heads[0],references[0]
        if head.get('bindings',{}).get('C') in (None,B):
            problems.append('crafted H2 self comparison '+key)
        if head['record']['exit']!=reference['record']['exit']:
            problems.append('crafted H2 status mismatch C exit %d, B exit %d %s' % (
                head['record']['exit'],reference['record']['exit'],key))
        if head['stdout']!=reference['stdout'] or head['stderr']!=reference['stderr']:
            problems.append('crafted H2 complete output mismatch '+key)
        if _effective_argv(head['record'])[1:]!=_effective_argv(reference['record'])[1:]:
            setup('crafted H2 corpus/argv mismatch '+key)
        if not _same(corpora[0],corpora[1]):
            setup('crafted H2 corpus/fixture identity mismatch '+key)
    return problems


def adapted_native_judge_findings(cid, judge):
    """Bind the actual M4 Refuse instance to every constructor argument in the frozen adaptation."""
    source = next(r for r in original_assertion_targets() if r['case_id']==cid and r['issue']=='BET-2469')
    predicate = source['candidate_predicate']
    ctor = predicate['constructor']
    problems = []
    if type(judge).__name__!=predicate['native_owner']['symbol']:
        problems.append('adapted native owner '+cid)
    values = [getattr(judge,name,None) for name in ('lib','seg','mode','valid')]
    if not _same(values,ctor['positional']):
        problems.append('adapted native Refuse positional arguments '+cid)
    for field in ('side','scanning','forbid'):
        if not _same(getattr(judge,field,None),ctor['keywords'][field]):
            problems.append('adapted native Refuse '+field+' '+cid)
    if (getattr(getattr(judge,'reason',None),'pattern',None)!=ctor['keywords']['reason']['regex_fullmatch'] or
            getattr(judge,'context',None) is not True):
        problems.append('adapted native Validate reason/Context '+cid)
    return problems


def validate_adapted_candidate_predicates(rows):
    source = [r for r in original_assertion_targets() if 'candidate_predicate' in r]
    want = {r['case_id']:r for r in source}
    problems,entries = _ordered_source_rows('adapted predicate',rows,list(want),('case_id',))
    for key,row in entries:
        if key in want and not _same(row,want[key]):
            problems.append('adapted predicate missing/changed native owner or condition '+key)
    return problems


def adapted_candidate_findings(cid, outcome, role='candidate'):
    """The named M4/W14 adaptation only. Native Refuse and shell w14 remain the predicate owners."""
    if type(outcome) is not dict or role not in ('baseline','candidate'):
        return ['malformed adapted predicate outcome '+str(cid)]
    row = next((r for r in original_assertion_targets() if r['case_id']==cid and 'candidate_predicate' in r),None)
    if row is None:
        return ['unknown adapted predicate '+str(cid)]
    predicate = row['candidate_predicate']
    problems = []
    if type(outcome.get('status')) is not int or outcome['status']!=1:
        problems.append('adapted predicate exit 1 '+cid)
    if cid=='M4-schema-rec':
        lines = outcome.get('lines',[])
        if type(lines) is not list or any(type(line) is not str for line in lines):
            return ['M4 unreadable native output']
        fatal = [i for i,line in enumerate(lines) if line.startswith('Fatal Error:')]
        contexts = [i for i,line in enumerate(lines) if line.startswith('Context: ')]
        if not fatal or not any(i<fatal[-1] for i in contexts):
            problems.append('M4 missing preceding Context dump')
        if not fatal or not any('Validation failed: ' in line for line in lines[fatal[-1]:]):
            problems.append('M4 Validation failed reason lost')
        return problems
    output = outcome.get('output','')
    if type(output) is not str:
        return ['W14 unreadable native output '+cid]
    flat = re.sub('[ \\n]+',' ',output)
    workers,main = outcome.get('worker_pids'),outcome.get('main_pid')
    window = outcome.get('window')
    mark = (re.fullmatch(r'main process ([1-9][0-9]*); stopped at the window: main (?:no|[1-9][0-9]*), workers '
                        r'([1-9][0-9]*(?: [1-9][0-9]*)*)',window) if type(window) is str else None)
    if not mark or not _same(main,int(mark[1])) or not _same(workers,[int(pid) for pid in mark[2].split()]):
        problems.append('W14 contradictory/missing native operation window '+cid)
    if (type(main) is not int or main<=0 or type(workers) is not list or not workers or
            any(type(pid) is not int or pid<=0 or pid==main for pid in workers) or len(workers)!=len(set(workers))):
        problems.append('W14 missing nonmain worker operation window '+cid)
    elif not any('Worker process %d exited with code 1 '%pid in flat for pid in workers):
        problems.append('W14 stopped worker PID mismatch '+cid)
    if (outcome.get('result') not in (('ok','fail') if role=='baseline' else ('ok',)) or
            type(outcome.get('reason')) is not str or (role=='candidate' and outcome['reason']!='')):
        problems.append('W14 missing successful setup/restoration-before-go '+cid)
    if 'Anomaly' in output:
        problems.append('W14 Anomaly '+cid)
    if role=='candidate':
        tree = outcome.get('tree')
        if type(tree) is not str or not tree or predicate['flat_output_contains'].replace('<case-tree>',tree) not in flat:
            problems.append('W14 wrong single-snapshot diagnostic '+cid)
    return problems


def _crafted_sidecar(capture, root, name, required=True):
    path = root+name
    raw = capture.get('outputs',{}).get(path)
    if raw is None and not required:
        return None
    if type(raw) is not bytes or (required and not raw):
        raise RecordError('missing/empty/unreadable crafted sidecar '+path)
    return raw


def _crafted_index(capture, role, cache):
    identifier = ('crafted-index',id(capture),role)
    if identifier in cache:
        return cache[identifier]
    argv = _effective_argv(capture['record'])
    shell = lambda arg: arg=='misc/rocqchk_crafted.sh' or arg.endswith('/test-suite/misc/rocqchk_crafted.sh')
    runner = lambda arg: arg=='misc/rocqchk_crafted/runner.py' or arg.endswith('/test-suite/misc/rocqchk_crafted/runner.py')
    script_at = 2 if len(argv)>1 and argv[1]=='-B' else 1
    native = bool(argv and (shell(argv[0]) or
        (Path(argv[0]).name in ('bash','sh') and len(argv)>1 and shell(argv[1])) or
        (Path(argv[0]).name in ('python','python3') and len(argv)>script_at and runner(argv[script_at])) or
        (Path(argv[0]).name in ('make','gmake') and 'misc/rocqchk_crafted.log' in argv)))
    if not native:
        raise RecordError('unsupported crafted native producer')
    names = [name for name in capture.get('outputs',{}) if name.endswith('/summary.json')]
    if len(names)!=1:
        raise RecordError('missing/duplicate crafted native summary.json')
    root = names[0][:-len('summary.json')]
    doc = _json(_crafted_sidecar(capture,root,'summary.json'),'crafted summary')
    profile = 'baseline-b' if role=='baseline' else 'strict'
    if (type(doc) is not dict or set(doc)!={'profile','complete','counts','rows'} or
            doc.get('profile')!=profile or doc.get('complete') is not True or type(doc.get('rows')) is not list):
        raise RecordError('incomplete/wrong-profile crafted native summary')
    if _crafted_sidecar(capture,root,'profile.txt').decode('ascii').strip()!=profile:
        raise RecordError('contradictory crafted native profile')
    _crafted_sidecar(capture,root,'trees.log')
    _crafted_sidecar(capture,root,'runs.tsv')
    source_paths = {r['case_id']:r['requirements'] for r in
                    _tsv('catalog/bet2483-kit-v17-inventory.tsv',('case_id','requirements'))}
    # The shell runs W14 before the 425 table rows; source inventory order is intentionally different.
    names = ['W14-worker-seek-error-j2','W14-worker-read-error-j2'] + list(source_paths)[:425]
    if [r.get('id') for r in doc['rows'] if type(r) is dict]!=names:
        raise RecordError('crafted native per-member summary order/population')
    rows,counts = {},dict(setup_errors=0,behavior_failures=0,regression_failures=0,ok=0,skipped=0)
    for row in doc['rows']:
        cid = row['id']
        kind = 'regression' if source_paths[cid]=='H' else 'behavior'
        outcome = row.get('outcome')
        if (set(row)!={'id','paths','kind','outcome','setup','reasons','exit'} or row['paths']!=source_paths[cid] or
                row['kind']!=kind or outcome not in ('ok','fail','setup','skipped') or
                row['setup']!=(outcome in ('setup','skipped')) or type(row['setup']) is not bool or
                type(row['reasons']) is not list or any(type(reason) is not str for reason in row['reasons'])):
            raise RecordError('malformed/contradictory crafted native result '+cid)
        counts[kind+'_failures' if outcome=='fail' else
               {'ok':'ok','setup':'setup_errors','skipped':'skipped'}[outcome]] += 1
        rows[cid] = row
    if not _same(doc['counts'],counts):
        raise RecordError('contradictory crafted native counts')
    cache[identifier] = root,rows
    return root,rows


def _crafted_context(native, source, argv, cwd, capture, root):
    """Bind native template placeholders to argv paths; no diagnostic supplies an expected value."""
    if type(argv) is not list or argv[:3]!=['timeout','--foreground','60'] or not all(type(a) is str and a for a in argv):
        raise RecordError('crafted native timeout/argv')
    command = argv[3:]
    tokens = source['template'].split()
    cursor,paths = 0,{}
    while tokens and re.fullmatch(r'@(AS:fit\+1|CWD:[^@]*)@',tokens[0]):
        prefix = tokens.pop(0)
        if prefix.startswith('@CWD:'):
            paths['@TREE:'+prefix[5:-1]+'@'] = os.fsencode(cwd).decode('latin-1')
    for token in tokens:
        if cursor>=len(command):
            raise RecordError('crafted native partial argv '+source['id'])
        actual = command[cursor]
        if token in ('@RC@','@RQ@'):
            if Path(actual).name!=('rocqchk' if token=='@RC@' else 'rocq'):
                raise RecordError('crafted native wrong binary '+source['id'])
        elif token.startswith('@TREE:'):
            paths[token] = os.fsencode(actual).decode('latin-1')
        elif token.startswith('@TFILE:'):
            tree,filename = token[7:-1].split(':',1)
            if Path(actual).name!=filename:
                raise RecordError('crafted native wrong fixture file '+source['id'])
            paths['@TREE:'+tree+'@'] = os.fsencode(str(Path(actual).parent)).decode('latin-1')
        elif token.startswith('@REQ:'):
            if Path(actual).name!='req.txt':
                raise RecordError('crafted native wrong request path '+source['id'])
        elif token.startswith('@CMP:'):
            tree,_,_ = token[5:-1].split(':')
            if command[cursor:cursor+6:2]!=['-compare','-challenge','-compare-out']:
                raise RecordError('crafted native comparison argv '+source['id'])
            paths['@CHAL@'] = os.fsencode(command[cursor+3]).decode('latin-1')
            paths['@CASE@'] = os.fsencode(str(Path(command[cursor+5]).parent)).decode('latin-1')
            cursor += 5
        elif actual!=token:
            raise RecordError('crafted native command selection '+source['id'])
        cursor += 1
    if cursor!=len(command) or type(cwd) is not str or not Path(cwd).is_absolute():
        raise RecordError('crafted native extra argv/missing cwd '+source['id'])
    paths.setdefault('@CASE@',os.fsencode(cwd).decode('latin-1'))
    paths.setdefault('@CHAL@',paths['@CASE@']+'/challenge')
    paths['@REPRO@'] = str(Path(paths['@CASE@']).parent.parent/'repro/out')
    # Runtime scalars are independently frozen by the build profile, not copied from output.
    paths.update({'@OCAMLV@':'4.14.2','@MAXINT@':str((1<<62)-1),'@MININT@':str(-(1<<62))})
    def expand(text):
        def one(match):
            token = match.group(0)
            if token not in paths:
                raise RecordError('unbound crafted native expectation token '+token)
            return paths[token]
        return native.TOKEN.sub(one,text)
    verdict_name = root+source['id']+'.verdict'
    verdict = capture['directory']/verdict_name
    if verdict_name not in capture['outputs'] and verdict.exists():
        raise RecordError('unlisted crafted verdict '+source['id'])
    return SimpleNamespace(expand=expand,verdict=str(verdict))


def _crafted_run_index(capture, root, cid, argv, status):
    """Bind the runner's TSV observation to this retained argv/status, not its summary verdict."""
    lines = _crafted_sidecar(capture,root,'runs.tsv').decode('utf-8').splitlines()
    matches = [line.split('\t') for line in lines if line.split('\t',1)[0]==cid]
    seconds = status.get('seconds')
    if type(seconds) not in (int,float) or not math.isfinite(seconds) or seconds<0:
        raise RecordError('crafted native elapsed time '+cid)
    as_kib = status.get('address_space_kib')
    if as_kib is not None and (type(as_kib) is not int or as_kib<=0):
        raise RecordError('crafted native address-space limit '+cid)
    want = [cid,str(status['exit']),format(seconds,'.3f'),str(as_kib or '-'),' '.join(argv[3:])]
    if matches!=[want]:
        raise RecordError('crafted native run index/argv/status mismatch '+cid)


def _crafted_fit_findings(native, source, capture, root, status):
    control = source['expect'].get('control')
    if control is None:
        if status['address_space_kib'] is not None:
            raise RecordError('unexpected crafted address-space limit '+source['id'])
        return
    lines = _crafted_sidecar(capture,root,'fit.log').decode('utf-8').splitlines()
    fits = [line.split('\t') for line in lines if line.split('\t')[-1]==control]
    if len(fits)!=1 or len(fits[0])!=3 or not re.fullmatch(r'(?:[1-9]|[1-5][0-9]|6[0-4]) GiB',fits[0][1]):
        raise RecordError('missing/failed honest-control memory fit '+source['id'])
    gib = int(fits[0][1].split()[0])
    if status['address_space_kib']!=(gib+1)*1048576:
        raise RecordError('crafted honest-control fit+1 limit '+source['id'])
    names = [name for name in capture['outputs'] if re.fullmatch(
        re.escape(root)+r'fit-control-[0-9]+-g'+str(gib)+r'\.status\.json',name)]
    for name in names:
        measured = _json(capture['outputs'][name],'honest-control status')
        if (type(measured.get('exit')) is not int or measured['exit']!=0 or
                measured.get('address_space_kib')!=gib*1048576 or measured.get('stack_kib')!=8192 or
                measured.get('timeout_seconds')!=60):
            continue
        stem = name[len(root):-len('.status.json')]
        argv = _json(_crafted_sidecar(capture,root,stem+'.argv.json'),'honest-control argv')
        cwd = _crafted_sidecar(capture,root,stem+'.cwd').decode('utf-8').strip()
        try:
            _crafted_context(native,dict(id=stem,template=control),argv,cwd,capture,root)
        except RecordError:
            continue
        return
    raise RecordError('missing successful bound honest-control execution '+source['id'])


def _crafted_w14(cid, capture, root, row, role):
    output = _crafted_sidecar(capture,root,cid+'.out').decode('utf-8','replace')
    argv = _crafted_sidecar(capture,root,cid+'.argv').decode('utf-8').rstrip('\0').split('\0')
    _crafted_sidecar(capture,root,cid+'.cwd')
    status = _crafted_sidecar(capture,root,cid+'.exit').decode('ascii').strip()
    window = _crafted_sidecar(capture,root,cid+'.window').decode('ascii').strip()
    result = _crafted_sidecar(capture,root,cid+'.result').decode('ascii').strip()
    # Successful native reasons are a retained empty line, not an absent file.
    reason = _crafted_sidecar(capture,root,cid+'.reason').decode('utf-8','replace').strip()
    match = re.fullmatch(r'main process ([1-9][0-9]*); stopped at the window: main (?:no|[1-9][0-9]*), workers '
                         r'([1-9][0-9]*(?: [1-9][0-9]*)*)',window)
    if not match or not re.fullmatch(r'-?[0-9]+',status) or row['exit']!=int(status):
        return 'setup',['W14 missing/malformed operation window/status '+cid]
    native_argv = _effective_argv(dict(argv=argv))
    if '-Q' not in native_argv:
        return 'setup',['W14 missing native case-tree argv '+cid]
    tree_at = native_argv.index('-Q')+1
    tree = native_argv[tree_at] if tree_at<len(native_argv) else ''
    expected = ['-o','-bytecode-compiler','yes','-j','2','-Q',tree,'T','-norec','T.X']
    if (not native_argv or Path(native_argv[0]).name!='rocqchk' or native_argv[1:]!=expected or
            not any(arg.startswith('ROCQCHK_OPAQUE_AT=before:T.X:') for arg in argv)):
        return 'setup',['W14 missing/wrong native operation selection '+cid]
    if row['setup'] or result=='setup':
        return 'setup',row['reasons'] or [reason or 'W14 setup/restoration failed '+cid]
    outcome = dict(status=int(status),output=output,tree=tree,main_pid=int(match[1]),
                   worker_pids=[int(pid) for pid in match[2].split()],window=window,result=result,reason=reason)
    problems = adapted_candidate_findings(cid,outcome,role)
    return ('fail' if problems else 'pass'),problems


def crafted_execution(key, records, role, cache=None):
    """A crafted row's actual native records. Summary ok lines alone cannot supply a case predicate."""
    cache = {} if cache is None else cache
    cid = key.split('/',1)[1]
    if cid.startswith(('H1-','H2-')):
        setup_errors = []
        validator = validate_crafted_h1_targets if cid.startswith('H1-') else crafted_h2_findings
        try:
            problems = validator(key,records,role,setup_errors=setup_errors)
        except READ_ERRORS as exc:
            return 'setup',[exc.reason if isinstance(exc,RecordError) else 'unreadable crafted native group '+cid+': '+str(exc)]
        return ('setup' if setup_errors else 'fail' if problems else 'pass'),problems
    if cid in CRAFTED_UNIT_ROWS:
        if role=='baseline':
            return 'setup',['candidate-only crafted OUnit compiled at B '+cid]
        path = 'unit-tests/lib/objFile_test.ml.log'
        matching = [(c,name) for c in records for name in (path,Path(path).name) if name in c.get('outputs',{})]
        if len(matching)!=1:
            return 'setup',['missing/duplicate crafted OUnit own log '+cid]
        capture,name = matching[0]
        argv = _effective_argv(capture['record'])
        if (capture.get('purpose')!='candidate' or not argv or Path(argv[0]).name not in ('make','gmake') or
                path not in argv or type(capture['outputs'][name]) is not bytes):
            return 'setup',['unbound/malformed crafted OUnit native execution '+cid]
        problems = crafted_unit_findings(cid,capture['outputs'][name].decode('utf-8','replace'),capture['record']['exit'])
        return ('fail' if problems else 'pass'),problems
    try:
        if len(records)!=1 or records[0].get('purpose')!=role:
            raise RecordError('missing/duplicate/wrong-stage crafted native execution '+cid)
        capture = records[0]
        if type(capture['record']['exit']) is not int or capture['record']['exit'] not in (0,1,2):
            raise RecordError('crafted command setup exit '+cid)
        root,rows = _crafted_index(capture,role,cache)
        row = rows[cid]
        if cid.startswith('W14-'):
            return _crafted_w14(cid,capture,root,row,role)
        if row['setup']:
            return 'setup',row['reasons'] or ['crafted native prerequisites failed '+cid]
        with _crafted_oracle() as native:
            if 'crafted-sources' not in cache:
                table = native.read_cases(str(Path(__file__).resolve().parent.parent/'rocqchk_crafted/cases.tsv'))
                frozen = {r['key'].split('/',1)[1]:r for r in crafted_oracle_rows('candidate')}
                if [r['id'] for r in table]!=list(frozen)[:425]:
                    raise RecordError('crafted native case-table identity/order')
                for item in table:
                    if not _same(item['expect'],frozen[item['id']]['expect']):
                        raise RecordError('crafted native C predicate weakened '+item['id'])
                cache['crafted-sources'] = {r['id']:r for r in table}
            source = cache['crafted-sources'][cid]
            data = _crafted_sidecar(capture,root,cid+'.out',required=False)
            if data is None:
                raise RecordError('missing crafted output '+cid)
            argv = _json(_crafted_sidecar(capture,root,cid+'.argv.json'),'crafted argv')
            status = _json(_crafted_sidecar(capture,root,cid+'.status.json'),'crafted status')
            status_fields = {'pid','exit','seconds','address_space_kib','stack_kib','timeout_seconds'}
            if (type(status) is not dict or set(status)!=status_fields or type(status.get('pid')) is not int or
                    status['pid']<=0 or type(status.get('exit')) is not int or status['exit']!=row['exit'] or
                    type(status.get('stack_kib')) is not int or status['stack_kib']!=8192 or
                    type(status.get('timeout_seconds')) is not int or status['timeout_seconds']!=60):
                raise RecordError('malformed/contradictory crafted command status '+cid)
            code = status['exit']
            exit_text = _crafted_sidecar(capture,root,cid+'.exit').decode('ascii').strip()
            wanted_exit = ('timeout' if code==124 else str(code)) if code>=0 else signal.Signals(-code).name
            if exit_text!=wanted_exit:
                raise RecordError('contradictory crafted exit sidecar '+cid)
            cwd = _crafted_sidecar(capture,root,cid+'.cwd').decode('utf-8').strip()
            context = _crafted_context(native,source,argv,cwd,capture,root)
            _crafted_run_index(capture,root,cid,argv,status)
            _crafted_fit_findings(native,source,capture,root,status)
            return crafted_case_verdict(key,role,source['expect'],data,code,context,oracle=native)
    except (RecordError,OSError,ValueError,TypeError,KeyError,AttributeError,IndexError) as exc:
        return 'setup',[exc.reason if isinstance(exc,RecordError) else 'unreadable crafted native row '+cid+': '+str(exc)]


def _raw_row(key, records, cache=None, role=None, setup_errors=None):
    """One regression row from its actual captures.

    One collection caches both native cyclic judgments and each comparison text's held-key Counter/verdict.
    Shared evidence supplies several assertions without rerunning a process or reparsing its native result.
    setup_errors is the row's one setup channel: it receives each reason that makes this row setup
    (exit 2), never a defect.
    """
    cache = {} if cache is None else cache
    setup_errors,setup = _setup_channel(setup_errors)
    role = role or (records[0].get('purpose') if records else None) or 'candidate'
    if key.startswith('crafted/'):
        status,problems = crafted_execution(key,records,role,cache)
        if status=='setup':
            for reason in problems:
                setup(reason)
        return status=='pass','; '.join(problems)
    if key.startswith('MISC/'):
        problems = misc_log_findings(key,records,role)
        return not problems,'; '.join(problems)
    if key.startswith('original2469/'):
        if key.startswith('original2469/H2-corpus-'):
            problems = validate_h2_scanner_census(key,records,role,setup_errors=setup_errors)
        else:
            judgment = {}
            problems = validate_std_rss(key,records,role,judgment,setup_errors=setup_errors)
            cache[('measurement',key)] = judgment
        return not problems,'; '.join(problems)
    text = '\n'.join(_text(r['stdout']+r['stderr'],key) for r in records)
    suite,case = key.split('/',1)
    if suite=='CY':
        findings = cyclic_placement_findings(key,records,cache)
        return not findings, '; '.join(findings) if findings else 'cyclic assertion '+case
    if suite=='DIFF':
        matches = [r for r in parse_cyclic_log(text) if r[0]==case]
        return len(matches)==1 and matches[0][1]=='ok', 'cyclic assertion '+case
    if suite=='UNIT':
        make_exit = _invocation(key,records,'make')['exit']
        if case.startswith('UT'):
            matches = [r for r in parse_unit_log(text) if r[0]==case]
            findings = native_unit_findings('marshalScan_test',text,make_exit)
            passed = len(matches)==1 and matches[0][1]=='succeeded'
        else:
            unit,name = case.split('/',1)
            successes = [l for l in text.splitlines() if l=='TEST SUCCEEDED: '+name]
            findings = consumer_log_findings(unit,text,make_exit)
            passed = len(successes)==1
        reason = 'unit assertion '+case
        return passed and not findings, (reason+': '+'; '.join(findings)) if findings else reason
    if suite=='CMP':
        if text not in cache:
            cache[text] = (collections.Counter(compare_run_keys(text)),compare_verdict(text)[0])
        held,accepted = cache[text]
        return held[case]==1 and accepted, 'compare held assertion '+case
    if suite=='GRADE':
        if len(records)!=1:
            raise RecordError('grade requires one outer forge-check capture '+case)
        run_setup = []
        composition = grade_composition_findings(case,records[0],role,setup_errors=run_setup)
        for reason in run_setup:
            setup(reason)
        if run_setup:
            return False,'; '.join(composition)
        parsed = parse_forge_rows(text)
        findings = composition + (['missing forge row '+case] if case not in parsed else forge_row_findings(case,parsed[case]))
        return not findings, '; '.join(findings) if findings else 'forge four assertions '+case
    if suite=='PY':
        return parse_judges_methods(text).count(case)==1 and bool(re.search(r'^OK$',text,re.M)), 'Python method '+case
    if suite=='LAZY':
        matches = re.findall(r'^LAZY '+re.escape(case)+r' (ok|FAIL)(?:\s|$)',text,re.M)
        return matches==['ok'], 'lazy target row '+case
    if suite=='EXT':
        cache_key = ('ext-run',tuple(id(r) for r in records))
        if cache_key not in cache:
            run_setup = []
            cache[cache_key] = (external_run_findings(records,setup_errors=run_setup),run_setup)
        findings,run_setup = cache[cache_key]
        for reason in run_setup:
            setup(reason)
        # A clean whole run has already passed vo_relevance_rows and all four ordered FILE judgments.
        ok = not findings and case in VO_FILES
        return ok, ('; '.join(findings) if findings else 'vo_relevance FILE '+case)
    if suite=='VOTOUR':
        return ('Corrupted file' not in text and 'Fatal Error' not in text and
                bool(re.search(r'object|block|field',text,re.I)) and all(r['record']['exit']==0 for r in records)), 'guided display'
    if suite=='SUPPORT':
        script,case_id = case.split('/',1)
        projected = cache.get(('native-support',role))
        if projected is None and _native_support_layout(records):
            projected = native_support_projection(records,role,scripts=(script,))
        if projected is not None:
            return _native_support_verdict(projected,script,case_id)
        row = next(r for r in _source_json('audited-reaching-map/misc-support-roster.json')['rows']
                   if r['script']==script and r['id']==case_id)
        expected = row['expected']
        if script=='rocqchk_name_parts':
            return len(re.findall(r'^RESULT '+re.escape(case_id)+r' ok$',text,re.M))==1, 'native support RESULT '+case
        if script=='rocqchk_private_include' and case_id.startswith('honest/'):
            findings = honest_include_findings(key,case_id.removeprefix('honest/'),records,text,expected)
            return not findings, '; '.join(findings) if findings else 'honest control '+case
        if script=='rocqchk_name_library':
            findings = name_library_probe_findings(key,case_id,records,text,expected)
            return not findings, '; '.join(findings) if findings else 'name library probe '+case
        process = _invocation(key,records,'checker')
        want = expected.get('outcome')
        if want is not None:
            accepted = process['exit']==0 if want=='accept' else process['exit'] not in (0,124,126,127) and process['exit']>0
            pattern = expected.get('diagnostic_regex')
            return accepted and (pattern is None or re.search(pattern,text) is not None), 'checker support '+case
        if script=='rocqchk_admitted_summary':
            assertions = expected.get('assertions',{})
            return process['exit']==expected['exit'] and all(
                str(value) in text for values in assertions.values() for value in (values if isinstance(values,list) else [values])
            ), 'context summary '+case
        raise RecordError('unknown native support assertion '+case)
    if suite in ('FIXTURE','GUARD','BUG'):
        findings=target_run_findings(key,records)
        return not findings, '; '.join(findings) if findings else 'compile/check '+case
    # original2469/* measurements are read by their dedicated native owners.
    raise RecordError('unknown R1 suite '+suite)


def behavior_execution(key, capture):
    """One behavior row from its one actual capture: (setup stage or None, passed, reason).

    A process or parsed outcome exit of 126 or 127 (not executable, command not
    found) is a setup stage in the regression branch's shape, never a behavior
    observation. Timeouts (124) and signals stay behavior observations.
    """
    if _capture_value(capture,'case-id')!=key:
        raise RecordError('binding actual behavior case '+key)
    name = key.removeprefix('BEHAVIOR/')
    if name in manifest('behavior-cyclic'):
        population = 'S1-S15'
    else:
        coordinate = next((r for r in _tsv('derived/f-lazyopaque-targets.tsv') if _lazy_key(r)==name),None)
        if coordinate is None:
            raise RecordError('unsupported behavior key '+key)
        group,selection = coordinate['group'],coordinate['selection']
        population = group
        if group=='o':
            population = ('o-object' if selection in ('corrupt-checked','corrupt-dep','corrupt-admitted','truncated','digest-checked')
                          else 'o-schema' if selection in ('illtyped','wrongtype-checked') else 'o-honest')
    outcome = _capture_value(capture,'outcome')
    missing = [code for code in (capture['record']['exit'],outcome['exit']) if code in (126,127)]
    if missing:
        reason = 'missing tool exit %d' % missing[0]
        return dict(name='execution '+key,status='setup',reason=reason),False,'not run: '+reason
    status,reason = behavior_verdict(population,outcome)
    return None,status=='pass',reason


def collect_execution_profile(header, captures, role):
    """Collect one actual role, without borrowing another role's identities or rows."""
    required = r1_required(role)
    mapping = header['executions'][role]
    errors = _inventory(role+' raw rows',list(mapping),[r['key'] for r in required])
    if errors:
        raise RecordError(errors[0])

    def required_capture(identifier):
        try:
            capture = captures[identifier]
            for field in ('output','bindings','stdout','stderr'):
                capture[field]
            record = capture['record']
            for field in ('argv','exit','files'):
                record[field]
            record['files'][capture['output']]['sha256']
        except KeyError as exc:
            raise RecordError('missing capture '+str(identifier)+' field '+str(exc.args[0])) from exc
        except (TypeError,AttributeError) as exc:
            raise RecordError('malformed capture '+str(identifier)) from exc
        return capture

    stages = []
    for name,identifier in header['stages'][role].items():
        capture = required_capture(identifier)
        stages.append(dict(name=name,status='ok' if capture['record']['exit']==0 else 'setup',
                           reason=_text(capture['stderr'],name).strip()))
    for name,entry in header.get('identities',{}).get(role,{}).get('build_profiles',{}).items():
        identifier = entry['build_identity_record']
        if identifier not in header['stages'][role].values():
            build = required_capture(identifier)
            stages.append(dict(name='build '+name,status='ok' if build['record']['exit']==0 else 'setup',
                               reason=_text(build['stderr'],name).strip()))
    rows,behavior_captures,cache = [],set(),{}
    support_ids = header.get('support_captures',{}).get(role,[])
    if _native_support_layout([captures[i] for i in support_ids if i in captures]):
        cache[('native-support',role)] = native_support_projection([required_capture(i) for i in support_ids],role)
    for row in required:
        ids = mapping[row['key']]
        records = [required_capture(identifier) for identifier in ids]
        if row['key'].startswith('crafted/'):
            status,problems = crafted_execution(row['key'],records,role,cache)
            passed,reason = status=='pass','; '.join(problems)
            if status=='setup':
                stages.append(dict(name='execution '+row['key'],status='setup',reason=reason))
        elif row['kind']=='behavior':
            if len(ids)!=1 or ids[0] in behavior_captures:
                raise RecordError('duplicate/multiple behavior execution '+row['key'])
            behavior_captures.add(ids[0])
            stage,passed,reason = behavior_execution(row['key'],records[0])
            if stage is not None:
                stages.append(stage)
        else:
            if any(c['record']['exit']<0 or c['record']['exit'] in (124,126,127) for c in records):
                stages.append(dict(name='execution '+row['key'],status='setup',reason='signal/timeout/missing tool'))
            row_setup = []
            passed,reason = _raw_row(row['key'],records,cache,role,setup_errors=row_setup)
            if row_setup:
                stages.append(dict(name='execution '+row['key'],status='setup',reason='; '.join(row_setup)))
        outputs = [dict(capture=identifier,output=captures[identifier]['output'],
                        sha256=captures[identifier]['record']['files'][captures[identifier]['output']]['sha256'])
                   for identifier in ids]
        rows.append(dict(row,status='ok' if passed else 'fail',reason='' if passed else reason,
                         raw_outputs=outputs,run_bindings={identifier:copy.deepcopy(captures[identifier]['bindings'])
                                                          for identifier in ids}))
        if ('measurement',row['key']) in cache:
            rows[-1]['measurement'] = cache[('measurement',row['key'])]
    first = captures[next(iter(mapping.values()))[0]]
    return dict(role=role,bindings=copy.deepcopy(first['bindings']),stages=stages,rows=rows)


def authenticate_executions(header, captures, facts):
    """Collect phase-correct roles and authenticate every required mutant assertion."""
    roles = ('baseline','candidate') if header['scope']=='pair' else (header['scope'],)
    facts['profiles']={role:collect_execution_profile(header,captures,role) for role in roles}
    for role,profile in facts['profiles'].items():
        errors = identity_findings(role,profile['bindings'],header['identities'][role])
        if errors:
            raise RecordError('collected '+role+' binding '+errors[0])
    selected = 'candidate' if 'candidate' in roles else 'baseline'
    facts['bindings']=copy.deepcopy(facts['profiles'][selected]['bindings'])
    if 'candidate' in roles and header['scope']=='pair':
        facts['original_assertions'] = original_assertion_projection(facts['profiles']['candidate'])
    if header['scope']!='pair':
        return
    facts['mutants']=[]
    runs = header['mutant_runs']
    problems = validate_mutant_inventory({
        name:dict(kind=MUTANT_BINDINGS.get(name,{}).get('kind'),red=list(run.get('results',{})))
        for name,run in runs.items()})
    if problems:
        raise RecordError(problems[0])
    for name,binding in MUTANT_BINDINGS.items():
        run = runs[name]
        stages = run.get('stages',{})
        if set(stages)!={'setup','apply','build'}:
            raise RecordError('mutant setup/apply/build '+name)
        for stage,identifier in stages.items():
            if identifier not in captures or captures[identifier]['record']['exit']!=0:
                raise RecordError('mutant setup '+name+'/'+stage)
        identity = header['identities']['mutants'][name]
        expected_patch = identity['patch_sha256']
        apply = captures[stages['apply']]
        if expected_patch not in apply['record']['inputs'].values():
            raise RecordError('mutant patch binding '+name)
        result_map = run.get('results',{})
        problems = _inventory(name+' required raw red',list(result_map),binding['red'])
        if problems:
            raise RecordError(problems[0])
        results = []
        for key,identifier in result_map.items():
            if identifier not in captures:
                raise RecordError('missing mutant red execution '+name+'/'+key)
            result = captures[identifier]
            if binding['kind']=='runtime' and result['record']['exit'] not in (0,1):
                raise RecordError('mutant setup/partial assertion process '+name+'/'+key)
            text = _mutant_assertion_text(key,result)
            red = mutant_assertion_red(key,result,binding['kind'])
            compile_only = binding['kind']=='compile'
            results.append(dict(id=key,status=('compile-failed' if compile_only else 'assertion-failed') if red else 'not-red',
                failure_kind='type-compatibility' if compile_only else 'behavior-assertion',
                assertion='consumer-compile' if compile_only else 'guided-display' if key=='VOTOUR/cyclic-summary' else 'behavior',
                reason=text))
        facts['mutants'].append(dict(bindings=dict(name=name,head=identity['C'],patch_sha256=expected_patch),
            stages=[dict(name=stage,status='ok') for stage in stages],results=results))


def _bundle_expected(header):
    expected = copy.deepcopy(header['expected'])
    identities = bundle_identities(header)
    selected = identities.get('release',identities.get('candidate',identities.get('baseline')))
    for key,value in selected.items():
        if key in expected and not _same(expected[key],value):
            raise RecordError('contradictory independent expectation '+key)
        expected[key]=copy.deepcopy(value)
    expected['roles']={role:copy.deepcopy(identities[role]) for role in ('baseline','candidate') if role in identities}
    if 'full_suite_run' in header:
        receipt = header['full_suite_run']['receipt']
        if 'whole_suite_receipt' in expected and not _same(expected['whole_suite_receipt'],receipt):
            raise RecordError('full-suite-selected-receipt-mismatch')
        expected['whole_suite_receipt'] = copy.deepcopy(receipt)
        profile = selected.get('build_profiles',{}).get('complete-suite-developer')
        if profile is None:
            raise RecordError('full-suite missing complete-suite-developer build profile')
        expected['full_suite_profile'] = copy.deepcopy(profile)
    if 'H' in selected:
        # Plan v52: C is exactly release_parents(H): B's 37 ordered parents, the one combined H, then the required
        # BET-2571 member. F, G and B are never members; no optional member exists.
        if selected['C_parents']!=release_parents(selected['H']):
            raise RecordError('binding fixed ordered release composition')
    if header['check']=='k3' and not _identity_type_ok('I',expected.get('I')):
        raise RecordError('missing independently expected promoted image I')
    if header['check']=='k3':
        # Plan v52 lines 725-727: current k3 binds its proposed-k11 pin to K11_V66_SHA256. A contrary header pin is
        # refused before any k3 evidence is read, so a v60 expectation cannot agree with a v60 reader run.
        if expected.get('reader_sha256',K11_V66_SHA256)!=K11_V66_SHA256:
            raise RecordError('binding current k11 reader_sha256: the expected pin is not the v66 reader')
        expected['reader_sha256']=K11_V66_SHA256
    if 'mutants' in identities:
        expected['mutants']={name:dict(name=name,head=values['C'],patch_sha256=values['patch_sha256'])
                             for name,values in identities['mutants'].items()}
    if header['check']=='k1':
        names = ('behavior','cyclic-strict','unit-marshalScan','diff','python-judges','honest-fixtures','lazy-full',
                 'compare','forge','support-records','support-scripts','support-fixed-log','support-checker',
                 'kernel-bug-pairs','consumer-misc-logs','vo_relevance-files')
        expected['rosters']={n:manifest(n) for n in names}
        for script in manifest('support-scripts'):
            expected['rosters']['support:'+script]=manifest('support:'+script)
        for unit in CONSUMER_UNITS:
            expected['rosters']['consumer:'+unit]=manifest('consumer:'+unit)
    elif header['check'] in ('k2','k3','k4'):
        if 'F' not in expected:
            raise RecordError('missing expected F')
        if expected['F']!=F:
            raise RecordError('binding original F')
    if header['check']=='k2':
        if 'audit' in header['expected']:
            raise RecordError('audit expectation is derived from the pinned source, not a caller allowance')
        expected['B_parents']=_frozen('baseline-carriage/parents.txt').splitlines()
        expected['audit']=audit_expectation(expected)
        proposed = _source_json('consumer/proposed-cases-roster.json.gz')
        existing = _source_json('consumer/existing-controls-roster.json')
        groups = _source_json('consumer/execution-plan.json')['groups']
        runtime = expected.get('consumer_runtime',{})
        # The reviewed consumer execution binding pins both sources; the roster's source_commit is census only.
        for key in ('consumer_base','consumer_head'):
            if key not in expected:
                raise RecordError('missing independently expected '+key)
            if not _identity_type_ok(key,expected[key]):
                raise RecordError('malformed independently expected '+key)
        if expected['consumer_base']==expected['consumer_head']:
            raise RecordError('binding consumer_base equals consumer_head')
        expected['consumer']={}
        for stage in ('baseline','repair'):
            if stage not in runtime:
                raise RecordError('missing independently expected consumer runtime '+stage)
            bindings = runtime[stage]
            consumer_sha = expected['consumer_base' if stage=='baseline' else 'consumer_head']
            if bindings.get('consumer_sha')!=consumer_sha:
                raise RecordError('binding consumer source '+stage)
            binary_names = {'C':('lean-reader','rocq-twin'),'real-beta':('bet-grade',),
                            'rocq-check':('rocq-check',),'isolated':()}
            if set(bindings.get('binary_sha256_by_group',{}))!=set(groups):
                raise RecordError('consumer binary group population '+stage)
            for group,names in binary_names.items():
                if set(bindings['binary_sha256_by_group'][group])!=set(names):
                    raise RecordError('consumer required binary map '+stage+'/'+group)
            cases = {}
            for row in proposed['cases']:
                group = next(g for g,nodes in groups.items() if row['node'] in nodes)
                key = row['node']+'['+row['case']+']'
                cases[key] = dict(case_id=key,group=group,producer_sha=F,consumer_sha=consumer_sha,
                    harness_sha256=bindings['harness_sha256'],binary_sha256=bindings['binary_sha256_by_group'][group],
                    observations=row['observations']['before' if stage=='baseline' else 'after'])
            expected['consumer'][stage]=dict(stage=stage,cases=cases,proposed_roster=proposed,
                existing_roster=existing,groups=groups,binary_sha256_by_group=bindings['binary_sha256_by_group'])
        if runtime['baseline']['harness_sha256']!=runtime['repair']['harness_sha256']:
            raise RecordError('binding consumer sealed harness differs')
    return expected


def _native_root(raw, captures, key):
    if raw.get(key) not in captures:
        raise RecordError('missing native capture '+key)
    return captures[raw[key]]


def authenticate_port_carriage(raw, captures, facts, expected):
    """H's OWN raw --carries report at C; a normalized new-port positive must equal it exactly."""
    identifier = raw.get('port_report')
    if type(identifier) is not str or identifier not in captures:
        raise RecordError('new-port-raw-missing no authenticated raw H --carries report at C')
    cls,problems,text,exit = native_carriage_capture(captures[identifier],expected['H'],expected['C'],
                                                     expected['release_branch'])
    if cls!='positive':
        binding = any(problem.startswith('native-carriage-binding') for problem in problems)
        raise RecordError(('new-port-raw-binding' if binding else 'port-not-carried')+' raw H report '+cls+
                          ''.join(' '+problem for problem in problems))
    if facts.get('carriage',{}).get('new_ports')!=[{'member':expected['H'],'text':text,'exit':exit}]:
        raise RecordError('new-port-raw-binding normalized H report differs from its authenticated raw report')


def authenticate_native_carriage(raw, captures, facts, expected):
    """Bind each normalized carriage report to its raw capture through native_carriage_verdict: the 37 original
    parents at B and at C, H's own report at C, and the separate optional diagnostic F/G probes."""
    carriage = facts['carriage']
    name = _source_json('baseline-carriage/baseline-carriage-roster.json')['target']['name']
    for role,target,target_name in (('baseline',B,name),('candidate',expected['C'],expected['release_branch'])):
        verify = _capture_value(_native_root(raw,captures,role+'_verify'),'json')
        if verify.get('commit')!=target:
            raise RecordError('binding native '+role+' verify target')
        report_map = raw.get(role+'_reports',{})
        problems = _inventory(role+' raw carriage',list(report_map),expected['B_parents'])
        if problems:
            raise RecordError(problems[0])
        for parent,identifier in report_map.items():
            if identifier not in captures:
                raise RecordError('missing native parent '+parent)
            cls,problems,text,exit = native_carriage_capture(captures[identifier],parent,target,target_name)
            if cls=='operational':
                raise RecordError('parent-report-unreadable '+parent+' '+'; '.join(problems))
            if role=='baseline':
                if carriage[role]['reports'][parent]!={'text':text,'exit':exit}:
                    raise RecordError('contradictory baseline parent '+parent)
                continue
            normalized = next((r for r in carriage[role]['reports'] if r['member']==parent),None)
            member = next((m for m in verify['audit']['members'] if m['commit']==parent),None)
            if normalized is None or member is None:
                raise RecordError('parent-report-missing-candidate '+parent)
            if (normalized['witnesses']!={k:member[k] for k in ('lost','held_by_words')} or
                    normalized['text']!=text or normalized['exit']!=exit):
                raise RecordError('contradictory candidate parent '+parent)
    authenticate_port_carriage(raw,captures,facts,expected)
    probes,rows = raw.get('original_probes',{}),carriage.get('original_probes',[])
    if type(probes) is not dict or set(probes)-{F,G}:
        raise RecordError('diagnostic probe binding '+repr(probes))
    observed = {}
    for member,identifier in probes.items():
        if identifier not in captures:
            raise RecordError('missing native diagnostic probe '+member)
        cls,problems,text,exit = native_carriage_capture(captures[identifier],member,expected['C'],
                                                         expected['release_branch'])
        if cls=='operational':
            raise RecordError('diagnostic probe unreadable '+member+' '+'; '.join(problems))
        observed[member] = {'member':member,'text':text,'exit':exit}
    normalized = {row.get('member'):row for row in rows if type(row) is dict} if type(rows) is list else None
    if normalized is None or len(normalized)!=len(rows) or normalized!=observed:
        raise RecordError('contradictory diagnostic probes')


def authenticate_required_vm(raw, captures, facts, expected, records):
    """Bind carriage.required_vm to its two distinct k2 release-read roots (root record types v4).

    raw.vm_member_report is the C-only native --carries report of VM_MEMBER at C. The generic
    native_carriage_capture reads it (authenticate_port_carriage stays H-only); its native classification is
    kept for validate_required_vm_member. raw.vm_member_ancestry is an execution-kind capture (records is the
    header's descriptor map) of the actual git merge-base run; the normalized ancestry must equal its argv,
    integer exit and stdout, where empty stdout is normal. A missing key, an unknown capture, a capture that
    another raw key also selects, or an H port_report that queries the member is refused before any judgment.
    """
    carriage = facts.get('carriage')
    row = carriage.get('required_vm') if type(carriage) is dict else None
    if type(row) is not dict:
        raise RecordError('vm-carriage-status missing normalized carriage.required_vm')
    selected = {}
    for key,code in (('vm_member_report','vm-carriage-status'),('vm_member_ancestry','vm-ancestry')):
        identifier = raw.get(key)
        if type(identifier) is not str or identifier not in captures:
            raise RecordError(code+' missing native capture '+key)
        selected[key] = identifier
    port = raw.get('port_report')
    if (port==selected['vm_member_report'] or
            (type(port) is str and port in captures and VM_MEMBER in captures[port]['record']['argv'])):
        raise RecordError('vm-as-new-port raw port_report selects the BET-2571 member report')
    others = set()
    def collect(value):
        if type(value) is str:
            others.add(value)
        elif type(value) in (dict,list):
            for item in (value.values() if type(value) is dict else value):
                collect(item)
    for key,value in raw.items():
        if key not in selected:
            collect(value)
    if selected['vm_member_report']==selected['vm_member_ancestry'] or set(selected.values())&others:
        raise RecordError('vm-carriage-status a VM root selects a capture that another raw key also selects')
    cls,problems,text,exit = native_carriage_capture(captures[selected['vm_member_report']],VM_MEMBER,
                                                     expected['C'],expected['release_branch'])
    if cls=='operational':
        raise RecordError('vm-carriage-status raw BET-2571 member report '+'; '.join(problems))
    if not _same({key:row.get(key) for key in ('member','text','exit')},{'member':VM_MEMBER,'text':text,'exit':exit}):
        raise RecordError('vm-carriage-status normalized carriage.required_vm differs from its authenticated raw report')
    identifier = selected['vm_member_ancestry']
    descriptor = records.get(identifier) if type(records) is dict else None
    if type(descriptor) is not dict or descriptor.get('kind')!='execution':
        raise RecordError('vm-ancestry raw.vm_member_ancestry is not an execution-kind capture')
    capture = captures[identifier]
    if capture.get('output')!='stdout.txt' or capture.get('outputs',{}).get('stdout.txt')!=capture['stdout']:
        raise RecordError('vm-ancestry native stdout must be the invocation stdout.txt')
    record = capture['record']
    native = {'argv':record['argv'],'exit':record['exit'],'stdout':_text(capture['stdout'],'VM member ancestry stdout')}
    if not _same(row.get('ancestry'),native):
        raise RecordError('vm-ancestry normalized ancestry differs from its authenticated native capture')


VM_PYTHON = r'python3(?:\.[0-9]+)?'


def _vm_output_text(capture, key, name='stdout.txt'):
    """One VM root's retained output text. An absent, tampered or undecodable output is a read failure."""
    outputs = capture.get('outputs',{})
    if name not in outputs:
        raise RecordError('vm-root-empty raw.'+key+' has no retained '+name)
    try:
        raw = outputs[name]
    except RecordError as exc:
        raise RecordError('vm-root-wrong-hash raw.'+key+' '+exc.reason) from exc
    try:
        return _text(raw,'raw.'+key+' '+name)
    except RecordError as exc:
        raise RecordError('vm-root-unreadable raw.'+key+' '+exc.reason) from exc


def _vm_retained(capture, key, path):
    """The bytes of one retained pre-command input at its recorded path; None when the run read no such input."""
    if path not in capture['record']['inputs']:
        return None
    try:
        return capture['inputs'][path]
    except (RecordError,KeyError) as exc:
        raise RecordError('vm-root-wrong-hash raw.%s retained input %s is not its recorded bytes' % (key,path)) from exc


def _vm_retained_json(capture, key, path):
    raw = _vm_retained(capture,key,path)
    if raw is None:
        return None
    try:
        return _json(raw,'raw.'+key+' '+Path(path).name)
    except RecordError as exc:
        raise RecordError('vm-root-unreadable raw.'+key+' '+exc.reason) from exc


def _vm_digests(capture, directory, names):
    """{name: the recorded pre-command SHA-256 of directory/name, or None}: what the sealed tool actually read."""
    inputs = capture['record']['inputs']
    return {name:inputs.get(directory.rstrip('/')+'/'+name) for name in names}


def _vm_closure(capture, root):
    """{C path: recorded pre-command SHA-256} of every file a sealed tool read under its C root's kernel/byterun/ and
    of the root's generator: the source closure that run actually read, extra files included."""
    prefix = root.rstrip('/')+'/'
    closure = {}
    for original,digest in capture['record']['inputs'].items():
        relative = original[len(prefix):] if original.startswith(prefix) else None
        if relative is not None and (relative.startswith('kernel/byterun/') or relative==VM_GENERATOR):
            closure[relative] = digest
    return closure


def _vm_inventory_facts(inventory):
    """The derived view of the retained C inventory c-inventory.json: its sites, site_count, per_block, per_class,
    files {path: sha256}, generator {path, sha256, opcode_count, last_opcode}, generated_headers {name: sha256} and
    root_writes {count, rows [{line, block, slot, class}]}. A malformed part reads as None, never as a default."""
    if type(inventory) is not dict:
        return dict(sites=None,site_count=None)
    def mapping(value):
        return value if type(value) is dict else {}
    def digests(value):
        if type(value) is not dict or any(type(spec) is not dict for spec in value.values()):
            return None
        return {name:spec.get('sha256') for name,spec in value.items()}
    generator = inventory.get('generator')
    writes = mapping(inventory.get('root_writes'))
    rows = writes.get('rows')
    return dict(sites=inventory.get('sites'),site_count=inventory.get('site_count'),
                per_block=inventory.get('per_block'),per_class=inventory.get('per_class'),
                files=digests(inventory.get('files')),
                generator=({field:generator.get(field) for field in ('path','sha256','opcode_count','last_opcode')}
                           if type(generator) is dict else None),
                generated_headers=digests(inventory.get('generated_headers')),
                root_writes=dict(count=writes.get('count'),
                                 rows=[{field:row.get(field) for field in ('line','block','slot','class')}
                                       if type(row) is dict else None for row in rows]
                                 if type(rows) is list else None))


def _vm_invocation(capture, key, script, interpreter, flags):
    """One sealed tool command: [interpreter, optional -B, <dir>/script, flag value ...] with known flags only.

    Returns (the invoked script's recorded path, {flag: value}). Another command, an unknown or repeated flag, or a
    script that is not a retained pre-command input is a tool failure: the capture is not that tool's run.
    """
    record = capture['record']
    argv = record['argv']
    at = 2 if len(argv)>2 and argv[1]=='-B' else 1
    if not re.fullmatch(interpreter,Path(argv[0]).name) or len(argv)<=at or Path(argv[at]).name!=script:
        raise RecordError('vm-root-tool-failure raw.%s is not an invocation of the sealed %s' % (key,script))
    rest = argv[at+1:]
    names = rest[0::2]
    if len(rest)%2 or any(name not in flags for name in names) or len(set(names))!=len(names):
        raise RecordError('vm-root-tool-failure raw.%s runs %s with unsupported arguments %r' % (key,script,rest))
    path = _recorded_path(record['cwd'],argv[at])
    if path not in record['inputs']:
        raise RecordError('vm-root-tool-failure raw.%s invoked %s is not a retained pre-command input' % (key,path))
    return path,dict(zip(names,rest[1::2]))


def _vm_tool_run(capture, key, script, flags=('--root',)):
    """raw.vm_source or raw.vm_source_controls: one text-only sealed tool run on `--root <C checkout>`; raw.vm_source
    also takes `--om1-gate <om1-gate/ record>` (plan v58), which flags names.

    Returns (the tool directory, the C root, the stdout report, the recorded --om1-gate directory or None). Exit 0
    and 1 are the tool's own verdicts; any other exit is a tool failure, and an empty report is an empty root."""
    path,values = _vm_invocation(capture,key,script,VM_PYTHON,flags)
    if '--root' not in values:
        raise RecordError('vm-root-tool-failure raw.%s runs %s without --root <C checkout>' % (key,script))
    # A source audit is text only: it names no rocq, rocqchk or coqc (the sealed python tool is its only program)
    # and reads no future build-identity.json.
    if (_executed_programs(capture['record']['argv'])&TEST_EXECUTABLES or
            any(Path(original).name=='build-identity.json' for original in capture['record']['inputs'])):
        raise RecordError('vm-root-undeclared-purpose raw.%s source audit runs a test executable or reads '
                          'build-identity.json' % key)
    if capture['record']['exit'] not in (0,1):
        raise RecordError('vm-root-tool-failure raw.%s native exit %r' % (key,capture['record']['exit']))
    text = _vm_output_text(capture,key)
    if not text.strip():
        raise RecordError('vm-root-empty raw.%s has an empty %s report' % (key,script))
    gate = _recorded_path(capture['record']['cwd'],values['--om1-gate']) if '--om1-gate' in values else None
    return os.path.dirname(path),_recorded_path(capture['record']['cwd'],values['--root']),text,gate


def _vm_gate_references(header, captures):
    """The capture IDs whose retained om1-gate/ outputs equal, by name and hash, the om1-gate/ record files that k1's
    raw.vm_source read (plan v58). The gate-only capture is consumed through raw.vm_source's own pre-command inputs,
    never through a raw key, so collect_bundle counts it as used; _authenticate_vm_gate requires exactly one."""
    raw = header.get('raw') if header.get('check')=='k1' else None
    identifier = raw.get('vm_source') if type(raw) is dict else None
    source = captures.get(identifier) if type(identifier) is str else None
    if source is None:
        return set()
    reads = {Path(original).name:digest for original,digest in source['record']['inputs'].items()
             if Path(original).parent.name=='om1-gate'}
    if not reads:
        return set()
    return {name for name,capture in captures.items()
            if all((capture['record']['files'].get('om1-gate/'+file) or {}).get('sha256')==digest
                   for file,digest in reads.items())}


def _authenticate_vm_gate(header, captures, selected, tools, directory, others, expected):
    """Plan v58 "How raw.vm_source reaches it": the one gate-only capture of this k1 collection, reached only through
    raw.vm_source's own pre-command inputs, as vm-audit-review.pin is carried: the om1-gate/ record files under its
    --om1-gate directory (vm_gate_files('gate'), its gate run record included) and the sealed om1-gate.json beside the
    auditor (VM_OM1_GATE's sha256). It is an ordinary candidate capture of the sealed C Job body in gate mode, never a
    support capture or a raw.vm_* root, with this C's commit and tree, raw.vm_source's profile and PRIMARY_IMAGE,
    retained outputs equal by name and hash to what raw.vm_source read, an image-digest.txt (plan v61, Q-J) whose one
    line is the capture's own image identity, a certified table, and a record that vm_gate_problems accepts in the
    gate mode for argv shape and bundle hashes, build identity (C's kernel/byterun/ closure, the build pins, and a
    checkout whose HEAD is C and whose tree is C_tree, Q-TS), gate run record and image digest. Each fault is a
    read/setup failure naming its control (vm-om1-gate-missing, -duplicate, -image, -input-hash, -support, -binding,
    -bundle, -uncertified). Returns the derived gate facts (validate_vm_integration judges its exit, counts,
    chronology and selection)."""
    source = captures[selected['vm_source']]
    inputs = source['record']['inputs']
    if directory is None or Path(directory).name!='om1-gate':
        raise RecordError('vm-om1-gate-missing raw.vm_source runs the auditor without --om1-gate <om1-gate/ record>')
    reads = {original[len(directory)+1:]:digest for original,digest in inputs.items()
             if original.startswith(directory+'/')}
    if not reads:
        raise RecordError('vm-om1-gate-missing raw.vm_source reads no file of its --om1-gate record '+directory)
    if inputs.get(tools+'/'+VM_OM1_GATE_PIN)!=VM_OM1_GATE['sha256']:
        raise RecordError('vm-om1-gate-bundle raw.vm_source read %s %s, not the sealed gate pin %s' %
                          (VM_OM1_GATE_PIN,inputs.get(tools+'/'+VM_OM1_GATE_PIN),VM_OM1_GATE['sha256']))
    def output(identifier, name):
        spec = captures[identifier]['record']['files'].get('om1-gate/'+name)
        return spec.get('sha256') if type(spec) is dict else None
    support = _capture_references(header.get('support_captures',{}),captures)
    for identifier in sorted(support):
        if output(identifier,'argv.txt') is not None:
            raise RecordError('vm-om1-gate-support support capture '+identifier+' carries an om1-gate/ gate record')
    for key,identifier in selected.items():
        if all(output(identifier,name)==digest for name,digest in reads.items()):
            raise RecordError('vm-om1-gate-support raw.%s %s is the gate capture that raw.vm_source reads' %
                              (key,identifier))
    suite = header.get('full_suite_run')
    selecting = set(selected.values())|({suite.get('record')} if type(suite) is dict else set())
    population = sorted(identifier for identifier in captures
                        if identifier not in selecting and output(identifier,'argv.txt') is not None)
    if not population:
        raise RecordError('vm-om1-gate-missing the collection holds no gate-only capture of an om1-gate/ record')
    if len(population)>1:
        raise RecordError('vm-om1-gate-duplicate %d gate-only captures %s, not exactly one' %
                          (len(population),', '.join(population)))
    identifier = population[0]
    # Plan v61 (Q-J): the gate record carries image-digest.txt; a record without it is refused as vm-om1-gate-image.
    if output(identifier,'image-digest.txt') is None:
        raise RecordError('vm-om1-gate-image the gate capture %s retains no om1-gate/image-digest.txt' % identifier)
    files = vm_gate_files('gate')
    if set(reads)!=set(files):
        raise RecordError('vm-om1-gate-input-hash raw.vm_source reads om1-gate/ files %s, not the gate record files '
                          '%s' % (sorted(reads),list(files)))
    for name in files:
        if output(identifier,name)!=reads[name]:
            raise RecordError("vm-om1-gate-input-hash raw.vm_source input om1-gate/%s is not the gate capture %s's "
                              "retained output" % (name,identifier))
    capture = captures[identifier]
    record = capture['record']
    if capture.get('purpose')!='candidate' or identifier in others:
        raise RecordError('vm-om1-gate-binding the gate capture %s has purpose %s or is also an execution, stage, '
                          'mutant or full-suite record, not an ordinary candidate capture' %
                          (identifier,capture.get('purpose')))
    argv = record['argv']
    if (len(argv)!=2 or Path(argv[0]).name!='bash' or Path(argv[1]).name!='r1job_c.sh' or
            record['inputs'].get(_recorded_path(record['cwd'],argv[1]))!=VM_TOOL_SHA256['r1job_c.sh']):
        raise RecordError('vm-om1-gate-binding the gate capture %s runs %r, not the sealed C Job body r1job_c.sh' %
                          (identifier,argv))
    bindings = capture.get('bindings') if type(capture.get('bindings')) is dict else {}
    measured = source.get('bindings') if type(source.get('bindings')) is dict else {}
    for field in ('C','C_tree','build_profile','image'):
        if bindings.get(field) is None or bindings.get(field)!=measured.get(field):
            raise RecordError("vm-om1-gate-binding the gate capture %s binds %s %r, not raw.vm_source's %r" %
                              (identifier,field,bindings.get(field),measured.get(field)))
    if bindings['C']!=expected.get('C') or bindings['image']!=PRIMARY_IMAGE:
        raise RecordError('vm-om1-gate-binding the gate capture %s builds %s on %s, not candidate C %s on '
                          'PRIMARY_IMAGE' % (identifier,bindings['C'],bindings['image'],expected.get('C')))
    texts = {}
    for name in files:
        try:
            texts[name] = _text(capture['outputs']['om1-gate/'+name],'gate capture om1-gate/'+name)
        except RecordError as exc:
            raise RecordError('vm-om1-gate-input-hash the gate capture %s %s' % (identifier,exc.reason)) from exc
    if texts['image-digest.txt'].splitlines()!=[bindings['image']]:
        raise RecordError('vm-om1-gate-image the gate capture %s records image digest %r, not its image identity %s' %
                          (identifier,texts['image-digest.txt'],bindings['image']))
    topology = vm_gate_directory_problems(capture['directory']/'om1-gate','gate')
    archive = vm_source_archive(capture)
    problems,head,_ = vm_gate_problems(texts,'gate',None,bindings['C_tree'],topology,archive)
    # Rule 15 refuses every record while om1-gate.json names no certified table.
    if problems['uncertified']:
        raise RecordError("vm-om1-gate-uncertified om1-gate.json names OM-1 table %s, which has not passed its "
                          "independent check and BET-790's acceptance with every condition met" %
                          VM_OM1_GATE['table_version'])
    if problems['bundle']:
        raise RecordError('vm-om1-gate-bundle the gate capture %s %s' % (identifier,problems['bundle'][0]))
    if head!=expected.get('C'):
        raise RecordError('vm-om1-gate-binding the gate capture %s build identity names head %s, not candidate C %s' %
                          (identifier,head,expected.get('C')))
    if problems['build'] or problems['runs']:
        raise RecordError('vm-om1-gate-binding the gate capture %s %s' % (identifier,(problems['build']+problems['runs'])[0]))
    if problems['image']:
        raise RecordError('vm-om1-gate-image the gate capture %s %s' % (identifier,problems['image'][0]))
    try:
        stdout = _text(capture['outputs']['stdout.txt'],'gate capture stdout')
    except RecordError as exc:
        raise RecordError('vm-om1-gate-input-hash the gate capture %s %s' % (identifier,exc.reason)) from exc
    return dict(capture=identifier,profile=bindings['build_profile'],exit=record['exit'],finished=record['finished'],
                record=texts,mode=[line[len('job mode: '):] for line in stdout.splitlines()
                                   if line.startswith('job mode: ')],
                topology=topology,source_archive=archive,tests=[name for name in VM_TEST_OUTPUTS if name in record['files']])


def _authenticate_vm_k1(header, captures, raw, expected):
    """k1's five VM roots: join raw.vm_source, raw.vm_source_controls, raw.vm_runtime, raw.vm_runtime_config and
    raw.vm_judge with the gate-only capture raw.vm_source reaches (_authenticate_vm_gate), and return the derived k1
    facts.vm_integration (see validate_vm_integration)."""
    unknown = sorted(set(raw)-set(VM_K1_ROOTS),key=str)
    if unknown:
        raise RecordError('vm-root-missing unknown k1 raw key '+str(unknown[0]))
    selected = {}
    for key in VM_K1_ROOTS:
        identifier = raw.get(key)
        if type(identifier) is not str or identifier not in captures:
            raise RecordError('vm-root-missing raw.'+key+' selects no authenticated capture')
        selected[key] = identifier
    support = _capture_references(header.get('support_captures',{}),captures)
    for key,identifier in selected.items():
        if identifier in support:
            raise RecordError('vm-support-capture raw.'+key+' '+identifier+' is also listed in support_captures')
    if len(set(selected.values()))!=len(selected):
        raise RecordError('vm-root-undeclared-purpose two raw VM roots select one capture')
    others = _capture_references({field:header.get(field,{}) for field in
                                  ('executions','stages','mutant_runs','full_suite_run')},captures)
    for key,identifier in selected.items():
        capture = captures[identifier]
        if capture.get('purpose')!=VM_K1_ROOTS[key]:
            raise RecordError('vm-root-undeclared-purpose raw.%s purpose %s, not %s' %
                              (key,capture.get('purpose'),VM_K1_ROOTS[key]))
        if key=='vm_runtime_config':
            continue
        if identifier in others:
            raise RecordError('vm-root-undeclared-purpose raw.%s %s is also an execution, stage, mutant or '
                              'full-suite record' % (key,identifier))
        if header['records'][identifier].get('kind')!='execution' or capture.get('output')!='stdout.txt':
            raise RecordError('vm-root-undeclared-purpose raw.%s must select an execution-kind capture of its '
                              'stdout.txt' % key)
    def profile(key):
        bindings = captures[selected[key]].get('bindings')
        return bindings.get('build_profile') if type(bindings) is dict else None
    source_profile,runtime_profile = profile('vm_source'),profile('vm_runtime')
    for key,value,allowed in (('vm_source',source_profile,('focused-developer',)),
                              ('vm_source_controls',profile('vm_source_controls'),(source_profile,)),
                              ('vm_runtime',runtime_profile,('focused-developer','complete-suite-developer')),
                              ('vm_judge',profile('vm_judge'),(runtime_profile,))):
        if value not in allowed:
            raise RecordError('vm-profile raw.%s build profile %s, not %s' % (key,value,' or '.join(map(str,allowed))))
    profiles = header.get('identities',{}).get('candidate',{}).get('build_profiles',{})
    entry = profiles.get(runtime_profile) if type(profiles) is dict else None
    if type(entry) is not dict or entry.get('build_identity_record')!=selected['vm_runtime_config']:
        raise RecordError("vm-profile raw.vm_runtime_config is not the build_identity_record of raw.vm_runtime's %s "
                          "profile" % runtime_profile)
    facts,gates = {},{}
    for key,script,names,flags in (('vm_source','audit_gc_roots_c.py',VM_SOURCE_TOOLS,('--root','--om1-gate')),
                                   ('vm_source_controls','run_controls.py',VM_CONTROLS_TOOLS,('--root',))):
        capture = captures[selected[key]]
        tools,root,text,gates[key] = _vm_tool_run(capture,key,script,flags)
        record = capture['record']
        facts[key] = dict(capture=selected[key],profile=source_profile,exit=record['exit'],
                          output_sha256=record['files']['stdout.txt']['sha256'],finished=record['finished'],
                          stdout=text,tools=_vm_digests(capture,tools,names),sources=_vm_closure(capture,root))
        if key=='vm_source':
            source_tools = tools
            facts[key]['started'] = record['started']
            facts[key]['stderr'] = _vm_output_text(capture,key,'stderr.txt')
            inventory = _vm_retained_json(capture,key,tools+'/c-inventory.json')
            facts[key]['inventory'] = None if inventory is None else _vm_inventory_facts(inventory)
        else:
            registry = _vm_retained_json(capture,key,tools+'/controls.json')
            rows = registry.get('controls') if type(registry) is dict else None
            facts[key]['registry'] = ([row.get('id') for row in rows] if type(rows) is list and
                                      all(type(row) is dict for row in rows) else None)
            facts[key]['gate_inputs'] = sorted(original for original in record['inputs']
                                               if 'om1-gate' in Path(original).parent.parts)
    gate = _authenticate_vm_gate(header,captures,selected,source_tools,gates['vm_source'],others,expected)
    runtime = captures[selected['vm_runtime']]
    record = runtime['record']
    path,_ = _vm_invocation(runtime,'vm_runtime','r1job_c.sh','bash',())
    if record['inputs'][path]!=VM_TOOL_SHA256['r1job_c.sh']:
        raise RecordError('vm-runtime-binding raw.vm_runtime runs '+path+', not the sealed C Job body r1job_c.sh')
    if record['exit']!=0:
        raise RecordError('vm-root-tool-failure raw.vm_runtime native exit %r' % record['exit'])
    missing = [name for name in VM_RUNTIME_LOGS if name not in record['files']]
    if missing:
        raise RecordError('vm-runtime-binding raw.vm_runtime log tree lacks '+missing[0])
    pins = {original:_vm_retained(runtime,'vm_runtime',original) for original in record['inputs']
            if Path(original).name==VM_REVIEW_PIN}
    runtime_facts = dict(capture=selected['vm_runtime'],profile=runtime_profile,started=record['started'],
                         inputs=dict(record['inputs']),pins=pins,
                         outputs={name:record['files'][name]['sha256'] for name in VM_RUNTIME_LOGS},
                         gate_topology=vm_gate_directory_problems(runtime['directory']/'om1-gate','runtime'),
                         source_archive=vm_source_archive(runtime),
                         gate={name[len('om1-gate/'):]:_vm_output_text(runtime,'vm_runtime',name)
                               for name in record['files'] if name.startswith('om1-gate/')})
    config = captures[selected['vm_runtime_config']]
    if any(name not in config['record']['files'] for name in ('runtime-command/argv.json','runtime-command/stdout.txt')):
        raise RecordError('vm-profile raw.vm_runtime_config has no native runtime-command record')
    if _json(_vm_output_text(config,'vm_runtime_config','runtime-command/argv.json'),'runtime-command argv')!=[
            'ocamlfind','ocamlopt','-config']:
        raise RecordError('vm-profile raw.vm_runtime_config runtime-command is not ocamlfind ocamlopt -config')
    config_text = _vm_output_text(config,'vm_runtime_config','runtime-command/stdout.txt')
    if not config_text.strip():
        raise RecordError('vm-root-empty raw.vm_runtime_config has an empty runtime-command stdout')
    judge = captures[selected['vm_judge']]
    record = judge['record']
    path,values = _vm_invocation(judge,'vm_judge','r1judge_c.py',VM_PYTHON,('--repo','--head','--results','--tools','--kit'))
    if not {'--head','--results','--kit'}<=set(values):
        raise RecordError('vm-root-tool-failure raw.vm_judge runs r1judge_c.py without --head, --results and --kit')
    tools = os.path.dirname(path)
    if '--tools' in values and _recorded_path(record['cwd'],values['--tools'])!=tools:
        raise RecordError('vm-runtime-binding raw.vm_judge --tools is not the sealed judge directory')
    # The judge reads its case manifest and inventory, runs the sealed auditor (INV-rocq-interp-sites) and, in
    # KIT-parser-fixtures, the kit's contract rows at C, the control battery and the tools' unit tests.
    for name,digest in _vm_digests(judge,tools,VM_JUDGE_TOOLS).items():
        if digest!=VM_TOOL_SHA256[name]:
            raise RecordError('vm-runtime-binding raw.vm_judge read '+name+' '+str(digest)+', not the sealed one')
    gate_pin = _vm_digests(judge,tools,(VM_OM1_GATE_PIN,))[VM_OM1_GATE_PIN]
    if gate_pin!=VM_OM1_GATE['sha256']:
        raise RecordError('vm-runtime-binding raw.vm_judge read %s %s, not the sealed gate pin' % (VM_OM1_GATE_PIN,gate_pin))
    if values['--head']!=expected.get('C'):
        raise RecordError('vm-runtime-binding raw.vm_judge judges '+values['--head']+', not candidate C')
    results = _recorded_path(record['cwd'],values['--results'])
    for name,digest in runtime_facts['outputs'].items():
        if record['inputs'].get(results+'/'+name)!=digest:
            raise RecordError('vm-runtime-binding raw.vm_judge input '+name+' is not the output of raw.vm_runtime')
    # The judge re-checks raw.vm_runtime's own OM-1 gate record (RESULTS/om1-gate) in the runtime mode; its absence is
    # the runtime's own setup failure (vm-runtime-gate-missing), judged by validate_vm_integration.
    for name in vm_gate_files('runtime'):
        spec = runtime['record']['files'].get('om1-gate/'+name)
        if spec is not None and record['inputs'].get(results+'/om1-gate/'+name)!=spec['sha256']:
            raise RecordError('vm-runtime-binding raw.vm_judge input om1-gate/'+name+' is not the output of raw.vm_runtime')
    if record['exit'] not in (0,1):
        raise RecordError('vm-root-tool-failure raw.vm_judge native exit %r' % record['exit'])
    source,controls = facts['vm_source'],facts['vm_source_controls']
    return dict(source=source,controls=controls,runtime=runtime_facts,
                config=dict(capture=selected['vm_runtime_config'],profile=runtime_profile,stdout=config_text),
                judge=dict(capture=selected['vm_judge'],profile=runtime_profile,exit=record['exit'],
                           stdout=_vm_output_text(judge,'vm_judge')),
                dependency=dict(source_sha256=source['output_sha256'],controls_sha256=controls['output_sha256'],
                                source_finished=source['finished'],controls_finished=controls['finished'],
                                pin=None,review_created_at=None),gate=gate)


def _vm_standing_header(result, bundle):
    """The k1 VM proof as the standing k1 bundle header records it: each raw.vm_* capture ID with its selected
    output's SHA-256 (files map), and each VM-selecting capture's (raw.vm_runtime, full_suite_run.record)
    vm-audit-review.pin inputs as their input_paths entry and files hash. Nothing is re-carried here."""
    def mapping(value):
        return value if type(value) is dict else {}
    bundle = mapping(bundle)
    roots,records,files,paths = (mapping(bundle.get(field)) for field in ('raw','records','files','input_paths'))
    captures = {}
    for key in VM_K1_ROOTS:
        identifier = roots.get(key)
        descriptor = mapping(records.get(identifier)) if type(identifier) is str else {}
        name = (descriptor['path'].rstrip('/')+'/'+descriptor['output']
                if type(descriptor.get('path')) is str and type(descriptor.get('output')) is str else None)
        spec = mapping(files.get(name)) if name is not None else {}
        captures[key] = dict(id=identifier,output_sha256=spec.get('sha256')) if type(identifier) is str else None
    pins = {}
    for identifier in (roots.get('vm_runtime'),mapping(bundle.get('full_suite_run')).get('record')):
        if type(identifier) is not str or identifier in pins:
            continue
        entries = []
        for original,relative in mapping(paths.get(identifier)).items():
            if type(original) is str and Path(original).name==VM_REVIEW_PIN:
                spec = mapping(files.get(relative)) if type(relative) is str else {}
                entries.append(dict(original=original,bytes=spec.get('bytes'),sha256=spec.get('sha256')))
        pins[identifier] = entries
    return dict(result_id=result.get('id'),check_sha256=result.get('check_sha256'),captures=captures,pins=pins)


def _authenticate_vm_k2(header, captures, raw, expected):
    """k2's two further VM roots: raw.vm_audit_review (a native `dispatch read` of the pre-runtime audit review)
    and raw.vm_applicability (the independent applicability record's Dispatch comment), joined with raw.standing_k1's
    authenticated bundle header. Returns the derived k2 facts.vm_integration (see validate_vm_integration)."""
    selected = {}
    for key in VM_K2_ROOTS:
        identifier = raw.get(key)
        if type(identifier) is not str or identifier not in captures:
            raise RecordError('vm-root-missing raw.'+key+' selects no authenticated capture')
        selected[key] = identifier
    others = _capture_references({key:value for key,value in raw.items() if key not in VM_K2_ROOTS},captures)
    if len(set(selected.values()))!=len(selected) or set(selected.values())&others:
        raise RecordError('vm-root-undeclared-purpose a k2 VM root selects a capture that another raw key also selects')
    comments = {}
    for key,identifier in selected.items():
        capture = captures[identifier]
        if capture.get('purpose')!='release-read':
            raise RecordError('vm-root-undeclared-purpose raw.%s purpose %s, not release-read' % (key,capture.get('purpose')))
        if capture['record']['exit']!=0:
            raise RecordError('vm-root-tool-failure raw.%s native exit %r' % (key,capture['record']['exit']))
        argv = capture['record']['argv']
        if key=='vm_audit_review' and (Path(argv[0]).name!='dispatch' or len(argv)<2 or argv[1]!='read'):
            raise RecordError('vm-root-undeclared-purpose raw.vm_audit_review is not a native dispatch read capture')
        if not capture['stdout'].strip():
            raise RecordError('vm-root-empty raw.'+key+' has an empty native read')
        try:
            native = _capture_value(capture,'json')
        except RecordError as exc:
            raise RecordError('vm-root-unreadable raw.'+key+' '+exc.reason) from exc
        comment = native.get('comment',native) if type(native) is dict else None
        if type(comment) is not dict:
            raise RecordError('vm-root-unreadable raw.'+key+' has no native Dispatch comment')
        comments[key] = comment
    review = comments['vm_audit_review']
    body = review.get('body')
    review_facts = dict(capture=selected['vm_audit_review'],
                        comment={field:copy.deepcopy(review[field]) for field in
                                 ('id','author','created_at','edited_at','deleted_at','deleted_by') if field in review},
                        body_sha256=sha256(body.encode()) if type(body) is str else None)
    try:
        record = _capture_value(captures[selected['vm_applicability']],'dispatch-block:'+VM_APPLICABILITY_BLOCK)
    except RecordError as exc:
        raise RecordError('vm-root-unreadable raw.vm_applicability '+exc.reason) from exc
    applicability = dict(capture=selected['vm_applicability'],
                         author=copy.deepcopy(comments['vm_applicability'].get('author')),
                         deleted_at=copy.deepcopy(comments['vm_applicability'].get('deleted_at')),record=record)
    result,bundle = _standing_k1(header,captures)
    standing = _vm_standing_header(result,bundle)
    identifier,digest = review_facts['comment'].get('id'),review_facts['body_sha256']
    pin = identifier+' '+digest+'\n' if type(identifier) is str and digest is not None else None
    if pin is not None and not VM_REVIEW_PIN_GRAMMAR.fullmatch(pin.encode()):
        pin = None
    created = review_facts['comment'].get('created_at')
    source = standing['captures'].get('vm_source') or {}
    controls = standing['captures'].get('vm_source_controls') or {}
    return dict(review=review_facts,applicability=applicability,standing_k1=standing,
                dependency=dict(source_sha256=source.get('output_sha256'),controls_sha256=controls.get('output_sha256'),
                                source_finished=None,controls_finished=None,pin=pin,
                                review_created_at=created if type(created) is str else None))


def authenticate_vm_integration(header, captures, facts, expected):
    """The native join/parser of the C-only BET-2571 VM proof (root record types v4; plan v53).

    k1's raw is exactly vm_source, vm_source_controls, vm_runtime, vm_runtime_config and vm_judge; k2's raw adds
    vm_audit_review and vm_applicability beside its other keys. Each selects one distinct ordinary capture under
    its declared purpose and profile, never one that support_captures lists. Each sealed tool's actual argv, exit,
    pre-command inputs and output hashes, the runtime's log tree that the judge reads, the runtime profile's
    runtime-command record and the review pin are joined here. A missing, empty, unreadable or wrong-hash VM root, a
    tool failure, an undeclared purpose or profile, or a runtime/judge binding fault is a read/setup failure
    (RecordError), never an intended defect. It then sets facts.vm_integration, which validate_vm_integration judges;
    a supplied vm_integration is refused, and the JSON tool allowlist is unchanged.
    """
    if 'vm_integration' in facts:
        raise RecordError('vm-root-undeclared-purpose facts.vm_integration is derived from the raw VM roots, not a recipe')
    raw = header.get('raw')
    if type(raw) is not dict:
        raise RecordError('vm-root-missing no raw VM roots in '+str(header.get('check')))
    if header.get('check')=='k1':
        facts['vm_integration'] = _authenticate_vm_k1(header,captures,raw,expected)
    elif header.get('check')=='k2':
        facts['vm_integration'] = _authenticate_vm_k2(header,captures,raw,expected)
    else:
        raise RecordError('vm-root-undeclared-purpose the VM roots belong to k1 and k2 only')


def authenticate_native_roots(header, captures, blobs, facts, expected):
    """Bind the compound semantic items back to their deciding native reads.

    raw is check-specific: k1 vm_source, vm_source_controls, vm_runtime, vm_runtime_config
    and vm_judge (its first root association: the C-only BET-2571 VM proof, bound by
    authenticate_vm_integration; the measured ocamlopt -config rule of validate_vm_integration
    is a setup gate here); k2 audit, baseline_verify, candidate_verify,
    baseline_reports/candidate_reports maps, port_report (H's own report at C),
    vm_member_report and vm_member_ancestry (the required BET-2571 member's C-only
    --carries report and its execution-kind git merge-base --is-ancestor run, bound
    by authenticate_required_vm), vm_audit_review and vm_applicability (the pre-runtime
    audit review read and the independent VM applicability record, bound with standing_k1
    by authenticate_vm_integration), optional original_probes {F|G: capture},
    parent_readers map; k3 commit, tag, tag_refs, branch, proposed_k11; k4 reader,
    pr_lists, children and protected_snapshot. Values are capture IDs except the
    two k4 file paths.
    """
    check_name = header['check']
    if check_name=='k1':
        authenticate_vm_integration(header,captures,facts,expected)
        setup_errors = []
        validate_vm_integration(facts,expected,setup_errors)
        if setup_errors:
            raise RecordError('setup '+setup_errors[0])
        return
    raw = header.get('raw')
    if not isinstance(raw,dict):
        raise RecordError('missing native raw roots '+check_name)
    def capture(key):
        name = raw.get(key)
        if name not in captures:
            raise RecordError('missing native capture '+key)
        return captures[name]
    if check_name=='k2':
        audit = capture('audit')
        native = _capture_value(audit,'json')
        if (facts['audit']['report']!=native or facts['audit']['native_exit']!=audit['record']['exit'] or
            facts['audit']['argv']!=audit['record']['argv']):
            raise RecordError('contradictory native audit')
        authenticate_required_vm(raw,captures,facts,expected,header['records'])
        authenticate_vm_integration(header,captures,facts,expected)
        authenticate_native_carriage(raw,captures,facts,expected)
        readers = raw.get('parent_readers',{})
        if set(readers)!={'k%d'%n for n in range(1,6)}:
            raise RecordError('missing native parent-reader roster')
        port_pr = _capture_value(capture('port_pr'),'json')
        if port_pr.get('headRefOid')!=expected['H'] or port_pr.get('number')!=expected['port_pr']['number']:
            raise RecordError('binding actual port PR/head')
        for name,identifier in readers.items():
            observed = _capture_value(captures[identifier],'reader')
            # --pr records get their head from the independent captured PR read.
            if observed['head'] is None and '--pr' in observed['argv']:
                observed['head']=port_pr['headRefOid']
            status,problems = parent_reader_verdict(name,observed,expected['H'])
            if status!='pass':
                raise RecordError('parent-reader '+name+' '+'; '.join(problems))
        authenticate_consumer(header,captures,facts,expected)
    elif check_name=='k3':
        creation=capture('api_create')
        request=publisher_request(creation)
        if request!=facts.get('publication',{}).get('after',{}).get('api',{}).get('request'):
            raise RecordError('contradictory actual publisher API request')
        if creation['record']['exit']!=0 or _capture_value(creation,'json').get('sha')!=expected['A']:
            raise RecordError('unconfirmed native publisher API result')
        problems = published_identity_findings(_capture_value(capture('commit'),'json'),
            _capture_value(capture('tag'),'json'),_capture_value(capture('tag_refs'),'json'),
            _capture_value(capture('branch'),'json'),
            dict(A=expected['A'],tree=expected['C_tree'],parents=expected['C_parents'],
                 branch=expected['release_branch'],tag=expected['release_tag']))
        proposed = _capture_value(capture('proposed_k11'),'reader')
        problems += proposed_k11_findings(proposed,expected)
        if problems:
            raise RecordError('native publication/preflight '+'; '.join(problems))
    else:
        reader = capture('reader')
        reader_digests = [digest for path,digest in reader['record']['inputs'].items()
                          if Path(path).name=='bet790_reads_delivery_candidate.py']
        if reader_digests!=[K7_SHA256]:
            raise RecordError('reader-digest actual k7 executable')
        stdout = _text(reader['stdout'],'k7 stdout')
        accepted,reason = delivery_reader_verdict(stdout,reader['record']['exit'])
        if not accepted:
            raise RecordError('native k7 '+reason)
        children_path = raw.get('children')
        if children_path not in blobs:
            raise RecordError('missing native children file')
        problems = delivery_children_findings(blobs[children_path])
        children = blobs[children_path].decode().splitlines()
        lists = {child:_capture_value(captures[name],'json') for child,name in raw.get('pr_lists',{}).items()}
        problems += delivery_body_read_findings(stdout,children,lists)
        protected_path = raw.get('protected_snapshot')
        if protected_path not in blobs or sha256(blobs[protected_path])!=REGISTER_SHA256:
            problems.append('protected snapshot authentication')
        if problems:
            raise RecordError('native delivery '+'; '.join(problems))


def _identity_index(rows, field, label):
    """{identity: row} built in one pass; a repeated identity is refused, never matched first."""
    index = {}
    for row in rows:
        if row[field] in index:
            raise RecordError('duplicate '+label+' '+str(row[field]))
        index[row[field]] = row
    return index


def authenticate_consumer_group(group, collected, native, collection_lines, normalized_rows, cases):
    """Join one group's parsed native/normalized rows using its duplicate-preserving collection Counter.

    Called after raw authentication; native is the JUnit parser's rows, normalized_rows
    is the stage's duplicate-checked case_id index. No observation expectation is made
    here: cases selects the properties that must equal the independently checked rows.
    """
    junit_rows = {}
    for row in native:
        if row['collected_id'] in junit_rows:
            raise RecordError('duplicate JUnit identity '+group)
        junit_rows[row['collected_id']] = row
    matched = {}
    for key,binding in collected.items():
        if binding['group']!=group:
            continue
        if '?' in key and binding['nodeid']==key:
            raise RecordError('unresolved non-printable parameter descriptor '+key)
        if collection_lines[binding['nodeid']]!=1:
            raise RecordError('missing collected pytest ID '+key)
        row = junit_rows.get(binding['junit_id'])
        if row is None:
            raise RecordError('missing JUnit execution '+key)
        normalized = normalized_rows.get(key)
        if normalized is None:
            raise RecordError('missing normalized consumer row '+key)
        if row['status']!=normalized['status']:
            raise RecordError('contradictory JUnit status '+key)
        if key in cases and not _same(row['scanner_observed'],normalized.get('scanner_observed')):
            raise RecordError('contradictory scanner_observed '+key)
        matched[key]=True
    if len(native)!=len(matched):
        raise RecordError('unexpected JUnit executions '+group)
    return matched


def authenticate_consumer(header, captures, facts, expected):
    """Bind every collected consumer descriptor to its native JUnit row and normalized row.

    header.consumer_runs is {stage: {group: {execution, collection, junit}}}: the
    pytest execution and collection capture IDs and the retained JUnit sidecar name.
    expected.consumer_collected is {stage: {case key: {group, nodeid, junit_id}}}.
    Each stage's normalized rows and each group's collection lines and JUnit rows
    are indexed once; a repeated identity is refused, never matched first.
    """
    runs = header.get('consumer_runs')
    collected = expected.get('consumer_collected')
    if not isinstance(runs,dict) or not isinstance(collected,dict):
        raise RecordError('missing consumer JUnit/collection bindings')
    for stage in ('baseline','repair'):
        all_rows = {}
        wanted = expected['consumer'][stage]
        source_keys = consumer_keys(wanted['proposed_roster'],wanted['existing_roster'])
        keys = source_keys['proposed']+source_keys['existing']
        problems = _inventory('consumer collected descriptors',list(collected[stage]),keys)
        if problems:
            raise RecordError(problems[0])
        normalized_rows = _identity_index(facts['consumer'][stage]['rows'],'case_id','normalized consumer row')
        sources = {r['node']+'['+r['case']+']':r for r in wanted['proposed_roster']['cases']}
        for group in wanted['groups']:
            run = runs[stage][group]
            execution = captures[run['execution']]
            collection = captures[run['collection']]
            if execution['record']['exit'] not in (0,1) or collection['record']['exit']!=0:
                raise RecordError('consumer setup '+stage+'/'+group)
            filename = run['junit']
            if filename not in execution['outputs']:
                raise RecordError('missing authenticated JUnit '+filename)
            native = _consumer_junit(execution['outputs'][filename],filename)
            runtime = expected['consumer_runtime'][stage]
            required_digests = [runtime['harness_sha256']]+list(runtime['binary_sha256_by_group'][group].values())
            if any(d not in execution['record']['inputs'].values() for d in required_digests):
                raise RecordError('consumer actual harness/binary inputs '+stage+'/'+group)
            collection_lines = collections.Counter(_text(collection['stdout'],'consumer collection').splitlines())
            all_rows.update(authenticate_consumer_group(group,collected[stage],native,collection_lines,
                                                       normalized_rows,wanted['cases']))
            if stage=='baseline':
                native_rows = {r['collected_id']:r for r in native}
                for key,binding in collected[stage].items():
                    if binding['group']!=group or key not in sources:
                        continue
                    changed = _consumer_changed(sources[key],wanted.get('typed_rows',{}).get(key),
                                                wanted.get('resolver'),wanted.get('reader'))
                    actual = native_rows[binding['junit_id']]
                    if changed and actual['status']=='failed' and not _consumer_intended_failure(sources[key],actual):
                        raise RecordError('consumer baseline unintended failure '+key)
        if set(all_rows)!=set(keys):
            raise RecordError('partial consumer execution '+stage)


def validate_bundle(path, check_name):
    header,captures,blobs = load_bundle(path,check_name)
    if header['scope']!=('pair' if check_name=='k1' else 'release'):
        raise RecordError(check_name+' requires a complete '+('paired k1' if check_name=='k1' else 'release')+' collection')
    facts = collect_bundle(header,captures,blobs)
    if check_name=='k1':
        for role,profile in facts['profiles'].items():
            verdict=profile_verdict(profile)
            if verdict['status']=='setup':
                raise RecordError('setup '+role+' '+verdict['reason'])
    expected = _bundle_expected(header)
    authenticate_native_roots(header,captures,blobs,facts,expected)
    if check_name=='k2':
        if 'consumer' not in facts or 'consumer' not in expected:
            raise RecordError('missing consumer baseline/repair execution bundle')
    findings = validate_evidence_facts(check_name,facts,expected)
    if check_name=='k1':
        mutants_expected = expected.get('mutants',{})
        for row in facts.get('source_map',{}).get('evidence',[]):
            print('PATH '+row['path']+' '+row['kind'])
        for mutant in facts['mutants']:
            name = mutant['bindings']['name']
            if name not in mutants_expected:
                raise RecordError('missing independently expected mutant patch '+name)
            want = dict(mutants_expected[name],name=name,kind=MUTANT_BINDINGS[name]['kind'],
                        required_red=MUTANT_BINDINGS[name]['red'])
            findings += validate_mutant_red(mutant,want)
    if check_name=='k2':
        _,_,lines = audit_item_verdict(facts['audit'],expected['audit'])
        for line in lines:
            print(line)
    return findings


def _known_cases(check_name):
    common = set(COMMON_FAILURES)
    if check_name in ('k1','k2','k3'):
        common.update(PROFILE_CONTROLS+COLLECTION_CONTROLS)
    if check_name=='k1':
        return common | set(SUPPORT_CONTROLS) | set(MEASUREMENT_CONTROLS) | set(FULL_SUITE_CONTROLS) | set(VM_K1_CONTROLS) | {
            'vm-interp-extra-delta',
            'source-field-relabelled-h','unmapped-path','duplicate-case','substituted-case',
            'failed-unit-with-zero-make-exit','missing-unit-summary','wrong-source','wrong-tests','wrong-runtime','setup-failure'}
    if check_name=='k4':
        return set(delivery_control_ids())
    if check_name=='k3':
        return common | set(RECONCILIATION_CONTROLS+NOTICE_INPUT_CONTROLS) | set(VM_K3_CONTROLS) | {'commit-unverified','tag-wrong-target',
            'published-tree-not-accepted-c','published-parents-not-accepted-c','pointer-written-by-child',
            'pointer-writer-missing','handoff-missing','handoff-mention-missing','handoff-release-misbound',
            'image-not-current','image-wrong-ancestry','assessment-missing',
            'assessment-limits-missing','affected-lane-answer-missing','member-tip-deleted','digest-deleted'}
    if check_name=='k2':
        return common | set(NATIVE_CARRIAGE_CONTROLS+NEW_PORT_RAW_CONTROLS) | set(VM_K2_CONTROLS+VM_MEMBER_CONTROLS) | set((
            'content-path-missing content-hunk-missing dependency-missing dependency-old-release dependency-pr26-history '
            'dependency-pr27-history provenance-hunk-missing provenance-wrong-subject original-fix-direct-parent '
            'original-fix-direct-parent-pr26 original-fix-direct-parent-pr27 old-release-direct-parent parent-missing '
            'parent-reordered new-port-missing indmerge-present indmerge-interface-present indmerge-call-restored '
            'seek-seam-production-caller seek-seam-declaration-missing port-not-carried '
            'adapted-disposition-missing inherited-disposition-missing adapted-disposition-wrong-hunks '
            'inherited-disposition-wrong-baseline unknown-carriage-shape parent-report-unreadable parent-report-misbound '
            'parent-report-missing-baseline parent-report-missing-candidate parent-report-extra parent-report-duplicate parent-substituted '
            'rehearsal-target-substituted positive-without-baseline-positive-candidate disposition-review-other-head '
            'disposition-review-other-diagnostic hidden-new-lost-hunk-same-exit3 accepted-resolution-changed-unreviewed d2-comment-restored '
            'audit-unreadable audit-no-github audit-new-problem audit-bet2522-finding resolution-unconflicted-edit false-parent-lines '
            'review-same-family review-model-missing review-wrong-head review-wrong-candidate-tree review-wrong-parents review-blocking '
            'comparison-missing comparison-blocking comparison-wrong-owner comparison-wrong-head comparison-wrong-consumer-binary '
            'parent-reader-missing parent-reader-wrong-head parent-reader-wrong-owner-session consumer-baseline-all-pass-no-change '
            'consumer-repair-behavior-failure consumer-required-skip consumer-observation-missing consumer-wrong-source consumer-wrong-binary '
            'consumer-wrong-harness consumer-null-key-omitted consumer-observation-wrong-stage consumer-control-rejection-unobserved').split()) | set(PARENT_READER_CONTROLS)
    return set()


def _emit_validation(path, check_name):
    try:
        findings = validate_bundle(path,check_name)
        for finding in findings:
            print(finding)
        print('FAIL '+findings[0] if findings else 'PASS')
        return 1 if findings else 0
    except (RecordError,KeyError,TypeError,ValueError,OSError,IndexError,AttributeError,StopIteration) as exc:
        reason = exc.reason if isinstance(exc,RecordError) else 'malformed '+str(exc)
        print('READ ERROR '+reason)
        return 2


def _save_json(path,value):
    Path(path).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')


def _differences(before, after, path=()):
    if type(before) is dict and type(after) is dict and before.keys()==after.keys():
        return [d for key in before for d in _differences(before[key],after[key],path+(key,))]
    if type(before) is list and type(after) is list and len(before)==len(after):
        return [d for i,(a,b) in enumerate(zip(before,after)) for d in _differences(a,b,path+(i,))]
    return [] if _same(before,after) else [(path,after)]


def _replace_path(value, path, replacement):
    if not path:
        return copy.deepcopy(replacement)
    parent = value
    for key in path[:-1]:
        parent = parent[key]
    parent[path[-1]] = copy.deepcopy(replacement)
    return value


def _pointer_parts(pointer):
    return [] if pointer=='' else [p.replace('~1','/').replace('~0','~') for p in pointer[1:].split('/')]


def _replace_pointer(value, parts, replacement):
    if not parts:
        return copy.deepcopy(replacement)
    key = int(parts[0]) if isinstance(value,list) else parts[0]
    value[key] = _replace_pointer(value[key],parts[1:],replacement)
    return value


def _mutable_capture(root, header, identifier):
    descriptor = header['records'][identifier]
    capture = capture_from_record(_relative(root,descriptor['path']),descriptor['output'])
    paths = _capture_input_paths(header,identifier)
    capture['input_files']={p:_relative(root,paths[p]) for p in capture['record']['inputs']}
    capture['inputs']=CaptureBytes(capture['input_files'],capture['record']['inputs'])
    matching = [p for p in capture['record']['inputs'] if paths[p]==descriptor['bindings']]
    if len(matching)!=1:
        raise RecordError('missing writable identity input '+identifier)
    capture['binding_file']=matching[0]
    capture['bindings']=_json(capture['inputs'][matching[0]])
    capture['bundle_context']=(root,header,identifier)
    return capture


def _clone_recipe(root, header, node):
    """Copy native projections before adding a deliberately unexpected assertion."""
    cloned = {}
    def visit(value):
        if isinstance(value,list):
            return [visit(v) for v in value]
        if not isinstance(value,dict):
            return copy.deepcopy(value)
        result = {k:visit(v) for k,v in value.items()}
        if 'capture' in value:
            old = value['capture']
            if old not in cloned:
                new = old+'.mutation'
                while new in header['records']:
                    new += '-copy'
                descriptor = copy.deepcopy(header['records'][old])
                original = _relative(root,descriptor['path'])
                descriptor['path']='mutated-captures/'+new
                destination = _relative(root,descriptor['path'])
                destination.parent.mkdir(parents=True,exist_ok=True)
                shutil.copytree(original,destination)
                binding = descriptor['bindings']
                fresh_binding=str(Path(descriptor['path'])/'identity-input.json')
                shutil.copyfile(_relative(root,binding),_relative(root,fresh_binding))
                record = _json(_bytes(destination/'record.json'))
                paths = _capture_input_paths(header,old)
                previous = [p for p in record['inputs'] if paths[p]==binding]
                if len(previous)!=1:
                    raise RecordError('clone lacks its captured identity')
                if header.get('collection_contract')==COLLECTION_CONTRACT:
                    header['input_paths'][new]=dict(paths)
                    header['input_paths'][new][previous[0]]=fresh_binding
                else:
                    digest = record['inputs'].pop(previous[0])
                    record['inputs_after'].pop(previous[0])
                    fresh_absolute = str(_relative(root,fresh_binding))
                    record['inputs'][fresh_absolute]=digest
                    record['inputs_after'][fresh_absolute]=digest
                    header['input_paths'][fresh_absolute]=fresh_binding
                descriptor['bindings']=fresh_binding
                _save_json(destination/'record.json',record)
                header['records'][new]=descriptor
                for path in destination.rglob('*'):
                    if path.is_file():
                        header['files'][str(path.relative_to(root))]=_file_identity(path)
                cloned[old]=new
            result['capture']=cloned[old]
        return result
    return visit(node)


def _resolve_recipe_leaf(root, header, node):
    if isinstance(node,list):
        return [_resolve_recipe_leaf(root,header,v) for v in node]
    if 'capture' in node:
        return capture_leaf(_mutable_capture(root,header,node['capture']),node['parser'],node['pointer'])
    if set(node)=={'concat'}:
        return [v for part in node['concat'] for v in _resolve_recipe_leaf(root,header,part)]
    raise RecordError('native concat constituent has no capture projection')


def _invert_recipe(root, header, node, before, after):
    if _same(before,after):
        return
    if isinstance(node,dict) and 'capture' in node:
        plant_capture_leaf(_mutable_capture(root,header,node['capture']),node['parser'],node['pointer'],after)
        return
    if isinstance(node,dict) and 'file' in node:
        if type(after) is not str or node['parser']!='text':
            raise RecordError('file inverse requires the native text projection')
        _relative(root,node['file']).write_text(after)
        return
    if isinstance(node,dict) and 'manifest' in node:
        keys=manifest(node['manifest'])
        values=[{'id':key} for key in keys] if node['manifest'].endswith('-items') else keys
        node['indices']=[values.index(value) for value in after]
        return
    if isinstance(node,dict) and set(node)=={'concat'}:
        offset=0
        for part in node['concat']:
            old = _resolve_recipe_leaf(root,header,part)
            suffix = before[offset+len(old):]
            if after[:offset]==before[:offset] and (not suffix or after[-len(suffix):]==suffix):
                end = len(after)-len(suffix) if suffix else len(after)
                if end>=offset:
                    _invert_recipe(root,header,part,old,after[offset:end])
                    return
            offset+=len(old)
        raise RecordError('one fault spans multiple unrelated native list projections')
    if isinstance(node,list) and isinstance(before,list) and isinstance(after,list):
        result=[]
        for i,value in enumerate(after):
            same = next((j for j,old in enumerate(before) if _same(old,value)),None)
            if same is not None:
                result.append(copy.deepcopy(node[same]))
            elif i<len(before):
                template=copy.deepcopy(node[i])
                _invert_recipe(root,header,template,before[i],value)
                result.append(template)
            elif before:
                template=_clone_recipe(root,header,node[0])
                _invert_recipe(root,header,template,before[0],value)
                result.append(template)
            else:
                raise RecordError('cannot invent a native assertion in an empty recipe')
        node[:]=result
        return
    if isinstance(node,dict) and isinstance(before,dict):
        if after is None:
            node.clear()
            return
        if isinstance(after,dict):
            templates=copy.deepcopy(node)
            for key in list(node):
                if key not in after:
                    del node[key]
            for key,value in after.items():
                if key in before:
                    _invert_recipe(root,header,node[key],before[key],value)
                elif before:
                    first=next(iter(before))
                    node[key]=_clone_recipe(root,header,templates[first])
                    _invert_recipe(root,header,node[key],before[first],value)
                else:
                    raise RecordError('cannot invent a captured field '+key)
            return
    raise RecordError('contradictory native recipe/value shape in inverse')


def _plant_captured_facts(root, header, before, after):
    """Invert the exact pure plant, including composed lists and derived stage views."""
    for path,replacement in _differences(before,after):
        if path[0]=='bindings':
            identifier=next(iter(header['executions']['candidate'].values()))[0]
            capture=_mutable_capture(root,header,identifier)
            changed=_replace_path(copy.deepcopy(capture['bindings']),path[1:],replacement)
            plant_capture_leaf(capture,'bindings','',changed)
            continue
        if path[0]=='profiles':
            _,role,part,index,field=path
            if part!='stages' or field not in ('status','reason'):
                raise RecordError('profile control has no native stage field')
            name=before['profiles'][role]['stages'][index]['name']
            capture=_mutable_capture(root,header,header['stages'][role][name])
            plant_capture_leaf(capture,'status' if field=='status' else 'reason','',replacement)
            continue
        if path[0]=='vm_content_authority':
            # The content judgment's native author is its comment's own metadata, never a recipe leaf (plan v56).
            carriage = header['evidence'].get('carriage')
            required = carriage.get('required_vm') if type(carriage) is dict else None
            node = required.get('content_review') if type(required) is dict else None
            if type(node) is not dict or node.get('capture') not in header['records']:
                raise RecordError('content-review author control requires the native judgment comment read')
            capture = _mutable_capture(root,header,node['capture'])
            native = capture_leaf(capture,'json')
            native.get('comment',native)['author'] = copy.deepcopy((after.get('vm_content_authority') or {}).get('author'))
            plant_capture_leaf(capture,'json','',native)
            continue
        node,previous=header['evidence'],before
        for index,key in enumerate(path):
            if isinstance(node,dict) and any(k in node for k in ('capture','file','concat','manifest')):
                changed=_replace_path(copy.deepcopy(previous),path[index:],replacement)
                _invert_recipe(root,header,node,previous,changed)
                break
            previous=previous[key]
            node=node[key]
        else:
            _invert_recipe(root,header,node,previous,replacement)


def _refresh_copy(root, header, bundle):
    """Rebind the private copy's record and file identities, hashing each retained file in streams."""
    for identifier,descriptor in header['records'].items():
        directory = _relative(root,descriptor['path'])
        path = directory/'record.json'
        if not path.is_file():
            continue
        record = _json(_bytes(path))
        for original in record['inputs']:
            relative = _capture_input_paths(header,identifier)[original]
            record['inputs'][original]=_file_identity(_relative(root,relative))['sha256']
        record['inputs_after']=dict(record['inputs'])
        for name in record['files']:
            output = directory/name
            record['files'][name]=dict(path=str(output),**_file_identity(output))
        _save_json(path,record)
    for name in header['files']:
        path = _relative(root,name)
        if path.is_file():
            header['files'][name]=_file_identity(path)
    _save_json(bundle,header)


def run_validator(argv, destination, inputs=()):
    """Invoke an actual validator and retain its real argv/streams/status/record."""
    destination=Path(destination)
    destination.mkdir(parents=True,exist_ok=True)
    for name in ('argv.json','stdout.txt','stderr.txt','status.txt','record.json'):
        if (destination/name).exists():
            raise RecordError('refusing stale validator output '+str(destination/name))
    started=datetime.now(timezone.utc).isoformat()
    before={str(Path(p).resolve()):sha256(_bytes(p)) for p in inputs}
    _save_json(destination/'argv.json',list(argv))
    failure=None
    result=None
    with (destination/'stdout.txt').open('wb') as stdout,(destination/'stderr.txt').open('wb') as stderr:
        try:
            result=subprocess.run(argv,stdout=stdout,stderr=stderr,timeout=1800)
        except (OSError,subprocess.TimeoutExpired) as exc:
            failure=type(exc).__name__+': '+str(exc)
    code=result.returncode if result is not None else None
    (destination/'status.txt').write_text(str(code)+'\n' if code is not None else 'unavailable\n')
    files={name:dict(path=str(destination/name),bytes=(destination/name).stat().st_size,sha256=sha256(_bytes(destination/name)))
           for name in ('argv.json','stdout.txt','stderr.txt','status.txt')}
    record=dict(schema_version=1,argv=list(argv),cwd=str(Path.cwd()),exit=code,
        started=started,finished=datetime.now(timezone.utc).isoformat(),files=files,inputs=before,
        inputs_after={p:sha256(_bytes(p)) for p in before})
    if failure is not None:
        record.update(status='partial',execution_failure=failure)
    _save_json(destination/'record.json',record)
    if failure is not None:
        raise RecordError('validator invocation did not complete; see '+str(destination/'record.json'))
    return code


def _plant_collection_control(root, header, case):
    """Plant the native contract/profile faults in the existing mutation copy, never normalized facts."""
    if case=='collection-contract-missing':
        del header['collection_contract']
        return
    if case=='collection-contract-wrong':
        header['collection_contract']='bet2522-release-v1'
        return
    if case=='collection-contract-label-only':
        for phase,identity in header['identities'].items():
            if phase!='mutants':
                identity.pop('build_profiles',None)
        return
    phase = next((phase for phase in ('candidate','release','baseline')
                  if header['identities'].get(phase,{}).get('build_profiles')),None)
    if phase is None:
        raise RecordError('control requires an actual build profile '+case)
    profiles = header['identities'][phase]['build_profiles']
    profile = 'release-install' if 'release-install' in profiles else next(iter(profiles))
    entry = profiles[profile]
    if case=='profile-missing':
        del profiles[profile]
        return
    if case=='profile-release-fallback':
        if 'release-install' not in profiles:
            raise RecordError('control requires actual release-install profile')
        developer = next((name for name in ('focused-developer','complete-suite-developer') if name in profiles),None)
        if developer is None:
            raise RecordError('control requires actual developer profile')
        profiles['release-install']['binary_sha256']=copy.deepcopy(profiles[developer]['binary_sha256'])
        return
    capture = _mutable_capture(root,header,entry['build_identity_record'])
    if case=='profile-wrong-recipe':
        old = entry['recipe_source']['build']
        other = 'tb_build' if old!='tb_build' else 'tb_build_release'
        capture['record']['argv'][2]=capture['record']['argv'][2].replace(old+' ',other+' ',1)
    else:
        path = capture['directory']/'build-identity.json'
        post = _json(_bytes(path),'build-identity.json')
        if case=='profile-wrong-binary':
            name = next(iter(post['binary_sha256']))
            post['binary_sha256'][name]=sha256(('wrong '+post['binary_sha256'][name]).encode())
        elif case=='profile-label-spoofed':
            post['build_profile']='focused-developer' if profile!='focused-developer' else 'release-install'
        elif case=='profile-source-mismatch':
            post['source_sha256']=sha256(('wrong '+post['source_sha256']).encode())
        else:
            raise RecordError('unknown native collection control '+case)
        _save_json(path,post)
    _write_capture(capture)


def _plant_measurement_control(root, header, case):
    """Use the measurement inverse on the actual private-copy leaves before the SAME CLI recollects them."""
    census = case.startswith('h2-census-')
    prefix = 'original2469/H2-corpus-' if census else 'original2469/STD-rss-'
    mapping = header.get('executions',{}).get('candidate',{})
    key = next((key for key in mapping if key.startswith(prefix)),None)
    if key is None:
        raise RecordError('control requires native measurement captures '+case)
    identifiers = mapping[key]
    records = [_mutable_capture(root,header,identifier) for identifier in identifiers]
    changed = measurement_control(case,key,records)
    by_directory = {capture['directory']:identifier for identifier,capture in zip(identifiers,records)}
    mapping[key] = [by_directory[capture['directory']] for capture in changed]
    for identifier in set(identifiers)-set(mapping[key]):
        if not any(identifier in ids for role in header['executions'].values() for ids in role.values()):
            header['records'].pop(identifier)
            header['input_paths'].pop(identifier,None)
    for capture in changed:
        identifier = by_directory[capture['directory']]
        original = records[identifiers.index(identifier)]
        # CaptureBytes holds paths, not corpus bytes. Only leaves assigned by the inverse are materialized.
        for name,raw in dict.items(capture['outputs']):
            if type(raw) is bytes:
                (capture['directory']/name).write_bytes(raw)
        for path,raw in dict.items(capture['inputs']):
            if type(raw) is bytes:
                capture['input_files'][path].write_bytes(raw)
        if not _same(capture['bindings'],original['bindings']):
            _save_json(capture['input_files'][capture['binding_file']],capture['bindings'])
        _save_json(capture['directory']/'argv.json',capture['record']['argv'])
        _save_json(capture['directory']/'record.json',capture['record'])


def _plant_parent_reader_control(root, header, case):
    """Change the invoked retained reader/input selection, never a normalized digest or pinned source file."""
    readers = header.get('raw',{}).get('parent_readers',{})
    name = 'k1' if case=='parent-reader-v61-outside-k3' else 'k3'
    identifier = readers.get(name)
    if identifier not in header['records']:
        raise RecordError('missing native parent-reader selector '+name)
    capture = _mutable_capture(root,header,identifier)
    record = capture['record']
    paths = _capture_input_paths(header,identifier)
    if case in ('parent-reader-k3-v60','parent-reader-v61-outside-k3'):
        desired = PARENT_READERS['k1' if name=='k3' else 'k3']
        selected = None
        for other in readers.values():
            candidate = _mutable_capture(root,header,other)
            argv = candidate['record']['argv']
            at = reader_invocation_index(argv)
            invoked = _recorded_path(candidate['record']['cwd'],argv[at])
            if Path(argv[at]).name==desired[0] and candidate['record']['inputs'].get(invoked)==desired[1]:
                selected = invoked,_capture_input_paths(header,other)[invoked],desired[1]
                break
        if selected is None:
            raise RecordError('missing retained pinned reader for '+case)
        at = reader_invocation_index(record['argv'])
        previous = _recorded_path(record['cwd'],record['argv'][at])
        invoked,relative,digest = selected
        record['argv'][at] = invoked
        record['inputs'].pop(previous)
        paths.pop(previous)
        record['inputs'][invoked] = digest
        paths[invoked] = relative
    else:
        owners = _argv_value(record['argv'],'--provenance-owner-sessions')
        if owners is None:
            raise RecordError('missing native provenance-owner flag for '+case)
        original = _recorded_path(record['cwd'],owners)
        if case=='parent-reader-provenance-owners-missing':
            at = record['argv'].index('--provenance-owner-sessions')
            del record['argv'][at:at+2]
            record['inputs'].pop(original)
            paths.pop(original)
        elif case=='parent-reader-provenance-owners-wrong':
            relative = header['records'][identifier]['path']+'/planted-provenance-owners.txt'
            path = _relative(root,relative)
            path.write_bytes(b'inert-other-provenance-owner\n')
            paths[original] = relative
            record['inputs'][original] = _file_identity(path)['sha256']
            header['files'][relative] = _file_identity(path)
        else:
            raise RecordError('unknown native parent-reader control '+case)
    record['inputs_after'] = dict(record['inputs'])
    _write_capture(capture)


def _remove_notice_judgment(header, child):
    """Remove that child's judgment selector and only captures no longer referenced anywhere in the graph."""
    removed = header['evidence']['reconciliation'][child].pop('semantic_check')
    remaining = {key:value for key,value in header.items() if key not in ('records','input_paths','files')}
    records = header['records']
    for identifier in _capture_references(removed,records)-_capture_references(remaining,records):
        del header['records'][identifier]
        del header['input_paths'][identifier]


def _tamper_vm_root(root, header):
    """vm-root-wrong-hash, after _refresh_copy: raw.vm_source's retained report no longer has its recorded SHA-256."""
    descriptor = header['records'][header['raw']['vm_source']]
    path = _relative(root,descriptor['path'])/descriptor['output']
    path.write_bytes(_bytes(path)+b'planted bytes after the transport hash\n')


def _plant_vm_control(root, header, case):
    """Plant one C-only VM control in the private mutation copy through its deciding raw bytes (plan v53).

    Root controls change the raw selector, the capture population or one native stream; evidence controls rewrite
    the sealed tool's own report, native exit, retained pre-command input or native comment that
    authenticate_vm_integration and validate_vm_integration read. A planted input is a private copy under the
    capture's own directory, so no other capture's input changes. _refresh_copy then rebinds the transport hashes
    (vm-root-wrong-hash changes its bytes after that, in _prepare_control_copy). Plan v58's gate controls change the
    gate-only capture (its population, record files, bindings, chronology or outputs), raw.vm_source's om1-gate/
    inputs or report, raw.vm_source_controls' inputs, or a VM-selecting run's own om1-gate/ record (raw.vm_runtime,
    with the judge's copy, or else the full_suite_run). A changed gate record file changes the gate capture's output
    and raw.vm_source's input together, as one gate run would."""
    raw = header.get('raw') if type(header.get('raw')) is dict else {}
    producers = header.get('expected',{}).get('producer_sessions')
    def capture_of(key):
        identifier = raw.get(key)
        if type(identifier) is not str or identifier not in header['records']:
            raise RecordError('VM control '+case+' requires the actual raw.'+key+' capture')
        return _mutable_capture(root,header,identifier)
    def drop(identifier):
        header['records'].pop(identifier)
        header['input_paths'].pop(identifier,None)
    def rewrite(capture, change, exit=None):
        path = capture['directory']/capture['output']
        lines = change(_text(_bytes(path),'planted VM report').splitlines())
        path.write_text(''.join(line+'\n' for line in lines))
        if exit is not None:
            capture['record']['exit'] = exit
        _write_capture(capture)
    def recount(lines, pattern, delta):
        out = []
        for line in lines:
            match = re.fullmatch(pattern,line)
            out.append(match[1]+str(int(match[2])+delta) if match else line)
        return out
    def inputs_named(capture, basename):
        matches = [original for original in capture['record']['inputs'] if Path(original).name==basename]
        if not matches:
            raise RecordError('VM control '+case+' requires a retained '+basename+' input')
        return matches
    def plant_input(capture, basename, change):
        identifier = capture['bundle_context'][2]
        matches = inputs_named(capture,basename)
        if len(matches)!=1:
            raise RecordError('VM control '+case+' requires one retained '+basename+' input')
        relative = header['records'][identifier]['path'].rstrip('/')+'/planted-'+basename
        _relative(root,relative).write_bytes(change(_bytes(capture['input_files'][matches[0]])))
        _capture_input_paths(header,identifier)[matches[0]] = relative
        header['files'][relative] = {}
    def drop_input(capture, basename):
        paths = _capture_input_paths(header,capture['bundle_context'][2])
        for original in inputs_named(capture,basename):
            capture['record']['inputs'].pop(original)
            capture['record']['inputs_after'].pop(original,None)
            paths.pop(original)
        _write_capture(capture)
    def comment(key, change):
        capture = capture_of(key)
        native = capture_leaf(capture,'json')
        change(native.get('comment',native))
        plant_capture_leaf(capture,'json','',native)
    def producer():
        if type(producers) is not list or not producers or type(producers[0]) is not str:
            raise RecordError('VM control '+case+' requires the independent producer_sessions')
        return {'kind':'session','id':producers[0]}
    def replant(capture, original, data):
        identifier = capture['bundle_context'][2]
        relative = header['records'][identifier]['path'].rstrip('/')+'/planted-'+original.strip('/').replace('/','-')
        _relative(root,relative).write_bytes(data)
        _capture_input_paths(header,identifier)[original] = relative
        header['files'][relative] = {}
    def gate_input(capture, name):
        matches = [original for original in capture['record']['inputs']
                   if Path(original).parent.name=='om1-gate' and Path(original).name==name]
        if len(matches)!=1:
            raise RecordError('VM control '+case+' requires one retained om1-gate/'+name+' input')
        return matches[0]
    def gate_capture():
        suite = header.get('full_suite_run')
        selecting = {value for value in raw.values() if type(value) is str}|(
            {suite.get('record')} if type(suite) is dict else set())
        found = [identifier for identifier,descriptor in header['records'].items()
                 if identifier not in selecting and type(descriptor.get('path')) is str and
                 descriptor['path'].rstrip('/')+'/om1-gate/argv.txt' in header['files']]
        if len(found)!=1:
            raise RecordError('VM control '+case+' requires the one gate-only capture')
        return _mutable_capture(root,header,found[0])
    def gate_file(name, change):
        gate = gate_capture()
        path = gate['directory']/'om1-gate'/name
        data = change(_bytes(path))
        path.write_bytes(data)
        _write_capture(gate)
        source = capture_of('vm_source')
        replant(source,gate_input(source,name),data)
        return gate
    def gate_stdout(data, delta):
        pins = VM_OM1_GATE['pin_count']
        lines = _text(data,'planted gate stdout').splitlines()
        at = [index for index,line in enumerate(lines) if line.startswith('ok ')]
        if not at:
            raise RecordError('VM control '+case+' requires the gate record ok lines')
        if delta<0:
            del lines[at[0]]
        else:
            lines.insert(at[-1]+1,'ok pin planted-extra')
        verdict = '%d of %d pins equal' % (pins,pins)
        return ''.join(line.replace(verdict,'%d of %d pins equal' % (pins+delta,pins+delta))+'\n'
                       for line in lines).encode()
    def selecting_run():
        if 'vm_runtime' in raw:
            return capture_of('vm_runtime')
        suite = header.get('full_suite_run')
        if type(suite) is not dict or suite.get('record') not in header['records']:
            raise RecordError('VM control '+case+' requires raw.vm_runtime or the actual full_suite_run record')
        return _mutable_capture(root,header,suite['record'])
    if case=='vm-root-missing':
        capture_of('vm_judge')
        drop(raw.pop('vm_judge'))
    elif case=='vm-root-empty':
        rewrite(capture_of('vm_source'),lambda lines: [])
    elif case=='vm-root-unreadable':
        capture = capture_of('vm_source')
        (capture['directory']/capture['output']).write_bytes(b'\xff\xfe planted undecodable report\n')
        _write_capture(capture)
    elif case=='vm-root-wrong-hash':
        capture_of('vm_source')
    elif case=='vm-root-tool-failure':
        capture = capture_of('vm_source')
        capture['record']['exit'] = 2
        _write_capture(capture)
    elif case=='vm-root-undeclared-purpose':
        capture_of('vm_runtime')
        judge = capture_of('vm_judge')['bundle_context'][2]
        raw['vm_judge'] = raw['vm_runtime']
        drop(judge)
    elif case=='vm-support-capture':
        capture_of('vm_runtime')
        header.setdefault('support_captures',{}).setdefault('candidate',[]).append(raw['vm_runtime'])
    elif case=='vm-profile':
        capture = capture_of('vm_source')
        identifier = capture['bundle_context'][2]
        relative = header['records'][identifier]['path'].rstrip('/')+'/planted-identity-input.json'
        _save_json(_relative(root,relative),dict(capture['bindings'],build_profile='complete-suite-developer'))
        _capture_input_paths(header,identifier)[capture['binding_file']] = relative
        header['records'][identifier]['bindings'] = relative
        header['files'][relative] = {}
    elif case=='vm-runtime-binding':
        capture = capture_of('vm_runtime')
        if 'cases.out' not in capture['record']['files']:
            raise RecordError('VM control '+case+' requires the runtime log cases.out')
        path = capture['directory']/'cases.out'
        path.write_bytes(_bytes(path)+b'planted runtime output that the judge never read\n')
        _write_capture(capture)
    elif case.startswith('vm-config-'):
        capture = capture_of('vm_runtime_config')
        nested = capture['directory']/'runtime-command'
        lines = _text(_bytes(nested/'stdout.txt'),'planted runtime configuration').splitlines()
        name = case.removeprefix('vm-config-')
        # The measured line each control removes, repeats, aliases or contradicts.
        old,new = {'missing':('naked_pointers: false',None),'duplicate':('flambda: true','flambda: true'),
                   'aliased':('naked_pointers: false','Naked-Pointers: false'),
                   'version':('version: 4.14.2','version: 4.14.1'),'word-size':('word_size: 64','word_size: 32'),
                   'flambda':('flambda: true','flambda: false'),
                   'nnp':('naked_pointers: false','naked_pointers: true')}.get(name,(None,None))
        if old is None:
            raise RecordError('unknown VM control '+case)
        if old not in lines:
            raise RecordError('VM control '+case+' requires the measured configuration line '+old)
        if name in ('duplicate','aliased'):
            lines = lines+[new]
        else:
            lines = [new if line==old else line for line in lines if new is not None or line!=old]
        (nested/'stdout.txt').write_text(''.join(line+'\n' for line in lines))
        record = _json(_bytes(nested/'record.json'),'planted runtime-command record')
        data = _bytes(nested/'stdout.txt')
        record['files']['stdout.txt'] = dict(path=str(nested/'stdout.txt'),bytes=len(data),sha256=sha256(data))
        _save_json(nested/'record.json',record)
        _write_capture(capture)
    elif case=='vm-inventory-absent':
        drop_input(capture_of('vm_source'),'c-inventory.json')
    elif case in ('vm-inventory-empty','vm-old-inventory'):
        def change(data):
            if case=='vm-old-inventory':
                return data+b'\n'
            document = _json(data,'planted C inventory')
            document.update(sites=[],site_count=0)
            return (json.dumps(document,indent=1)+'\n').encode()
        plant_input(capture_of('vm_source'),'c-inventory.json',change)
    elif case in ('vm-source-stale-header','vm-old-source'):
        basename = 'rocq_memory.h' if case=='vm-source-stale-header' else 'rocq_interp.c'
        plant_input(capture_of('vm_source'),basename,lambda data: data+b'/* planted non-C bytes */\n')
    elif case in ('vm-inventory-missing-site','vm-inventory-extra-site','vm-inventory-moved-site','vm-source-violation'):
        def change(lines):
            at = [index for index,line in enumerate(lines) if VM_SITE_LINE.fullmatch(line)]
            if len(at)<2:
                raise RecordError('VM control '+case+' requires the audited site lines')
            if case=='vm-inventory-missing-site':
                del lines[at[0]]
                return recount(lines,r'(cases passed: )(\d+)',-1)
            if case=='vm-inventory-extra-site':
                lines.insert(at[-1]+1,'ok PLANTED#1:extra')
                return recount(lines,r'(cases passed: )(\d+)',1)
            if case=='vm-inventory-moved-site':
                lines[at[0]],lines[at[1]] = lines[at[1]],lines[at[0]]
                return lines
            site = VM_SITE_LINE.fullmatch(lines[at[0]])[2]
            lines[at[0]] = 'FAIL '+site+' line 1 root accu holds untagged value written at line 1 (planted)'
            return recount(lines,r'(cases passed: )(\d+)',-1)
        rewrite(capture_of('vm_source'),change,exit=1 if case=='vm-source-violation' else None)
    elif case in ('vm-source-stale-macro','vm-source-unclassified'):
        added = (['MACRO-BODY line 1 Rocq_alloc_small pinned macro body changed',
                  'FAIL macro-body: 1 unaudited or changed macro body(s)'] if case=='vm-source-stale-macro' else
                 ['UNCLASSIFIED line 1 PLANTED accu planted untagged root write',
                  'FAIL unclassified: 1 unaudited root write(s)'])
        def change(lines):
            at = next((index for index,line in enumerate(lines) if line.startswith('inventory: ')),len(lines))
            return lines[:at]+added+lines[at:]
        rewrite(capture_of('vm_source'),change,exit=1)
    elif case=='vm-source-controls':
        def change(lines):
            at = next((index for index,line in enumerate(lines) if line.startswith('ok ')),None)
            if at is None:
                raise RecordError('VM control '+case+' requires a control result line')
            lines[at] = 'FAIL '+lines[at][len('ok '):]+' verdict=ok want FAIL'
            return recount(lines,r'(controls passed: )(\d+)',-1)
        rewrite(capture_of('vm_source_controls'),change,exit=1)
    elif case=='vm-summary-only' or case.startswith('vm-cases-'):
        name = case.removeprefix('vm-cases-')
        def change(lines):
            at = [index for index,line in enumerate(lines) if re.fullmatch(r'(?:ok|FAIL) \S+(?: .*)?',line)]
            if len(at)<20:
                raise RecordError('VM control '+case+' requires the judged case lines')
            if case=='vm-summary-only':
                return [line for line in lines if line.startswith('cases ')]
            if name in ('39','41'):
                delta = -1 if name=='39' else 1
                if delta<0:
                    del lines[at[-1]]
                else:
                    lines.insert(at[-1]+1,'ok PLANTED-case')
                lines = recount(lines,r'(cases required: )(\d+)',delta)
                return recount(lines,r'(cases passed: )(\d+)',delta)
            if name=='omitted':
                del lines[at[0]]
                return recount(lines,r'(cases passed: )(\d+)',-1)
            if name=='duplicate':
                lines.insert(at[0]+1,lines[at[0]])
                return lines
            if name=='unexpected':
                lines[at[0]] += '-renamed'
                return lines
            if name in ('skip','failed'):
                identifier = lines[at[0]].split(' ')[1]
                lines[at[0]] = 'FAIL '+identifier+(' missing done.txt or cases.out/cases.rc' if name=='skip' else
                                                   ' planted case failure')
                lines = recount(lines,r'(cases passed: )(\d+)',-1)
                return recount(lines,r'(cases skipped: )(\d+)',1) if name=='skip' else lines
            if name=='partial':
                return lines[:at[19]+1]
            if name=='silent':
                return ['planted judge output without a case report']
            if name=='exit-only':
                return []
            if name=='controls':
                controls = [index for index,line in enumerate(lines) if line.startswith('control ')]
                if not controls:
                    raise RecordError('VM control '+case+' requires the arithmetic control lines')
                del lines[controls[-1]]
                return lines
            raise RecordError('unknown VM control '+case)
        rewrite(capture_of('vm_judge'),change,exit=1 if name in ('skip','failed') else None)
    elif case=='vm-runtime-before-audit':
        source = capture_of('vm_source')
        capture = capture_of('vm_runtime')
        capture['record']['started'] = source['record']['started']
        _write_capture(capture)
    elif case=='full-suite-before-vm-audit':
        suite = header.get('full_suite_run')
        if type(suite) is not dict or suite.get('record') not in header['records']:
            raise RecordError('VM control '+case+' requires the actual full_suite_run record')
        drop_input(_mutable_capture(root,header,suite['record']),VM_REVIEW_PIN)
    elif case.startswith('vm-audit-review-'):
        def change(native):
            if case=='vm-audit-review-edited':
                native['edited_at'] = '2099-01-01T00:00:00+00:00'
            elif case=='vm-audit-review-deleted':
                native.update(deleted_at='2099-01-01T00:00:00+00:00',deleted_by={'kind':'session','id':'planted-deleter'})
            elif case=='vm-audit-review-edit-fields-missing':
                for field in ('edited_at','deleted_at','deleted_by'):
                    native.pop(field,None)
            elif case=='vm-audit-review-body':
                native['body'] = str(native.get('body',''))+'\nplanted edit of the approving body'
            elif case=='vm-audit-review-producer':
                native['author'] = producer()
            else:
                raise RecordError('unknown VM control '+case)
        comment('vm_audit_review',change)
    elif case=='vm-applicability-stale-k1':
        capture = capture_of('vm_applicability')
        parser = 'dispatch-block:'+VM_APPLICABILITY_BLOCK
        block = capture_leaf(capture,parser)
        if type(block) is not dict:
            raise RecordError('VM control '+case+' requires the actual applicability record')
        block['k1_result_id'] = 'planted-superseded-standing-k1'
        plant_capture_leaf(capture,parser,'',block)
    elif case=='vm-applicability-producer':
        comment('vm_applicability',lambda native: native.update(author=producer()))
    elif case=='vm-om1-gate-missing':
        drop(gate_capture()['bundle_context'][2])
    elif case=='vm-om1-gate-duplicate':
        identifier = gate_capture()['bundle_context'][2]
        descriptor = header['records'][identifier]
        path = descriptor['path'].rstrip('/')+'-planted-duplicate'
        shutil.copytree(_relative(root,descriptor['path']),_relative(root,path))
        header['records'][identifier+'-planted-duplicate'] = dict(descriptor,path=path)
        header['input_paths'][identifier+'-planted-duplicate'] = dict(_capture_input_paths(header,identifier))
        for file in _relative(root,path).rglob('*'):
            if file.is_file():
                header['files'][path+'/'+file.relative_to(_relative(root,path)).as_posix()] = {}
    elif case=='vm-om1-gate-input-hash':
        source = capture_of('vm_source')
        original = gate_input(source,'bundle.sha256')
        replant(source,original,_bytes(source['input_files'][original])+b'planted line the gate never wrote\n')
    elif case=='vm-om1-gate-exit':
        # A refused check_pins.py run: exit 2, so the sealed Job body ends with its setup exit 3.
        gate = gate_file('exit.txt',lambda data: b'2\n')
        gate['record']['exit'] = 3
        _write_capture(gate)
    elif case=='vm-om1-gate-counts':
        gate_file('stdout.txt',lambda data: gate_stdout(data,-1))
    elif case=='vm-om1-gate-binding':
        gate = gate_capture()
        identifier = gate['bundle_context'][2]
        relative = header['records'][identifier]['path'].rstrip('/')+'/planted-identity-input.json'
        _save_json(_relative(root,relative),dict(gate['bindings'],C_tree='0'*40))
        _capture_input_paths(header,identifier)[gate['binding_file']] = relative
        header['records'][identifier]['bindings'] = relative
        header['files'][relative] = {}
    elif case=='vm-om1-gate-bundle':
        # The staged bundle's line names another hash than om1-gate.json's certified bundle.sha256.
        staged = ('  '+VM_OM1_GATE['staged_name']).encode()
        gate_file('bundle.sha256',lambda data: b''.join(b'0'*64+line[64:] if line.rstrip(b'\n').endswith(staged) else line
                                                       for line in data.splitlines(True)))
    elif case=='vm-om1-gate-image':
        # Plan v61 (Q-J): the gate run recorded another image digest than its capture's image identity.
        gate_file('image-digest.txt',lambda data: b'sha256:'+b'0'*64+b'\n')
    elif case=='vm-om1-gate-late':
        gate = gate_capture()
        started = capture_of('vm_source')['record']['started']
        gate['record'].update(started=started,finished=started)
        _write_capture(gate)
    elif case=='vm-om1-gate-selects-test':
        gate = gate_capture()
        (gate['directory']/'cases.out').write_bytes(b'planted VM case output of a gate-only capture\n')
        gate['record']['files']['cases.out'] = {}
        header['files'][header['records'][gate['bundle_context'][2]]['path'].rstrip('/')+'/cases.out'] = {}
        _write_capture(gate)
    elif case=='vm-om1-gate-support':
        header.setdefault('support_captures',{}).setdefault('candidate',[]).append(gate_capture()['bundle_context'][2])
    elif case=='vm-om1-gate-controls':
        source,controls = capture_of('vm_source'),capture_of('vm_source_controls')
        original = gate_input(source,'argv.txt')
        digest = source['record']['inputs'][original]
        controls['record']['inputs'][original] = controls['record']['inputs_after'][original] = digest
        replant(controls,original,_bytes(source['input_files'][original]))
        _write_capture(controls)
    elif case.startswith('vm-om1-lift-'):
        def change(lines):
            lifted = [index for index,line in enumerate(lines) if line.startswith('OM1-LIFTED ')]
            if not lifted:
                raise RecordError('VM control '+case+' requires the OM1-LIFTED lines')
            if case=='vm-om1-lift-unbound':
                refused = ['OM1-GATE refused: check_pins.py exit 2, not 0',
                           'FAIL om1-gate: 1 problem(s) in the gate record; OM-1 stays open']
                kept = [line for line in lines[lifted[0]:] if not line.startswith('OM1-LIFTED ')]
                return lines[:lifted[0]]+refused+kept
            if case=='vm-om1-lift-count':
                del lines[lifted[-1]]
                return lines
            if case=='vm-om1-lift-form':
                lines[lifted[0]] = lines[lifted[0]].replace(' row '+VM_OM1_GATE['row']+' ',' row planted-row ')
                return lines
            raise RecordError('unknown VM control '+case)
        rewrite(capture_of('vm_source'),change,exit=1 if case=='vm-om1-lift-unbound' else None)
    elif case=='vm-runtime-gate-missing':
        run = selecting_run()
        for name in [name for name in run['record']['files'] if name.startswith('om1-gate/')]:
            del run['record']['files'][name]
        _write_capture(run)
    elif case=='vm-runtime-gate-mismatch':
        run = selecting_run()
        path = run['directory']/'om1-gate'/'stdout.txt'
        if 'om1-gate/stdout.txt' not in run['record']['files']:
            raise RecordError('VM control '+case+' requires the run\'s own om1-gate/stdout.txt')
        data = gate_stdout(_bytes(path),1)
        path.write_bytes(data)
        _write_capture(run)
        if 'vm_runtime' in raw:
            judge = capture_of('vm_judge')
            matches = [original for original in judge['record']['inputs'] if original.endswith('/om1-gate/stdout.txt')]
            if len(matches)!=1:
                raise RecordError('VM control '+case+' requires the judge\'s copy of om1-gate/stdout.txt')
            replant(judge,matches[0],data)
    else:
        raise RecordError('unknown VM control '+case)


def _plant_vm_content_review(root, header, before, after):
    """A BET-2571 content-review control on a positive member report. plant_fault turns the report non-positive and
    adds the judgment under test, but a positive report has no judgment capture and no other recipe leaf means one.
    The private copy gains one native comment read, a copy of raw.vm_applicability's Dispatch read whose body is one
    VM_CONTENT_REVIEW_BLOCK block holding the planted judgment and whose native author is the planted
    vm_content_authority author (the session the block names, plan v56), and carriage.required_vm.content_review
    selects it. before then names that judgment and author, so the generic inverse plants only the report's own text
    and exit."""
    row = before.get('carriage',{}).get('required_vm')
    planted = after.get('carriage',{}).get('required_vm')
    recipe = header['evidence'].get('carriage',{}).get('required_vm')
    if (type(row) is not dict or type(planted) is not dict or type(recipe) is not dict or 'content_review' in row or
            'content_review' not in planted):
        return
    template = (header.get('raw') or {}).get('vm_applicability')
    if type(template) is not str or template not in header['records']:
        raise RecordError('content-review control requires the native raw.vm_applicability comment read')
    node = _clone_recipe(root,header,dict(capture=template,parser='json',pointer=''))
    capture = _mutable_capture(root,header,node['capture'])
    native = capture_leaf(capture,'json')
    comment = native.get('comment',native) if type(native) is dict else None
    if type(comment) is not dict:
        raise RecordError('content-review control requires a native Dispatch comment')
    comment['body'] = '```'+VM_CONTENT_REVIEW_BLOCK+'\n'+json.dumps(planted['content_review'],sort_keys=True)+'\n```'
    authority = after.get('vm_content_authority')
    if type(authority) is dict:
        comment['author'] = copy.deepcopy(authority.get('author'))
        before['vm_content_authority'] = copy.deepcopy(authority)
    plant_capture_leaf(capture,'json','',native)
    recipe['content_review'] = dict(capture=node['capture'],parser='dispatch-block:'+VM_CONTENT_REVIEW_BLOCK,pointer='')
    row['content_review'] = copy.deepcopy(planted['content_review'])


def _drop_vm_content_review(header, before, after):
    """vm-content-review-missing on a source whose non-positive BET-2571 member report is already judged: the plant
    removes the judgment and its native authority, so the private copy loses the judgment's recipe leaf and, as
    _remove_notice_judgment does, every capture no longer referenced anywhere in the graph (its native comment
    read). before then matches the plant, so the validator reads the report with no judgment (vm-content-review-
    missing) instead of refusing an unconsumed capture."""
    row = before.get('carriage',{}).get('required_vm')
    planted = after.get('carriage',{}).get('required_vm')
    carriage = header['evidence'].get('carriage')
    recipe = carriage.get('required_vm') if type(carriage) is dict else None
    if (type(row) is not dict or type(planted) is not dict or type(recipe) is not dict or
            'content_review' not in row or 'content_review' in planted or 'content_review' not in recipe):
        return
    removed = recipe.pop('content_review')
    remaining = {key:value for key,value in header.items() if key not in ('records','input_paths','files')}
    records = header['records']
    for identifier in _capture_references(removed,records)-_capture_references(remaining,records):
        del header['records'][identifier]
        del header['input_paths'][identifier]
    row.pop('content_review')
    if 'vm_content_authority' not in after:
        before.pop('vm_content_authority',None)


def _prepare_control_copy(check_name, case, source, destination):
    header,captures,blobs=load_bundle(source,check_name)
    copyroot = destination/'bundle'
    copyroot.mkdir()
    target = copyroot/source.name
    shutil.copyfile(source,target)
    for name in header['files']:
        path = _relative(copyroot,name)
        path.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(_relative(source.parent,name),path)
    if case in PARENT_READER_CONTROLS:
        _plant_parent_reader_control(copyroot,header,case)
        _refresh_copy(copyroot,header,target)
        return target
    if case=='reconciliation-second-semantic-missing':
        _remove_notice_judgment(header,'BET-2483')
        _refresh_copy(copyroot,header,target)
        return target
    if case in PROFILE_CONTROLS+COLLECTION_CONTROLS:
        _plant_collection_control(copyroot,header,case)
        if case in COLLECTION_CONTROLS:
            _save_json(target,header)
        else:
            _refresh_copy(copyroot,header,target)
        return target
    if case in FULL_SUITE_CONTROLS or case=='source-field-relabelled-h':
        _plant_full_suite_control(copyroot,header,case)
        _refresh_copy(copyroot,header,target)
        return target
    if case in MEASUREMENT_CONTROLS:
        _plant_measurement_control(copyroot,header,case)
        _refresh_copy(copyroot,header,target)
        return target
    if case in VM_K1_CONTROLS+VM_K2_CONTROLS:
        _plant_vm_control(copyroot,header,case)
        _refresh_copy(copyroot,header,target)
        if case=='vm-root-wrong-hash':
            _tamper_vm_root(copyroot,header)
        return target
    if case=='new-port-raw-missing':
        # The recipe still reads H's report; only its raw-root binding is withheld from the authenticator.
        header['raw'].pop('port_report',None)
        _save_json(target,header)
        return target
    before = collect_bundle(header,captures,blobs)
    if case in set(COMMON_FAILURES)-{'short-count'}:
        if check_name=='k1':
            identifier=header['executions']['candidate']['UNIT/UT1'][0] if case=='empty-output' else \
                       header['executions']['candidate'][next(k for k in header['executions']['candidate'] if k.startswith('BEHAVIOR/'))][0]
        else:
            identifier=next(name for name,capture in captures.items() if capture['stdout'].strip())
        first=header['records'][identifier]
        directory = _relative(copyroot,first['path'])
        if case=='missing-file':
            (directory/'record.json').unlink()
        elif case=='empty-output':
            (directory/first['output']).write_bytes(b'')
        elif case=='silent-zero':
            (directory/first['output']).write_bytes(b'')
            (directory/'stderr.txt').write_bytes(b'')
            (directory/'status.txt').write_bytes(b'0\n')
            record_path = directory/'record.json'
            record = _json(_bytes(record_path))
            record['exit']=0
            _save_json(record_path,record)
        elif case in ('skipped-one','skipped-all'):
            directories = [first] if case=='skipped-one' else header['records'].values()
            for descriptor in directories:
                path = _relative(copyroot,descriptor['path'])/'record.json'
                record = _json(_bytes(path))
                record['status']='skipped'
                _save_json(path,record)
    else:
        expected = (_bundle_expected(header) if check_name=='k2' and (case.startswith('consumer-') or
                                                                       case in VM_MEMBER_CONTROLS) else None)
        after = plant_fault(check_name,case,before,expected)
        if check_name=='k2' and case in VM_MEMBER_CONTROLS:
            _plant_vm_content_review(copyroot,header,before,after)
            _drop_vm_content_review(header,before,after)
        _plant_captured_facts(copyroot,header,before,after)
    _refresh_copy(copyroot,header,target)
    return target


def mutate_bundle(check_name, case, bundle_path, out, om1_gate_pin=None):
    """check.py mutate: preflight, plant and run the SAME validator. om1_gate_pin, the --om1-gate-pin file, goes to
    both validator runs unchanged, and run_validator records its hash with each run's inputs."""
    if case not in _known_cases(check_name):
        print('READ ERROR unknown case '+case)
        return 2
    if case.startswith('consumer-'):
        raise RecordError('external reviewed typed/prose/symbol binding required for '+case)
    source=Path(bundle_path).resolve()
    destination=Path(out).resolve()
    destination.mkdir(parents=True,exist_ok=False)
    executable=[sys.executable,str(Path(__file__).resolve()),check_name]
    pinned=[]
    if om1_gate_pin is not None:
        pinned=[Path(om1_gate_pin).resolve()]
        executable+=['--om1-gate-pin',str(pinned[0])]
    executable.append('--bundle')
    try:
        # A pre-existing failure must not be credited to an unapplied fault.
        source_status=run_validator(executable+[str(source)],destination/'source-validator',inputs=[source]+pinned)
        read_record(destination/'source-validator','execution')
        if source_status!=0:
            raise RecordError('source bundle is not PASS; see source-validator/stdout.txt')
        target=_prepare_control_copy(check_name,case,source,destination)
    except (RecordError,OSError,ValueError,TypeError,KeyError,IndexError,StopIteration) as exc:
        reason=exc.reason if isinstance(exc,RecordError) else str(exc)
        _save_json(destination/'preparation.json',dict(case=case,planted_validator_invoked=False,state='setup',reason=reason))
        print('MUTATION PREPARATION ERROR '+reason)
        return 2
    status=run_validator(executable+[str(target)],destination,inputs=[target]+pinned)
    print(case+': '+_text(_bytes(destination/'stdout.txt'),'stdout'),end='')
    return status


def main(argv=None):
    global VM_OM1_LOADED
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command',required=True)
    pin_help = ("the private OM-1 gate pin (the kit's vm/om1-gate.json); gate_options and direct_runs are loaded from it "
                "only after its SHA-256 equals VM_OM1_GATE['sha256']")
    for name in ('k1','k2','k3','k4'):
        command = sub.add_parser(name)
        command.add_argument('--bundle',required=True)
        command.add_argument('--om1-gate-pin',help=pin_help)
    mutate = sub.add_parser('mutate')
    mutate.add_argument('--check',choices=('k1','k2','k3','k4'),required=True)
    mutate.add_argument('--case',required=True)
    mutate.add_argument('--bundle',required=True)
    mutate.add_argument('--out',required=True)
    mutate.add_argument('--om1-gate-pin',help=pin_help)
    r1 = sub.add_parser('r1')
    r1.add_argument('--records',required=True)
    r1.add_argument('--role',choices=('baseline','candidate'),required=True)
    r1.add_argument('--head',required=True)
    r1.add_argument('--plant',choices=('missing-file','empty','silence','partial','skipped'))
    r1.add_argument('--without')
    r1.add_argument('--om1-gate-pin',help=pin_help)
    consumer = sub.add_parser('consumer-packet',help='Validate authenticated BEFORE/AFTER raw JUnit observations',
                              description='seal8 is historical diagnostic input; seal9 is the architect-designated '
                              'successor; seal10 is the seal-10 input; seal11, with --seal, is the seal-11 input; '
                              'seal12, with --seal, is the seal-12 input (--carry names its reviewed final consumer head); '
                              'explicitly select seal13, with --seal, for the current seal-13 input. '
                              'Selecting a profile accepts no runtime claim.')
    consumer.add_argument('--profile',choices=tuple(CONSUMER_PROFILES),default='seal8',
                          help='Descriptor, seal, binary-provenance and assertion-site rules (default: seal8; never inferred)')
    for name in ('packet','rosters','supplement','bundle'):
        consumer.add_argument('--'+name,required=True)
    consumer.add_argument('--before-base',default=_CONSUMER_MISSING,help='Override the selected profile BEFORE commit')
    consumer.add_argument('--after-head',default=_CONSUMER_MISSING,help='Override the selected profile AFTER commit')
    consumer.add_argument('--producer-sha',default=F)
    consumer.add_argument('--packet-sha256',default=_CONSUMER_MISSING,help='Override only the selected packet SHA-256')
    consumer.add_argument('--packet-bytes',type=int,default=_CONSUMER_MISSING,help='Override only the selected packet size')
    consumer.add_argument('--seal',help='The seal11, seal12 or seal13 seal archive holding seal.json and both stage '
                          'parameters (required by seal11, seal12 and seal13, refused by every other profile)')
    consumer.add_argument('--seal-sha256',default=_CONSUMER_MISSING,help='Override only the selected seal archive SHA-256')
    consumer.add_argument('--seal-bytes',type=int,default=_CONSUMER_MISSING,help='Override only the selected seal archive size')
    consumer.add_argument('--carry',help='The seal12 reviewed carry record that lets an accepted report name the final '
                          'consumer head (read only by seal12, and never parsed)')
    consumer.add_argument('--carry-sha256',default=_CONSUMER_MISSING,help='Override only the selected carry record SHA-256')
    consumer.add_argument('--carry-bytes',type=int,default=_CONSUMER_MISSING,help='Override only the selected carry record size')
    consumer.add_argument('--out')
    args = parser.parse_args(argv)
    try:
        if getattr(args,'om1_gate_pin',None) is not None:
            # BET-790's decision 07eb541d: refused before any bundle or record is read.
            VM_OM1_LOADED = load_vm_om1_gate(args.om1_gate_pin)
        if args.command in ('k1','k2','k3','k4'):
            return _emit_validation(args.bundle,args.command)
        if args.command=='mutate':
            return mutate_bundle(args.check,args.case,args.bundle,args.out,args.om1_gate_pin)
        if args.command=='consumer-packet':
            report = validate_consumer_packet(args.packet,args.rosters,args.supplement,args.bundle,
                                             before_base=args.before_base,after_head=args.after_head,
                                             producer_sha=args.producer_sha,out_dir=args.out,
                                             packet_sha256=args.packet_sha256,packet_bytes=args.packet_bytes,
                                             profile=args.profile,seal_path=args.seal,seal_sha256=args.seal_sha256,
                                             seal_bytes=args.seal_bytes,carry_path=args.carry,
                                             carry_sha256=args.carry_sha256,carry_bytes=args.carry_bytes)
            print(json.dumps(report,indent=2,sort_keys=True))
            return report['exit_code']
        path = Path(args.records)/'k1.json'
        if not path.is_file():
            profile = collect_profile(args.records)
            print('READ ERROR setup '+(profile['reason'] or 'missing authenticated k1.json'))
            return 2
        header,captures,blobs = load_bundle(path,'k1')
        expected = _bundle_expected(header)
        if header['scope'] not in (args.role,'pair'):
            raise RecordError('binding R1 role '+args.role)
        if args.head!=(B if args.role=='baseline' else header['identities']['candidate']['H']):
            raise RecordError('binding head')
        facts = collect_bundle(header,captures,blobs)
        profile = facts['profiles'][args.role]
        if args.plant:
            profile = plant_fault('r1',args.plant,profile)
        if args.without:
            profile = plant_fault('r1','without='+args.without,profile)
        status,text = r1_report(profile,expected)
        print(text,end='')
        return status
    except READ_ERRORS as exc:
        print('READ ERROR '+(exc.reason if isinstance(exc,RecordError) else str(exc)))
        return 2


if __name__=='__main__':
    sys.exit(main())
