"""Release-evidence validator contract tests of BET-2522.

Run from test-suite/ as

    python3 -m unittest -v misc.rocqchk_release.test_check

The tests hold k1's inventories, behaviour oracle, support runs, source maps and mutants; k2's content,
carriage, review, parent-reader and consumer evidence; k3's publication and production observations; and
k4's register-delivery boundary. They prove predicate behavior, not a current release result.

Fixtures are authentic captures or identified public excerpts/projections, listed with their own bytes/hash,
complete private source hash and extraction/omission provenance in fixtures/MANIFEST.tsv. Full originals
stay in the private immutable evidence artifacts. Inventory extractions identify F, B, O, kit v7 or plan v32.
Clearly labelled inert count/protocol states are constructed in tests, never stored as captured output and
never counted as release evidence (BET-2522 decisions 7c5a11dd and 8ba11391). No checker observation is
invented. A captured <name>.log is stored as <name>.log.txt because the misc harness removes *.log.
Contract tests use inert inputs to exercise predicates and CLI refusal boundaries. Release checks require
complete authenticated native records; inert inputs never count as measured evidence.

Public CI versus private authority: this tree holds the three reviewed public projections of the catalog originals
(fixtures/catalog/*.public.json) and static inventories, never an original. The test suite runs without
private files or credentials. check() gives each test its own fresh module instance with the public catalog
context injected through mock.patch.object; production_check() and every subprocess CLI call keep the original
authority pins and refuse absent, changed or projected originals.

The interface of check.py that these tests fix (one owner function per rule):

  manifest(name) -> list of keys, in manifest order
  validate_inventory(name, observed_keys) -> list of findings ([] = exact identity set); a finding names each
      missing, duplicate and unexpected key
      names: cyclic-literal (139 ids), cyclic-strict (136), behavior-cyclic (31), behavior (137),
      case-table-245 (622 run names), case-table-243 (654), lazy-full (283), lazy-common (106),
      unit-marshalScan (10), diff (1), python-judges (14), honest-fixtures (15), compare (532), forge (9),
      support-records (268), support:<script>, support-scripts (5), support-fixed-log (27), support-checker (241),
      kernel-bug-pairs (3), consumer:<check> (35, 1, 18, 8), consumer-misc-logs (9), vo_relevance-files (4),
      source-paths (historical F-only 44, retained for the original content census),
      source-kept-paths (97), known-source-paths (116, including 2 dropped and 17 EQ)
      keys: cyclic ids and run names as F prints them; lazyopaque rows "group/selection/mutation/jJ/debug";
      support records "script/id"
  behavior_verdict(population, outcome) -> (status, reason)
      population: "S1-S15", "o-honest", "o-object", "o-schema", "p", "t", "u" (the Common behavior oracle rows)
      outcome: {"exit": int or None, "signal": str or None, "timed_out": bool, "output": str or None,
                "compare_out": str or None, optional "diagnostic": str}
      A diagnostic-only value is a typed historical forge-row excerpt, never a reconstructed raw stream.
      status: "pass" or "fail"; reason names "exit 0", "fatal object refusal", "timeout", "signal",
      "stack overflow", "out of memory", "anomaly", "validation failed", "type error",
      "passing compare verdict" or "incomplete"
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
      parse_native_unit_log preserves full native labels; unit_suite_records/native_unit_findings apply the
      independent suite roster (MarshalScan UT prefixes versus full consumer names) and exact framework totals.
  parse_lazy_rows(text) -> lazyopaque target keys the log holds; lazy_log_verdict(text) -> (accepted, reason)
  parse_forge_rows(text) -> {row: {assertion: (exit, error or None)}}, assertions "reverted-chk Control",
      "reverted-chk Forge", "control", "base-chk"; forge_verdict(rows) -> (accepted, findings)
  parse_compare_log(text) -> {"ok": n, "skipped": n, "held": n}; compare_verdict(text) -> (accepted, reason)
  vo_relevance_files(stdout) -> the relative names of the FILE lines ("Init/Prelude.vo", ...)
  vo_relevance_verdict(x1_dir) -> (status, findings); x1_dir holds the X1 records run/ and compile/
  consumer_log_findings(check_name, text, make_exit=0) -> findings; _raw_row passes each UNIT row's recorded
      Make exit here and to native_unit_findings (one capture, or the row's one make capture; else ambiguous).
  validate_support_runs(facts, expected) -> findings; facts is the normalized k1 core input below.
  support_script_findings(script, text) -> findings of native misc framework TESTING/SUCCESS/script-Ok rows.
      Framework summaries alone never assert that per-invocation retention exists.
  honest_include_findings(key, module, captures, text, expected) and name_library_probe_findings(key, probe,
      captures, text, expected) -> findings: the raw SUPPORT rules of B's private-include honest controls (one
      `rocq c` and one `rocqchk -norec PI.<M>` record, exit 0) and of lib.sh's name_library refuse probes. Both
      honest invocations uniquely map -R <d> PI to the compiler source directory under their recorded cwd; paths
      are compared lexically, without using the validator's filesystem. Each rule refuses an expectation it does
      not know. Other checker support rows read the row's one rocqchk record.
  compare_run_keys(text) -> ordered held-assertion keys; compare_run_kinds(text) -> {key: kind}.
      A native forgeries challenge-compile guard is not a comparator execution. A collection's _raw_row calls
      share one cache, so the 532 CMP rows compute the held-key Counter and verdict once per distinct text.
  r1_stdout_problems(text, role, expected) -> findings of identity, exact ordered keys/counts or unsolicited
      stdout; role is baseline (1393) or candidate (2486).
  HARNESS_PATHS; INHERITED_RESOLUTION {path: "EQ"|"ADAPT"}.
  validate_path_map(facts, expected), validate_inherited_resolution(facts, expected),
      validate_hunk_map(facts, expected), validate_port_hunks(facts, expected) -> findings.
      Inputs are the typed source_map_inputs shape, not files. source_hunk_census() binds immutable O..F/O..G
      hunks and 17 EQ paths, retaining the two explicit drops. The kept evidence map has 114 paths plus all
      candidate/conflict/harness discoveries. Interfaces are build/API; prose needs per-sentence review.
      Candidate targets, new G-only reaching rows and reviews in these tests are strict synthetic records,
      labelled INERT, never claimed C measurements, source audits or approvals.
  MUTANT_BINDINGS {mutant: {"red": [ids], "kind": "runtime"|"compile"}} has 76 identities;
      validate_mutant_inventory(bindings) checks each exact required-red set and kind. The 30 crafted mutants
      use qualified crafted/<case> or crafted/<UT-group>:<row> identities. mutant_assertion_red(key,capture,kind)
      shares the real native collector's rule; a summary-only, missing or setup-failed case is never red.
      mutant_red_verdict(mutant, job_dir, head) -> (status, reason), status the first that holds of "binding"
      (records of another head, or of another mutant's patch under inputs/), "setup" (the mutant not applied
      cleanly or not built), "missing-case" (a required red id not run), "not-red" (a required red id passes),
      else "red"
  profile_verdict(facts) -> the collect_profile result shape; stages setup/compile/forge/readback/reference
      failures take precedence over behaviour assertions and produce no defect rows.
  r1_report(facts, expected) -> (exit, complete stdout); the raw CLI calls this same owner AFTER authentication.
      facts holds bindings, role, stages [{name,status,reason}], rows [{key,path,kind,status,reason}].
      kind is behavior or regression; row status is ok or fail. Exact keys/order are frozen in r1_required.
      Setup returns (2, "READ ERROR setup <stage>: <reason>\\n"); binding failures name the mismatched field.
      behavior_execution(key, capture) -> (setup stage or None, passed, reason) is the behavior row the raw
      collector uses: a process/outcome exit 126 or 127 is a setup stage, while timeouts and signals stay verdicts.
      Raw collection uses separate baseline/candidate identities and pre-build/post-build phases. A 1393-key
      baseline collection is not full k1 evidence; pure INERT role-policy rows below prove no actual executions.
  validate_r1_rows(facts, expected), validate_baseline_pair(baseline, candidate, expected) -> findings.
      All-pass B runs report exit0 but fail the required paired negative control. Preserved failures are not it.
  plant_fault("r1", state, facts) shares the real --plant helper: change the first row to fail/reason=state.
      "without=checker/marshalScan.ml" changes each bound row to fail/reason="without checker/marshalScan.ml".
      k1_control pins each semantic k1 plant's exact deciding change; raw-file plants stay at the raw reader.
  validate_mutant_red(facts, expected) -> findings; facts holds bindings{name,head,patch_sha256},
      stages[{name,status}], results[{id,status,failure_kind,assertion,reason}]. expected supplies independent
      name/head/patch/kind/required_red. Runtime red means every required behavior assertion failed AFTER all
      setup/apply/build stages succeeded. Only stock-signature permits type-compatibility compile failures
      at BOTH EXT/compile and UT10; missing tools/dependencies are setup, not its red proof.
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
  plant_fault(check_name, case, facts, expected=None) -> a changed deep copy; leaves facts untouched, plants
      exactly the named semantic fault, raises ValueError naming an unknown case. Consumer controls require
      independent expected assertion sources. The real mutator shares this helper after raw reading;
      raw-file faults remain the shared reader's responsibility.
  native_carriage_verdict(text, exit, member, target, target_name) -> (classification, findings), classification
      "positive" (exact carried-exact/carried-rewritten/carried-rebased at integer exit 0), "non-positive"
      (merged-then-edited/3), "diagnostic" (not-carried/1, conflicted/1) or "operational" with native-* findings.
      The pinned envelope is exactly repo rocq, revision "<member> @ <member[:12]>", notes, one check naming
      target_name and commit target, and problems present as []. Exit 3 is never positive.
      native_carriage_capture(capture, member, target, target_name) -> (classification, findings, text, exit) requires
      the canonical knives release --repo rocq --series 9.2 members TARGET --carries MEMBER --json command.
      Its absolute argv[0] is the same path record.inputs and inputs_after measure at the frozen knives digest;
      a binary_sha256 label or another input named knives cannot replace that measurement. Only the actual
      stdout.txt may supply the report. native_carriage_verdict still owns native JSON/spelling/status.
      authenticate_native_carriage(raw, captures, facts, expected) binds the 37 B/C parent reports, H's own report
      (raw port_report, through authenticate_port_carriage) and optional separate F/G probes (raw original_probes) to
      carriage.{baseline,candidate}.reports, new_ports [{member, text, exit}] and original_probes [{member, text, exit}].
      A normalized H positive without its authenticated raw report is new-port-raw-missing.
  k2 normalized item shapes (plan v40 k2 items 1-4, 8, 9; strict synthetic INERT records, no captured H/C exists):
      baseline_content {B, comparison_base O, direct_read, censuses [{original F|G, source_paths, dropped_paths,
      blob_census}]} against both pinned B ls-tree reads; provenance {subject, kind, anchor H, originals [F, G],
      evidence including H/F/G, hunk_maps {F: 44, G: 63 incl. 2 dropped-by-resolution}, release_resolution items 1-6
      of BET-2483 plan v28, legacy_exclusions {F|G: {base O, paths including indmerge.ml(i)}}, sole_active_member H,
      exclusions [F, G], untouched [bet-2469/base, F, bet-2483/base, G], review}; C parents are B's 37 then H only;
      cross_family_review adds completion_envelope {requested, served, fallback}, ports [F, G], release_resolution,
      the applicability identities/receipt and both mappings; comparison decisions are unique nonempty strings.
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
  reader_labels() -> labels semantically read by the active pinned readers: v60 k1/k2/k4/k5 and v61 root k3.
  parent_record_labels(text) -> labels outside fenced output in BET-790 records, preserving repeats.
  read_record(path, "reader") -> authenticated reader transport metadata; unlike kind "tool", exits
      0 through 3 are retained for the semantic reader predicate. Empty/missing/malformed/partial records
      and stream/hash contradictions still fail before this function returns.
  parent_reader_verdict(name, facts, expected_head, carry=None) -> (status, findings), status
      "pass", "carried" or "fail". facts includes observed head/argv/exit/stdout/reader_sha256 and
      provenance_owners_sha256 (the authenticated --provenance-owner-sessions input digest), not a path.
      parent_reader_identity_findings(name, facts) is its one pin rule: v60 bet790_reads.py for k1/k2/k4/k5,
      v61 bet790_reads_r3_v61.py for k3 with the pinned owner input distinct from ledger --owner-sessions.
      reader_invocation_index(argv) accepts only SCRIPT, python3 SCRIPT and prlimit --as=2147483648
      python3 SCRIPT; the "reader" parser digests exactly that invoked path under record cwd.
  validate_parent_reader_runs(facts, expected) -> findings; exact k1-k5 roster, per-reader pins and bindings.
  consumer_keys(proposed_roster, existing_roster, supplement_roster=None) -> {"proposed": [key], "existing": [key]}.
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
  authenticate_consumer_group(group, collected, native, collection_lines, normalized_rows, cases) -> matched
      case keys: the raw consumer authenticator's parsed-row join; collection_lines is a Counter, native is
      parsed JUnit rows and normalized_rows is a duplicate-checked case_id index. Missing normalized rows raise
      RecordError, not StopIteration; duplicate JUnit and missing/duplicate collected identities still fail.
  published_identity_findings(commit, tag, tag_refs, branch_ref, expected) -> findings;
      expected {"A", "tree", "parents", "branch", "tag"}, ordered parents and annotated unsigned tag required.
  validate_published_identity(facts, expected) also compares published tree/parents with accepted_c
      {C, C_tree, C_parents, whole_suite_receipt}, which must bind the independently expected S_acc receipt.
  current_image_findings(entry_path, A, H) -> findings; the public projection preserves the observed
      digest/status/built_from.rocq values and the source hash, never an invented current image.
  proposed_k11_findings(reader_facts, expected) -> findings; plain --closed/--results-file PASS/0 only,
      never --pending. Reader transport is authenticated upstream, then this predicate checks its facts.
  validate_publication_transition(before, after, expected) -> findings. k3 consumes these normalized
      publication/readback records. It checks preserved identities, actual API request fields, allowed
      writes, confirmation/readback receipts and closing/post-close ordering; it generates no action,
      command or instruction string. The named publication tests cover the plan's full state table.
      Closing results stay at M or at a source descendant with merge_ancestry {ancestor M, descendant,
      is_ancestor true} and branch_currency {branch, head, current true}; original_reconciliation_required
      is {BET-2469: true, BET-2483: true}.
  validate_original_issue_reconciliation(facts, expected) -> findings over reconciliation {BET-2469: receipt,
      BET-2483: receipt}; reconciliation_notice_findings(child, receipt, expected) is the per-child owner. A
      receipt holds comment (the native Dispatch API response, including author and mentions), body_sha256,
      comment_sha256, original_pr, port_pr, publication (record.py argv/cwd/exit/stdout/inputs of the
      completion command), image_observation {sha256, status, digest, built_from, authoritative_branch} and
      semantic_check. Each finding reads '<code> <child>: <detail>'. _rebind_notice is the plant helper.
      notice_publication_findings(child, publication, comment) binds `dispatch comment --issue CHILD` or
      `dispatch edit-comment --comment ID`, its one body argument and returned comment ID. Native parsers
      "notice-judgment" (author from /comment/author, never the body block) and "notice-publication" feed it.
  delivery_snapshot(text, row_bindings) -> [{row_id, defect_cell_id, fix_cell_id, primary, cells}],
      cells maps the canonical seven column names to their exact untrimmed contents.
  delivery_row_findings(rows) -> findings; counts and identities, markers and protected cells of the exact
      three-row roster. The protected cells are check.DELIVERY_PROTECTED, derived once from the pinned v1268
      register excerpt and the plan's pinned values, never a caller input. validate_delivery_rows calls this
      same owner before the reader rule.
  delivery_control_ids() -> the complete frozen 46-control ID set (8 x 3 + 22).
  delivery_children_findings(bytes) -> findings; exact ordered LF-terminated BET-2469, BET-2483, BET-2522 file.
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
  k1 normalized inputs: bindings, inventories{name:[keys]}, profiles{baseline,candidate}, support{baseline,
      candidate}, unit and source_map. The pure owners consume the same normalized values the real raw
      collectors produce. inert_k1/inert_support/source_map_inputs specify their fields; they are never CLI
      bundle formats. k1_expected is independent of observations, including frozen rosters and source hunks.
  v32 audit_historical_entries(raw_bytes, pinned_sha256) -> exact entries[{branch,published_identifier,
      missing_sha,problem,finding}], authenticating the immutable source before deriving its one-to-one set.
      Invalid bytes/digest/population raise RecordError. No hand-maintained allowlist, prefix-only check or
      set-dedup conversion replaces exact full problem/finding/subject comparison.
  audit_item_verdict(facts, expected) -> (accepted, findings, report_lines). facts is audit_facts: actual
      native report/exit plus normalized execution/read state. expected is audit_expected, with independently
      protected branches/commits/PRs and source-derived entries. The existing k2 audit/resolution owner calls
      this predicate and separately enforces resolution/false-parent guards. report_lines preserve every
      problem/finding/subject/note/branch and optional-field absence as test_audit_and_resolution_guard fixes.
      The bounded positive reports "known historical problems: 39", not a clean audit or full k2 pass.
      Additional inventory names: audit-historical-problems (full lines), audit-historical-findings (each
      complete native finding serialized with json.dumps(..., sort_keys=True)), 39 each.

  Plan v40 source-catalog contracts (static identity checks, not runtime judgments):
  expanded_roster(role) -> ordered full row dictionaries from the authenticated B1393/C2486 source.
      role is baseline|candidate; another role raises ValueError. Required source reads use RecordError,
      including missing or changed bytes; no old950/1485 fallback is allowed.
  r1_required(role) -> the same catalog's ordered {key,path,kind} projection.
  validate_expanded_roster(role, rows) -> findings; compare ordered key/path/kind/stage/runtime_profile.
      Inputs are INERT normalized row identities, not native capture records. Missing, duplicate, unexpected,
      reordered and mistyped rows fail, naming the affected key/field; bad roles name the role.
  manifest names original-assertions, original-assertions:BET-2469 and original-assertions:BET-2483
      -> ordered issue/case_id strings from the original kit inventories (601/151/450).
  original_assertion_targets() -> ordered full rows of the authenticated target-map source.
  validate_original_assertion_map(rows) -> findings; preserve issue/case_id, original_inventory_line,
      original_judgment_key and ordered expanded_assertions {key,stage,runtime_profile}, plus source metadata.
      Every target resolves in the frozen candidate roster. Findings name the original and affected target
      or field. Empty/non-list/non-object inputs fail, never supply an empty successful population.
      This checks source identity/map integrity only, not native predicate success or applicability.
  Catalog authority: CATALOG_ORIGINALS pins the COMPLETE private originals' bytes and SHA-256 at their logical
      catalog/ paths. CATALOG_FIXTURES is empty unless a test sets it on its own module instance to map each
      logical original to its public projection and that projection's OWN bytes/SHA-256. A damaged projection
      never falls back to the original path, and a projected or damaged file at an original's path is refused.
  bundle_identities(header) also requires every baseline/candidate image to equal the frozen primary-runtime
      digest PRIMARY_IMAGE (binding <role> image), beside the OCaml 4.14.2 rule. The identity wire has no
      word-size or tag-limit field, so a claim of one is an unexpected identity field.
      These identity checks do not measure native word size or tag limit; native profile enforcement is a
      separate required check.
  Plan v40 native collection contracts:
  k1/k2/k3 retain schema_version 1 and require collection_contract bet2522-release-v2, with closed
      collection/phase/profile fields. Historical raw-record identity tests retain their original grammar.
  identities.<phase>.build_profiles selects actual focused-developer, complete-suite-developer or
      release-install builds. Entries contain exactly recipe_source, runtime_identity, build_identity_record
      and nonempty binary_sha256. Common source/test/image/tree/parents come only from that phase.
      Setup bindings contain no future binary map; the measured post-build record and native stages must agree.
  full_suite_run, when present, is exactly {record,receipt,inventory}; each immutable descriptor is exactly
      {ref,sha256}. Baseline-only collections claim none. validate_full_suite owns semantic validation.
  v2 input_paths is {capture_id:{original_path:retained_path}}. Each capture owns an exact input index;
      profile Jobs may use identical /w paths with different bytes. Flat v1 indexes cannot select v2 evidence.
  Native placement/original/applicability owners (plan v40):
  cyclic_placement_findings(key, captures, cache=None) -> findings; _raw_row/collect_execution_profile
      call this same owner. It reads the existing authenticated nested sidecars, including every singleton,
      checks the frozen table and exact Spec command, and calls the actual sealed native judge. C6-linear
      remains derived. _capture_value/capture_leaf/plant_capture_leaf share parser cyclic-placements.
  cyclic_source_findings(roster, mapping) -> independent table-to-roster/original completeness findings.
  original_assertion_projection(profile) -> two child-qualified lists, preserving native judgment values,
      source predicates, adaptations and all ordered memberships rather than only names or scalar counts.
  validate_original_assertions(facts, expected) -> source-map, raw-judgment and applicability findings.
  validate_composition_applicability(facts, expected) -> exact selected-receipt, independent native author,
      completion-before-judgment and H/C/source/build/test/map/roster findings. k2 item 8 calls the same owner.
      authenticate_composition_applicability obtains the author and chronology from an attributed native
      Dispatch comment, not labels in its block. k2 also authenticates its standing tester k1 selection.
      All new successful unit inputs are explicitly INERT native-shape examples, not runtime evidence.
  Full-suite owner (plan v40):
  validate_full_suite(facts, expected) -> findings of the exact-C receipt, frozen Make-derived inventory,
      per-target primary/companion completions, immutable source/test/config/build/output bindings, native
      command/report/Utest outcomes, omissions and terminal Job state. k1 and k2 call this same owner.
  authenticate_full_suite reads only existing authenticated captures and retained files; normalized full_suite
      cannot be supplied as evidence. Empty successful checker logs remain legal with bound CHECK stage proof.
  full_suite_inputs/full_suite_native_bundle construct strict synthetic declared-record examples because the
      complete-C inventory, whole-suite receipt and its producer do not yet exist. They claim no release PASS.
      Their synthetic source/tests manifests carry computed Git commit/tree/blob proofs and native-format tar
      archives; aggregate k1/k2 helpers bind focused literal heads to those proofs, while focused tests keep them.
      Rebinding is restricted to declared identity slots and native carriage identity fields. Fixture predicates,
      expected blocks, raw-output descriptors, prose, byte strings and capture names remain unchanged.
      test_full_suite_native_controls uses the same native mutation inverse as the k1 CLI, not a new input mode.
      S_impl stays historical; a distinct S_acc requires a newly bound independent exact-hash judgment.
"""
import ast
import base64
import collections
import contextlib
import copy
import csv
import gzip
import hashlib
import importlib.util
import io
import itertools
import json
import math
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import types
import unittest
from unittest import mock
from pathlib import Path
import xml.etree.ElementTree as ET
import zlib

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"
TEST_SUITE = HERE.parent.parent
CHECK_PY = HERE / "check.py"
AUDITED_MAP = "audited-reaching-map/audited-reaching-map.json"

B = "a21277fb70e55ae59fa6df524377bce8befcedb1"
BT = "f8fd3e66140972109d3083500d2733966f8e3bb1"
O = "07e45e36f6e9966faa88bcc16fa5a1bd7bc34b72"
F = "f89a66dc2071a95fcac37358103271d32f099b9d"
G = "4c6ca87e1a0d1c372d410747d8f139cdfbf3a98b"
DROPPED_PATHS = ("checker/loadRefusal.ml", "checker/loadRefusal.mli")
MUTANT_BASE = "40866649c939a9eba4027031ee2aba353107e5c3"
N_AT_B = 1393
N_AT_H = 2486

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
ADAPT_PATHS = ("checker/checkLibrary.ml", "checker/checkNames.ml", "checker/checkNames.mli",
               "checker/checkWorkers.ml", "checker/coqchk_main.ml", "checker/mod_checking.ml",
               "checker/mod_checking.mli")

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


# Plan 685-710, 772-871, 988-1022. These are identities, not captured result records.
V60_SHA256 = "98a7121b83d9223acba841f36b2231df82f809d0dceaadba7417a78538d19e5f"
# Plan v40 lines 1506-1507: the separately staged root-R3 reader and its explicit provenance-owner input.
V61_SHA256 = "ba3941738bb91bd70a5e02576a5b99473c729ab8aaf3cd66604401556765dd7e"
R3_OWNERS_SHA256 = "1be49b91fdc1776c124f3a311dbb33a8268ef6efa277fc9157a15073aed7529d"
K7_SHA256 = "7b1ceca0fd68502f0dcd6c0f6d9993b3fcfc10509f174cdd08a19a76427704a9"
DELIVERY_SHA256 = "1328f78dd0b63df3a4aaf59ff8d668ba730abe551d4203a04332f6d3140c6bf3"
# Plan v40 lines 1513 and 1517: the pinned protected-field snapshot BET-783/spec@v1268, 1,026,401 bytes.
REGISTER_SHA256 = "ff0ca964a10ff7b199ef1a15865609d619492443c288479f19feb0345f7c11a1"
# The earlier v1240 two-row snapshot is historical provenance only, never a current k4 identity.
V1240_REGISTER_SHA256 = "c757b6d9b63e5c611cecf440d537381ae91f6818c8a0f6e8cc12bf308c8d90fb"
# Plan v40 lines 1583-1587: full archive member sizes/hashes, exit and last line of the three inert k7 runs.
K7_READER_OUTPUTS = {
    "selected-delivery-positive": (
        (4147, "ca0bfaab03ac2d1762f595d2a91dc66b644b63c119ab6d20d1ede25d6384ee27"),
        (1413, "e26499dc24acba98ee092e48e882fb25d93c19fe78f4b85ef2c8d2be3ef11c24"), 0, "PASS"),
    "delivery-child-record-still-required": (
        (4213, "df62c925e84bc8aa066166fec0f6e18c031e4ace7630e89a82181024f69efab4"),
        (1583, "b3133d878f769e71931d2ea2091943015be122b520279595143cb6730e439790"), 1,
        "FAIL BET-2522: R7 new defects absent in body file"),
    "selection-empty-read-error": (
        (146, "63b14a45f3daebe9f606dafa44845450a4d862516f144aa6bfbc8d2aa2c286bb"),
        (1648, "2d94ddcf0704b1001ffa16cd005d9cbff032e612be55a463e30e6d5e0934ae7c"), 2,
        "READ ERROR delivery children file")}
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
PROFILE_FAILURE_ROWS = ("profile-missing", "profile-wrong-recipe", "profile-wrong-binary", "profile-label-spoofed",
                        "profile-release-fallback", "profile-source-mismatch")
COLLECTION_FAILURE_ROWS = ("collection-contract-missing", "collection-contract-wrong", "collection-contract-label-only")
NATIVE_COLLECTION_FAILURE_ROWS = PROFILE_FAILURE_ROWS + COLLECTION_FAILURE_ROWS
CONSUMER_BASE = "ed21d78baba285a7770229b1fab704dce92d250a"
# Consumer-owned v1: BET-2533 comments 62829456-5b48-43b9-b781-863c280a370e (seven keys)
# and 3d3dd642-875d-400c-8a94-18f81f0f9e4e (the exact Boolean-valued absence object).
SCANNER_OBS_KEYS = ("schema_version", "case_id", "producer_sha", "consumer_sha", "harness_sha256",
                    "binary_sha256", "observations")
# Plan v40 lines 598-610: the negative native rows of the shared carriage matrix, planted on a normalized report.
NATIVE_CARRIAGE_FAILURE_ROWS = ("native-bare-alias", "native-positive-nonzero", "native-status-type",
                                "native-carriage-binding", "native-carriage-checks", "native-carriage-problems",
                                "native-unknown-verdict", "native-nonexistent-missing", "native-diagnostic-status")
K2_FAILURE_ROWS = COMMON_FAILURE_ROWS + (
    "comparison-missing", "comparison-blocking", "review-same-family", "review-model-missing",
    "review-wrong-head", "port-not-carried", "adapted-disposition-missing", "indmerge-present",
    "original-fix-direct-parent", "original-fix-direct-parent-pr26", "original-fix-direct-parent-pr27",
    "parent-missing", "parent-reordered", "unknown-carriage-shape",
    "audit-unreadable", "audit-no-github", "audit-new-problem", "audit-bet2522-finding",
    "parent-report-missing-baseline", "parent-report-missing-candidate",
    "parent-report-extra", "parent-report-duplicate", "parent-substituted", "rehearsal-target-substituted",
    "hidden-new-lost-hunk-same-exit3", "disposition-review-other-head", "disposition-review-other-diagnostic",
    "d2-comment-restored", "positive-without-baseline-positive-candidate") + NATIVE_CARRIAGE_FAILURE_ROWS
# Plan v40 line 552 and gap A9/A31: the frozen published-B target and BET-2483 plan-md@v28 (release resolution).
BASELINE_RELEASE = "release/9.2/2026-12-08-speed-8.1.4"
RESOLUTION_PLAN_SHA256 = "f16405e908077ac9700d3129e22b81de60b9896369653f4690666130d521ec41"
# The INERT unit-test release name of expected_bindings(); not a cut or published release.
INERT_RELEASE = "release/9.2/2099-01-01-speed-8.1.99"
# Plan v40 lines 1451, 1462 and 1485: two child-keyed notices; each control runs the SAME k3 validator.
RECONCILIATION_CONTROLS = (
    "reconciliation-missing-bet2469", "reconciliation-missing-bet2483", "reconciliation-port-labelled-pr26",
    "reconciliation-port-labelled-pr27", "reconciliation-second-notice-changed",
    "reconciliation-second-notice-deleted", "reconciliation-wrong-child", "reconciliation-wrong-notice",
    "reconciliation-second-semantic-missing")
NOTICE_INPUT_CONTROLS = ("notice-self-judged", "notice-image-input-missing", "notice-image-input-late",
                         "notice-image-input-wrong")
K3_FAILURE_ROWS = COMMON_FAILURE_ROWS + (
    "commit-unverified", "tag-wrong-target", "published-tree-not-accepted-c", "published-parents-not-accepted-c",
    "pointer-written-by-child", "handoff-missing") + RECONCILIATION_CONTROLS + NOTICE_INPUT_CONTROLS + (
    "image-not-current", "image-wrong-ancestry", "assessment-missing", "affected-lane-answer-missing",
    "member-tip-deleted", "digest-deleted")
# A control's exact deciding finding: its code and the one child receipt it invalidates. The second-notice
# controls plant on BET-2483 and keep BET-2469's notice unchanged; the notice-input controls plant on BET-2469.
CONTROL_FINDINGS = {
    "reconciliation-missing-bet2469": "reconciliation-missing BET-2469",
    "reconciliation-missing-bet2483": "reconciliation-missing BET-2483",
    "reconciliation-port-labelled-pr26": "port-labelled-original-pr BET-2469",
    "reconciliation-port-labelled-pr27": "port-labelled-original-pr BET-2483",
    "reconciliation-second-notice-changed": "reconciliation-notice-changed BET-2483",
    "reconciliation-second-notice-deleted": "reconciliation-notice-deleted BET-2483",
    "reconciliation-wrong-child": "reconciliation-wrong-child BET-2483",
    "reconciliation-wrong-notice": "reconciliation-wrong-notice BET-2483",
    "reconciliation-second-semantic-missing": "reconciliation-semantic-missing BET-2483",
    **{case: case + " BET-2469" for case in NOTICE_INPUT_CONTROLS}}
# Root R3 reader-identity controls of validate_parent_reader_runs (v61 for k3 only, v60 for the other four).
PARENT_READER_V61_CONTROLS = ("parent-reader-k3-v60", "parent-reader-v61-outside-k3",
                              "parent-reader-provenance-owners-missing", "parent-reader-provenance-owners-wrong")
K4_GLOBAL_CONTROLS = (
    "incomplete-roster", "normal-child-delivery-only", "reader-digest", "input-digest", "document-identity",
    "duplicate-row", "unexpected-row", "children-omits-delivery-child", "children-extra-key",
    "children-duplicate-key", "children-empty", "reader-fail-complete-roster", "reader-read-error",
    "body-read-no-pr-yet", "body-read-via-r7-comment", "body-read-line-missing") + COMMON_FAILURE_ROWS
K4_ROW_CONTROLS = ("remove-marker", "plain-link", "wrong-column", "primary-removed", "primary-substituted",
                   "changed-kind", "changed-owner", "changed-fixed")


def delivery_controls():
    """Plan v40 line 1579: the complete fixed 46-control ID set, 8 row prefixes x 3 stable rows + 22 globals."""
    return K4_GLOBAL_CONTROLS + tuple("%s-%s" % (case, row[0]) for row in DELIVERY_ROWS for case in K4_ROW_CONTROLS)


NO_REAL_CAPTURE = {
    "current-image": ("records/current-image/entry.yaml", "public projection of the authoritative current image"),
    "review-result-public": ("representative/D/D1-result.json", "approved public excerpt of a real Dispatch result"),
    "register-public": ("register/spec-v1268-rows.md", "approved public excerpts of v1268's three selected rows"),
    "x2-live-output": ("preedit/x2-corrected/reader/stdout.txt", "approved public excerpt of corrected X2"),
    "x3-pending-output": ("preedit/x3/stdout.txt", "approved public excerpt of X3's pending k11 output"),
    "k7-positive-output": ("delivery-reader/selected-delivery-positive/stdout.txt",
                           "approved public excerpt of the real k7 PASS output on inert inputs"),
    "k7-failure-output": ("delivery-reader/delivery-child-record-still-required/stdout.txt",
                          "approved public excerpt of the real k7 FAIL output on inert inputs"),
}


# Plan v40 lines 359-365: the COMPLETE private originals. Their names, sizes and hashes are public identities;
# the files are not, and check.CATALOG_ORIGINALS must pin exactly these.
ORIGINAL_AUTHORITY = {
    "expanded-release-baseline-v2.json":
        (375830, "5658ed5a636a62db7e7357830947f69f091bd3a693679adcc66d70500a292efc"),
    "expanded-release-candidate-v3.json":
        (769539, "ae18d22f30fae589a944869db11de6801b48c2166ef1830cee65cf700dd415e2"),
    "original-assertion-targets-v4.json":
        (936742, "dc21c5c3df410c307854cf0b102d6f38710baf1b4600ba75417bdbc8c0a644b0")}
# dispatch://BET-2522/comment/025add42-dd11-42b0-818a-d8f9d9d33502: the three accepted public-CI projections of
# those originals, each under its OWN size/hash. Only /runtime_profiles/0/image differs from its original.
PUBLIC_FIXTURES = {
    "expanded-release-baseline-v2.json":
        ("expanded-release-baseline-v2.public.json", 375733,
         "b07e4eb06f8dd69ee28545a1cf70e6a68b2127b85547a456759be9772f3630d9"),
    "expanded-release-candidate-v3.json":
        ("expanded-release-candidate-v3.public.json", 769442,
         "f1d12c0a6d3436d5bbcd05f8a5ff38600ca203522753ef063014bf1bd3e1181e"),
    "original-assertion-targets-v4.json":
        ("original-assertion-targets-v4.public.json", 936645,
         "4e3489cfb5d4952e2bf05fe3344ed26e93558cc32730728129922192093c12a3")}
# Static auxiliary source files, never private originals or runtime evidence.
STATIC_FIXTURES = {
    "placement-selector-completeness-v2.json":
        (160094, "1e718ca9111e6b22ade6199d6058cad6aa504e16ce7a2d5d39d0dcc92388a911"),
    "bet2469-kit-v7-inventory.tsv":
        (2815, "c6049ba7a629703b9551a59547dd9daa75b4ee38fdf7d9eaceb7dfafd5b42fc4"),
    "bet2483-kit-v17-inventory.tsv":
        (9075, "b5bd5b66c1e54735c4dfed83eab19e12c6c5e0848b8419caa1add4c1da3a42b3"),
    "bet2469-kit-v7-geninventory-h1-targets.py.txt":
        (1079, "db1ceda81eb8a92ea5f2d31a9a2f9c0796db41ffd42bdc7cd45b0f5274919207"),
    "bet2483-kit-v17-r1judge-h1-targets.py.txt":
        (2066, "bd2f7bf7f0514afa3cec13220c9f3f304e4447085f108fe13103a2a6ffa2282f")}
EXPANDED_ROSTER_FILES = {"baseline": "expanded-release-baseline-v2.json",
                         "candidate": "expanded-release-candidate-v3.json"}
ORIGINAL_INVENTORY_FILES = {"BET-2469": "bet2469-kit-v7-inventory.tsv",
                            "BET-2483": "bet2483-kit-v17-inventory.tsv"}
# Plan v40 line 367: the independently frozen primary runtime (digest, compiler, word size, tag limit).
PRIMARY_RUNTIME = {
    "id": "ocaml-4.14.2-64-tag245", "ocaml": "4.14.2", "word_size": 64,
    "last_non_constant_constructor_tag": 245,
    "image": "sha256:2106f3c76138bce327972a9941cf35aae1c7ab138bc1e86790bcdf66904f75c5"}
ROSTER_IDENTITY_FIELDS = ("key", "path", "kind", "stage", "runtime_profile")
CRAFTED_OUNIT_IDS = ("UT-namelen", "UT-handler", "UT-catch", "UT-cut", "UT-refusal", "UT-w1", "UT-w2")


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
        """Verify a fixture's own bytes/hash. A .gz used only for storage is decoded when the MANIFEST
        identifies its uncompressed contents; the original-source hash is provenance, never this hash."""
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

    def fresh_module(self):
        self.assertTrue(CHECK_PY.is_file(), "P1 red-first: the release evidence validator check.py is absent")
        spec = importlib.util.spec_from_file_location("rocqchk_release_check", CHECK_PY)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def public_catalog(self):
        """The explicit public-CI context: each logical original -> (its projection under FIXTURES, the projection's
        OWN bytes, its OWN SHA-256). No original identity appears in it."""
        return {"catalog/" + name: ("catalog/" + public, size, digest)
                for name, (public, size, digest) in PUBLIC_FIXTURES.items()}

    def check(self):
        """A fresh private module (not sys.modules) with the public-CI catalog context injected into THIS instance
        only, for the rest of the test. A subprocess CLI call never sees it."""
        module = self.fresh_module()
        patcher = mock.patch.object(module, "CATALOG_FIXTURES", self.public_catalog())
        patcher.start()
        self.addCleanup(patcher.stop)
        return module

    def production_check(self):
        """A fresh private module with the ordinary production globals: original authority pins, no fixture context."""
        module = self.fresh_module()
        self.assertEqual(module.CATALOG_FIXTURES, {})
        return module

    def run_production(self, check_py, *args):
        """The real CLI file in a fresh interpreter: nothing set in this process reaches it."""
        self.assertTrue(Path(check_py).is_file(), "P1 red-first: the release evidence validator check.py is absent")
        return subprocess.run([sys.executable, str(check_py)] + [str(a) for a in args], cwd=str(TEST_SUITE),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=1800)

    def run_check(self, *args):
        return self.run_production(CHECK_PY, *args)

    def native_proof_root(self, name):
        """Retain isolated raw-leaf proofs in the external Job's collected out/."""
        parent = TEST_SUITE.parent / "out"
        if parent.is_dir():
            return Path(tempfile.mkdtemp(prefix="native-validator-" + name + "-", dir=parent))
        return self.tmpdir()  # Ordinary CI still keeps the actual result on stdout.

    def invoke_native_validator(self, check, root, kind, suite="marshalScan_test", expected=None):
        """Call production leaf owners in a child; this is NOT a complete CLI release bundle."""
        script = root / "invoke.py"
        script.write_text(
            "import importlib.util,json,sys\n"
            "from pathlib import Path\n"
            "spec=importlib.util.spec_from_file_location('release_check',sys.argv[1])\n"
            "check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)\n"
            "capture=check.capture_from_record(Path(sys.argv[2]))\n"
            "kind,suite=sys.argv[3:5]\n"
            "if kind=='unit':\n"
            " findings=check.native_unit_findings(suite,capture['stdout'].decode(),capture['record']['exit'])\n"
            " status=1 if findings else 0\n"
            "elif kind=='setup':\n"
            " facts={'stages':[{'name':'forge','status':check.capture_leaf(capture,'status'),"
            "'reason':check.capture_leaf(capture,'reason')}],'rows':[]}\n"
            " result=check.profile_verdict(facts)\n"
            " status=2 if result['status']=='setup' else 0\n"
            " findings=[result['reason']] if status else []\n"
            "elif kind=='audit':\n"
            " expected=json.loads(Path(sys.argv[5]).read_text())\n"
            " facts={'argv':capture['record']['argv'],'native_exit':capture['record']['exit'],"
            "'completed':True,'read_state':'ok','operational_errors':[],"
            "'github_reconciliation':'complete','tool_sha256':check.KNIVES_SHA256,"
            "'report':check.capture_leaf(capture,'json')}\n"
            " accepted,findings,lines=check.audit_item_verdict(facts,expected)\n"
            " status=0 if accepted else 1\n"
            "elif kind=='bug':\n"
            " findings=check.target_run_findings('BUG/bug_22383',[capture])\n"
            " status=1 if findings else 0\n"
            "else:\n"
            " raise RuntimeError('unknown proof kind '+kind)\n"
            "print('recorded process exit:',capture['record']['exit'])\n"
            "print('\\n'.join(findings))\n"
            "print(('FAIL '+findings[0]) if findings else 'PASS native leaf only')\n"
            "sys.exit(status)\n")
        command = [sys.executable, str(script), str(CHECK_PY), str(root / "mutated"), kind, suite]
        if expected is not None:
            expected_path = root / "independent-expectations.json"
            expected_path.write_text(json.dumps(expected, sort_keys=True) + "\n")
            command.append(str(expected_path))
        destination = root / "validator"
        status = check.run_validator(command, destination, inputs=[CHECK_PY, script])
        output = (destination / "stdout.txt").read_text()
        self.assertEqual(int((destination / "status.txt").read_text()), status)
        record = check.read_record(destination, "execution")
        self.assertEqual(record["exit"], status)
        self.assertEqual(record["argv"], command)
        print(json.dumps({"native_leaf_proof": kind, "root": str(root), "exit": status,
                          "stdout": output, "stderr": (destination / "stderr.txt").read_text()}, sort_keys=True))
        return status, output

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
        out.update(self.crafted_mutant_plan())
        return out

    def crafted_mutant_plan(self):
        """Plan28 T1-T4/T9, task a, decision paths and native v17 coordinates, not old run verdicts."""
        rows = [line.split("\t") for line in self.fixture_text("catalog/bet2483-kit-v17-inventory.tsv").splitlines()]
        cases = [cid for cid, _ in rows if not cid.startswith(("UT-", "H1-", "H2-"))]
        def path(w):
            return [cid for cid, paths in rows if w in paths.split(",") and cid in cases]
        def units(group, names):
            return [group + ":" + name for name in names.split()]
        red = {
            # UT-w1 calls outside_table_reason, not access_opaque_table's mutated index guard.
            "mu-w1": path("W1"),
            "mu-w2": path("W2"),
            "mu-w2-table": ["O5-notaname-j1", "O5-notaname-j2", "UT-w2:w2-table-imm", "UT-w2:w2-table-block"],
            "mu-w2-lookup-guard": ["O5-notaname-j1"],
            "mu-w2-ready-guard": ["O5-notaname-j2"],
            "mu-w2-index": ["UT-w1:w1-index-block", "UT-w2:w2-index-block"],
            "mu-w2-canonical": ["UT-w2:w2-library-dual"],
            "mu-w2-nosuffix": ["UT-w2:w2-reason-dual"],
            "mu-w2-caller-canonize": ["O5-dual-report-j1", "O5-dual-report-j2"],
            "mu-w3": path("W3") + ["UT-catch:load-refused"],
            "mu-w3-noncritical": units("UT-catch", "assert-failure anomaly match-failure break out-of-memory stack-overflow"),
            "mu-w4-report": path("W4"),
            "mu-w4-explain": self.fixture_text("derived/g-crafted-refusals.txt").splitlines(),
            "mu-w5": path("W5"), "mu-w6": path("W6"), "mu-w7": path("W7"),
            "mu-w7-maxeof": [cid for cid in cases if cid.startswith("S7-maxpos-") or
                            (cid.startswith("S7-maxeof-") and "-dep-" in cid)],
            # Later W8 entries cover distinct EOF, read-handler and hash-fallback sites.
            "mu-w8": [cid for cid in path("W8") if cid.startswith("S6-")],
            "mu-w8-hole": [cid for cid in cases if cid.startswith("S7-hole-") and "-dep-" in cid],
            "mu-w8-intern-fallback": ["S7-hole-opa-j2"],
            "mu-w9-left": [cid for cid in cases if cid.startswith(("T3-", "T12-"))] +
                          units("UT-namelen", "left+1 max-past bit30-past left-0"),
            "mu-w9-convert": ["UT-namelen:bit31-small-32"],
            # Bad_vo itself is excluded by the real catchall patch; T7-hdr is not a killer.
            "mu-w9-catchall": [cid for cid in cases if cid.startswith(("T5-", "T6-", "T7-", "T8-", "T13-")) and
                              "-hdr-" not in cid] + units("UT-handler", "eof failure sys-error"),
            "mu-w9-magic": [cid for cid in cases if cid.startswith(("T10-", "T11-"))] +
                           units("UT-handler", "magic version"),
            "mu-w10": path("W10"),
            "mu-w11": [cid for cid in path("W11") if cid not in ("WK-1023-j2", "WK-1024-j2")] +
                       units("UT-cut", "esc-over esc-over-ctl raw-over v65 n1025 quote-over bad8") +
                       units("UT-refusal", "chain-1025 table-library-long constant-long"),
            "mu-refusal-twice": units("UT-refusal", "chain-1025 table-library-long reason-escape-once"),
            "mu-w12": path("W12"), "mu-w13": path("W13"),
            "mu-w14-worker-sys-error": path("W14")}
        return {name: ["crafted/" + cid for cid in keys] for name, keys in red.items()}

    def k1_rosters(self):
        """Independent source/plan inventories. No parser under test supplies its own expected IDs."""
        lazy = self.lazy_rows()
        support = self.fixture_tsv("audited-reaching-map/misc-support-cases.tsv")
        keys = ["%s/%s" % (r["script"], r["id"]) for r in support]
        units = self.fixture_json("derived/b-consumer-unit-names.json")
        rosters = {
            "behavior": expand_slashes(BEHAVIOR_31, "; ") + [
                self.lazy_key(r) for r in lazy if r["group"] in LAZY_COMMON],
            "cyclic-strict": [i for i in self.primary_ids() if i != "DIFF-corpus"],
            "unit-marshalScan": ["UT%d" % n for n in range(1, 11)], "diff": ["DIFF-corpus"],
            "python-judges": ["test_growth_2_24_ok", "test_growth_2_25_ok", "test_growth_just_above_2_25_fails",
                "test_growth_2_26_fails", "test_lookups_equal_edges_ok", "test_lookups_edges_plus_one_fails",
                "test_bytes_equal_length_ok", "test_bytes_length_plus_one_fails", "test_bytes_length_minus_one_fails",
                "test_order_growth_counter_before_step", "test_order_growth_steps_in_order",
                "test_order_growth_before_lookups", "test_order_lookups_in_run_order", "test_c6_linear_not_run"],
            "honest-fixtures": ["chaldep/ClC4.v", "lazyu/Dep.v", "src/C2.v", "src/C4.v", "src/C5.v",
                "src/C5s.v", "src/ClC2.v", "src/ClC4.v", "src/ClC5.v", "src/ClC5s.v", "src/ClX.v",
                "src/Swap.v", "src/UseSwap.v", "src/X.v", "swapj/Swap.v"],
            "lazy-full": [self.lazy_key(r) for r in lazy],
            "compare": [r["key"] for r in self.fixture_tsv("derived/b-compare-runs.tsv")],
            "forge": ["parray-630", "rocq-22760", "rocq-fdelta-sealed", "rocq-fdelta-sealedac",
                "rocq-private-functor", "rocq-private-include", "rocqchk-alias-label",
                "rocqchk-register-type", "rocqchk-repeated-label"],
            "support-records": keys, "support-scripts": list(SUPPORT_SCRIPTS),
            "support-fixed-log": [k for k, r in zip(keys, support) if r["kind"] == "fixed-log policy assertion"],
            "support-checker": [k for k, r in zip(keys, support) if r["kind"] != "fixed-log policy assertion"],
            "kernel-bug-pairs": list(KERNEL_BUGS), "consumer-misc-logs": list(CONSUMER_MISC_LOGS),
            "vo_relevance-files": list(VO_RELEVANCE_FILES)}
        rosters.update({"support:" + s: [k for k in keys if k.startswith(s + "/")] for s in SUPPORT_SCRIPTS})
        rosters.update({"consumer:" + name: row["names"] for name, row in units.items()})
        return rosters

    def k1_bindings(self):
        """Literal INERT bindings; not any current H/C identity and never read from observed records."""
        return {"B": B, "B_tree": BT, "H": "1" * 40, "C": "2" * 40, "C_tree": "5" * 40,
                "C_parents": self.fixture_text("baseline-carriage/parents.txt").splitlines() + ["1" * 40],
                "source_sha256": "a" * 64, "tests_sha256": "b" * 64, "tests_generation": "123456789",
                "binary_sha256": {"rocqchk": "c" * 64, "rocq": "d" * 64},
                "image": PRIMARY_RUNTIME["image"], "ocaml": PRIMARY_RUNTIME["ocaml"]}

    def k1_expected(self):
        return self.full_suite_core_inputs({}, dict(self.composition_inputs()[1],
            rosters=self.k1_rosters(), source_map=self.source_map_inputs()[1]))[1]

    def r1_source_prefix(self, role):
        """Independent pre-expansion suite derivation; cross-check the catalog's preserved identity prefix."""
        rosters = self.k1_rosters()
        groups = [("BEHAVIOR", "behavior", "checker/marshalScan.ml", "behavior")]
        if role == "candidate":
            groups += [("CY", "cyclic-strict", "checker/marshalScan.ml", "regression"),
                       ("UNIT", "unit-marshalScan", "checker/marshalScan.ml", "regression"),
                       ("DIFF", "diff", "test-suite/misc/rocqchk_cyclic/diff.ml", "regression"),
                       ("PY", "python-judges", "test-suite/misc/rocqchk_cyclic/judges.py", "regression"),
                       ("FIXTURE", "honest-fixtures", "test-suite/misc/rocqchk_cyclic/run.py", "regression"),
                       ("LAZY", "lazy-full", "test-suite/misc/rocqchk_lazyopaque.sh", "regression")]
        groups += [("CMP", "compare", "test-suite/misc/compare.sh", "regression"),
                   ("GRADE", "forge", "dev/ci/forge-check.sh", "regression")]
        rows = [{"key": prefix + "/" + key, "path": path, "kind": kind}
                for prefix, roster, path, kind in groups for key in rosters[roster]]
        rows += [{"key": "GUARD/bug_guard_filter_stack_env", "path": "test-suite/bugs/bug_guard_filter_stack_env.v",
                  "kind": "regression"}]
        rows += [{"key": "SUPPORT/" + key, "path": "test-suite/misc/" + key.split("/")[0] + ".sh",
                  "kind": "regression"} for key in rosters["support-records"]]
        rows += [{"key": "BUG/" + bug, "path": "test-suite/bugs/" + bug + ".v", "kind": "regression"}
                 for bug in KERNEL_BUGS]
        if role == "candidate":
            rows += [{"key": "MISC/" + path, "path": "test-suite/" + path.removesuffix(".log") + ".sh",
                      "kind": "regression"} for path in CONSUMER_MISC_LOGS]
            rows += [{"key": "UNIT/" + unit + "/" + name, "path": "test-suite/unit-tests/checker/" + unit + ".ml",
                      "kind": "regression"} for unit in CONSUMER_UNITS for name in rosters["consumer:" + unit]]
            rows += [{"key": "VOTOUR/cyclic-summary", "path": "checker/votour.ml", "kind": "regression"}]
            rows += [{"key": "EXT/" + path, "path": "checker/analyze.ml", "kind": "regression"}
                     for path in VO_RELEVANCE_FILES]
        return rows

    def r1_required(self, role):
        """Ordered expected rows from plan v40's public projection, never from the validator or observed runs."""
        return self.catalog_json(EXPANDED_ROSTER_FILES[role])["rows"]

    def inert_r1(self, role):
        """Normalized production aggregation input AFTER raw authentication; never written as evidence."""
        bindings = self.k1_bindings()
        return {"description": "INERT R1 predicate input, not an observed Job", "role": role,
                "bindings": bindings,
                "stages": [{"name": stage, "status": "ok", "reason": ""}
                           for stage in ("tool", "job", "module", "compile", "forge", "readback", "reference")],
                "rows": [dict(r, status="ok", reason="") for r in self.r1_required(role)]}

    def inert_support(self, revision):
        """Complete typed support assertions; these are not invented per-invocation capture records."""
        source = self.fixture_json("audited-reaching-map/misc-support-roster.json")
        return {"revision": revision, "make_exit": 0, "report_exit": 0,
                "scripts": [{"id": s, "log_state": "present", "success": True} for s in SUPPORT_SCRIPTS],
                "assertions": [{"script": r["script"], "id": r["id"], "kind": r["kind"],
                    "status": "ok", "checker_runs": 0 if r["kind"] == "fixed-log policy assertion" else 1,
                    "observed": copy.deepcopy(r["expected"])} for r in source["rows"]],
                "cached_twins": [{"id": "separately-retained-honest-twin", "status": "ok", "checker_runs": 0}],
                "bugs": [{"id": b, "compile": "ok", "checker": "ok"} for b in KERNEL_BUGS],
                "units": [{"id": unit, "make_exit": 0, "summary": True, "log_state": "present",
                           "cases": [{"id": n, "status": "succeeded"}
                                     for n in self.k1_rosters()["consumer:" + unit]]}
                          for unit in CONSUMER_UNITS],
                "misc": [{"id": log, "log_state": "present", "success": True} for log in CONSUMER_MISC_LOGS],
                "votour": {"id": "VOTOUR/cyclic-summary", "status": "guided-display"},
                "external": {"compile": "ok", "tool": "ok", "exit": 0, "errors": [], "unknown_lines": [],
                             "files": [{"id": path, "refused": 0, "status": "ok"} for path in VO_RELEVANCE_FILES]}}

    def inert_k1(self):
        rosters = self.k1_rosters()
        original, _ = self.original_inputs()
        baseline, candidate = self.inert_r1("baseline"), original["profiles"]["candidate"]
        baseline["rows"][0].update(status="fail", reason="behavior assertion")
        data = {"description": "INERT k1 core input; not a measured bundle or CLI schema",
                "bindings": copy.deepcopy(candidate["bindings"]), "profiles": {"baseline": baseline, "candidate": candidate},
                "inventories": copy.deepcopy(rosters),
                "support": {"baseline": self.inert_support(B), "candidate": self.inert_support("2" * 40)},
                "unit": {"make_exit": 0, "summary": True,
                         "cases": [{"id": key, "status": "succeeded"} for key in rosters["unit-marshalScan"]]},
                "source_map": self.source_map_inputs()[0], "original_assertions": original["original_assertions"]}
        return self.full_suite_core_inputs(data, {})[0]

    def k1_control(self, check, case, facts, expected, owner="validate_evidence_facts"):
        """Pin each pure plant's single deciding change and require the production predicate to name it."""
        before = copy.deepcopy(facts)
        altered = check.plant_fault("k1", case, facts)
        wanted = copy.deepcopy(facts)
        support = wanted["support"]["candidate"]
        script = support["scripts"][0]
        first_checker = next(r for r in support["assertions"] if r["checker_runs"] == 1)
        first_fixed = next(r for r in support["assertions"] if r["checker_runs"] == 0)
        needles = [case]
        if case == "short-count":
            wanted["inventories"]["behavior"].pop()
        elif case == "unmapped-path":
            wanted["source_map"]["candidate_paths"].append("checker/unmapped.ml")
            needles.append("checker/unmapped.ml")
        elif case == "duplicate-case":
            wanted["inventories"]["cyclic-strict"].append(wanted["inventories"]["cyclic-strict"][0])
        elif case == "substituted-case":
            wanted["inventories"]["cyclic-strict"][-1] = "unexpected-row-key"
            needles.append("unexpected-row-key")
        elif case == "failed-unit-with-zero-make-exit":
            wanted["unit"]["cases"][3]["status"] = "failed"
            needles.append("UT4")
        elif case == "missing-unit-summary":
            wanted["unit"]["summary"] = False
        elif case in ("wrong-source", "wrong-tests", "wrong-runtime"):
            field = {"wrong-source": "source_sha256", "wrong-tests": "tests_sha256", "wrong-runtime": "ocaml"}[case]
            wanted["bindings"][field] = "5.3.0" if field == "ocaml" else "0" * 64
            needles.append(field)
        elif case == "setup-failure":
            next(s for s in wanted["profiles"]["candidate"]["stages"] if s["name"] == "forge").update(
                status="setup", reason="inert failed forge")
        elif case in ("support-log-missing", "support-log-empty"):
            script["log_state"] = "missing" if case.endswith("missing") else "empty"
            needles.append(script["id"])
        elif case == "support-fail-under-make-zero":
            first_checker["status"] = "failed"
            needles += [first_checker["script"], first_checker["id"]]
        elif case == "support-success-row-missing":
            script["success"] = False
            needles.append(script["id"])
        elif case == "support-report-failed":
            support["report_exit"] = 1
        elif case == "support-count-short":
            removed = support["assertions"].pop()
            needles += [removed["script"], removed["id"]]
        elif case == "support-duplicate-case":
            support["assertions"].append(copy.deepcopy(support["assertions"][0]))
            needles += [support["assertions"][0]["script"], support["assertions"][0]["id"]]
        elif case == "support-substituted-case":
            old = support["assertions"][-1]
            needles += [old["script"], old["id"], "unexpected-case"]
            old["id"] = "unexpected-case"
        elif case == "support-fixed-log-as-run":
            first_fixed["checker_runs"] = 1
            needles += [first_fixed["script"], first_fixed["id"]]
        elif case == "support-bug-pair-missing":
            support["bugs"][0]["compile"] = "missing"
            needles.append(support["bugs"][0]["id"])
        elif case in ("support-consumer-short", "support-consumer-extra"):
            unit = support["units"][0]
            if case.endswith("short"):
                unit["cases"].pop()
            else:
                unit["cases"].append(copy.deepcopy(unit["cases"][0]))
            needles.append(unit["id"])
        elif case == "support-consumer-log-missing":
            support["units"][0]["log_state"] = "missing"
            needles.append(support["units"][0]["id"])
        elif case == "support-votour-refusal":
            support["votour"]["status"] = "loader-refusal"
            needles.append("VOTOUR/cyclic-summary")
        elif case == "support-ext-count":
            support["external"]["files"].pop()
            needles.append("Init/Nat.vo")
        elif case == "support-ext-refuse":
            support["external"]["files"][0]["refused"] = 1
            needles.append("Init/Prelude.vo")
        elif case == "support-ext-error":
            support["external"]["errors"].append("INERT ERROR protocol state")
        elif case == "support-ext-setup":
            support["external"]["compile"] = "failed"
        else:
            raise AssertionError("unspecified k1 core plant: " + case)
        self.assertEqual(facts, before, "plant modified its input")
        self.assertEqual(altered, wanted, "plant did not make exactly its named deciding change")
        self.assertNotEqual(altered, before, "plant made no change")
        findings = (check.validate_evidence_facts("k1", altered, expected) if owner == "validate_evidence_facts"
                    else getattr(check, owner)(altered, expected))
        self.named_findings(findings, *needles)
        return altered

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

    def transport(self, dest, stdout, stderr=b"", exit_code=0, argv=None, inputs=None):
        """INERT local schema-v1 envelope around authentic streams, not an observed execution.

        Projected private envelopes cannot authenticate their omitted fields. Rewrap their unchanged safe
        streams with local paths/hashes, exactly as record.py writes them. No release binding is invented.
        """
        dest = Path(dest)
        dest.mkdir(parents=True, exist_ok=True)
        argv = ["inert-transport", "authentic-stream"] if argv is None else list(argv)
        streams = {"argv.json": (json.dumps(argv, indent=2, sort_keys=True) + "\n").encode(),
                   "stdout.txt": stdout, "stderr.txt": stderr, "status.txt": b"%d\n" % exit_code}
        for name, data in streams.items():
            (dest / name).write_bytes(data)
        record = {"schema_version": 1, "argv": argv, "cwd": str(dest),
                  "description": "INERT local transport around authentic streams; not an observed execution",
                  "exit": exit_code, "started": "2000-01-01T00:00:00+00:00",
                  "finished": "2000-01-01T00:00:01+00:00", "inputs": dict(inputs or {}), "inputs_after": dict(inputs or {}),
                  "files": {name: {"path": str(dest / name), "bytes": len(data), "sha256": sha256(data)}
                            for name, data in streams.items()}}
        (dest / "record.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        return dest

    def inert_capture(self, check, name, stdout, argv, exit_code=0):
        """One INERT transport() envelope around the given stdout bytes (empty stderr), read by capture_from_record."""
        return check.capture_from_record(self.transport(self.tmpdir() / name, stdout, b"", exit_code, argv))

    def x1_dir(self, root):
        """Safe X1 streams plus receipts; never restore the private archive or its out/ orchestration."""
        prefix = "gcs/BET-2522/x1r/"
        success = self.fixture_json(prefix + "x1-success.json")
        self.assertEqual((success["status"], success["shape_verdict"], success["standing_release_pass"]),
                         ("success", "expected shape", False))
        self.assertEqual(success["uploads"]["records"]["sha256"],
                         "111c19eeb56a1c0605b8b90e9c864b3fc59b8e71b29d44913d41f80b3c67616e")
        root = Path(root) / "x1"
        for stage in ("run", "compile", "query"):
            rel = prefix + "x1/" + stage + "/"
            # Check the public projection's OWN digest through fixture_json, not its private source digest.
            original = self.fixture_json(rel + "record.json")
            stdout = self.fixture_bytes(rel + "stdout.txt")
            stderr = self.fixture_bytes(rel + "stderr.txt")
            code = int(self.fixture_text(rel + "status.txt"))
            self.assertEqual(original["exit"], code)
            argv = self.fixture_json(rel + "argv.json")
            self.assertEqual(original.get("inputs"), original.get("inputs_after"))
            self.transport(root / stage, stdout, stderr, code, argv, original.get("inputs"))
        # Receipts remain authentic public projections, separate from the inert transport metadata.
        receipts = [p for p in manifest_rows() if p.startswith(prefix + "receipts/")]
        self.assertTrue(receipts)
        self.place(root / "receipts", {p: p.split("/receipts/", 1)[1] for p in receipts})
        return root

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

    # ================================================================== v40 frozen expanded source catalog

    def catalog_bytes(self, name):
        """Public-CI fixture bytes under the PUBLIC identity: a projection's own size and hash, or a static
        auxiliary file's. An original's identity is never used here."""
        if name in PUBLIC_FIXTURES:
            public, size, digest = PUBLIC_FIXTURES[name]
        else:
            public, (size, digest) = name, STATIC_FIXTURES[name]
        raw = self.fixture_bytes("catalog/" + public)
        self.assertEqual((len(raw), sha256(raw)), (size, digest), public)
        return raw

    def catalog_json(self, name):
        return json.loads(self.catalog_bytes(name))

    def original_ids(self, issue):
        rows = list(csv.reader(io.StringIO(self.catalog_bytes(ORIGINAL_INVENTORY_FILES[issue]).decode()),
                               delimiter="\t"))
        self.assertTrue(rows)
        self.assertEqual({len(r) for r in rows}, {2})
        return [r[0] for r in rows]

    def kit_h1_targets(self, issue):
        """Read only H1_TARGETS data syntax; do not import, eval or execute an original kit."""
        name = ("bet2469-kit-v7-geninventory-h1-targets.py.txt" if issue == "BET-2469"
                else "bet2483-kit-v17-r1judge-h1-targets.py.txt")
        body = ast.parse(self.catalog_bytes(name).decode()).body
        self.assertEqual(len(body), 1)
        assignment = body[0]
        self.assertIsInstance(assignment, ast.Assign)
        self.assertEqual([t.id for t in assignment.targets], ["H1_TARGETS"])

        def data(node, names):
            if isinstance(node, ast.Constant) and type(node.value) is str:
                return node.value
            if isinstance(node, (ast.List, ast.Tuple)):
                values = [data(e, names) for e in node.elts]
                return tuple(values) if isinstance(node, ast.Tuple) else values
            if isinstance(node, ast.Name):
                return names[node.id]
            if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
                left, right = data(node.left, names), data(node.right, names)
                return left + right if isinstance(node.op, ast.Add) else left % right
            if isinstance(node, ast.ListComp):
                self.assertEqual(len(node.generators), 1)
                gen = node.generators[0]
                self.assertIsInstance(gen.target, ast.Name)
                self.assertEqual((gen.ifs, gen.is_async), ([], 0))
                return [data(node.elt, dict(names, **{gen.target.id: value}))
                        for value in data(gen.iter, names)]
            self.fail("unexpected H1_TARGETS data syntax: " + ast.dump(node))

        return data(assignment.value, {})

    def primary_placements(self):
        """Independent limit-245 native table; no cases.py or check.py execution."""
        table = sorted(self.case_table(245), key=lambda r: int(r["index"]))
        by_original = collections.defaultdict(list)
        for row in table:
            if row["id"] != "DIFF-corpus":
                by_original[row["id"]].append(row)
        singletons = {case for case, rows in by_original.items()
                      if len(rows) == 1 and rows[0]["name"] == case}
        additions = sorted((r for case, rows in by_original.items() if case not in singletons for r in rows),
                           key=lambda r: int(r["index"]))
        return table, by_original, singletons, additions

    def catalog_source_ref(self, name):
        """The ORIGINAL authority descriptor (artifact, size, hash), never a projection's."""
        size, digest = ORIGINAL_AUTHORITY[name]
        artifact = name.removesuffix(".json") + "-json"
        return {"ref": "dispatch://BET-2522/artifact/" + artifact + "@v1", "bytes": size, "sha256": digest}

    def catalog_refusals(self, name, consumers):
        """INERT damage of one public-CI source copy, not a forged capture or a new CLI route.

        Every control runs on a fresh private module whose fixture context stays active while FIXTURES points at
        the damaged copy. For a projection, a decoy with the valid projection bytes sits at the ORIGINAL's logical
        path: refusing the damaged projection proves nothing falls back to that path."""
        public = PUBLIC_FIXTURES.get(name)
        rel = "catalog/" + (public[0] if public else name)
        raw = self.catalog_bytes(name)
        for state in ("missing", "empty", "truncated", "hash-changed"):
            root = self.tmpdir()
            for child in FIXTURES.iterdir():
                if child.name != "catalog":
                    (root / child.name).symlink_to(child, target_is_directory=child.is_dir())
            (root / "catalog").mkdir()
            for child in (FIXTURES / "catalog").iterdir():
                if child.name != Path(rel).name:
                    (root / "catalog" / child.name).symlink_to(child)
            if public:
                (root / "catalog" / name).write_bytes(raw)
            if state != "missing":
                altered = {"empty": b"", "truncated": raw[:len(raw) // 2],
                           "hash-changed": raw[:-1] + b" "}[state]
                (root / rel).write_bytes(altered)
            check = self.check()  # A private module, not sys.modules/process-global state.
            reason = "missing " + str(root / rel) if state == "missing" else "source authentication " + rel
            with mock.patch.object(check, "FIXTURES", root):
                for consumer, call in consumers:
                    with self.subTest(source=rel, state=state, consumer=consumer):
                        with self.assertRaises(check.RecordError) as error:
                            call(check)
                        self.assertEqual(error.exception.reason, reason)

    def test_expanded_roster_sources(self):
        check = self.check()
        catalogs = {role: self.catalog_json(name) for role, name in EXPANDED_ROSTER_FILES.items()}
        table, native, singletons, additions = self.primary_placements()
        self.assertEqual([int(r["index"]) for r in table], list(range(622)))
        self.assertEqual((len(native), len(singletons), len(native.keys() - singletons), len(additions)),
                         (135, 89, 46, 532))
        primary = [r for r in table if r["id"] != "DIFF-corpus"]
        self.assertEqual((len(primary), len({r["name"] for r in primary})), (621, 621))
        self.assertEqual([r["id"] for r in table if r["id"] == "DIFF-corpus"], ["DIFF-corpus"])
        aggregate_ids = [i for i in self.primary_ids() if i != "DIFF-corpus"]
        self.assertEqual(set(native), set(aggregate_ids) - {"C6-linear"})
        self.assertEqual(len(aggregate_ids), 136)
        appended_keys = ["CY/" + r["name"] for r in additions]
        inventory_grouped = ["CY/" + r["name"] for case in aggregate_ids if case not in singletons
                             for r in native.get(case, [])]
        lexicographic = ["CY/" + r["name"] for r in sorted(additions, key=lambda r: r["index"])]
        self.assertNotEqual(appended_keys, inventory_grouped, "numeric order control must distinguish grouping")
        self.assertNotEqual(appended_keys, lexicographic, "native index is an integer, not a string")
        self.assertEqual(collections.Counter(r["judge"] for r in additions), {"Accept": 48, "Refuse": 484})

        ids83 = self.original_ids("BET-2483")
        h1_69 = self.kit_h1_targets("BET-2469")
        misc_logs = [log for _, logs in h1_69 for log in logs]
        added_misc = [log for log in misc_logs if log not in CONSUMER_MISC_LOGS]
        measurement_ids = [case for case in self.original_ids("BET-2469")
                           if case.startswith(("H2-", "STD-rss-"))]
        for role, count in (("baseline", 1393), ("candidate", 2486)):
            doc = catalogs[role]
            rows = doc["rows"]
            with self.subTest(role=role, row="frozen-source-identities"):
                self.assertIs(doc["runtime_evidence"], False)
                self.assertEqual((doc["schema"], type(doc["schema_version"]), doc["schema_version"]),
                                 ("bet2522-expanded-roster", int, 1))
                self.assertEqual((doc["stage"], doc["source_binding"]),
                                 (role, "identities." + role + (".B" if role == "baseline" else ".C")))
                self.assertEqual(doc["runtime_profiles"], [PRIMARY_RUNTIME])
                self.assertEqual((len(rows), len({r["key"] for r in rows})), (count, count))
                self.assertEqual({r["stage"] for r in rows}, {role})
                self.assertEqual({r["runtime_profile"] for r in rows}, {PRIMARY_RUNTIME["id"]})
                # Independent historical prefix and kit order; neither comes from check.py.
                prefix = self.r1_source_prefix(role)
                triples = [{k: r[k] for k in ("key", "path", "kind")} for r in rows]
                self.assertEqual(triples[:len(prefix)], prefix)
                crafted = [r for r in rows if r["key"].startswith("crafted/")]
                wanted_crafted = [case for case in ids83 if role == "candidate" or case not in CRAFTED_OUNIT_IDS]
                self.assertEqual([r["key"] for r in crafted], ["crafted/" + case for case in wanted_crafted])
                self.assertEqual([r["original_inventory_line"] for r in crafted],
                                 [i for i, case in enumerate(ids83, 1) if case in wanted_crafted])
                for row in crafted:
                    case = row["key"].split("/", 1)[1]
                    self.assertEqual(row["path"], ("test-suite/unit-tests/lib/objFile_test.ml"
                                                  if case in CRAFTED_OUNIT_IDS else
                                                  "test-suite/misc/rocqchk_crafted.sh"))
                self.assertEqual(check.expanded_roster(role), rows)
                # Exercise the real required-row owner, not only the new accessor.
                self.assertEqual(check.r1_required(role), triples)
                self.assertEqual(check.validate_expanded_roster(role, copy.deepcopy(rows)), [])
                self.named_findings(check.validate_expanded_roster(role, rows[:len(prefix)]),
                                    "crafted/" + ids83[0], "missing")

            # INERT normalized identities only. Every mutation keeps all unrelated fields intact.
            first, last = rows[0]["key"], rows[-1]["key"]
            for state in ("missing", "duplicate", "substituted", "reordered"):
                altered = copy.deepcopy(rows)
                if state == "missing":
                    altered.pop()
                    needles = (last, "missing")
                elif state == "duplicate":
                    altered[-1] = copy.deepcopy(altered[0])  # Same total, different multiset.
                    needles = (last, first, "duplicate")
                elif state == "substituted":
                    altered[-1]["key"] = "CY/U1-tag-244"
                    needles = (last, "CY/U1-tag-244", "unexpected")
                else:
                    altered[:2] = reversed(altered[:2])
                    needles = (first, "order")
                with self.subTest(role=role, row="INERT-" + state):
                    self.named_findings(check.validate_expanded_roster(role, altered), *needles)
            # A wrong profile id differs from the frozen requirement in exactly one dimension: compiler,
            # word size or tag limit. The profile id is how a roster row names those three.
            for field, wrong in (("kind", "regression"), ("path", "checker/objFile.ml"),
                                 ("stage", "candidate" if role == "baseline" else "baseline"),
                                 ("runtime_profile", "ocaml-5.3.0-64-tag245"),
                                 ("runtime_profile", "ocaml-4.14.2-32-tag245"),
                                 ("runtime_profile", "ocaml-4.14.2-64-tag243")):
                altered = copy.deepcopy(rows)
                altered[0][field] = wrong
                with self.subTest(role=role, row="INERT-wrong-" + field, value=wrong):
                    self.named_findings(check.validate_expanded_roster(role, altered), first, field)
            for malformed in (None, {}, "", 1, True, [None], ["BEHAVIOR/S1-sum-rec"], [{}]):
                with self.subTest(role=role, row="INERT-malformed-rows", value=malformed):
                    self.named_findings(check.validate_expanded_roster(role, malformed), "malformed")
            self.named_findings(check.validate_expanded_roster(role, []), first, "missing")
            for field in ROSTER_IDENTITY_FIELDS:
                for state in ("absent", "null", "mistyped"):
                    altered = copy.deepcopy(rows)
                    if state == "absent":
                        del altered[0][field]
                    else:
                        altered[0][field] = None if state == "null" else True
                    with self.subTest(role=role, row="INERT-" + state, field=field):
                        needles = (field,) if field == "key" else (first, field)
                        self.named_findings(check.validate_expanded_roster(role, altered), *needles)

        candidate = catalogs["candidate"]["rows"]
        candidate_by_key = {r["key"]: r for r in candidate}
        self.assertEqual([r["key"] for r in candidate[1935:1948]], ["MISC/" + log for log in added_misc])
        self.assertEqual([r["key"] for r in candidate[1948:1954]],
                         ["original2469/" + case for case in measurement_ids])
        self.assertEqual([r["key"] for r in candidate[1954:]], appended_keys)
        self.assertEqual({r["key"] for r in candidate if r["key"].startswith("CY/")},
                         {"CY/" + case for case in aggregate_ids} | set(appended_keys))
        self.assertEqual(sum(r["key"].startswith("CY/") for r in candidate), 668)
        for row, source in zip(candidate[1954:], additions):
            self.assertEqual((row["native_case_table_row"], row["original_case_id"], row["predicate"]),
                             (source, source["id"], "cyclic-placement"))
        for source in primary:
            self.assertIn("CY/" + source["name"], candidate_by_key)
        for name in ("S1-sum-rec", additions[0]["name"]):
            key = "CY/" + name
            with self.subTest(row="INERT-missing-native-name", key=key):
                self.named_findings(check.validate_expanded_roster("candidate",
                                    [r for r in candidate if r["key"] != key]), key, "missing")
        grouped_order = candidate[:1954] + [candidate_by_key[k] for k in inventory_grouped]
        self.named_findings(check.validate_expanded_roster("candidate", grouped_order), "order",
                            appended_keys[3])
        for role in ("release", "Candidate", "", None, 1):
            with self.subTest(row="INERT-unknown-role", role=role):
                with self.assertRaisesRegex(ValueError, "role"):
                    check.expanded_roster(role)
                with self.assertRaisesRegex(ValueError, "role"):
                    check.r1_required(role)
                self.named_findings(check.validate_expanded_roster(role, candidate), "role")

        proof = self.catalog_json("placement-selector-completeness-v2.json")
        self.assertIs(proof["runtime_evidence"], False)
        self.assertEqual((proof["baseline_count"], proof["candidate_count"], proof["cyclic_aggregate_count"],
                          proof["cyclic_expanded_count"], proof["additional_placement_count"]),
                         (1393, 2486, 136, 668, 532))
        self.assertIs(proof["global_native_index_order"], True)
        self.assertEqual(proof["source_table_sha256"],
                         "30c5aba96f1eecd87a48b042156910d4edc8e9a2ce006f0a23b1400085be6763")
        self.assertEqual(proof["candidate"], self.catalog_source_ref(EXPANDED_ROSTER_FILES["candidate"]))
        self.assertEqual(proof["mapping"], self.catalog_source_ref("original-assertion-targets-v4.json"))
        self.assertEqual(proof["added_placements"],
                         [{"issue": "BET-2469", "case_id": r["id"], "key": "CY/" + r["name"],
                           "native_case_table_row": r} for r in additions])
        self.assertEqual(proof["affected_originals"],
                         [{"issue": "BET-2469", "case_id": case,
                           "added_keys": ["CY/" + r["name"] for r in native[case]]}
                          for case in aggregate_ids if case in native and case not in singletons])
        self.assertEqual(proof["mapping_target_counts"], {"BET-2469": 707, "BET-2483": 450})
        self.assertEqual(proof["h1_target_memberships"], {"baseline": 58, "candidate": 58})
        for role, name in EXPANDED_ROSTER_FILES.items():
            self.catalog_refusals(name, (
                ("expanded_roster", lambda module, role=role: module.expanded_roster(role)),
                ("r1_required", lambda module, role=role: module.r1_required(role)),
                ("validate_expanded_roster",
                 lambda module, role=role: module.validate_expanded_roster(role, catalogs[role]["rows"]))))
        self.catalog_refusals("placement-selector-completeness-v2.json", (
            ("authenticated-source", lambda module:
             module._source_json("catalog/placement-selector-completeness-v2.json")),))

    def test_original_assertion_inventory(self):
        check = self.check()
        inventories = {issue: self.original_ids(issue) for issue in ORIGINAL_INVENTORY_FILES}
        self.assertEqual({issue: (len(ids), len(set(ids))) for issue, ids in inventories.items()},
                         {"BET-2469": (151, 151), "BET-2483": (450, 450)})
        self.assertEqual(inventories["BET-2469"][:136],
                         [case for case in self.primary_ids() if case != "DIFF-corpus"])
        overlap = set(inventories["BET-2469"]) & set(inventories["BET-2483"])
        self.assertEqual(overlap, {"H1-" + name for name in
                                  ("lazyopaque", "compare", "forge", "statement", "parallel", "votour", "loader")})
        self.assertEqual(len(set(inventories["BET-2469"]) | set(inventories["BET-2483"])), 594)
        qualified = [issue + "/" + case for issue, ids in inventories.items() for case in ids]
        for suffix, keys, foreign in (
                ("", qualified, "BET-2469/H1-names"),
                (":BET-2469", ["BET-2469/" + case for case in inventories["BET-2469"]], "BET-2469/H1-names"),
                (":BET-2483", ["BET-2483/" + case for case in inventories["BET-2483"]], "BET-2483/UT-scanner")):
            name = "original-assertions" + suffix
            with self.subTest(manifest=name, row="exact-source-IDs"):
                self.assertEqual(check.manifest(name), keys)
                self.assertEqual(check.validate_inventory(name, keys), [])
                self.named_findings(check.validate_inventory(name, keys[:-1]), keys[-1], "missing")
                self.named_findings(check.validate_inventory(name, keys + [keys[0]]), keys[0], "duplicate")
                self.named_findings(check.validate_inventory(name, keys + [foreign]), foreign, "unexpected")
                self.named_findings(check.validate_inventory(name, keys[:-1] + [foreign]),
                                    keys[-1], foreign, "missing", "unexpected")

        doc = self.catalog_json("original-assertion-targets-v4.json")
        rows = doc["rows"]
        self.assertIs(doc["runtime_evidence"], False)
        self.assertEqual((doc["schema"], type(doc["schema_version"]), doc["schema_version"]),
                         ("bet2522-original-assertion-targets", int, 2))
        self.assertEqual(doc["runtime_profiles"], [PRIMARY_RUNTIME])
        # The public map keeps the COMPLETE original authority refs of the rosters it resolves into.
        self.assertEqual(doc["expanded_roster_sources"],
                         {role: self.catalog_source_ref(name) for role, name in EXPANDED_ROSTER_FILES.items()})
        self.assertEqual([r["issue"] + "/" + r["case_id"] for r in rows], qualified)
        self.assertEqual([r["original_inventory_line"] for r in rows],
                         list(range(1, 152)) + list(range(1, 451)))
        self.assertEqual([r["original_judgment_key"] for r in rows], ["ORIGINAL/" + key for key in qualified])
        self.assertEqual(check.original_assertion_targets(), rows)
        self.assertEqual(check.validate_original_assertion_map(copy.deepcopy(rows)), [])

        table, native, singletons, additions = self.primary_placements()
        h1 = {issue: self.kit_h1_targets(issue) for issue in inventories}
        self.assertEqual([len(logs) for _, logs in h1["BET-2469"]], [1, 1, 10, 2, 2, 1, 5])
        self.assertEqual([len(logs) for _, logs in h1["BET-2483"]], [1, 1, 9, 1, 15, 13, 2, 10, 5, 1])
        self.assertEqual((sum(len(logs) for _, logs in h1["BET-2469"]),
                          sum(len(logs) for _, logs in h1["BET-2483"])), (22, 58))
        h1_lookup = {issue: dict(groups) for issue, groups in h1.items()}
        catalogs = {role: self.catalog_json(name)["rows"] for role, name in EXPANDED_ROSTER_FILES.items()}
        candidate = {r["key"]: r for r in catalogs["candidate"]}
        mapped = {issue: [] for issue in inventories}
        by_original = {(r["issue"], r["case_id"]): r for r in rows}
        c6_names = [r["name"] for r in table if r["id"].startswith("C6-")]
        self.assertEqual(c6_names, ["C6-N", "C6-2N", "C6-4N"])
        for row in rows:
            issue, case = row["issue"], row["case_id"]
            identity = issue + "/" + case
            if issue == "BET-2483":
                target_keys = ["crafted/" + case]
            elif case == "C6-linear":
                target_keys = ["CY/" + case] + ["CY/" + name for name in c6_names]
            elif case in native:
                target_keys = ["CY/" + case] + ([] if case in singletons else
                                               ["CY/" + r["name"] for r in native[case]])
            elif case == "UT-scanner":
                target_keys = ["UNIT/UT%d" % n for n in range(1, 11)]
            elif case == "DIFF-corpus":
                target_keys = ["DIFF/DIFF-corpus"]
            elif case in h1_lookup[issue]:
                target_keys = ["MISC/" + log for log in h1_lookup[issue][case]]
            else:
                self.assertTrue(case.startswith(("H2-", "STD-rss-")), identity)
                target_keys = ["original2469/" + case]
            with self.subTest(original=identity, row="ordered-source-targets"):
                self.assertEqual(row["source_predicate"]["case_id"], case)
                self.assertEqual(row["expanded_assertions"],
                                 [{"key": key, "stage": "candidate", "runtime_profile": PRIMARY_RUNTIME["id"]}
                                  for key in target_keys])
                if issue == "BET-2469":
                    self.assertEqual(row["native_case_table_rows"], native.get(case, []))
                for target in row["expanded_assertions"]:
                    self.assertIn(target["key"], candidate, identity)
                    actual = candidate[target["key"]]
                    self.assertEqual((actual["stage"], actual["runtime_profile"]),
                                     (target["stage"], target["runtime_profile"]))
            mapped[issue].extend(target_keys)
        self.assertEqual(sum(map(len, mapped.values())), 1160)
        self.assertEqual({issue: len(set(keys)) for issue, keys in mapped.items()},
                         {"BET-2469": 707, "BET-2483": 450})
        self.assertEqual(set(mapped["BET-2469"]) & set(mapped["BET-2483"]), set())
        memberships = collections.Counter(mapped["BET-2469"] + mapped["BET-2483"])
        self.assertEqual({key: count for key, count in memberships.items() if count > 1},
                         {"CY/" + name: 2 for name in c6_names})
        for source in table:
            if source["id"] != "DIFF-corpus":
                row = by_original["BET-2469", source["id"]]
                self.assertIn("CY/" + source["name"], [t["key"] for t in row["expanded_assertions"]])
        for case in overlap:
            self.assertNotEqual(by_original["BET-2469", case]["original_judgment_key"],
                                by_original["BET-2483", case]["original_judgment_key"])
        h1_source = {
            "artifact": "dispatch://BET-2483/artifact/bet2483-kit-tar@v17",
            "archive_sha256": "4a01abc2917b434aaee6b844c43bb1b3c89deffa7075667c9f01dd8965f10fff",
            "member": "bet2483-kit/r1judge.py",
            "member_sha256": "4bd14e4275cea03f9ead3917a8cf0ddb5e146779fc29f7ad04f81319c8e7a42d",
            "symbol": "H1_TARGETS"}
        for issue, groups in h1.items():
            for case, logs in groups:
                source = by_original[issue, case]["source_predicate"]
                self.assertEqual(source["target_logs"], logs, (issue, case))
                if issue == "BET-2469":
                    self.assertEqual(source["target_source_member"], "bet2469-kit/geninventory.py:H1_TARGETS")
                    for log in logs:
                        self.assertEqual(candidate["MISC/" + log]["target_log"], log)
                else:
                    self.assertEqual(source["target_logs_source"], h1_source)
                    for role, roster in catalogs.items():
                        entry = next(r for r in roster if r["key"] == "crafted/" + case)
                        self.assertEqual((entry["target_logs"], entry["target_logs_source"]),
                                         (logs, h1_source), (role, case))
        self.assertEqual({r["key"] for r in catalogs["candidate"] if r["key"].startswith("MISC/")},
                         {"MISC/" + log for _, logs in h1["BET-2469"] for log in logs})
        self.assertEqual(self.catalog_json("placement-selector-completeness-v2.json")["h1_source"], h1_source)

        # INERT normalized source-map controls; no runtime judgments or positive sidecars are constructed.
        self.named_findings(check.validate_original_assertion_map(rows + [copy.deepcopy(rows[0])]),
                            "BET-2469/S1-sum-rec", "duplicate")
        extra = copy.deepcopy(by_original["BET-2483", "H1-names"])
        extra.update(issue="BET-2469", original_judgment_key="ORIGINAL/BET-2469/H1-names")
        self.named_findings(check.validate_original_assertion_map(rows + [extra]),
                            "BET-2469/H1-names", "unexpected")
        for state in ("missing", "duplicate", "substituted", "wrong-issue", "reordered", "bare-judgment"):
            altered = copy.deepcopy(rows)
            if state == "missing":
                altered.pop()
                needles = ("BET-2483/H2-norec-j16", "missing")
            elif state == "duplicate":
                altered[-1] = copy.deepcopy(altered[0])
                needles = ("BET-2469/S1-sum-rec", "BET-2483/H2-norec-j16", "duplicate")
            elif state == "substituted":
                altered[-1]["case_id"] = "INERT-unexpected-original"
                needles = ("BET-2483/H2-norec-j16", "INERT-unexpected-original", "unexpected")
            elif state == "wrong-issue":
                next(r for r in altered if (r["issue"], r["case_id"]) == ("BET-2483", "H1-forge"))["issue"] = "BET-2469"
                needles = ("BET-2483/H1-forge", "BET-2469/H1-forge", "duplicate")
            elif state == "reordered":
                altered[:2] = reversed(altered[:2])
                needles = ("BET-2469/S1-sum-rec", "order")
            else:
                entry = next(r for r in altered if (r["issue"], r["case_id"]) == ("BET-2483", "H1-forge"))
                entry["original_judgment_key"] = "ORIGINAL/H1-forge"
                needles = ("BET-2483/H1-forge", "original_judgment_key")
            with self.subTest(row="INERT-original-assertion-" + state):
                self.named_findings(check.validate_original_assertion_map(altered), *needles)
        for issue, case, target in (
                ("BET-2469", "S1-sum-rec", "CY/S1-sum-rec"),
                ("BET-2469", "M1-len-past-rec", "CY/M1-len-past-rec.j2"),
                ("BET-2469", "C6-linear", "CY/C6-2N"),
                ("BET-2469", "UT-scanner", "UNIT/UT10"),
                ("BET-2469", "H1-parallel", "MISC/misc/rocqchk_stream.log"),
                ("BET-2483", "H1-forge", "crafted/H1-forge")):
            altered = copy.deepcopy(rows)
            entry = next(r for r in altered if (r["issue"], r["case_id"]) == (issue, case))
            entry["expanded_assertions"] = [t for t in entry["expanded_assertions"] if t["key"] != target]
            with self.subTest(row="INERT-original-assertion-unmapped", original=issue + "/" + case, target=target):
                self.named_findings(check.validate_original_assertion_map(altered), issue + "/" + case, target)
        for state in ("substituted", "duplicate", "reordered", "stage", "runtime_profile"):
            altered = copy.deepcopy(rows)
            entry = next(r for r in altered if r["case_id"] == "M1-len-past-rec")
            targets = entry["expanded_assertions"]
            removed = targets[1]["key"]
            if state == "substituted":
                targets[1]["key"] = "CY/M1-len-past-dep.j1"
            elif state == "duplicate":
                targets[1] = copy.deepcopy(targets[0])
            elif state == "reordered":
                targets[1:3] = reversed(targets[1:3])
            else:
                targets[1][state] = "baseline" if state == "stage" else "ocaml-5.3.0-64-tag243"
            with self.subTest(row="INERT-original-target-" + state):
                self.named_findings(check.validate_original_assertion_map(altered), "BET-2469/M1-len-past-rec",
                                    removed, "order" if state == "reordered" else
                                    state if state in ("stage", "runtime_profile") else removed)
        for issue, groups in h1.items():
            for case, logs in groups:
                altered = copy.deepcopy(rows)
                entry = next(r for r in altered if (r["issue"], r["case_id"]) == (issue, case))
                entry["source_predicate"]["target_logs"] = logs[:-1]
                with self.subTest(row="INERT-h1-target-missing", original=issue + "/" + case):
                    self.named_findings(check.validate_original_assertion_map(altered),
                                        issue + "/" + case, logs[-1])
        altered = copy.deepcopy(rows)
        entry = next(r for r in altered if r["case_id"] == "M1-len-past-rec")
        entry["native_case_table_rows"].pop()
        self.named_findings(check.validate_original_assertion_map(altered),
                            "BET-2469/M1-len-past-rec", "native_case_table_rows")
        for malformed in (None, {}, "", 1, True, [None], [{}], ["BET-2469/S1-sum-rec"]):
            with self.subTest(row="INERT-originals-malformed", value=malformed):
                self.named_findings(check.validate_original_assertion_map(malformed), "malformed")
        self.named_findings(check.validate_original_assertion_map([]), "BET-2469/S1-sum-rec", "missing")
        for field in ("key", "stage", "runtime_profile"):
            for state in ("absent", "mistyped"):
                altered = copy.deepcopy(rows)
                target = altered[0]["expanded_assertions"][0]
                if state == "absent":
                    del target[field]
                else:
                    target[field] = True
                with self.subTest(row="INERT-original-target-" + state, field=field):
                    self.named_findings(check.validate_original_assertion_map(altered),
                                        "BET-2469/S1-sum-rec", field)
        for field, wrong in (("original_inventory_line", 2),
                             ("original_judgment_key", "ORIGINAL/BET-2483/H1-forge")):
            altered = copy.deepcopy(rows)
            altered[0][field] = wrong
            with self.subTest(row="INERT-original-wrong-" + field):
                self.named_findings(check.validate_original_assertion_map(altered),
                                    "BET-2469/S1-sum-rec", field)
        for field in ("issue", "case_id", "original_inventory_line", "original_judgment_key", "expanded_assertions"):
            for state in ("absent", "null", "mistyped"):
                altered = copy.deepcopy(rows)
                if state == "absent":
                    del altered[0][field]
                else:
                    altered[0][field] = None if state == "null" else True
                with self.subTest(row="INERT-original-" + state, field=field):
                    self.named_findings(check.validate_original_assertion_map(altered), field)
        for issue, name in ORIGINAL_INVENTORY_FILES.items():
            self.catalog_refusals(name, (
                ("original-inventory", lambda module, issue=issue: module.manifest("original-assertions:" + issue)),
                ("qualified-inventory", lambda module: module.manifest("original-assertions"))))
        self.catalog_refusals("original-assertion-targets-v4.json", (
            ("original_assertion_targets", lambda module: module.original_assertion_targets()),
            ("validate_original_assertion_map", lambda module: module.validate_original_assertion_map(rows))))
        self.catalog_refusals(EXPANDED_ROSTER_FILES["candidate"], (
            ("map-target-roster-resolution", lambda module: module.validate_original_assertion_map(rows)),))

    @contextlib.contextmanager
    def cyclic_sources(self):
        """Read the native predicate constructors, without importing run.py or starting a process."""
        root = HERE.parent / "rocqchk_cyclic"
        names = ("vobytes", "judges", "cases")
        saved = {name: sys.modules.get(name) for name in names}
        bytecode = sys.dont_write_bytecode
        try:
            sys.dont_write_bytecode = True
            modules = {}
            for name in names:
                spec = importlib.util.spec_from_file_location(name, root / (name + ".py"))
                module = importlib.util.module_from_spec(spec)
                sys.modules[name] = module
                spec.loader.exec_module(module)
                modules[name] = module
            yield modules["cases"], modules["judges"]
        finally:
            sys.dont_write_bytecode = bytecode
            for name, previous in saved.items():
                if previous is None:
                    sys.modules.pop(name, None)
                else:
                    sys.modules[name] = previous

    def cyclic_native_capture(self, check):
        """Synthetic-but-strict PlacementCapture.persist wire; never a measured checker success.

        The source table supplies identities. Native Spec/judge constructors supply command and predicate
        parameters. These generated strings are INERT predicate inputs, not authentic runtime output.
        """
        root = self.tmpdir() / "cyclic"
        directory = self.transport(root, "".join("ok " + case + "\n" for case in self.primary_ids()).encode(),
                                   argv=["bash", "misc/rocqchk_cyclic.sh"])
        prefix, files = "out/cyclic/", {}
        limits = "ulimit -s 8192 || exit 125; ulimit -v 25165824 2>/dev/null || " \
                 '[ "$(ulimit -H -v)" != unlimited ] || exit 125; '
        wrapper = limits + 'echo $$ > "$0" || exit 125; exec "$@"'

        def put(path, raw):
            files[prefix + path] = raw
            return dict(path=path, bytes=len(raw), sha256=sha256(raw))

        def document(path, value):
            return put(path, (json.dumps(value, sort_keys=True) + "\n").encode())

        inventory = self.fixture_bytes("derived/f-cyclic-inventory.tsv")
        oracle = {name.replace(".", "_") + "_sha256": sha256((HERE.parent / "rocqchk_cyclic" / name).read_bytes())
                  for name in ("cases.py", "judges.py", "run.py")}
        oracle["inventory_tsv_sha256"] = sha256(inventory)

        def outcome(spec, name, judge=None):
            relative = ("refs/" if spec.id is None else "runs/") + name
            cwd = "/inert/cyclic/" + relative
            tree = cwd + "/tree" if spec.window else "/inert/cyclic/trees/" + spec.tree
            argv = ["/inert/bin/rocqchk", "-o", "-bytecode-compiler", "yes", "-d", "checker-scan", "-Q", tree, "T"]
            if spec.j is not None:
                argv += ["-j", str(spec.j)]
            if spec.budget:
                argv += ["-worker-budget", "60"]
            req = put(relative + "/req.txt", ("req " + spec.sr + " -\n").encode()) if spec.sr else None
            if spec.sr:
                argv += ["-statement-report", cwd + "/req.txt"]
            config = None
            if spec.cmp:
                value = json.loads((HERE.parent / "rocqchk_cyclic" / "compare-config.json").read_bytes())
                value["theorems"][0]["name"] = spec.cmp[2]
                value["prechecked"][0]["sha256"] = sha256(b"INERT compiled prelude")
                value["challenge_files"] = []
                for filename in spec.cmp[1] + spec.cmp[3]:
                    descriptor = put(relative + "/challenge/" + filename, ("INERT challenge " + filename).encode())
                    if filename in spec.cmp[1]:
                        value["challenge_files"].append(dict(path=filename, sha256=descriptor["sha256"]))
                config = document(relative + "/config.json", value)
                argv += ["-compare", cwd + "/config.json", "-challenge", cwd + "/challenge",
                         "-compare-out", cwd + "/out.json"]
            argv += list(spec.sel)
            status, text = 0, "INERT accepted output\n"
            verdict = {"theorems": [{"name": spec.cmp[2], "verdict": "pass"}]} if spec.cmp else None
            if judge is not None:
                kind = type(judge).__name__
                if kind == "Refuse":
                    status, verdict = 1, None
                    file = (cwd + "/challenge" if judge.side == "challenge" else tree) + "/" + judge.lib.split(".")[-1] + ".vo"
                    reason = "INERT malformed object"
                    if judge.reason is not None:
                        reason = judge.reason.pattern.replace(r"\d+", "4").replace(".*", "INERT validation")
                    text = ("challenge load begin\n" if judge.side == "challenge" else "")
                    text += "intern %s %s mode=%s validated=%s\n" % (judge.lib, file, judge.mode, judge.valid)
                    if judge.scanning:
                        text += "opaques %s %s: scanning at intern by pid 123 main\n" % (judge.lib, file)
                    if judge.context:
                        text += "Context: INERT Validate dump\n"
                    text += 'Fatal Error: User error: Corrupted file "%s": library %s, segment %s: %s. Try to rebuild it.\n' % (
                        file, judge.lib, judge.seg, reason)
                elif kind == "Stock":
                    status, verdict = 1, None
                    file = (cwd + "/challenge" if judge.side == "challenge" else tree) + "/" + judge.lib.split(".")[-1] + ".vo"
                    text = ("challenge load begin\n" if judge.side == "challenge" else "")
                    text += ('Fatal Error: User error: Corrupted file "%s"\n' % file if judge.text is None else
                             "Fatal Error: User error: %s: %s. Try to rebuild it.\n" % (file, judge.text))
                elif kind == "Parsed":
                    text = "opaques T.X %s/X.vo: parsed at intern by pid 123 main\n" % tree
                elif kind == "Hashed":
                    text = ("opaques T.X %s/X.vo: scanned at intern by pid 123 main, range 1+2\n"
                            "opaques T.X %s/X.vo: read by pid 124 worker, range 1+2, digest ok\n") % (tree, tree)
                elif kind == "Deep":
                    text = ("scan T.X %s/X.vo summary mode=Root validated=yes grammar=Analyze "
                            "by=main at=intern bytes=20 objects=1000000 edges=0 lookups=0\n") % tree
                elif kind == "ChalUnused":
                    text = ("challenge load begin\nopaques T.X %s/challenge/X.vo: scanned at intern "
                            "by pid 123 main, range 1+2\nchallenge load end\n") % cwd
                elif kind == "WindowRefuse":
                    status, verdict = 1, None
                    text = ('Fatal Error: User error: Corrupted file "%s/Swap.vo": library T.Swap, segment opaques: '
                            'its opaque proofs changed while it was being checked. Try to rebuild it.\n') % tree
                    if judge.worker:
                        text += "Worker process 124 exited with code 1\n"
                        text += "opaques T.Swap %s/Swap.vo: read by pid 123 main, range 1+2, digest ok\n" % tree
            environment = {"ROCQCHK_CHECK_AT": "before:%s:%s/hooks" % (spec.hook, cwd)}
            if spec.window:
                environment["ROCQCHK_OPAQUE_AT"] = (
                    ("before,captured,decoded" if spec.window == "T1b" else "before") + ":T.Swap:" + cwd + "/w")
            return dict(executed=True, missing_trees=[], not_run_reason=None, run_exception=None, argv=argv,
                        command_argv=["timeout", "--foreground", "60", "bash", "-c", wrapper, cwd + "/pid"] + argv,
                        cwd=cwd, environment=environment, limits={"LIMIT": 60, "LIMITS": limits}, status=status,
                        main_pid=123, marks=[], window_error=None, verdict=verdict,
                        output_file=put(relative + "/output.txt", text.encode()),
                        pid_file=put(relative + "/pid", b"123\n"), config_file=config,
                        verdict_file=document(relative + "/out.json", verdict) if verdict is not None else None,
                        req_file=req, hook_files=[put(relative + "/hooks/go", b"")],
                        window_files=[put(relative + "/w/go", b"")] if spec.window else [])

        with self.cyclic_sources() as (cases, judges):
            placements, references, refs = [], [], {}
            for index, spec in enumerate(cases.case_table(245)):
                if spec.id == "DIFF-corpus":
                    placements.append(dict(schema_version=1, index=index, limit=245, id=spec.id, name=spec.name))
                    continue
                record = dict(schema_version=1, index=index, limit=245, id=spec.id, name=spec.name,
                              placement="-" if spec.id == spec.name else spec.name[len(spec.id):],
                              tree=spec.tree, j=spec.j, judge=type(spec.judge).__name__, oracle_source=oracle,
                              sel=list(spec.sel), budget=spec.budget, sr=spec.sr,
                              cmp=json.loads(json.dumps(spec.cmp)), hook=spec.hook, window=spec.window,
                              judge_ran=True, judge_exception=False, judge_reason=None, judge_verdict="ok")
                record.update(outcome(spec, spec.name, spec.judge))
                ref = getattr(spec.judge, "ref", None)
                if ref is not None:
                    if ref.key() not in refs:
                        ref.name = "ref-%d" % (len(refs) + 1)
                        rr = dict(schema_version=1, name=ref.name, ref_key=json.loads(json.dumps(ref.key())),
                                  **outcome(ref, ref.name))
                        refs[ref.key()] = rr
                        references.append(rr)
                        document("refs/" + ref.name + "/reference.json", rr)
                    rr = refs[ref.key()]
                    record.update(ref_name=rr["name"], ref_key=rr["ref_key"])
                placements.append(record)
            index = dict(schema_version=1, profile=None, limit=245, placements=placements,
                         references=references, aggregates={case: None for case in self.primary_ids()},
                         steps_log=put("steps.log", b"INERT fixture/forge/readback record\n"),
                         inventory_tsv=put("inventory.tsv", inventory),
                         selected_inventory_tsv=put("selected-inventory.tsv", "".join(
                             "\t".join((case, paths)) + "\n" for case, paths, flag in self.f_inventory()
                             if flag != "tag-above-limit").encode()), trees_failed={}, diff_corpus={})
            for record in placements:
                document("runs/" + record["name"] + "/placement.json", record)
            document("cyclic-placements.json", index)
        metadata = json.loads((directory / "record.json").read_text())
        for name, raw in files.items():
            path = directory / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            metadata["files"][name] = dict(path=str(path), bytes=len(raw), sha256=sha256(raw))
        (directory / "record.json").write_text(json.dumps(metadata))
        capture = check.capture_from_record(directory)
        capture["bindings"] = self.k1_bindings()
        return capture

    def alter_cyclic_native(self, capture, name=None, change=None):
        """Change native leaves and their matching per-Spec sidecar, never stdout aggregate successes."""
        altered = copy.deepcopy(capture)
        path = "out/cyclic/cyclic-placements.json"
        index = json.loads(altered["outputs"][path])
        if name is None:
            change(index)
        else:
            record = next(row for row in index["placements"] if row["name"] == name)
            change(record)
            altered["outputs"]["out/cyclic/runs/" + name + "/placement.json"] = json.dumps(record).encode()
        altered["outputs"][path] = json.dumps(index).encode()
        return altered

    def alter_cyclic_output(self, capture, name, raw):
        altered = copy.deepcopy(capture)
        relative = "runs/" + name + "/output.txt"
        altered["outputs"]["out/cyclic/" + relative] = raw
        return self.alter_cyclic_native(altered, name, lambda row: row.update(
            output_file=dict(path=relative, bytes=len(raw), sha256=sha256(raw))))

    def test_cyclic_placement_evidence(self):
        check = self.check()
        self.assertTrue(callable(getattr(check, "cyclic_placement_findings", None)), "missing native placement reader")
        capture = self.cyclic_native_capture(check)
        rows = [row for row in self.r1_required("candidate") if row["key"].startswith("CY/")]
        cache = {}
        for row in rows:
            with self.subTest(control="cyclic-placement-complete", key=row["key"]):
                self.assertEqual(check._raw_row(row["key"], [capture], cache), (True, "cyclic assertion " + row["key"][3:]))
        index = check._capture_value(capture, "cyclic-placements")
        self.assertEqual(len([r for r in index["placements"] if r["id"] != "DIFF-corpus"]), 621)
        _, native, singletons, additions = self.primary_placements()
        accepting = next(r["name"] for r in additions if r["judge"] == "Accept")
        refusing = next(r["name"] for r in additions if r["judge"] == "Refuse")
        tests = [
            ("cyclic-placement-failed", accepting, lambda r: r.update(judge_reason="native assertion failed", judge_verdict="fail")),
            ("cyclic-placement-wrong-original", accepting, lambda r: r.update(id="S1-sum-rec")),
            ("cyclic-placement-wrong-runtime", accepting, lambda r: r.update(limit=243)),
            ("cyclic-placement-accept-mismatch", accepting, lambda r: r.update(verdict={"INERT": "different verdict"})),
            ("cyclic-placement-refusal-mismatch", refusing, lambda r: r.update(judge_reason="wrong segment", judge_verdict="fail")),
            ("cyclic-placement-evidence-missing", accepting, lambda r: r.update(executed=False)),
            ("cyclic-placement-evidence-missing-singleton", "S1-sum-rec", lambda r: r.update(judge_ran=False)),
            ("cyclic-placement-judge-exception", accepting, lambda r: r.update(judge_exception=True)),
            ("cyclic-placement-command", accepting, lambda r: r["argv"].append("-silent")),
            ("cyclic-placement-limit-type", accepting, lambda r: r["limits"].update(LIMIT=True))]
        for control, name, change in tests:
            altered = self.alter_cyclic_native(capture, name, change)
            original = next(r["id"] for r in self.case_table(245) if r["name"] == name)
            for key in dict.fromkeys(("CY/" + name, "CY/" + original)):
                with self.subTest(control=control, key=key):
                    passed, reason = check._raw_row(key, [altered])
                    self.assertFalse(passed, reason)
                    self.assertIn(name, reason)
            self.assertEqual(altered["stdout"], capture["stdout"])
        for control, name, transform, predicate in (
                ("cyclic-placement-accept-mismatch", accepting, lambda raw: raw + b"INERT changed result\n", "Accept"),
                ("cyclic-placement-refusal-mismatch", refusing,
                 lambda raw: re.sub(rb"segment \w+:", b"segment INERT_wrong_segment:", raw), "Refuse")):
            relative = "out/cyclic/runs/" + name + "/output.txt"
            raw = capture["outputs"][relative]
            altered = self.alter_cyclic_output(capture, name, transform(raw))
            self.assertEqual(check._capture_value(altered, "cyclic-placements")["aggregates"],
                             check._capture_value(capture, "cyclic-placements")["aggregates"])
            with self.subTest(control=control, native_judgment="ok", exit=0 if predicate == "Accept" else 1):
                self.named_findings(check.cyclic_placement_findings("CY/" + name, [altered]), name, predicate, "predicate")
        altered = self.alter_cyclic_native(capture, change=lambda d: d["placements"].append(copy.deepcopy(d["placements"][36])))
        with self.subTest(control="cyclic-placement-duplicate"):
            self.named_findings(check.cyclic_placement_findings("CY/" + accepting, [altered]), "duplicate", accepting)
        for name in (accepting, "S1-sum-rec"):
            altered = copy.deepcopy(capture)
            del altered["outputs"]["out/cyclic/runs/" + name + "/placement.json"]
            self.named_findings(check.cyclic_placement_findings("CY/" + name, [altered]), name, "missing")
        spoof = copy.deepcopy(capture)
        spoof["outputs"] = {key: value for key, value in spoof["outputs"].items() if not key.startswith("out/cyclic/")}
        with self.subTest(control="cyclic-placement-aggregate-spoof"):
            self.named_findings(check.cyclic_placement_findings("CY/" + accepting, [spoof]), "native", accepting)
        claimed = copy.deepcopy(capture)
        claimed["record"]["argv"] = ["echo", "misc/rocqchk_cyclic.sh"]
        with self.subTest(control="cyclic-placement-aggregate-spoof", producer="asserted-script-label"):
            with self.assertRaisesRegex(check.RecordError, "unsupported native cyclic"):
                check._capture_value(claimed, "cyclic-placements")
        for state, raw in (("empty", b""), ("unreadable", b"\xff"), ("wrong-type", b"[]"),
                           ("unknown-version", b'{"schema_version":2}')):
            altered = copy.deepcopy(capture)
            altered["outputs"]["out/cyclic/cyclic-placements.json"] = raw
            with self.subTest(control="cyclic-placement-" + state):
                with self.assertRaises(check.RecordError):
                    check._capture_value(altered, "cyclic-placements")
        # Each native subset boundary goes through the production reader, not a scalar-only counter.
        populations = ([r["name"] for r in self.case_table(245) if r["id"] != "DIFF-corpus"],
                       [r["name"] for r in additions], sorted(singletons))
        self.assertEqual([len(population) for population in populations], [621, 532, 89])
        for population in populations:
            for delta in (-1, 1):
                name = population[-1]
                def change(d, delta=delta, name=name):
                    if delta == -1:
                        d["placements"] = [r for r in d["placements"] if r["name"] != name]
                    else:
                        d["placements"].append(copy.deepcopy(next(r for r in d["placements"] if r["name"] == name)))
                altered = self.alter_cyclic_native(capture, change=change)
                with self.subTest(population=len(population), delta=delta):
                    self.named_findings(check.cyclic_placement_findings("CY/" + name, [altered]), name)
        fields = ("schema_version", "limit", "index", "id", "placement", "tree", "j", "judge", "oracle_source",
                  "sel", "budget", "sr", "cmp", "hook", "window", "executed", "missing_trees", "not_run_reason",
                  "run_exception", "argv", "command_argv", "cwd", "environment", "limits", "status", "main_pid",
                  "marks", "window_error", "verdict", "output_file", "pid_file", "config_file", "verdict_file",
                  "req_file", "hook_files", "window_files", "judge_ran", "judge_exception", "judge_reason", "judge_verdict",
                  "ref_key", "ref_name")
        for field in fields:
            for state in ("absent", "empty", "wrong-type"):
                def change(record, field=field, state=state):
                    if state == "absent":
                        record.pop(field)
                    else:
                        record[field] = "" if state == "empty" else {"INERT_wrong_type": True}
                altered = self.alter_cyclic_native(capture, accepting, change)
                with self.subTest(control="cyclic-placement-field", field=field, state=state):
                    self.named_findings(check.cyclic_placement_findings("CY/" + accepting, [altered]), accepting)
        # Real profile collection calls the same owner. No second placement collector is used.
        header = {"executions": {"candidate": {r["key"]: ["cyclic"] for r in rows}}, "stages": {"candidate": {}}}
        with mock.patch.object(check, "r1_required", return_value=[{k: r[k] for k in ("key", "path", "kind")} for r in rows]):
            profile = check.collect_execution_profile(header, {"cyclic": capture}, "candidate")
        self.assertEqual([r["key"] for r in profile["rows"] if r["status"] == "ok"], [r["key"] for r in rows])
        # The inverse updates the real retained index and per-Spec JSON, preserving aggregate stdout.
        planted = self.tmpdir() / "native-plant"
        shutil.copytree(capture["directory"], planted)
        leaf = check.capture_from_record(planted)
        pointer = "/placements/36/judge_reason"
        check.plant_capture_leaf(leaf, "cyclic-placements", pointer, "INERT native judge failed")
        reread = check.capture_from_record(planted)
        self.assertEqual(check.capture_leaf(reread, "cyclic-placements", pointer), "INERT native judge failed")
        self.assertEqual(reread["stdout"], capture["stdout"])
        self.named_findings(check.cyclic_placement_findings("CY/" + accepting, [reread]), accepting)

    def composition_inputs(self):
        """Independent INERT selection and judgment, separate from historical S_impl."""
        expected = dict(self.k1_bindings(), producer_sessions=["inert-producer"],
                        whole_suite_receipt={"ref": "dispatch://BET-2522/artifact/inert-tester-suite@v2",
                                             "sha256": sha256(b"INERT finished tester receipt v2")},
                        implementer_receipt={"ref": "dispatch://BET-2522/artifact/inert-implementer-suite@v1",
                                             "sha256": sha256(b"INERT finished implementation receipt")})
        judgment = {field: copy.deepcopy(expected[field]) for field in
                    ("H", "C", "C_tree", "C_parents", "source_sha256", "tests_sha256", "tests_generation",
                     "binary_sha256", "image", "ocaml")}
        judgment.update(schema_version=1, verdict="pass", session="inert-independent-reader",
                        whole_suite_receipt=copy.deepcopy(expected["whole_suite_receipt"]),
                        assertion_mapping=self.catalog_source_ref("original-assertion-targets-v4.json"),
                        expanded_rosters={role: self.catalog_source_ref(name) for role, name in EXPANDED_ROSTER_FILES.items()})
        authority = dict(author={"kind": "session", "id": "inert-independent-reader"},
                         receipt_finished="2000-01-01T00:00:01+00:00", created_at="2000-01-01T00:00:02+00:00")
        return {"composition_applicability": judgment, "composition_authority": authority}, expected

    def original_projection(self, profile):
        by_key = {row["key"]: row for row in profile["rows"]}
        projections = {issue: [] for issue in ORIGINAL_INVENTORY_FILES}
        for source in self.catalog_json("original-assertion-targets-v4.json")["rows"]:
            row = copy.deepcopy(source)
            row["judgments"] = [{field: copy.deepcopy(by_key[target["key"]][field]) for field in
                                 ("key", "status", "reason", "raw_outputs", "run_bindings")}
                                for target in source["expanded_assertions"]]
            row["status"] = "ok" if all(j["status"] == "ok" for j in row["judgments"]) else "fail"
            projections[row["issue"]].append(row)
        return projections

    def original_inputs(self):
        facts, expected = self.composition_inputs()
        profile = self.inert_r1("candidate")
        for row in profile["rows"]:
            row.update(raw_outputs=[{"capture": "INERT/" + row["key"], "output": "stdout.txt", "sha256": "a" * 64}],
                       run_bindings={"INERT/" + row["key"]: copy.deepcopy(profile["bindings"])})
        facts.update(profiles={"candidate": profile}, original_assertions=self.original_projection(profile))
        return facts, expected

    def test_original_assertion_crosswalk(self):
        check = self.check()
        self.assertTrue(callable(getattr(check, "validate_original_assertions", None)), "missing original assertion validator")
        facts, expected = self.original_inputs()
        self.assertEqual(check.validate_original_assertions(facts, expected), [])
        self.assertEqual(check.original_assertion_projection(facts["profiles"]["candidate"]), facts["original_assertions"])
        projection = facts["original_assertions"]
        self.assertEqual([len(projection[issue]) for issue in ORIGINAL_INVENTORY_FILES], [151, 450])
        self.assertEqual(sum(len(r["judgments"]) for rows in projection.values() for r in rows), 1160)
        for control in ("original-assertion-missing", "original-assertion-duplicate", "original-assertion-substituted",
                        "original-assertion-wrong-issue", "original-assertion-unmapped", "h1-target-missing",
                        "original-oracle-substituted", "original-assertion-non-equivalent", "original-assertion-raw-missing"):
            altered = copy.deepcopy(facts)
            rows = altered["original_assertions"]["BET-2469"]
            if control.endswith("-missing") and control == "original-assertion-missing":
                rows.pop()
            elif control.endswith("-duplicate"):
                rows[-1] = copy.deepcopy(rows[0])
            elif control.endswith("-substituted") and control != "original-oracle-substituted":
                rows[0]["case_id"] = "INERT-substitution"
            elif control.endswith("-wrong-issue"):
                rows[0]["issue"] = "BET-2483"
            elif control == "original-oracle-substituted":
                rows[0]["source_predicate"]["symbol"] = "behavior_verdict"
            elif control == "h1-target-missing":
                next(r for r in rows if r["case_id"] == "H1-parallel")["expanded_assertions"].pop()
            elif control == "original-assertion-non-equivalent":
                next(r for r in rows if r["case_id"] == "H1-forge")["expanded_assertions"][0]["key"] = "GRADE/parray-630"
            elif control == "original-assertion-unmapped":
                next(r for r in rows if r["case_id"] == "M1-len-past-rec")["expanded_assertions"].pop()
            else:
                rows[0]["judgments"][0]["raw_outputs"] = []
            with self.subTest(control=control):
                self.named_findings(check.validate_original_assertions(altered, expected), "original")
        for state in ("skipped", "not_run", "error", "failed", "", None, True):
            altered = copy.deepcopy(facts)
            altered["original_assertions"]["BET-2469"][0]["judgments"][0]["status"] = state
            with self.subTest(control="original-assertion-state", state=state):
                self.named_findings(check.validate_original_assertions(altered, expected), "BET-2469/S1-sum-rec")
        for issue in ORIGINAL_INVENTORY_FILES:
            for delta in (-1, 1):
                altered = copy.deepcopy(facts)
                rows = altered["original_assertions"][issue]
                rows.pop() if delta == -1 else rows.append(copy.deepcopy(rows[0]))
                with self.subTest(population=len(projection[issue]), qualified=601, delta=delta):
                    self.named_findings(check.validate_original_assertions(altered, expected), issue)
        for delta in (-1, 1):
            altered = copy.deepcopy(facts)
            targets = altered["original_assertions"]["BET-2469"][36]["judgments"]
            targets.pop() if delta == -1 else targets.append(copy.deepcopy(targets[0]))
            with self.subTest(population=1160, distinct_child_targets=707, delta=delta):
                self.named_findings(check.validate_original_assertions(altered, expected), "judgment")
        rows = self.r1_required("candidate")
        mapping = self.catalog_json("original-assertion-targets-v4.json")["rows"]
        self.assertEqual(check.cyclic_source_findings(rows, mapping), [])
        key = "CY/M1-len-past-rec.j1"
        altered = copy.deepcopy(mapping)
        owner = next(r for r in altered if r["case_id"] == "M1-len-past-rec")
        owner["expanded_assertions"] = [t for t in owner["expanded_assertions"] if t["key"] != key]
        with self.subTest(control="cyclic-placement-map-missing"):
            self.named_findings(check.cyclic_source_findings(rows, altered), key)
        for delta in (-1, 1):
            cy = [row for row in rows if row["key"].startswith("CY/")]
            altered = rows[:-1] if delta == -1 else rows + [copy.deepcopy(cy[0])]
            with self.subTest(control="cyclic-placement-roster-missing", population=668, delta=delta):
                self.named_findings(check.cyclic_source_findings(altered, mapping), "CY/")
        # A failed raw placement remains failed in its original, even when every aggregate is still ok.
        altered = copy.deepcopy(facts)
        next(r for r in altered["profiles"]["candidate"]["rows"] if r["key"] == key)["status"] = "fail"
        altered["original_assertions"] = check.original_assertion_projection(altered["profiles"]["candidate"])
        self.named_findings(check.validate_original_assertions(altered, expected), key)
        # Distinct child targets, not just memberships: remove one unique target or add an unknown one.
        for issue, count in (("BET-2469", 707), ("BET-2483", 450)):
            for delta in (-1, 1):
                altered = copy.deepcopy(facts)
                entries = altered["original_assertions"][issue]
                entry = next(r for r in entries if r["case_id"] ==
                             ("M1-len-past-rec" if issue == "BET-2469" else entries[0]["case_id"]))
                if delta == -1:
                    entry["expanded_assertions"].pop()
                    entry["judgments"].pop()
                else:
                    target = dict(entry["expanded_assertions"][-1], key="CY/INERT-extra-target")
                    entry["expanded_assertions"].append(target)
                    entry["judgments"].append(dict(entry["judgments"][-1], key=target["key"]))
                distinct = {t["key"] for r in entries for t in r["expanded_assertions"]}
                self.assertEqual(len(distinct), count + delta)
                with self.subTest(population=count, delta=delta):
                    self.named_findings(check.validate_original_assertions(altered, expected), "original", issue)
        for value in (None, [], "", True, {}, {"BET-2469": [], "BET-2483": []}):
            altered = copy.deepcopy(facts)
            altered["original_assertions"] = value
            with self.subTest(control="original-assertion-malformed", value=value):
                self.named_findings(check.validate_original_assertions(altered, expected), "original")

    # ------------------------------------------------------------------ crafted native predicates (inert records only)

    def crafted_context(self, verdict=None):
        root = self.tmpdir()
        path = root / "verdict.json"
        if verdict is not None:
            path.write_bytes(verdict)
        return types.SimpleNamespace(expand=lambda text: text, verdict=str(path))

    def own_log_capture(self, check, path, role="candidate", data=None, exit=0):
        """An inert native transport, never a claim that a command ran."""
        data = b"==========> SUCCESS <==========\n" if data is None else data
        target = path.replace(".stock.log", ".log")
        return dict(record=dict(argv=["make", target], cwd="/neutral/test-suite", exit=exit,
                                inputs={}, files={path: dict(bytes=len(data), sha256=sha256(data))}),
                    outputs={path: data}, stdout=b"", stderr=b"", purpose=role,
                    bindings=dict(B=B, B_tree=BT, **({} if role == "baseline" else {"C": "1" * 40}),
                                  binary_sha256={"rocqchk": "2" * 64}), inputs={})

    def crafted_h1_records(self, check, cid, logs, role):
        paths = ["misc/rocqchk_lazyopaque.log"] if role == "baseline" and cid == "H1-lazyopaque-stock" else logs
        records = [self.own_log_capture(check, path, role) for path in paths]
        if cid == "H1-compare":
            records[0]["outputs"][paths[0]] += self.fixture_bytes("native-support/compare-532.log.txt")
        if cid in ("H1-lazyopaque", "H1-lazyopaque-stock") and role == "baseline":
            records[0]["inputs"]["/neutral/test-suite/misc/rocqchk_lazyopaque.sh"] = self.fixture_bytes(
                "baseline-content/B/test-suite/misc/rocqchk_lazyopaque.sh")
        if cid == "H1-lazyopaque-stock" and role == "candidate":
            ref = self.crafted_h1_records(check, "H1-lazyopaque", ["misc/rocqchk_lazyopaque.log"], "baseline")[0]
            binary = b"neutral inert executable bytes, never run\n"
            ref["inputs"]["/neutral/reference/rocqchk"] = binary
            ref["bindings"]["binary_sha256"]["rocqchk"] = sha256(binary)
            records[0]["record"]["argv"] = ["env", "ROCQCHK_STOCK=/neutral/reference/rocqchk"] + records[0]["record"]["argv"]
            records[0]["inputs"]["/neutral/reference/rocqchk"] = binary
            records[0]["inputs"]["/neutral/test-suite/misc/rocqchk_lazyopaque.sh"] = (
                TEST_SUITE / "misc/rocqchk_lazyopaque.sh").read_bytes()
            records.append(ref)
        return records

    def crafted_h2_capture(self, check, mode, jobs, role="baseline"):
        """Complete neutral census/selection and retained fixture inputs; no checker executes."""
        capture = self.own_log_capture(check, "neutral.log", role)
        libraries = [dict(name="Stdlib." + name, file=self.measurement_file(n), sha256=sha256(b"neutral object"))
                     for n, name in enumerate(("Neutral", "Other"))]
        if mode != "check":
            libraries += [dict(name="Corelib.N%d" % n, file=self.measurement_file(n), sha256=sha256(b"neutral object"))
                          for n in range(2, 1199)]
        libraries.sort(key=lambda library: library["name"])
        helper = "/neutral/client0/Client0.vo" if mode == "load" else None
        corpus = dict(image=PRIMARY_RUNTIME["image"], load_path=["-coqlib", "/neutral/corpus"],
                      libraries=libraries, helper_file=helper)
        binary = ("neutral %s executable; never run\n" % role).encode()
        executable = "/neutral/%s/bin/rocqchk" % role
        capture["bindings"].update(image=PRIMARY_RUNTIME["image"], binary_sha256={"rocqchk": sha256(binary)})
        capture["inputs"] = {executable: binary, "/neutral/h2-census.tsv": self.measurement_census(),
                             "/neutral/corpus.json": json.dumps(corpus).encode()}
        capture["inputs"].update({library["file"]: b"neutral object" for library in libraries})
        argv = [executable, "-silent", "-o", "-bytecode-compiler", "yes"] + corpus["load_path"] + ["-j", str(jobs)]
        if mode == "load":
            argv += ["-R", "/neutral/client0", "T"] + [arg for lib in libraries for arg in ("-admit", lib["name"])]
            argv += ["-norec", "T.Client0"]
            capture["inputs"][helper] = b"neutral compiled helper; never decoded\n"
            capture["inputs"][helper.removesuffix(".vo") + ".v"] = b"Definition use := Prop.\n"
        else:
            argv += ["-worker-budget", "20"] + [arg for lib in libraries for arg in ("-norec", lib["name"])]
        capture["record"]["argv"] = argv
        capture["stdout"] = b"complete neutral output\n"
        return capture

    def test_crafted_h2_invocations(self):
        check = self.measurement_module()
        for mode in ("load", "check", "norec"):
            for jobs in (1, 16):
                key = "crafted/H2-%s-j%d" % (mode, jobs)
                base = self.crafted_h2_capture(check, mode, jobs)
                head = self.crafted_h2_capture(check, mode, jobs, "candidate")
                self.assertEqual(check.crafted_h2_findings(key, [base, head], "candidate"), [])
                for fault in ("selection-omitted", "matching-reduced-corpus", "wrong-mode", "wrong-image",
                              "missing-census", "missing-corpus-member", "changed-helper", "wrong-binary"):
                    altered = copy.deepcopy([base, head])
                    for capture in altered:
                        corpus = json.loads(capture["inputs"]["/neutral/corpus.json"])
                        if fault in ("selection-omitted", "matching-reduced-corpus"):
                            library = corpus["libraries"][0]
                            option = "-admit" if mode == "load" else "-norec"
                            at = capture["record"]["argv"].index(library["name"])
                            self.assertEqual(capture["record"]["argv"][at - 1], option)
                            del capture["record"]["argv"][at - 1:at + 1]
                            if fault == "matching-reduced-corpus":
                                corpus["libraries"].pop(0)
                                capture["inputs"].pop(library["file"])
                        elif fault == "wrong-mode":
                            other = "norec" if mode != "norec" else "check"
                            replacement = self.crafted_h2_capture(check, other, jobs, capture["purpose"])
                            capture.update(replacement)
                            continue
                        elif fault == "wrong-image":
                            corpus["image"] = capture["bindings"]["image"] = "sha256:" + "0" * 64
                        elif fault == "missing-census":
                            capture["inputs"].pop("/neutral/h2-census.tsv")
                        elif fault == "missing-corpus-member":
                            capture["inputs"].pop(corpus["libraries"][0]["file"])
                        elif fault == "changed-helper":
                            if mode == "load":
                                capture["inputs"][corpus["helper_file"]] = b"different neutral helper\n"
                            else:
                                capture["record"]["argv"][-1] = "Neutral.Unselected"
                        else:
                            capture["inputs"][capture["record"]["argv"][0]] = b"different neutral executable\n"
                        capture["inputs"]["/neutral/corpus.json"] = json.dumps(corpus).encode()
                    # Keep both selections valid; change only one side's retained helper bytes.
                    if fault == "changed-helper" and mode == "load":
                        altered[1] = head
                    with self.subTest(mode=mode, jobs=jobs, fault=fault):
                        self.assertTrue(check.crafted_h2_findings(key, altered, "candidate"))
                same_source = copy.deepcopy(head)
                same_source["bindings"]["C"] = B
                with self.subTest(control="crafted-b-self-comparison", key=key):
                    self.assertIsNot(base, same_source)
                    self.assertEqual(check.crafted_h2_findings(key, [base, same_source], "candidate"),
                                     ["crafted H2 self comparison " + key])
                for fault in ("missing-record", "missing-tool", "unreadable-output"):
                    altered = copy.deepcopy(base)
                    if fault == "missing-tool":
                        altered["record"]["exit"] = 127
                    elif fault == "unreadable-output":
                        altered["stdout"] = None
                    records = [] if fault == "missing-record" else [altered]
                    self.assertEqual(check.crafted_execution(key, records, "baseline")[0], "setup")

    def crafted_native_capture(self, check, role, cid="O1-empty-j1"):
        """Strict synthetic native sidecars. Only one inert row is marked complete; nothing executes."""
        root = "out/crafted/"
        capture = self.own_log_capture(check, "misc/rocqchk_crafted.log", role, exit=2)
        capture["directory"] = self.tmpdir()
        source_paths = dict(line.split("\t") for line in self.fixture_text(
            "catalog/bet2483-kit-v17-inventory.tsv").splitlines())
        names = ["W14-worker-seek-error-j2", "W14-worker-read-error-j2"] + list(source_paths)[:425]
        rows = [dict(id=name, paths=source_paths[name], kind="regression" if source_paths[name] == "H" else "behavior",
                     outcome="ok" if name == cid else "setup", setup=name != cid,
                     reasons=[] if name == cid else ["neutral unexecuted fixture"], exit=1 if name == cid else None)
                for name in names]
        profile = "baseline-b" if role == "baseline" else "strict"
        summary = dict(profile=profile, complete=True, rows=rows,
                       counts=dict(setup_errors=426, behavior_failures=0, regression_failures=0, ok=1, skipped=0))
        with check._crafted_oracle() as native:
            source = next(r for r in native.read_cases(str(TEST_SUITE / "misc/rocqchk_crafted/cases.tsv")) if r["id"] == cid)
        expand = lambda text: re.sub(r"@TREE:([^@]+)@", r"/neutral/trees/\1",
            text.replace("@RC@", "/neutral/bin/rocqchk").replace("@REPRO@", "/neutral/repro/out"))
        argv = ["timeout", "--foreground", "60"] + expand(source["template"]).split()
        lines = source["expect"].get("context", []) + [source["expect"]["last"]]
        data = ("\n".join(expand(line) for line in lines) + "\n").encode()
        values = {"summary.json": (json.dumps(summary) + "\n").encode(), "profile.txt": (profile + "\n").encode(),
                  "trees.log": b"neutral fixture setup log\n",
                  "runs.tsv": (cid + "\t1\t0.100\t-\t" + " ".join(argv[3:]) + "\n").encode(),
                  cid + ".out": data, cid + ".argv.json": json.dumps(argv).encode(),
                  cid + ".status.json": json.dumps(dict(pid=23, exit=1, seconds=0.1, address_space_kib=None,
                                                        stack_kib=8192, timeout_seconds=60)).encode(),
                  cid + ".exit": b"1\n", cid + ".cwd": ("/neutral/cases/" + cid + "\n").encode()}
        capture["outputs"].update({root + name: value for name, value in values.items()})
        return capture

    def test_crafted_reproducer_context(self):
        check = self.check()
        cid = "V1-sumlib-norec-j1"
        capture = self.crafted_native_capture(check, "candidate", cid)
        output = "out/crafted/" + cid + ".out"
        self.assertIn(b"/neutral/repro/out/inputs/honest/X.v", capture["outputs"][output])
        self.assertEqual(check.crafted_execution("crafted/" + cid, [capture], "candidate"), ("pass", []))
        altered = copy.deepcopy(capture)
        altered["outputs"][output] = altered["outputs"][output].replace(b"/repro/out/", b"/repro/")
        status, reasons = check.crafted_execution("crafted/" + cid, [altered], "candidate")
        self.assertEqual(status, "fail")
        self.assertTrue(any("Context:" in reason and "dump" in reason for reason in reasons))

    def test_crafted_stock_candidate_input(self):
        check = self.check()
        key, path = "crafted/H1-lazyopaque-stock", "/neutral/reference/rocqchk"
        records = self.crafted_h1_records(check, "H1-lazyopaque-stock", ["misc/rocqchk_lazyopaque.stock.log"], "candidate")
        self.assertEqual(check.validate_crafted_h1_targets(key, records, "candidate"), [])
        for argv_occurrence in (False, True):
            altered = copy.deepcopy(records)
            altered[0]["inputs"][path] = b"different neutral candidate-path bytes\n"
            if argv_occurrence:
                altered[1]["record"]["argv"].append(path)
            with self.subTest(reference_argv_occurrence=argv_occurrence):
                self.assertEqual(check.validate_crafted_h1_targets(key, altered, "candidate"),
                                 ["crafted H1 wrong ROCQCHK_STOCK binary " + key])
        altered = copy.deepcopy(records)
        altered[0]["inputs"].pop(path)
        self.assertEqual(check.validate_crafted_h1_targets(key, altered, "candidate"),
                         ["crafted H1 missing ROCQCHK_STOCK input " + key])

    def test_baseline_crafted_common_oracle(self):
        check = self.check()
        self.assertTrue(callable(getattr(check, "crafted_oracle_rows", None)), "missing crafted common oracle")
        inventories = {role: check.crafted_oracle_rows(role) for role in ("baseline", "candidate")}
        for role, count in (("baseline", 443), ("candidate", 450)):
            rows = inventories[role]
            self.assertEqual(len(rows), count)
            self.assertEqual([r["key"] for r in rows],
                             [r["key"] for r in self.r1_required(role) if r["key"].startswith("crafted/")])
            for delta in (-1, 0, 1):
                altered = rows[:-1] if delta == -1 else rows + [copy.deepcopy(rows[-1])] if delta else rows
                with self.subTest(population=count, delta=delta):
                    self.assertEqual(bool(check.validate_crafted_oracle_rows(role, altered)), delta != 0)
        baseline = inventories["baseline"]
        self.assertEqual(collections.Counter(r["kind"] for r in baseline), {"behavior": 298, "regression": 145})
        altered = copy.deepcopy(baseline)
        next(r for r in altered if r["kind"] == "regression")["kind"] = "behavior"
        with self.subTest(control="crafted-b-regression-kind"):
            self.assertTrue(check.validate_baseline_crafted_common_oracle(altered))
        originals = {r["case_id"]: r for r in self.catalog_json("original-assertion-targets-v4.json")["rows"]
                     if r["issue"] == "BET-2483"}
        overrides = []
        for row in inventories["candidate"]:
            cid = row["key"].split("/", 1)[1]
            source = originals[cid]
            if "expect" not in source["source_predicate"]:
                continue
            want = copy.deepcopy(source["source_predicate"]["expect"])
            want.update(source.get("candidate_override", {}))
            self.assertEqual(row["expect"], want)
            if "candidate_override" in source:
                overrides.append(cid)
                damaged = copy.deepcopy(inventories["candidate"])
                next(r for r in damaged if r["key"] == row["key"])["expect"] = source["source_predicate"]["expect"]
                with self.subTest(control="crafted-c-admitted-metadata-missing", case=cid):
                    self.assertTrue(check.validate_crafted_oracle_rows("candidate", damaged))
        self.assertEqual(len(overrides), 5)
        damaged = copy.deepcopy(inventories["candidate"])
        next(r for r in damaged if r["expect"] and "last" in r["expect"])["expect"].pop("last")
        with self.subTest(control="crafted-c-oracle-weakened"):
            self.assertTrue(check.validate_crafted_oracle_rows("candidate", damaged))

        # Every retained mask/operator is exercised through the production native judge.
        key = "crafted/O1-empty-j1"
        ctx = self.crafted_context()
        common = dict(exit=1, last="Fatal Error: User error: canonical", contains="canonical",
                      output="canonical", notices=["canonical"], scan={"on": "ref", "drop": []})
        data = b"Fatal Error: User error: historical wording\n"
        with self.subTest(control="crafted-b-wording-only"):
            self.assertEqual(check.crafted_case_verdict(key, "baseline", common, data, 1, ctx)[0], "pass")
            self.assertEqual(check.crafted_case_verdict(key, "candidate", common, data, 1, ctx)[0], "fail")
        examples = (
            ({"exit": 0}, b"", 0, True),
            ({"exit": 1, "block": "canonical"}, data, 1, True),
            ({"exit": 1, "context": ["original dump"], "last": "canonical"},
             b"Context: neutral\n neutral dump\n" + data, 1, True),
            ({"exit": 1, "context": ["original dump"], "last": "canonical"}, data, 1, False),
            ({"exit": 0, "nofatal": True}, data, 0, False),
            ({"exit": 1, "noreport": True}, b"Warning: Statement report stopped\n", 1, False),
            ({"exit": 1, "noanomaly": True}, b"Anomaly\n", 1, False),
            ({"exit": 1, "noerror": True}, b"Error: neutral\n", 1, False),
            ({"exit": 1, "scan": {"on": "output", "drop": []}}, b"\xff", 1, False),
            ({"exit": 1, "scan": {"on": "output", "drop": ["neutral"]}}, b"neutral\n", 1, True),
            ({"exit": 1, "worker": "canonical"},
             data + b"Fatal Error: Worker process 23 exited with code 1\n", 1, True),
            ({"exit": 1, "worker": "canonical"},
             data + b"Fatal Error: Worker process 23 exited with code 2\n", 1, False))
        for expect, output, code, passed in examples:
            with self.subTest(expect=expect, output=output):
                self.assertEqual(check.crafted_case_verdict(key, "baseline", expect, output, code, ctx)[0],
                                 "pass" if passed else "fail")
        for code in (-9, 124, 126, 127, None, True, "1"):
            with self.subTest(control="crafted-b-setup-as-defect", code=code):
                status = check.crafted_case_verdict(key, "baseline", {"exit": 1}, data, code, ctx)[0]
                self.assertEqual(status, "fail" if code in (-9, 124) and type(code) is int else "setup")
        for setup in ("missing-tree", "honest-control", "native", "large-file", "operation-window", "record"):
            with self.subTest(control="crafted-b-setup-as-defect", prerequisite=setup):
                self.assertEqual(check.crafted_case_verdict(key, "baseline", {"exit": 1}, data, 0, ctx,
                                                           setup_errors=[setup])[0], "setup")
        verdict = b'{"theorems":[{"name":"Neutral.fact","verdict":"pass"}],"admitted":[]}\n'
        ctx = self.crafted_context(verdict)
        expect = {"verdict": '{"theorems":[{"name":"Neutral.fact","verdict":"pass"}]}\n'}
        self.assertEqual(check.crafted_case_verdict(key, "baseline", expect, b"", 0, ctx)[0], "pass")
        self.assertEqual(check.crafted_case_verdict(key, "candidate", expect, b"", 0, ctx)[0], "fail")
        self.assertEqual(check.crafted_case_verdict(key, "baseline", {"noverdict": True}, b"", 0, ctx)[0], "fail")
        for target in ("ref", "last", "output"):
            expect = {"exit": 1, "worker": "canonical", "scan": {"on": target, "drop": []}}
            bad = b"Fatal Error: User error: \xff\nFatal Error: Worker process 23 exited with code 1\n"
            self.assertEqual(check.crafted_case_verdict(key, "baseline", expect, bad, 1, ctx)[0],
                             "pass" if target == "last" else "fail")
        for uid, size in zip(CRAFTED_OUNIT_IDS, (18, 17, 10, 17, 8, 1, 10)):
            names = check.crafted_unit_names(uid)
            self.assertEqual(len(names), size)
            text = "\n".join("TEST SUCCEEDED: %s:%d:%s" % (group, n, name) for group in CRAFTED_OUNIT_IDS
                             for n, name in enumerate(check.crafted_unit_names(group)))
            text += "\n*** Ran 81 tests, with 81 successes and 0 failures ***\n"
            self.assertEqual(check.crafted_unit_findings(uid, text, 0), [])
            for delta in (-1, 1):
                lines = text.splitlines()
                own = next(i for i, line in enumerate(lines) if line.startswith("TEST SUCCEEDED: " + uid + ":"))
                changed = lines[:own] + lines[own + 1:] if delta == -1 else [lines[own]] + lines
                self.assertTrue(check.crafted_unit_findings(uid, "\n".join(changed), 0))
            self.assertTrue(check.crafted_unit_findings(uid, text.replace("81 successes", "80 successes"), 0))
            self.assertTrue(check.crafted_unit_findings(uid, text, 1))
        check = self.measurement_module()
        for mode in ("load", "check", "norec"):
            for jobs in (1, 16):
                for role in ("baseline", "candidate"):
                    key = "crafted/H2-%s-j%d" % (mode, jobs)
                    ref = self.crafted_h2_capture(check, mode, jobs)
                    head = self.crafted_h2_capture(check, mode, jobs, "candidate")
                    self.assertEqual(check.crafted_h2_findings(key, [ref] if role == "baseline" else [ref, head], role), [])
                    for value in (b"", b"different\n"):
                        altered = copy.deepcopy(head)
                        altered["stdout"] = value
                        self.assertTrue(check.crafted_h2_findings(key, [ref, altered], "candidate"))
                    for count in (0, 3):
                        self.assertTrue(check.crafted_h2_findings(key, ([ref, head, head])[:count], "candidate"))
        # The same row reader used by collect_execution_profile, with the existing native sidecar grammar.
        for role in ("baseline", "candidate"):
            capture = self.crafted_native_capture(check, role)
            key = "crafted/O1-empty-j1"
            self.assertEqual(check.crafted_execution(key, [capture], role)[0], "pass")
            self.assertEqual(check._raw_row(key, [capture], role=role)[0], True)
            root = "out/crafted/"
            for name in ("summary.json", "profile.txt", "trees.log", "runs.tsv", "O1-empty-j1.out",
                         "O1-empty-j1.argv.json", "O1-empty-j1.cwd", "O1-empty-j1.status.json", "O1-empty-j1.exit"):
                for value in (None, b"", b"unreadable", [], {}):
                    altered = copy.deepcopy(capture)
                    if value is None:
                        altered["outputs"].pop(root + name)
                    else:
                        altered["outputs"][root + name] = value
                    with self.subTest(native_sidecar=name, value=value, role=role):
                        status = check.crafted_execution(key, [altered], role)[0]
                        expected = ("pass" if name == "trees.log" and value == b"unreadable" else
                                    "fail" if name.endswith(".out") and type(value) is bytes else "setup")
                        self.assertEqual(status, expected)
            for code in (126, 127):
                altered = copy.deepcopy(capture)
                altered["record"]["exit"] = code
                self.assertEqual(check.crafted_execution(key, [altered], role)[0], "setup")
            altered = copy.deepcopy(capture)
            altered["record"]["argv"] = ["echo", "misc/rocqchk_crafted.sh"]
            self.assertEqual(check.crafted_execution(key, [altered], role)[0], "setup")
            for delta in (-1, 1):
                altered = copy.deepcopy(capture)
                doc = json.loads(altered["outputs"][root + "summary.json"])
                doc["rows"] = doc["rows"][:-1] if delta == -1 else doc["rows"] + [doc["rows"][-1]]
                altered["outputs"][root + "summary.json"] = json.dumps(doc).encode()
                self.assertEqual(check.crafted_execution(key, [altered], role)[0], "setup")
            for field, boundary in (("stack_kib", 8192), ("timeout_seconds", 60)):
                for delta in (-1, 0, 1):
                    altered = copy.deepcopy(capture)
                    name = root + "O1-empty-j1.status.json"
                    measured = json.loads(altered["outputs"][name])
                    measured[field] = boundary + delta
                    altered["outputs"][name] = json.dumps(measured).encode()
                    self.assertEqual(check.crafted_execution(key, [altered], role)[0], "pass" if delta == 0 else "setup")
        with check._crafted_oracle() as native:
            capture = self.crafted_native_capture(check, "candidate")
            context = check._crafted_context(native, dict(id="neutral", template="@CWD:neutral@ @RQ@ c -q X.v"),
                ["timeout", "--foreground", "60", "/neutral/bin/rocq", "c", "-q", "X.v"],
                "/neutral/trees/neutral", capture, "out/crafted/")
            self.assertEqual(context.expand("@TREE:neutral@"), "/neutral/trees/neutral")

    def test_crafted_h1_targets(self):
        check = self.check()
        self.assertTrue(callable(getattr(check, "validate_crafted_h1_targets", None)), "missing crafted H1 reader")
        groups = [(r["case_id"], r["source_predicate"]["target_logs"])
                  for r in self.catalog_json("original-assertion-targets-v4.json")["rows"]
                  if r["issue"] == "BET-2483" and r["case_id"].startswith("H1-")]
        self.assertEqual([len(logs) for _, logs in groups], [1, 1, 9, 1, 15, 13, 2, 10, 5, 1])
        self.assertEqual(sum(len(logs) for _, logs in groups), 58)
        for role in ("baseline", "candidate"):
            for cid, logs in groups:
                records = self.crafted_h1_records(check, cid, logs, role)
                if role == "baseline" and cid in ("H1-lazyopaque", "H1-lazyopaque-stock"):
                    altered = copy.deepcopy(records)
                    altered[0]["inputs"] = {}
                    with self.subTest(control="crafted-b-wrong-script", role=role, group=cid):
                        self.assertTrue(check.validate_crafted_h1_targets("crafted/" + cid, altered, role))
                self.assertEqual(check.validate_crafted_h1_targets("crafted/" + cid, records, role), [])
                indexed = copy.deepcopy(records)
                for capture in indexed:
                    paths, digests = {}, {}
                    for name, raw in capture["inputs"].items():
                        retained = self.tmpdir() / Path(name).name
                        retained.write_bytes(raw)
                        paths[name], digests[name] = retained, sha256(raw)
                    capture["inputs"] = check.CaptureBytes(paths, digests)
                self.assertEqual(check.validate_crafted_h1_targets("crafted/" + cid, indexed, role), [])
                for n, log in enumerate(logs):
                    if role == "baseline" and cid == "H1-lazyopaque-stock":
                        log = "misc/rocqchk_lazyopaque.log"
                    for control in ("crafted-h1-missing-log", "crafted-h1-wrong-log", "crafted-h1-partial-group",
                                    "crafted-h1-marker-substring", "crafted-h1-wrong-stage"):
                        altered = copy.deepcopy(records)
                        if control in ("crafted-h1-missing-log", "crafted-h1-partial-group"):
                            altered[n]["outputs"].pop(log)
                        elif control == "crafted-h1-wrong-log":
                            altered[n]["outputs"] = {"misc/neutral.log": altered[n]["outputs"][log]}
                        elif control == "crafted-h1-marker-substring":
                            altered[n]["outputs"][log] = b"prefix ==========> SUCCESS <========== suffix\n"
                        else:
                            altered[n]["purpose"] = "baseline" if role == "candidate" else "candidate"
                        with self.subTest(control=control, role=role, group=cid, log=log):
                            self.assertTrue(check.validate_crafted_h1_targets("crafted/" + cid, altered, role))
                for delta in (-1, 1):
                    altered = records[:-1] if delta == -1 else records + [copy.deepcopy(records[-1])]
                    self.assertTrue(check.validate_crafted_h1_targets("crafted/" + cid, altered, role))
        for role in ("baseline", "candidate"):
            records = self.crafted_h1_records(check, "H1-lazyopaque-stock", ["misc/rocqchk_lazyopaque.stock.log"], role)
            self.assertEqual(check.validate_crafted_h1_targets("crafted/H1-lazyopaque-stock", records, role), [])
            own = "misc/rocqchk_lazyopaque.log" if role == "baseline" else "misc/rocqchk_lazyopaque.stock.log"
            substitute = "misc/rocqchk_lazyopaque.stock.log" if role == "baseline" else "misc/rocqchk_lazyopaque.log"
            records[0]["outputs"][substitute] = records[0]["outputs"].pop(own)
            with self.subTest(control="crafted-h1-stock-substituted", role=role):
                self.assertEqual(check.validate_crafted_h1_targets("crafted/H1-lazyopaque-stock", records, role),
                                 ["own log missing/duplicate " + own])

    def test_crafted_h1_setup_is_read_error(self):
        check = self.check()
        key = "crafted/H1-votour"
        required = next(row for row in check.r1_required("baseline") if row["key"] == key)
        path = dict(check.h1_target_groups("BET-2483"))["H1-votour"][0]
        header = {"scope": "baseline", "executions": {"baseline": {key: ["h1"]}}, "stages": {"baseline": {}}}
        records = self.tmpdir()
        (records / "k1.json").write_text("{}")
        for fault in ("none", "missing-tool", "missing-own-log", "predicate"):
            directory = self.transport(self.tmpdir() / "h1", ("ok " + key + "\n").encode(),
                                       exit_code=127 if fault == "missing-tool" else 0, argv=["make", path])
            if fault != "missing-own-log":
                raw = b"not a SUCCESS marker\n" if fault == "predicate" else b"==========> SUCCESS <==========\n"
                log = directory / path
                log.parent.mkdir(parents=True, exist_ok=True)
                log.write_bytes(raw)
                record = json.loads((directory / "record.json").read_bytes())
                record["files"][path] = dict(path=str(log), bytes=len(raw), sha256=sha256(raw))
                (directory / "record.json").write_text(json.dumps(record))
            capture = check.capture_from_record(directory)
            capture.update(purpose="baseline", bindings={field: value for field, value in self.k1_bindings().items()
                                                         if field in check.CAPTURE_FIELDS["baseline"]})
            captures = {"h1": capture}
            with self.subTest(fault=fault), mock.patch.object(check, "r1_required", return_value=[required]):
                status, reasons = check.crafted_execution(key, [capture], "baseline")
                self.assertEqual(status, "pass" if fault == "none" else "fail" if fault == "predicate" else "setup")
                profile = check.collect_execution_profile(header, captures, "baseline")
                verdict = check.profile_verdict(profile)
                self.assertEqual(verdict["status"], status)
                self.assertEqual(verdict["defect_rows"], [])
                if fault not in ("missing-tool", "missing-own-log"):
                    continue
                expected_reason = ("own log unsuccessful execution " if fault == "missing-tool" else
                                   "own log missing/duplicate ") + path
                self.assertEqual(reasons, [expected_reason])
                expected = "READ ERROR setup execution " + key + ": " + expected_reason + "\n"
                self.assertEqual(check.r1_report(profile, {}), (2, expected))
                output = io.StringIO()
                with mock.patch.object(check, "load_bundle", return_value=(header, captures, {})), \
                        mock.patch.object(check, "_bundle_expected", return_value={}), \
                        mock.patch.object(check, "collect_bundle", side_effect=lambda h, c, b:
                                          {"profiles": {"baseline": check.collect_execution_profile(h, c, "baseline")}}), \
                        contextlib.redirect_stdout(output):
                    self.assertEqual(check.main(["r1", "--records", str(records), "--role", "baseline", "--head", B]), 2)
                self.assertEqual(output.getvalue(), expected)

    def test_h1_target_bindings(self):
        check = self.check()
        self.assertTrue(callable(getattr(check, "misc_log_findings", None)), "missing own-MISC reader")
        rows = [r for r in self.r1_required("candidate") if r["key"].startswith("MISC/")]
        self.assertEqual(len(rows), 22)
        for row in rows:
            key, path = row["key"], row["key"].split("/", 1)[1]
            capture = self.own_log_capture(check, path, data=b"\xff\n==========> SUCCESS <==========\r\n")
            self.assertEqual(check.misc_log_findings(key, [capture], "candidate"), [])
            self.assertEqual(check._raw_row(key, [capture])[0], True)
            for control in ("misc-log-missing-own", "misc-log-success-from-other"):
                altered = copy.deepcopy(capture)
                altered["outputs"] = {} if control.endswith("own") else {"misc/neutral.log": capture["outputs"][path]}
                altered["stdout"] = path.encode() + b"\n==========> SUCCESS <==========\n"
                with self.subTest(control=control, key=key):
                    self.assertTrue(check.misc_log_findings(key, [altered], "candidate"))
                    self.assertFalse(check._raw_row(key, [altered])[0])
            for data in (b"", b"==========> FAILURE <==========\n==========> SUCCESS <==========\n",
                         b"prefix ==========> SUCCESS <==========\n"):
                altered = copy.deepcopy(capture)
                altered["outputs"][path] = data
                self.assertTrue(check.misc_log_findings(key, [altered], "candidate"))
            for code in (1, 124, 126, 127, -9, True, None, "0"):
                altered = copy.deepcopy(capture)
                altered["record"]["exit"] = code
                self.assertTrue(check.misc_log_findings(key, [altered], "candidate"))
            self.assertTrue(check.misc_log_findings(key, [capture, capture], "candidate"))
            altered = copy.deepcopy(capture)
            altered["record"]["argv"] = ["printf", path.removesuffix(".log") + ".sh"]
            self.assertTrue(check.misc_log_findings(key, [altered], "candidate"))
            for value in (None, "", [], {}, True):
                altered = copy.deepcopy(capture)
                altered["outputs"][path] = value
                self.assertTrue(check.misc_log_findings(key, [altered], "candidate"))
        for value in (None, "", {}, True, [], [None], [{}]):
            self.assertTrue(check.misc_log_findings(rows[0]["key"], value, "candidate"))

    def test_adapted_candidate_predicates(self):
        check = self.check()
        self.assertTrue(callable(getattr(check, "validate_adapted_candidate_predicates", None)),
                        "missing frozen adapted predicates")
        rows = [r for r in self.catalog_json("original-assertion-targets-v4.json")["rows"]
                if "candidate_predicate" in r]
        self.assertEqual(len(rows), 3)
        self.assertEqual(check.validate_adapted_candidate_predicates(rows), [])
        for issue in ("BET-2469", "BET-2483"):
            self.assertEqual(check.h1_target_groups(issue), self.kit_h1_targets(issue))
        with check._cyclic_oracle() as (native, _):
            judge = next(spec.judge for spec in native.case_table(245) if spec.id == "M4-schema-rec")
            self.assertEqual(check.adapted_native_judge_findings("M4-schema-rec", judge), [])
            for field, value in (("side", "challenge"), ("scanning", True), ("context", False), ("mode", "Dep"),
                                 ("valid", "no"), ("seg", "summary"), ("reason", re.compile("neutral"))):
                altered = copy.deepcopy(judge)
                setattr(altered, field, value)
                self.assertTrue(check.adapted_native_judge_findings("M4-schema-rec", altered))
        for field, control in (("candidate_predicate", "adapted-predicate-missing"),
                               ("native_owner", "adapted-predicate-wrong-owner")):
            altered = copy.deepcopy(rows)
            if field == "candidate_predicate":
                altered[0].pop(field)
            else:
                altered[0]["candidate_predicate"][field]["symbol"] = "neutral"
            with self.subTest(control=control):
                self.assertTrue(check.validate_adapted_candidate_predicates(altered))
        for delta in (-1, 1):
            self.assertTrue(check.validate_adapted_candidate_predicates(rows[:-1] if delta == -1 else rows + [rows[0]]))
        m4 = dict(status=1, lines=["Context: neutral", " neutral object dump",
                  'Fatal Error: User error: Corrupted file "/neutral/X.vo": library T.X, segment opaques: '
                  "Validation failed: neutral. Try to rebuild it."])
        self.assertEqual(check.adapted_candidate_findings("M4-schema-rec", m4), [])
        for control in ("m4-context-missing", "m4-validation-reason-lost"):
            altered = copy.deepcopy(m4)
            altered["lines"] = altered["lines"][2:] if control.endswith("missing") else [
                line.replace("Validation failed: neutral", "neutral") for line in altered["lines"]]
            with self.subTest(control=control):
                self.assertTrue(check.adapted_candidate_findings("M4-schema-rec", altered))
        for row in rows[1:]:
            cid = row["case_id"]
            predicate = row["candidate_predicate"]
            output = (predicate["flat_output_contains"].replace("<case-tree>", "/neutral") +
                      "\nFatal Error: Worker process 23 exited with code 1 \n")
            outcome = dict(status=1, output=output, tree="/neutral", main_pid=17, worker_pids=[23],
                           result="ok", reason="", window="main process 17; stopped at the window: main no, workers 23")
            self.assertEqual(check.adapted_candidate_findings(cid, outcome), [])
            baseline_wording = dict(outcome, output=output.replace("segment opaques", "segment neutral"),
                                    result="fail", reason="no line is the worker's changed-file refusal")
            self.assertEqual(check.adapted_candidate_findings(cid, baseline_wording, "baseline"), [])
            for control in ("w14-operation-window-missing", "w14-restore-missing",
                            "w14-worker-pid-mismatch", "w14-wrong-diagnostic"):
                altered = copy.deepcopy(outcome)
                if control == "w14-operation-window-missing":
                    altered["worker_pids"] = []
                elif control == "w14-restore-missing":
                    altered["result"] = "setup"
                    altered["reason"] = "X.vo could not be put back"
                elif control == "w14-worker-pid-mismatch":
                    altered["output"] = output.replace("process 23", "process 24")
                else:
                    altered["output"] = output.replace("segment opaques", "segment neutral")
                with self.subTest(control=control, case=cid):
                    self.assertTrue(check.adapted_candidate_findings(cid, altered))
            for field in ("window", "worker_pids", "main_pid", "result", "status", "output"):
                for value in (None, "", [], {}, True):
                    altered = copy.deepcopy(outcome)
                    altered[field] = value
                    self.assertTrue(check.adapted_candidate_findings(cid, altered))
            for role in ("baseline", "candidate"):
                capture = self.crafted_native_capture(check, role)
                root = "out/crafted/"
                doc = json.loads(capture["outputs"][root + "summary.json"])
                for native_row in doc["rows"]:
                    complete = native_row["id"] == cid
                    native_row.update(outcome="ok" if complete else "setup", setup=not complete,
                                      reasons=[] if complete else ["neutral unexecuted fixture"],
                                      exit=1 if complete else None)
                capture["outputs"][root + "summary.json"] = json.dumps(doc).encode()
                argv = ["env", "-u", "OCAMLRUNPARAM", "ROCQCHK_OPAQUE_AT=before:T.X:/neutral/window",
                        "/neutral/bin/rocqchk", "-o", "-bytecode-compiler", "yes", "-j", "2",
                        "-Q", "/neutral", "T", "-norec", "T.X"]
                raw = {".out": output.encode(), ".argv": ("\0".join(argv) + "\0").encode(),
                       ".cwd": b"/neutral/test-suite\n", ".exit": b"1\n", ".result": b"ok\n", ".reason": b"\n",
                       ".window": b"main process 17; stopped at the window: main no, workers 23\n"}
                capture["outputs"].update({root + cid + suffix: data for suffix, data in raw.items()})
                self.assertEqual(check.crafted_execution("crafted/" + cid, [capture], role)[0], "pass")
                for suffix in (".argv", ".cwd", ".exit", ".result", ".reason", ".window"):
                    altered = copy.deepcopy(capture)
                    altered["outputs"].pop(root + cid + suffix)
                    self.assertEqual(check.crafted_execution("crafted/" + cid, [altered], role)[0], "setup")

    def test_crafted_reference_capture_reuse(self):
        check = self.check()
        self.assertTrue(callable(getattr(check, "crafted_reference_phase", None)), "missing narrow B-reference binding")
        sources = self.catalog_json("original-assertion-targets-v4.json")["rows"]
        keys = {"crafted/" + r["case_id"] for r in sources if r["issue"] == "BET-2483" and
                r["source_predicate"].get("symbol") == "judge_h2"}
        keys.update(r["key"] for r in self.catalog_json("expanded-release-candidate-v3.json")["rows"]
                    if "stock_predicate" in r)
        self.assertEqual(check.crafted_reference_keys(), keys)
        self.assertEqual(len(keys), 7)
        key = next("crafted/" + r["case_id"] for r in sources if r["issue"] == "BET-2483" and
                   r["source_predicate"].get("symbol") == "judge_h2")
        _, base_header = self.build_profile_bundle(role="baseline")
        _, head_header = self.build_profile_bundle(profiles=("focused-developer",))
        base_identity = base_header["identities"]["baseline"]
        head_identity = head_header["identities"]["candidate"]
        binding = check._profile_expectation(base_identity, "baseline", "focused-developer")
        header = dict(scope="pair", collection_contract=check.COLLECTION_CONTRACT,
                      identities=dict(baseline=base_identity, candidate=head_identity),
                      executions=dict(baseline={key: ["reference"]}, candidate={key: ["head", "reference"]}))
        self.assertEqual(check.crafted_reference_phase(header, {"reference": binding}, key, "reference", "candidate"), "baseline")
        facts, expected = self.original_inputs()
        base_binding = {field: value for field, value in self.k1_bindings().items() if field in check.CAPTURE_FIELDS["baseline"]}
        expected["roles"] = dict(baseline=copy.deepcopy(base_binding), candidate=copy.deepcopy(self.k1_bindings()))
        reference = dict(key=key, kind="regression", path="test-suite/misc/rocqchk_crafted.sh", status="ok", reason="",
                         raw_outputs=[dict(capture="reference", output="stdout.txt", sha256=sha256(b"neutral output\n"))],
                         run_bindings={"reference": copy.deepcopy(base_binding)})
        facts["profiles"]["baseline"] = dict(role="baseline", bindings=base_binding, rows=[reference], stages=[])
        head = next(r for r in facts["profiles"]["candidate"]["rows"] if r["key"] == key)
        head["raw_outputs"] += copy.deepcopy(reference["raw_outputs"])
        head["run_bindings"]["reference"] = copy.deepcopy(base_binding)
        facts["original_assertions"] = self.original_projection(facts["profiles"]["candidate"])
        self.assertEqual(check.validate_original_assertions(facts, expected), [])
        controls = ("crafted-reference-other-key", "crafted-reference-baseline-id-missing",
                    "crafted-reference-candidate-purpose", "crafted-reference-wrong-b-binding",
                    "crafted-reference-retained-bytes-changed", "crafted-reference-candidate-scope")
        for control in controls:
            changed, want = copy.deepcopy(facts), copy.deepcopy(expected)
            entry = next(r for r in changed["profiles"]["candidate"]["rows"] if r["key"] == key)
            if control == "crafted-reference-other-key":
                other = next(r for r in changed["profiles"]["candidate"]["rows"] if r["key"] == "crafted/O1-empty-j1")
                other["run_bindings"]["reference"] = entry["run_bindings"].pop("reference")
                other["raw_outputs"] += [entry["raw_outputs"].pop()]
            elif control == "crafted-reference-baseline-id-missing":
                changed["profiles"]["baseline"]["rows"][0]["run_bindings"] = {}
            elif control == "crafted-reference-candidate-purpose":
                entry["run_bindings"]["reference"] = copy.deepcopy(self.k1_bindings())
            elif control == "crafted-reference-wrong-b-binding":
                entry["run_bindings"]["reference"]["source_sha256"] = "0" * 64
            elif control == "crafted-reference-retained-bytes-changed":
                entry["raw_outputs"][-1]["sha256"] = sha256(b"different neutral bytes\n")
            else:
                changed["profiles"].pop("baseline")
                want["roles"].pop("baseline")
            changed["original_assertions"] = self.original_projection(changed["profiles"]["candidate"])
            with self.subTest(control=control):
                self.assertTrue(check.validate_original_assertions(changed, want))
        for control in controls[:4] + controls[5:]:
            changed, observed = copy.deepcopy(header), {"reference": copy.deepcopy(binding)}
            target = key
            if control == "crafted-reference-other-key":
                target = "crafted/O1-empty-j1"
            elif control == "crafted-reference-baseline-id-missing":
                changed["executions"]["baseline"][key] = []
            elif control == "crafted-reference-candidate-purpose":
                observed["reference"] = check._profile_expectation(head_identity, "candidate", "focused-developer")
            elif control == "crafted-reference-wrong-b-binding":
                observed["reference"]["source_sha256"] = "0" * 64
            else:
                changed["scope"] = "candidate"
                changed["identities"].pop("baseline")
                changed["executions"].pop("baseline")
            with self.subTest(control=control, boundary="capture-purpose"):
                with self.assertRaises(check.RecordError):
                    check.crafted_reference_phase(changed, observed, target, "reference", "candidate")

    def measurement_file(self, index):
        if index < 2:
            return "/neutral/corpus/user-contrib/Stdlib/" + ("Neutral" if index == 0 else "Other") + ".vo"
        return "/neutral/corpus/theories/N%d.vo" % index

    def measurement_census(self, files=1199):
        """Strict SYNTHETIC census: neutral paths/counts, not a measured image corpus."""
        return ("file\tsegment\tobjects\n" + "".join(
            "%s\t%s\t%d\n" % (self.measurement_file(n), segment, 10 + n + index)
            for n in range(files) for index, segment in enumerate(("summary", "library", "opaques")))).encode()

    def measurement_module(self):
        check = self.check()
        census = self.measurement_census()
        # The real pins remain in production. These stand-ins authenticate ONLY these synthetic bytes.
        for field, value in (("H2_CENSUS_PIN", (len(census), sha256(census))),
                             ("MEASUREMENT_WRAPPER_SHA256", sha256(b"neutral wrapper; never executed\n"))):
            patcher = mock.patch.object(check, field, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        return check

    def measurement_capture(self, check, case, repeat=1, reading=1):
        """SYNTHETIC capture of one fresh runcase.py invocation and declared plan fields.

        No native measurement producer exists in the kit yet. result.json follows kit v7 runcase.py;
        measurement.json retains units/owner/ceiling/finite Job memory and a corpus/load-path manifest.
        The nested Client0 compile is an inert schema-1 transport, not evidence that compilation ran.
        """
        census = case.startswith("H2-corpus-")
        row = case.removeprefix("STD-rss-")
        h2 = census or row.startswith("h2-")
        jobs = case.rsplit("-j", 1)[1]
        limit = 9000 if row == "p-j1" else 3600
        root = self.tmpdir()
        directory = "/neutral/runs/%s-r%d" % (case, repeat)
        binary = b"neutral installed checker; never executed\n"
        compiler = b"neutral installed compiler; never executed\n"
        wrapper = b"neutral wrapper; never executed\n"
        source = b"Definition use := Prop.\n"
        recipe = b"# neutral recipe fixture; never executed\nexport BET2469_NO_FALLBACK=1\n"
        profile = dict(path="kit/treebuild.sh", sha256=sha256(recipe),
                       recipe="tb_recipe_release", setup=None, build="tb_build_release", install_prefix="release-prefix")
        binding = dict(self.k1_bindings(), build_profile="release-install", recipe_source=profile,
                       runtime_identity=PRIMARY_RUNTIME, binary_sha256={"rocqchk": sha256(binary), "rocq": sha256(compiler)})
        libraries = [dict(name="Stdlib." + name, file=self.measurement_file(n), sha256=sha256(b"neutral object"))
                     for n, name in enumerate(("Neutral", "Other"))]
        if h2:
            libraries += [dict(name="Corelib.N%d" % n, file=self.measurement_file(n), sha256=sha256(b"neutral object"))
                          for n in range(2, 1199)]
        libraries.sort(key=lambda lib: lib["name"])
        names = [lib["name"] for lib in libraries]
        load_path = ["-coqlib", "/neutral/corpus"]
        helper = "/neutral/client0/Client0.vo" if h2 else None
        corpus = dict(image=PRIMARY_RUNTIME["image"], load_path=load_path, libraries=libraries, helper_file=helper)
        argv = ["/w/release-prefix/bin/rocqchk"] + (["-d", "checker-scan"] if census else [])
        argv += ["-silent", "-o", "-bytecode-compiler", "yes"] + load_path + ["-j", jobs]
        argv += (["-R", "/neutral/client0", "T"] + [v for name in names for v in ("-admit", name)] +
                 ["-norec", "T.Client0"]) if h2 else (
                     ["-worker-budget", "20"] + [v for name in names for v in ("-norec", name)])
        hook = "T.Client0" if h2 else "none"
        env = ["OCAMLRUNPARAM=b"]
        if h2:
            env += ["ROCQCHK_%s_AT=before:T.Client0:%s/hooks/%s" % (kind.upper(), directory, kind)
                    for kind in ("intern", "check")]
        command = ["timeout", "--foreground", str(limit), "env"] + env + [argv[0], "-d", "misc"] + argv[1:]
        lines = []
        if census:
            for line in self.measurement_census().decode().splitlines()[1:]:
                path, segment, objects = line.split("\t")
                lines.append("scan Neutral %s %s mode=Root validated=yes grammar=current by=main at=intern "
                             "bytes=1 objects=%s edges=0 lookups=0" % (path, segment, objects))
            lines += ["scan T.Client0 %s %s mode=Root validated=yes grammar=current by=main at=intern "
                      "bytes=1 objects=1 edges=0 lookups=0" % (helper, segment)
                      for segment in ("summary", "library", "opaques")]
        output = ("\n".join(lines) + "\n").encode()
        result = dict(command=command, cwd=directory, exit=0, signal=None, elapsed_s=0.1, peak_rss_kib=reading,
                      user_s=0.1, sys_s=0.0, marks={"intern": ["before-23"], "check": ["before-23"]} if h2 else
                      {"intern": [], "check": []}, hook_lib=hook, limit_s=limit, stack_kib=8192, as_kib=None,
                      survivors=[], output_bytes=len(output))
        metadata = dict(schema_version=1, units="KiB",
                        measurement_owner="resource.getrusage(RUSAGE_CHILDREN).ru_maxrss",
                        ceiling_kib=None if census else
                        {"p-j1": 579222, "p-j16": 928019, "h2-j1": 902458, "h2-j16": 589163}[row],
                        job_memory_kib=33554432)
        job = dict(apiVersion="batch/v1", kind="Job", metadata={"uid": "neutral-job"},
                   spec={"template": {"spec": {"containers": [{"name": "measurement",
                       "image": "neutral@" + PRIMARY_RUNTIME["image"], "resources": {"limits": {"memory": "32Gi"}}}]}}},
                   status={"succeeded": 1})
        inputs = {"/neutral/kit/runcase.py": wrapper, argv[0]: binary,
                  "/w/release-prefix/bin/rocq": compiler, "/neutral/build-identity.json": json.dumps(binding).encode(),
                  "/neutral/corpus.json": json.dumps(corpus).encode(), "/neutral/kit/treebuild.sh": recipe}
        inputs.update({lib["file"]: b"neutral object" for lib in libraries})
        inputs["/neutral/h2-census.tsv"] = self.measurement_census()
        wrapper_argv = ["python3", "/neutral/kit/runcase.py", "--dir", directory, "--limit", str(limit),
                        "--stack", "8192", "--as", "none", "--hook-lib", hook, "--"] + argv
        self.transport(root, b"", argv=wrapper_argv, inputs={path: sha256(raw) for path, raw in inputs.items()})
        for name, raw in (("result.json", json.dumps(result).encode()), ("output.txt", output),
                          ("measurement.json", json.dumps(metadata).encode()), ("job.json", json.dumps(job).encode())):
            (root / name).write_bytes(raw)
        if h2:
            client_inputs = {"/neutral/client0/Client0.v": source, "/w/release-prefix/bin/rocq": compiler,
                             "/neutral/build-identity.json": json.dumps(binding).encode()}
            nested = self.transport(root / "client0-compile", b"",
                argv=["/w/release-prefix/bin/rocq", "c", "-q", "-noinit", "-R", ".", "T", "Client0.v"],
                inputs={path: sha256(raw) for path, raw in client_inputs.items()})
            native = json.loads((nested / "record.json").read_bytes())
            native["cwd"] = "/neutral/client0"
            (nested / "Client0.vo").write_bytes(b"neutral helper object")
            native["files"]["Client0.vo"] = dict(path=str(nested / "Client0.vo"), bytes=len(b"neutral helper object"),
                                                sha256=sha256(b"neutral helper object"))
            (nested / "record.json").write_text(json.dumps(native))
            inputs.update(client_inputs)
            inputs[helper] = b"neutral helper object"
            for kind in ("intern", "check"):
                go = root / "hooks" / kind / "go"
                go.parent.mkdir(parents=True, exist_ok=True)
                go.write_bytes(b"")
        record = json.loads((root / "record.json").read_bytes())
        record["inputs"] = record["inputs_after"] = {path: sha256(raw) for path, raw in inputs.items()}
        for path in root.rglob("*"):
            if path.is_file() and path.name != "record.json":
                name = path.relative_to(root).as_posix()
                record["files"][name] = dict(path=str(path), bytes=path.stat().st_size, sha256=sha256(path.read_bytes()))
        if h2:
            name = "client0-compile/record.json"
            record["files"][name] = dict(path=str(root / name), bytes=(root / name).stat().st_size,
                                        sha256=sha256((root / name).read_bytes()))
        (root / "record.json").write_text(json.dumps(record))
        capture = check.capture_from_record(root, "output.txt" if census else "result.json")
        capture.update(inputs=inputs, bindings=binding, purpose="candidate")
        return capture

    def measurement_result(self, capture, **changes):
        result = json.loads(capture["outputs"]["result.json"])
        result.update(changes)
        capture["outputs"]["result.json"] = json.dumps(result).encode()
        # Deliberate semantic mutations keep the complete output authenticated, like rewrite_stream().
        output = capture["outputs"]["output.txt"]
        capture["record"]["files"]["output.txt"].update(bytes=len(output), sha256=sha256(output))

    def measurement_native_control(self, check, control, key, captures):
        """The CLI inverse and real required-record reader on SYNTHETIC native leaves, not a release bundle."""
        root = self.tmpdir()
        header = dict(collection_contract=check.COLLECTION_CONTRACT, records={}, input_paths={}, files={},
                      executions={"candidate": {key: []}})
        for index, capture in enumerate(captures):
            identifier = "sample-%d" % index
            shutil.copytree(capture["directory"], root / identifier)
            paths = {}
            for original, raw in capture["inputs"].items():
                relative = "inputs/" + sha256(raw)
                if relative not in header["files"]:
                    path = root / relative
                    path.parent.mkdir(exist_ok=True)
                    path.write_bytes(raw)
                paths[original] = relative
                header["files"][relative] = {}
            header["input_paths"][identifier] = paths
            header["records"][identifier] = dict(path=identifier, output=capture["output"], kind="execution",
                bindings=paths["/neutral/build-identity.json"])
            header["executions"]["candidate"][key].append(identifier)
            for path in (root / identifier).rglob("*"):
                if path.is_file():
                    header["files"][path.relative_to(root).as_posix()] = {}
        bundle = root / "k1.json"
        check._refresh_copy(root, header, bundle)
        check._plant_measurement_control(root, header, control)
        check._refresh_copy(root, header, bundle)
        result = []
        for identifier in header["executions"]["candidate"][key]:
            paths = {original: root / path for original, path in header["input_paths"][identifier].items()}
            capture = check.capture_from_record(root / identifier, header["records"][identifier]["output"], paths)
            capture.update(purpose="candidate", bindings=json.loads(capture["inputs"]["/neutral/build-identity.json"]))
            result.append(capture)
        self.assertFalse(check._raw_row(key, result)[0], control)

    def test_h2_scanner_census(self):
        check = self.check()
        self.assertTrue(callable(getattr(check, "validate_h2_scanner_census", None)), "missing H2 census reader")
        self.assertEqual(check.H2_CENSUS_PIN,
                         (318440, "1a63dee0477cb3db512495aa3aaa0108b2cc8c69f792e3c8c613622fa57af560"))
        self.assertEqual(check.MEASUREMENT_WRAPPER_SHA256,
                         "10f7bbd8fa2bcd595639336c94660497435ca67c83a1a64ec2e376ece492aa97")
        check = self.measurement_module()
        controls = ("h2-census-wrong-pin", "h2-census-invalid-manifest", "h2-census-missing-scan",
                    "h2-census-wrong-objects", "h2-census-extra-scan", "h2-census-duplicate-scan",
                    "h2-census-helper-mismatch", "h2-census-malformed-scan", "h2-census-not-run",
                    "h2-census-run-failed", "h2-census-wrong-image", "h2-census-limit-missing",
                    "h2-census-limit-type", "h2-census-limit-stack-mismatch", "h2-census-limit-as-cap",
                    "h2-census-limit-time-limit-mismatch")
        for jobs in (1, 16):
            case = "H2-corpus-j%d" % jobs
            key = "original2469/" + case
            capture = self.measurement_capture(check, case)
            self.assertEqual(check.validate_h2_scanner_census(key, [capture]), [])
            self.assertTrue(check._raw_row(key, [capture])[0])
            for raw in (None, b"", b"\xff", [], {}):
                altered = copy.deepcopy(capture)
                if raw is None:
                    altered["inputs"].pop("/neutral/h2-census.tsv")
                else:
                    altered["inputs"]["/neutral/h2-census.tsv"] = raw
                self.assertTrue(check.validate_h2_scanner_census(key, [altered]))
            lines = capture["outputs"]["output.txt"].decode().splitlines()
            ignored = copy.deepcopy(capture)
            ignored["outputs"]["output.txt"] += (
                lines[0].replace("by=main", "by=worker") + "\n" +
                lines[0].replace("at=intern", "at=read") + "\n").encode()
            self.measurement_result(ignored, output_bytes=len(ignored["outputs"]["output.txt"]))
            self.assertEqual(check.validate_h2_scanner_census(key, [ignored]), [])
            for control in controls:
                with self.subTest(control=control, jobs=jobs):
                    self.assertIn(control, check._known_cases("k1"))
                    altered = check.measurement_control(control, key, [capture])
                    self.assertTrue(check.validate_h2_scanner_census(key, altered))
                    self.measurement_native_control(check, control, key, [capture])
            for fault in (lines[:-1], lines + [lines[-1]],
                          [line.replace("scan T.Client0 ", "scan Neutral ") for line in lines],
                          ["scan malformed"] + lines, ["Fatal Error: neutral"] + lines):
                altered = copy.deepcopy(capture)
                altered["outputs"]["output.txt"] = ("\n".join(fault) + "\n").encode()
                self.measurement_result(altered, output_bytes=len(altered["outputs"]["output.txt"]))
                self.assertTrue(check.validate_h2_scanner_census(key, [altered]))
            for values in ([], [capture, capture], None, {}, [None], [{}]):
                self.assertTrue(check.validate_h2_scanner_census(key, values))
            self.assertTrue(check.validate_h2_scanner_census(key, [capture], role="baseline"))
            self.measurement_limit_rows(check, key, [capture], check.validate_h2_scanner_census)
            self.measurement_context_rows(check, key, [capture], check.validate_h2_scanner_census)
        # Authenticate first, then exercise every structural census boundary with its OWN stand-in pin.
        original = self.measurement_census()
        rows = original.splitlines(keepends=True)
        malformed = (b"", b"\xff", b"wrong\n" + b"".join(rows[1:]), b"".join(rows[:-1]),
                     original + rows[1], original + b"/neutral/extra.vo\tsummary\t1\n",
                     original.replace(b"\tsummary\t", b"\tunknown\t", 1),
                     original.replace(b"\t10\n", b"\tTrue\n", 1),
                     original.replace(b"/neutral/corpus/theories/N2.vo", b"/neutral/corpus/theories/./N3.vo"),
                     self.measurement_census(1198), self.measurement_census(1200),
                     original.replace(b"/neutral/corpus/theories/N1198.vo", b"/neutral/corpus/theories/N1197.vo"))
        for raw in malformed:
            altered = self.measurement_capture(check, "H2-corpus-j1")
            altered["inputs"]["/neutral/h2-census.tsv"] = raw
            with self.subTest(manifest_bytes=len(raw)), mock.patch.object(check, "H2_CENSUS_PIN", (len(raw), sha256(raw))):
                self.assertTrue(check.validate_h2_scanner_census("original2469/H2-corpus-j1", [altered]))

    def measurement_populations(self, check):
        rows = [row for row in self.r1_required("candidate") if row["key"].startswith("original2469/")]
        captures, mapping = {}, {}
        for row in rows:
            case = row["key"].split("/", 1)[1]
            mapping[row["key"]] = []
            for repeat in range(1, 2 if case.startswith("H2-") else 4):
                identifier = "measurement-%d" % len(captures)
                captures[identifier] = self.measurement_capture(check, case, repeat)
                mapping[row["key"]].append(identifier)
        self.assertEqual((len(rows), len(captures)), (6, 14))
        header = dict(executions={"candidate": mapping}, identities={"candidate": {}},
                      stages={"candidate": {"compile": next(iter(captures))}})
        with mock.patch.object(check, "r1_required", return_value=rows):
            collected = check.collect_execution_profile(header, captures, "candidate")
            self.assertEqual([row["status"] for row in collected["rows"]], ["ok"] * 6)
            self.assertEqual(sum("measurement" in row for row in collected["rows"]), 4)
            for prefix, count in (("H2-corpus-", 2), ("STD-rss-", 4)):
                own = [key for key in mapping if key.startswith("original2469/" + prefix)]
                self.assertEqual(len(own), count)
                for delta in (-1, 1):
                    altered = copy.deepcopy(header)
                    target = altered["executions"]["candidate"]
                    if delta == -1:
                        del target[own[0]]
                    else:
                        target["original2469/" + prefix + "neutral"] = target[own[0]]
                    with self.subTest(measurement_population=count, delta=delta):
                        with self.assertRaises(check.RecordError):
                            check.collect_execution_profile(altered, captures, "candidate")

    def measurement_context_rows(self, check, key, captures, validator):
        for name in ("result.json", "measurement.json", "job.json"):
            original = json.loads(captures[0]["outputs"][name])
            for field in original:
                for value in (None, "", [], {}, True):
                    altered = copy.deepcopy(captures)
                    document = dict(original, **{field: value})
                    altered[0]["outputs"][name] = json.dumps(document).encode()
                    with self.subTest(key=key, sidecar=name, field=field, invalid=value):
                        # Null AS/signal and the census's null ceiling are the actual valid native values.
                        accepted = value is None and field in ("as_kib", "signal", "ceiling_kib") and original[field] is None
                        # Empty survivors is a successful native run; empty p-hook marks are handled separately.
                        accepted |= value == [] and type(value) is list and field == "survivors"
                        ignored = name == "result.json" and (field in ("elapsed_s", "user_s", "sys_s") or
                                  (field == "peak_rss_kib" and "H2-corpus-" in key))
                        accepted |= ignored
                        self.assertEqual(not validator(key, altered), accepted)
                altered = copy.deepcopy(captures)
                document = dict(original)
                del document[field]
                altered[0]["outputs"][name] = json.dumps(document).encode()
                # Timing/cgroup diagnostics are retained but are not alternative measurement predicates.
                required = (name != "result.json" or field not in
                            ("elapsed_s", "peak_rss_kib", "user_s", "sys_s"))
                if field == "peak_rss_kib" and "STD-rss-" in key:
                    required = True
                self.assertEqual(bool(validator(key, altered)), required)
        for raw in (b"", b"\xff", b"{}", b"[]", b'{"image":null,"image":null}'):
            altered = copy.deepcopy(captures)
            altered[0]["inputs"]["/neutral/corpus.json"] = raw
            self.assertTrue(validator(key, altered))
        corpus = json.loads(captures[0]["inputs"]["/neutral/corpus.json"])
        for fault in ("missing-member", "extra-member", "duplicate-member", "objects-changed", "unknown-field"):
            altered = copy.deepcopy(captures)
            document = copy.deepcopy(corpus)
            if fault == "missing-member":
                document["libraries"].pop()
            elif fault == "extra-member":
                document["libraries"].append(dict(name="Neutral.Extra", file="/neutral/extra.vo", sha256="0" * 64))
            elif fault == "duplicate-member":
                document["libraries"].append(document["libraries"][0])
            elif fault == "objects-changed":
                document["libraries"][0]["sha256"] = "0" * 64
            else:
                document["unknown"] = True
            altered[0]["inputs"]["/neutral/corpus.json"] = json.dumps(document).encode()
            self.assertTrue(validator(key, altered))
        # Shrink BOTH the manifest and real native argv. Agreement alone must not replace the pinned workload.
        altered = copy.deepcopy(captures)
        document = copy.deepcopy(corpus)
        removed = document["libraries"].pop()["name"]
        for capture in altered:
            capture["inputs"]["/neutral/corpus.json"] = json.dumps(document).encode()
            command = capture["record"]["argv"]
            at = command.index(removed)
            del command[at - 1:at + 1]
            result = json.loads(capture["outputs"]["result.json"])
            at = result["command"].index(removed)
            del result["command"][at - 1:at + 1]
            capture["outputs"]["result.json"] = json.dumps(result).encode()
        with self.subTest(key=key, control="source-bound-corpus-shrunk-with-matching-argv"):
            self.assertTrue(validator(key, altered))
        for state in ("not_run", "not_run_reason", "skipped", "status", "error", "failed"):
            for value in (None, "", True, "failed"):
                altered = copy.deepcopy(captures)
                self.measurement_result(altered[0], **{state: value})
                self.assertTrue(validator(key, altered))
        for field, value in (("source_sha256", "0" * 64), ("binary_sha256", {"rocqchk": "0" * 64}),
                             ("image", "sha256:" + "0" * 64), ("build_profile", "focused-developer")):
            altered = copy.deepcopy(captures)
            altered[0]["bindings"][field] = value
            self.assertTrue(validator(key, altered))
        for fault in ("misc", "checker-scan", "OCAMLRUNPARAM=b", "T.Client0"):
            altered = copy.deepcopy(captures)
            result = json.loads(altered[0]["outputs"]["result.json"])
            if fault in result["command"]:
                result["command"].remove(fault)
            else:
                result["command"].append(fault)
            altered[0]["outputs"]["result.json"] = json.dumps(result).encode()
            self.assertTrue(validator(key, altered))
        for memory in (None, True, 0, "", "0", "unlimited", "-1Gi", "31Gi", "33Gi"):
            altered = copy.deepcopy(captures)
            job = json.loads(altered[0]["outputs"]["job.json"])
            job["spec"]["template"]["spec"]["containers"][0]["resources"]["limits"]["memory"] = memory
            altered[0]["outputs"]["job.json"] = json.dumps(job).encode()
            self.assertTrue(validator(key, altered))
        if corpus["helper_file"] is not None:
            for name in ("record.json", "argv.json", "stdout.txt", "stderr.txt", "status.txt", "Client0.vo"):
                altered = copy.deepcopy(captures)
                altered[0]["outputs"].pop("client0-compile/" + name)
                self.assertTrue(validator(key, altered))
            for kind in ("intern", "check"):
                altered = copy.deepcopy(captures)
                altered[0]["outputs"].pop("hooks/" + kind + "/go")
                self.assertTrue(validator(key, altered))

    def measurement_limit_rows(self, check, key, captures, validator):
        limit = 9000 if key.endswith("STD-rss-p-j1") else 3600
        for field, values in (("stack_kib", (8191, 8192, 8193, None, True, "8192", 8192.0)),
                              ("limit_s", (limit - 1, limit, limit + 1, None, True, str(limit), float(limit))),
                              ("as_kib", (None, 0, 8192, True, False, 8192.0, "none", "unlimited", -1))):
            for value in values:
                altered = copy.deepcopy(captures)
                self.measurement_result(altered[0], **{field: value})
                wanted = (type(value) is int and value == (8192 if field == "stack_kib" else limit)
                          if field != "as_kib" else value is None)
                with self.subTest(key=key, limit_field=field, value=value):
                    self.assertEqual(not validator(key, altered), wanted)
            altered = copy.deepcopy(captures)
            result = json.loads(altered[0]["outputs"]["result.json"])
            del result[field]
            altered[0]["outputs"]["result.json"] = json.dumps(result).encode()
            self.assertTrue(validator(key, altered))
        for option in ("--stack", "--as", "--limit"):
            for mode in ("missing", "duplicate", "disconnected"):
                altered = copy.deepcopy(captures)
                argv = altered[0]["record"]["argv"]
                at = argv.index(option)
                if mode == "missing":
                    del argv[at:at + 2]
                elif mode == "duplicate":
                    argv[at:at] = argv[at:at + 2]
                else:
                    argv[at + 1] = "8191"
                with self.subTest(key=key, native_option=option, fault=mode):
                    self.assertTrue(validator(key, altered))

    def test_std_rss(self):
        check = self.check()
        self.assertTrue(callable(getattr(check, "validate_std_rss", None)), "missing STD RSS reader")
        ceilings = {"p-j1": 579222, "p-j16": 928019, "h2-j1": 902458, "h2-j16": 589163}
        self.assertEqual(check.STD_RSS_CEILINGS, ceilings)
        check = self.measurement_module()
        permutations_seen = 0
        rejected_mutants = {name: False for name in ("mean", "max", "min", "unsorted-second")}
        for row, ceiling in ceilings.items():
            key = "original2469/STD-rss-" + row
            samples = [self.measurement_capture(check, "STD-rss-" + row, repeat, ceiling)
                       for repeat in (1, 2, 3)]
            summary, cache = {}, {}
            self.assertEqual(check.validate_std_rss(key, samples, judgment=summary), [])
            self.assertEqual(summary, dict(readings_kib=[ceiling] * 3, median_kib=ceiling, ceiling_kib=ceiling,
                units="KiB", measurement_owner="resource.getrusage(RUSAGE_CHILDREN).ru_maxrss", verdict="pass",
                wrapper_directories=["/neutral/runs/STD-rss-%s-r%d" % (row, repeat) for repeat in (1, 2, 3)]))
            self.assertTrue(check._raw_row(key, samples, cache)[0])
            self.assertEqual(cache[("measurement", key)], summary)
            for delta in (-1, 0, 1):
                altered = copy.deepcopy(samples)
                for capture in altered:
                    self.measurement_result(capture, peak_rss_kib=ceiling + delta)
                self.assertEqual(bool(check.validate_std_rss(key, altered)), delta > 0)
            for numbers, accepted in (((ceiling - 1, ceiling, ceiling + 9), True),
                                      ((ceiling - 9, ceiling + 1, ceiling + 2), False)):
                for order in itertools.permutations(numbers):
                    altered = copy.deepcopy(samples)
                    for capture, value in zip(altered, order):
                        self.measurement_result(capture, peak_rss_kib=value)
                    with self.subTest(row=row, readings=order):
                        self.assertEqual(not check.validate_std_rss(key, altered), accepted)
                    permutations_seen += 1
                    for name, reducer in (("mean", lambda values: sum(values) / 3), ("max", max), ("min", min),
                                          ("unsorted-second", lambda values: values[1])):
                        with mock.patch.object(check, "_rss_median", reducer):
                            rejected_mutants[name] |= (not check.validate_std_rss(key, altered)) != accepted
            for control in ("std-rss-missing-repeat", "std-rss-duplicate-repeat", "std-rss-invalid-value",
                            "std-rss-run-failed", "std-rss-wrong-units", "std-rss-wrong-recipe",
                            "std-rss-wrong-source", "std-rss-ceiling-substituted", "std-rss-over-ceiling",
                            "rss-limit-missing", "rss-limit-type", "rss-stack-mismatch", "rss-as-cap",
                            "rss-time-limit-mismatch"):
                with self.subTest(control=control, row=row):
                    self.assertIn(control, check._known_cases("k1"))
                    self.assertTrue(check.validate_std_rss(key, check.measurement_control(control, key, samples)))
                    self.measurement_native_control(check, control, key, samples)
            for value in (None, True, False, 0, -1, "1", 1.0, [], {}):
                altered = copy.deepcopy(samples)
                self.measurement_result(altered[0], peak_rss_kib=value)
                with self.subTest(row=row, invalid_reading=value):
                    self.assertTrue(check.validate_std_rss(key, altered))
            altered = copy.deepcopy(samples)
            result = json.loads(altered[0]["outputs"]["result.json"])
            del result["peak_rss_kib"]
            altered[0]["outputs"]["result.json"] = json.dumps(result).encode()
            self.assertTrue(check.validate_std_rss(key, altered))
            for code, sig in ((1, None), (-9, "SIGKILL"), (124, "timeout"), (0, "SIGTERM"), (True, None)):
                altered = copy.deepcopy(samples)
                self.measurement_result(altered[0], exit=code, signal=sig)
                self.assertTrue(check.validate_std_rss(key, altered))
            for count in (0, 1, 2, 4):
                self.assertTrue(check.validate_std_rss(key, (samples + [samples[0]])[:count]))
            altered = copy.deepcopy(samples)
            altered[1]["record"]["argv"] = list(altered[0]["record"]["argv"])
            self.assertTrue(check.validate_std_rss(key, altered))
            altered = copy.deepcopy(samples)
            altered[1]["directory"] = samples[0]["directory"] / "unused" / ".."
            self.assertTrue(check.validate_std_rss(key, altered))
            # RSS output is binary data, not an additional text predicate. A SAME-LENGTH substitution still
            # fails its recorded identity; the same non-UTF-8 bytes with their own identity remain valid.
            binary_output = copy.deepcopy(samples)
            binary_output[0]["outputs"]["output.txt"] = b"\xff" * len(samples[0]["outputs"]["output.txt"])
            findings = check.validate_std_rss(key, binary_output)
            self.assertTrue(findings)
            self.assertIn("whole-output identity", "; ".join(findings))
            self.measurement_result(binary_output[0], output_bytes=len(binary_output[0]["outputs"]["output.txt"]))
            self.assertEqual(check.validate_std_rss(key, binary_output), [])
            for name in ("result.json", "measurement.json", "output.txt", "job.json"):
                for raw in (None, b"", b"\xff", b"{}", b'{"exit":0,"exit":1}', True, []):
                    altered = copy.deepcopy(samples)
                    if raw is None:
                        altered[0]["outputs"].pop(name)
                    else:
                        altered[0]["outputs"][name] = raw
                    self.assertTrue(check.validate_std_rss(key, altered))
            self.measurement_limit_rows(check, key, samples, check.validate_std_rss)
            self.measurement_context_rows(check, key, samples, check.validate_std_rss)
            for field in ("source_sha256", "binary_sha256", "image", "recipe_source", "runtime_identity"):
                altered = copy.deepcopy(samples)
                altered[0]["bindings"][field] = None
                self.assertTrue(check.validate_std_rss(key, altered))
            for path in ("/neutral/corpus.json", "/neutral/kit/runcase.py", "/neutral/kit/treebuild.sh",
                         "/neutral/h2-census.tsv", "/w/release-prefix/bin/rocqchk"):
                altered = copy.deepcopy(samples)
                altered[0]["inputs"].pop(path)
                self.assertTrue(check.validate_std_rss(key, altered))
            self.assertTrue(check.validate_std_rss(key, samples, role="baseline"))
        self.assertEqual(permutations_seen, 48)
        self.assertEqual(rejected_mutants, dict.fromkeys(rejected_mutants, True))
        self.measurement_populations(check)
        for values in (None, {}, "", [None], [{}]):
            self.assertTrue(check.validate_std_rss("original2469/STD-rss-p-j1", values))
        # The same required-record reader authenticates native transports before either measurement owner.
        capture = self.measurement_capture(check, "STD-rss-p-j1")
        for state in ("skipped", "partial", "not run", "not_run", "error", "failed", "unknown", "", None, True, {}):
            record = dict(capture["record"], status=state)
            (capture["directory"] / "record.json").write_text(json.dumps(record))
            with self.subTest(required_record_state=state):
                with self.assertRaises(check.RecordError):
                    check.capture_from_record(capture["directory"])

    def test_measurement_child_setup_failure(self):
        """SYNTHETIC successful wrapper transports; native child setup failures are never defect results."""
        check = self.measurement_module()
        cases = ("H2-corpus-j1", "H2-corpus-j16") + tuple("STD-rss-" + row for row in check.STD_RSS_CEILINGS)
        outcomes = ((1, None, False), (126, None, True), (127, None, True), (None, "SIGKILL", True),
                    (124, "timeout", True), (124, None, True), (0, "SIGTERM", True))
        for case in cases:
            key = "original2469/" + case
            required = next(row for row in check.r1_required("candidate") if row["key"] == key)
            baseline = [self.measurement_capture(check, case, repeat)
                        for repeat in range(1, 2 if case.startswith("H2-") else 4)]
            for code, sig, setup in outcomes:
                for failed_repeat in range(len(baseline)):
                    captures = {}
                    for index, original in enumerate(baseline):
                        capture = copy.deepcopy(original)
                        if index == failed_repeat:
                            root = self.tmpdir() / "native"
                            shutil.copytree(original["directory"], root)
                            result = json.loads(original["outputs"]["result.json"])
                            result.update(exit=code, signal=sig)
                            self.rewrite_stream(root, "result.json", json.dumps(result).encode())
                            capture = check.capture_from_record(root, original["output"])
                            capture.update(inputs=original["inputs"], bindings=original["bindings"], purpose="candidate")
                            self.assertEqual(capture["record"]["exit"], 0)
                            self.assertEqual(json.loads(capture["outputs"]["result.json"])["exit"], code)
                        captures["sample-%d" % index] = capture
                    header = dict(scope="candidate", identities={"candidate": baseline[0]["bindings"]},
                                  executions={"candidate": {key: list(captures)}}, stages={"candidate": {}})
                    with self.subTest(key=key, child_exit=code, signal=sig, repeat=failed_repeat), \
                            mock.patch.object(check, "r1_required", return_value=[required]):
                        profile = check.collect_execution_profile(header, captures, "candidate")
                        verdict = check.profile_verdict(profile)
                        if not setup:
                            self.assertEqual(profile["stages"], [])
                            self.assertEqual(verdict["status"], "fail")
                            status, text = check.r1_report(profile, baseline[0]["bindings"])
                            self.assertEqual(status, 1, text)
                            self.assertIn("FAIL " + key, text)
                            continue
                        self.assertEqual(len(profile["stages"]), 1)
                        stage = profile["stages"][0]
                        self.assertEqual((stage["name"], stage["status"]), ("execution " + key, "setup"))
                        self.assertIn("measurement child setup", stage["reason"])
                        self.assertEqual((verdict["status"], verdict["rows"], verdict["defect_rows"]),
                                         ("setup", {key: "not run"}, []))
                        expected = "READ ERROR setup execution " + key + ": " + stage["reason"] + "\n"
                        self.assertEqual(check.r1_report(profile, {}), (2, expected))
                        # Same focused native collector and actual CLI setup gates as other setup regressions.
                        # This is not a complete authenticated release bundle or a release-pass fixture.
                        records = self.tmpdir()
                        (records / "k1.json").write_text("{}")
                        for command in ("r1", "k1"):
                            cli_header = dict(header, scope="pair" if command == "k1" else "candidate")
                            output = io.StringIO()
                            argv = (["r1", "--records", str(records), "--role", "candidate",
                                     "--head", baseline[0]["bindings"]["H"]] if command == "r1" else
                                    ["k1", "--bundle", str(records / "k1.json")])
                            with mock.patch.object(check, "load_bundle", return_value=(cli_header, captures, {})), \
                                    mock.patch.object(check, "_bundle_expected", return_value={}), \
                                    mock.patch.object(check, "collect_bundle", side_effect=lambda h, c, b:
                                        {"profiles": {"candidate": check.collect_execution_profile(h, c, "candidate")}}), \
                                    contextlib.redirect_stdout(output):
                                self.assertEqual(check.main(argv), 2)
                            cli_expected = expected if command == "r1" else expected.replace(
                                "setup execution ", "setup candidate execution ", 1)
                            self.assertEqual(output.getvalue(), cli_expected)
                            self.assertNotIn("FAIL ", output.getvalue())
                            self.assertNotIn("PASS", output.getvalue())

    def test_composition_applicability(self):
        check = self.check()
        self.assertTrue(callable(getattr(check, "validate_composition_applicability", None)), "missing applicability validator")
        facts, expected = self.composition_inputs()
        self.assertEqual(check.validate_composition_applicability(facts, expected), [])
        mutations = {
            "original-assertion-judgment-missing": lambda f: f.pop("composition_applicability"),
            "original-assertion-judgment-producer": lambda f: f["composition_applicability"].update(session="inert-producer"),
            "original-assertion-judgment-stale-mapping": lambda f: f["composition_applicability"]["assertion_mapping"].update(sha256="0" * 64),
            "full-suite-judgment-missing": lambda f: f.pop("composition_applicability"),
            "full-suite-judgment-producer": lambda f: f["composition_applicability"].update(session="inert-producer"),
            "full-suite-judgment-stale-receipt-hash": lambda f: f["composition_applicability"]["whole_suite_receipt"].update(sha256="0" * 64),
            "content-review-missing-receipt": lambda f: f["composition_applicability"].pop("whole_suite_receipt"),
            "content-review-wrong-mapping": lambda f: f["composition_applicability"]["assertion_mapping"].update(sha256="0" * 64),
            "content-review-wrong-roster": lambda f: f["composition_applicability"]["expanded_rosters"]["candidate"].update(sha256="0" * 64),
            "content-review-producer": lambda f: f["composition_applicability"].update(session="inert-producer"),
            "content-review-wrong-composition": lambda f: f["composition_applicability"]["C_parents"].reverse(),
            "source-field-relabelled-h": lambda f: f["composition_applicability"].update(C=expected["H"]),
            "full-suite-implementer-receipt-substituted": lambda f: f["composition_applicability"].update(
                whole_suite_receipt=copy.deepcopy(expected["implementer_receipt"])),
            "full-suite-selected-receipt-mismatch": lambda f: f["composition_applicability"]["whole_suite_receipt"].update(
                ref="dispatch://BET-2522/artifact/inert-diagnostic-suite@v1"),
            "full-suite-rerun-review-stale": lambda f: f["composition_applicability"]["whole_suite_receipt"].update(
                ref="dispatch://BET-2522/artifact/inert-tester-suite@v1", sha256="1" * 64)}
        review = copy.deepcopy(self.inert_facts("k2")["cross_family_review"])
        item8_expected = dict(expected, implementer_family="anthropic")
        for control, change in mutations.items():
            altered = copy.deepcopy(facts)
            change(altered)
            with self.subTest(control=control):
                self.assertTrue(check.validate_composition_applicability(altered, expected))
                self.assertTrue(check.validate_cross_family_review(dict(altered, cross_family_review=review), item8_expected))
        for field in ("H", "C", "C_tree", "C_parents", "source_sha256", "tests_sha256", "tests_generation", "binary_sha256"):
            for state in ("absent", "empty", "wrong-type"):
                altered = copy.deepcopy(facts)
                row = altered["composition_applicability"]
                if state == "absent":
                    row.pop(field)
                else:
                    row[field] = "" if state == "empty" else True
                with self.subTest(field=field, state=state):
                    self.named_findings(check.validate_composition_applicability(altered, expected), field)
        # Honest tester transition: S_impl stays historical; the new finished tester receipt gets its own review.
        transitioned, selected = copy.deepcopy(facts), copy.deepcopy(expected)
        selected["whole_suite_receipt"] = dict(ref="dispatch://BET-2522/artifact/inert-tester-suite@v3",
                                             sha256=sha256(b"INERT finished tester receipt v3"))
        self.assertTrue(check.validate_composition_applicability(transitioned, selected))
        transitioned["composition_applicability"]["whole_suite_receipt"] = copy.deepcopy(selected["whole_suite_receipt"])
        transitioned["composition_authority"].update(receipt_finished="2000-01-01T00:00:03+00:00",
                                                    created_at="2000-01-01T00:00:04+00:00")
        with self.subTest(control="full-suite-honest-tester-transition"):
            self.assertEqual(check.validate_composition_applicability(transitioned, selected), [])
        for state, change in (
                ("native-author-missing", lambda f: f.pop("composition_authority")),
                ("native-author-mismatch", lambda f: f["composition_authority"]["author"].update(id="another-reader")),
                ("judged-before-receipt", lambda f: f["composition_authority"].update(created_at="1999-01-01T00:00:00Z")),
                ("judgment-not-finished", lambda f: f["composition_applicability"].update(verdict="running"))):
            altered = copy.deepcopy(facts)
            change(altered)
            with self.subTest(control=state):
                self.assertTrue(check.validate_composition_applicability(altered, expected))
        # Read the strict declared native shape through a real record.py transport, not a fabricated release pass.
        raw_facts = copy.deepcopy(facts)
        raw_facts.pop("composition_authority")
        comment = dict(issue_key="BET-2522", author=facts["composition_authority"]["author"], created_at="2000-01-01T00:00:02+00:00",
                       body="```rocq-release-applicability\n" + json.dumps(facts["composition_applicability"]) + "\n```")
        reader = self.transport(self.tmpdir() / "review", json.dumps({"comment": comment}).encode(),
                                argv=["dispatch", "api", "--path", "/inert/comment"],
                                inputs={"/inert/finished-receipt": expected["whole_suite_receipt"]["sha256"]})
        capture = check.capture_from_record(reader)
        suite = self.inert_capture(check, "suite-finish", b"INERT full-suite chronology", ["make"])
        header = dict(check="k1", scope="pair", evidence={"composition_applicability": {
            "capture": "review", "parser": "dispatch-block:rocq-release-applicability", "pointer": ""}},
                      full_suite_run=dict(record="suite", receipt=expected["whole_suite_receipt"], inventory=dict(
                          ref="dispatch://BET-2522/artifact/inert-suite-inventory@v1", sha256=sha256(b"INERT suite inventory"))))
        check.authenticate_composition_applicability(header, {"review": capture, "suite": suite}, raw_facts)
        self.assertEqual(raw_facts["composition_authority"], facts["composition_authority"])
        self.assertEqual(check.validate_composition_applicability(raw_facts, expected), [])
        for state, created, updated in (
                ("expressly-updated-judgment", "1999-01-01T00:00:00Z", "2000-01-01T00:00:02+00:00"),
                ("contradictory-edit-chronology", "2000-01-01T00:00:03Z", "2000-01-01T00:00:02Z")):
            native = copy.deepcopy(comment)
            native.update(created_at=created, updated_at=updated)
            changed = copy.deepcopy(facts)
            changed.pop("composition_authority")
            altered = copy.deepcopy(capture)
            altered["stdout"] = json.dumps({"comment": native}).encode()
            with self.subTest(control=state):
                if state == "expressly-updated-judgment":
                    check.authenticate_composition_applicability(header, {"review": altered, "suite": suite}, changed)
                    self.assertEqual(check.validate_composition_applicability(changed, expected), [])
                else:
                    with self.assertRaisesRegex(check.RecordError, "timestamps"):
                        check.authenticate_composition_applicability(header, {"review": altered, "suite": suite}, changed)
        for state in ("producer-written", "source-only-h", "receipt-input-missing", "asserted-authority"):
            altered, changed, metadata = copy.deepcopy(capture), copy.deepcopy(raw_facts), copy.deepcopy(header)
            changed.pop("composition_authority")
            if state == "receipt-input-missing":
                altered["record"]["inputs"] = {}
            elif state == "asserted-authority":
                changed["composition_authority"] = copy.deepcopy(facts["composition_authority"])
            else:
                native = copy.deepcopy(comment)
                record = copy.deepcopy(facts["composition_applicability"])
                if state == "producer-written":
                    native["author"]["id"] = record["session"] = "inert-producer"
                else:
                    record["C"] = expected["H"]
                native["body"] = "```rocq-release-applicability\n" + json.dumps(record) + "\n```"
                altered["stdout"] = json.dumps({"comment": native}).encode()
                changed["composition_applicability"] = record
            with self.subTest(control=state):
                if state in ("receipt-input-missing", "asserted-authority"):
                    with self.assertRaises(check.RecordError):
                        check.authenticate_composition_applicability(metadata, {"review": altered, "suite": suite}, changed)
                else:
                    check.authenticate_composition_applicability(metadata, {"review": altered, "suite": suite}, changed)
                    self.assertTrue(check.validate_composition_applicability(changed, expected))
        # k2 selects S_acc from an attributed standing tester k1, never an implementer/diagnostic receipt.
        # These are native selector inputs, not a complete synthetic release bundle or a release PASS.
        base_bundle = dict(schema_version=1, collection_contract="bet2522-release-v2", check="k1", scope="pair",
                           identities={"candidate": self.k1_bindings()}, full_suite_run=header["full_suite_run"])
        for state in ("complete", "producer", "old-check-words", "old-result", "wrong-source", "selected-receipt-mismatch"):
            bundle = copy.deepcopy(base_bundle)
            if state == "wrong-source":
                bundle["identities"]["candidate"]["C"] = expected["H"]
            elif state == "selected-receipt-mismatch":
                bundle["full_suite_run"]["receipt"] = copy.deepcopy(expected["implementer_receipt"])
            raw = json.dumps(bundle, sort_keys=True).encode()
            selection = dict(expected, k1_result_id="inert-standing-k1", k1_check_sha256=sha256(b"INERT current k1 words"),
                             k1_bundle=dict(ref="dispatch://BET-2522/artifact/inert-standing-k1-bundle@v1", sha256=sha256(raw)))
            native = dict(id=selection["k1_result_id"], actor={"kind": "session", "id": "inert-tester"},
                          session="inert-tester", role="tester", issue_key="BET-2522", check_issue_key="BET-2522",
                          check_block_id="k1", commit_sha=expected["H"], check_sha256=selection["k1_check_sha256"],
                          check_words_moved=False, currency="current", verdict="pass", failed=0, skipped=0,
                          run="rocq release bundle " + selection["k1_bundle"]["ref"] + " sha256:" + sha256(raw))
            if state == "producer":
                native["session"] = native["actor"]["id"] = "inert-producer"
            elif state == "old-check-words":
                native["check_sha256"] = sha256(b"INERT obsolete k1 words")
            elif state == "old-result":
                native["id"] = "inert-superseded-k1"
            source = self.tmpdir() / "k1.json"
            source.write_bytes(raw)
            run = self.transport(self.tmpdir() / "standing", json.dumps(native).encode(),
                                 argv=["dispatch", "api", "--path", "/inert/standing-k1"],
                                 inputs={"/inert/k1.json": sha256(raw)})
            standing = check.capture_from_record(run, input_paths={"/inert/k1.json": source})
            metadata = dict(header, check="k2", scope="release", raw={"standing_k1": "standing"},
                            identities={"release": self.k1_bindings()}, expected=selection)
            changed = copy.deepcopy(facts)
            changed.pop("composition_authority")
            with self.subTest(control="standing-k1-" + state):
                if state == "complete":
                    check.authenticate_composition_applicability(metadata, {"review": capture, "suite": suite, "standing": standing}, changed)
                    self.assertEqual(check.validate_composition_applicability(changed, selection), [])
                else:
                    with self.assertRaises(check.RecordError):
                        check.authenticate_composition_applicability(metadata, {"review": capture, "suite": suite, "standing": standing}, changed)

    def full_suite_source_fixture(self, targets, rules):
        """Real Git object proofs and deterministic native-format archives of explicitly synthetic source bytes."""
        contents = {"test-suite/Makefile": rules}
        for row in targets:
            path = "test-suite/" + row["source"]
            if row["kind"] == "unit":
                if row["source"] in ("unit-tests/parsing/lexer_recovery.ml", "unit-tests/parsing/resumption.ml"):
                    data = (TEST_SUITE / row["source"]).read_bytes()
                else:
                    data = (b"open Utest\nlet () = run_tests __FILE__ (open_log_out_ch __FILE__)\n"
                            b' [mk_bool_test "neutral" "neutral" true]\n')
            else:
                data = b"(* INERT synthetic source *)\n"
            contents[path] = data
        contents["test-suite/neutral-link"] = b"Makefile"
        def entries(data):
            return {path: dict(mode="120000" if path.endswith("/neutral-link") else
                              "100755" if path.endswith(".sh") else "100644",
                              bytes=len(raw), sha256=sha256(raw),
                              blob=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
                    for path, raw in data.items()}
        def tree(files):
            directories = {path.split("/", 1)[0] for path in files if "/" in path}
            rows = [(name.encode() + b"/", b"40000 " + name.encode() + b"\0" + bytes.fromhex(tree({
                        path[len(name) + 1:]: entry for path, entry in files.items() if path.startswith(name + "/")})))
                    for name in directories]
            rows += [(path.encode(), entry["mode"].encode() + b" " + path.encode() + b"\0" + bytes.fromhex(entry["blob"]))
                     for path, entry in files.items() if "/" not in path]
            body = b"".join(row for _, row in sorted(rows))
            return hashlib.sha1(b"tree " + str(len(body)).encode() + b"\0" + body).hexdigest()
        def commit(root, parents, message):
            raw = (("tree " + root + "\n" + "".join("parent " + parent + "\n" for parent in parents) +
                    "author Inert <inert@example.invalid> 0 +0000\n"
                    "committer Inert <inert@example.invalid> 0 +0000\n\n" + message + "\n").encode())
            return hashlib.sha1(b"commit " + str(len(raw)).encode() + b"\0" + raw).hexdigest(), base64.b64encode(raw).decode()
        def archive(data, files):
            stream = io.BytesIO()
            with tarfile.open(fileobj=stream, mode="w", format=tarfile.PAX_FORMAT) as tar:
                for path, raw in sorted(data.items()):
                    member = tarfile.TarInfo(path)
                    if files[path]["mode"] == "120000":
                        member.type, member.mode, member.linkname = tarfile.SYMTYPE, 0o777, raw.decode()
                        tar.addfile(member)
                    else:
                        member.mode = 0o755 if files[path]["mode"] == "100755" else 0o644
                        member.size = len(raw)
                        tar.addfile(member, io.BytesIO(raw))
            return gzip.compress(stream.getvalue(), mtime=0)
        origin = entries(dict(contents, **{"production/neutral.txt": b"INERT H production\n"}))
        h_tree = tree(origin)
        head, h_raw = commit(h_tree, [], "INERT test head")
        parents = self.fixture_text("baseline-carriage/parents.txt").splitlines() + [head]
        source_contents = dict(contents, **{"production/neutral.txt": b"INERT C production\n"})
        source_files = entries(source_contents)
        c_tree = tree(source_files)
        candidate, c_raw = commit(c_tree, parents, "INERT composed source")
        source_archive = archive(source_contents, source_files)
        test_files = entries(contents)
        tests_archive = archive(contents, test_files)
        source = dict(schema_version=1, kind="source", commit=candidate, raw_commit=c_raw, tree=c_tree,
                      parents=parents, files=source_files, file_count=len(source_files),
                      archive=dict(bytes=len(source_archive), sha256=sha256(source_archive)))
        tests = dict(schema_version=1, kind="tests", commit=head, raw_commit=h_raw, tree=h_tree, parents=[],
                     files=test_files, file_count=len(test_files),
                     selections=sorted({"test-suite/" + path.split("/")[1] for path in test_files}),
                     origin={path: {field: entry[field] for field in ("mode", "blob")} for path, entry in origin.items()},
                     archive=dict(bytes=len(tests_archive), sha256=sha256(tests_archive)))
        return dict(source=source, tests=tests, source_archive=source_archive, tests_archive=tests_archive,
                    contents=source_contents, identities=dict(H=head, C=candidate, C_tree=c_tree, C_parents=parents,
                    source_sha256=sha256(source_archive), tests_sha256=sha256(tests_archive)))

    def test_full_suite_native_shell_target(self):
        check = self.check()
        facts, expected = self.full_suite_inputs()
        receipt, inventory = (json.loads(facts["full_suite"][name]) for name in ("receipt_raw", "inventory_raw"))
        shell = next(row for row in inventory["targets"] if row["kind"] == "sh")
        old = shell["target"]
        native = shell["source"].removesuffix(".sh") + ".log"
        shell["target"] = native
        next(row for row in receipt["completions"] if row["target"] == old)["target"] = native
        if old != native:
            facts["full_suite"]["logs"][native] = facts["full_suite"]["logs"].pop(old)
        raw = self.full_suite_make_data(inventory)
        inventory["resolved_make"]["sha256"] = sha256(raw)
        facts["full_suite"]["retained"][sha256(raw)] = raw
        self.full_suite_rebind(facts, expected, receipt, inventory)
        self.assertEqual(check.validate_full_suite(facts, expected), [])
        shell["target"] = shell["source"] + ".log"
        next(row for row in receipt["completions"] if row["target"] == native)["target"] = shell["target"]
        facts["full_suite"]["logs"][shell["target"]] = facts["full_suite"]["logs"].pop(native)
        raw = self.full_suite_make_data(inventory)
        inventory["resolved_make"]["sha256"] = sha256(raw)
        facts["full_suite"]["retained"][sha256(raw)] = raw
        self.full_suite_rebind(facts, expected, receipt, inventory)
        self.named_findings(check.validate_full_suite(facts, expected), "malformed selected target")

    def test_full_suite_unit_contracts(self):
        check = self.check()
        facts, expected = self.full_suite_inputs()
        self.assertEqual(check.validate_full_suite(facts, expected), [])
        rows = {row["source"]: row for row in json.loads(facts["full_suite"]["inventory_raw"])["targets"]}
        programs = ("unit-tests/nested/neutral.ml", "unit-tests/parsing/lexer_recovery.ml", "unit-tests/parsing/resumption.ml")
        for source in programs:
            self.assertIn(source, rows)
            for fault in ("empty", "truncated", "false-result", "nonzero", "wrong-contract"):
                altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
                receipt = json.loads(altered["full_suite"]["receipt_raw"])
                inventory = json.loads(altered["full_suite"]["inventory_raw"])
                target = rows[source]["target"]
                log = altered["full_suite"]["logs"][target]
                if fault == "empty":
                    log = b""
                elif fault == "truncated":
                    log = log[:max(1, len(log) // 2)]
                elif fault == "false-result":
                    log = log.replace(b"TEST SUCCEEDED", b"TEST FAILED").replace(b": true", b": false").replace(b"bp: 58", b"bp: 57")
                elif fault == "nonzero":
                    next(row for row in receipt["completions"] if row["target"] == target)["primary"]["exit"] = 1
                else:
                    log = (b"split parsing test passed: true\n" if source.endswith("neutral.ml") else
                           b"TEST SUCCEEDED: neutral\n*** Ran 1 tests, with 1 successes and 0 failures ***\n"
                           b"==========> SUCCESS <==========\n")
                altered["full_suite"]["logs"][target] = log
                self.full_suite_rebind(altered, want, receipt, inventory)
                with self.subTest(program=source, fault=fault):
                    self.assertTrue(check.validate_full_suite(altered, want), (source, fault))

    def test_full_suite_source_proof(self):
        check = self.check()
        facts, expected = self.full_suite_inputs()
        receipt = json.loads(facts["full_suite"]["receipt_raw"])
        check._full_suite_sources(receipt["source_export"], facts["full_suite"]["retained"], receipt)
        for manifest in ("extraction_manifest", "tests_manifest"):
            for fault in ("truncated-manifest", "wrong-raw-commit", "invalid-base64", "tree-mismatch",
                          "archive-missing", "archive-empty", "archive-member", "archive-extra", "archive-duplicate"):
                export, retained = copy.deepcopy(receipt["source_export"]), copy.deepcopy(facts["full_suite"]["retained"])
                descriptor = export[manifest]
                doc = json.loads(retained[descriptor["sha256"]])
                observed = copy.deepcopy(receipt)
                if fault == "truncated-manifest":
                    path = "production/neutral.txt" if manifest == "extraction_manifest" else next(iter(doc["files"]))
                    doc["files"].pop(path)
                    doc["file_count"] -= 1
                elif fault == "wrong-raw-commit":
                    doc["raw_commit"] = base64.b64encode(base64.b64decode(doc["raw_commit"]) + b"changed").decode()
                elif fault == "invalid-base64":
                    doc["raw_commit"] = "!"
                elif fault == "tree-mismatch":
                    doc["files"][next(iter(doc["files"]))]["blob"] = "0" * 40
                elif fault == "archive-missing":
                    retained.pop(doc["archive"]["sha256"])
                else:
                    original = retained.pop(doc["archive"]["sha256"])
                    if fault == "archive-empty":
                        changed = b""
                    else:
                        out = io.BytesIO()
                        with tarfile.open(fileobj=io.BytesIO(original), mode="r:gz") as src, \
                                tarfile.open(fileobj=out, mode="w") as dest:
                            members = list(src)
                            for index, member in enumerate(members):
                                data = src.extractfile(member).read() if member.isfile() else None
                                if fault == "archive-member" and index == 0 and data is not None:
                                    data = b"x" * len(data)
                                dest.addfile(member, io.BytesIO(data) if data is not None else None)
                            if fault == "archive-extra":
                                extra = tarfile.TarInfo("neutral-extra")
                                dest.addfile(extra, io.BytesIO(b""))
                            elif fault == "archive-duplicate":
                                member = members[0]
                                dest.addfile(member, src.extractfile(member) if member.isfile() else None)
                        changed = gzip.compress(out.getvalue(), mtime=0)
                    # Bind the changed archive's actual transport identity, not a stale hash failure.
                    doc["archive"] = dict(bytes=len(changed), sha256=sha256(changed))
                    retained[sha256(changed)] = changed
                    if manifest == "extraction_manifest":
                        export["archive"]["sha256"], export["bytes"] = sha256(changed), len(changed)
                    else:
                        observed["tests_sha256"] = sha256(changed)
                raw = json.dumps(doc).encode()
                descriptor["sha256"] = sha256(raw)
                retained[sha256(raw)] = raw
                observed["source_sha256"] = export["archive"]["sha256"]
                with self.subTest(manifest=manifest, fault=fault):
                    with self.assertRaises(check.RecordError):
                        check._full_suite_sources(export, retained, observed)

    def test_full_suite_rule_composition(self):
        check = self.check()
        rules = ("_full_suite_documents", "_full_suite_build", "_full_suite_configuration", "_full_suite_inventory",
                 "_full_suite_targets", "_full_suite_omissions", "_full_suite_completion", "_full_suite_judgment")
        for name in rules:
            self.assertTrue(callable(getattr(check, name, None)), "missing focused rule " + name)
        facts, expected = self.full_suite_inputs()
        calls = []
        with contextlib.ExitStack() as patches:
            for name in rules:
                original = getattr(check, name)
                def visit(state, name=name, original=original):
                    calls.append(name)
                    return original(state)
                patches.enter_context(mock.patch.object(check, name, side_effect=visit))
            self.assertEqual(check.validate_full_suite(facts, expected), [])
        self.assertEqual(calls, list(rules))
        receipt = json.loads(facts["full_suite"]["receipt_raw"])
        receipt["build"]["installed_targets"] = None
        self.full_suite_rebind(facts, expected, receipt, json.loads(facts["full_suite"]["inventory_raw"]))
        with mock.patch.object(check, "_full_suite_configuration") as later:
            self.named_findings(check.validate_full_suite(facts, expected), "installed targets")
            later.assert_not_called()

    def test_full_suite_receipt_field_types(self):
        check = self.check()
        facts, expected = self.full_suite_inputs()
        original = json.loads(facts["full_suite"]["receipt_raw"])
        for field in original:
            for state in ("absent", "empty", "wrong-type", "duplicate"):
                altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
                doc = copy.deepcopy(original)
                if state == "absent":
                    doc.pop(field)
                elif state != "duplicate":
                    doc[field] = "" if state == "empty" else 1 if field == "fresh_outputs" else True
                raw = json.dumps(doc).encode()
                if state == "duplicate":
                    raw = raw[:-1] + b"," + json.dumps(field).encode() + b":" + json.dumps(doc[field]).encode() + b"}"
                suite = altered["full_suite"]
                suite["receipt_raw"], suite["receipt"]["sha256"] = raw, sha256(raw)
                want["whole_suite_receipt"] = copy.deepcopy(suite["receipt"])
                altered["composition_applicability"]["whole_suite_receipt"] = copy.deepcopy(suite["receipt"])
                with self.subTest(field=field, state=state):
                    findings = check.validate_full_suite(altered, want)
                    self.assertTrue(findings, (field, state))
                    if state == "duplicate":
                        self.named_findings(findings, "duplicate")
        for value in (True, False, 1, 0, "true", None, [], {}):
            altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
            doc = copy.deepcopy(original)
            doc["fresh_outputs"] = value
            self.full_suite_rebind(altered, want, doc, json.loads(altered["full_suite"]["inventory_raw"]))
            with self.subTest(fresh_outputs=value, type=type(value)):
                self.assertEqual(not check.validate_full_suite(altered, want), value is True)

    def full_suite_changed_paths(self, before, after, path=()):
        """Independent test diff: dictionary keys, native prose and list order are observations, not identities."""
        if type(before) is dict and type(after) is dict:
            return {path + (key,) for key in before.keys() ^ after.keys()} | set().union(
                *(self.full_suite_changed_paths(before[key], after[key], path + (key,))
                  for key in before.keys() & after.keys()))
        if type(before) in (list, tuple) and type(after) is type(before) and len(before) == len(after):
            return set().union(*(self.full_suite_changed_paths(left, right, path + (index,))
                                 for index, (left, right) in enumerate(zip(before, after))))
        return {path} if type(before) is not type(after) or before != after else set()

    def test_full_suite_core_identity_fields(self):
        old = self.k1_bindings()
        text = "INERT native text: " + " ".join(old[field] for field in
                                                ("H", "C", "C_tree", "source_sha256", "tests_sha256"))
        source = next(row for row in self.catalog_json("original-assertion-targets-v4.json")["rows"]
                      if row["issue"] == "BET-2483" and row["case_id"] == "P5-64-dep-j1")
        capture = "INERT-capture-" + old["source_sha256"]
        profile_row = dict(key=text, raw_outputs=[dict(capture=capture, output="stdout.txt", sha256=old["source_sha256"])],
                           run_bindings={capture: copy.deepcopy(old)}, source_predicate=copy.deepcopy(source["source_predicate"]))
        projection = dict(source, judgments=[copy.deepcopy(profile_row)])
        source_map = dict(bindings=copy.deepcopy(old), review=copy.deepcopy(old),
                          resolutions=[dict(review=copy.deepcopy(old), C_blob=old["C"])],
                          evidence=[dict(expected=text, H=old["H"])])
        facts = dict(bindings=copy.deepcopy(old),
                     profiles={"candidate": dict(bindings=copy.deepcopy(old), rows=[profile_row])},
                     original_assertions={"BET-2483": [projection]}, source_map=source_map,
                     support={"candidate": dict(revision=old["C"], observed=dict(H=old["H"], block=text))},
                     notes=[text], arbitrary=dict(H=old["H"], source_sha256=old["source_sha256"]),
                     native_bytes=text.encode())
        expected = dict(self.composition_inputs()[1],
                        roles={"candidate": copy.deepcopy(old)},
                        source_map=dict(old, review=copy.deepcopy(old), source_predicate=copy.deepcopy(source["source_predicate"])),
                        rosters={old["H"]: [old["source_sha256"], text]}, expected_block=text)
        before = copy.deepcopy((facts, expected))
        bound, selected = self.full_suite_core_inputs(facts, expected)
        self.assertEqual((facts, expected), before, "fixture binding changed its input")
        self.assertEqual(bound["original_assertions"]["BET-2483"][0]["source_predicate"], source["source_predicate"])
        self.assertEqual(bound["profiles"]["candidate"]["rows"][0]["source_predicate"], source["source_predicate"])
        identity_fields = ("H", "C", "C_tree", "source_sha256", "tests_sha256")
        prefixes = (
            ("facts", "bindings"), ("facts", "profiles", "candidate", "bindings"),
            ("facts", "profiles", "candidate", "rows", 0, "run_bindings", capture),
            ("facts", "original_assertions", "BET-2483", 0, "judgments", 0, "run_bindings", capture),
            ("facts", "source_map", "bindings"), ("facts", "source_map", "review"),
            ("facts", "source_map", "resolutions", 0, "review"),
            ("expected",), ("expected", "roles", "candidate"), ("expected", "source_map"),
            ("expected", "source_map", "review"))
        allowed = {prefix + (field,) for prefix in prefixes for field in identity_fields}
        allowed |= {prefix + ("C_parents", len(old["C_parents"]) - 1) for prefix in prefixes}
        allowed |= {("facts", "support", "candidate", "revision"),
                    ("facts", "composition_applicability"), ("facts", "composition_authority"), ("facts", "full_suite"),
                    ("expected", "full_suite_profile"), ("expected", "whole_suite_receipt", "ref"),
                    ("expected", "whole_suite_receipt", "sha256")}
        changed = self.full_suite_changed_paths(dict(facts=facts, expected=expected), dict(facts=bound, expected=selected))
        self.assertEqual(changed, allowed, "a non-identity fixture field was rebound")
        # The real catalogs/rosters/predicates must also remain unchanged in complete aggregate inputs.
        original, _ = self.original_inputs()
        core = self.inert_k1()
        for issue, rows in core["original_assertions"].items():
            for row, previous in zip(rows, original["original_assertions"][issue]):
                self.assertEqual({key: value for key, value in row.items() if key != "judgments"},
                                 {key: value for key, value in previous.items() if key != "judgments"})
        for row, previous in zip(core["profiles"]["candidate"]["rows"], original["profiles"]["candidate"]["rows"]):
            self.assertEqual({key: value for key, value in row.items() if key != "run_bindings"},
                             {key: value for key, value in previous.items() if key != "run_bindings"})

    def test_full_suite_core_carriage_identity_fields(self):
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        old = self.k1_bindings()
        text = "INERT notes retain " + old["H"] + " " + old["C"] + " " + old["source_sha256"]
        facts["provenance"]["release_resolution"][0]["evidence"] = text
        facts["comparison"]["decisions"] = [text]
        facts["parent_readers"][0]["argv"] += ["--inert-note", old["H"]]
        groups = ("new_ports", "original_probes")
        reports = facts["carriage"]["candidate"]["reports"] + [
            row for group in groups for row in facts["carriage"][group]]
        for report in reports:
            native = json.loads(report["text"])
            native["notes"].append(text)
            report["text"] = json.dumps(native)
        before = copy.deepcopy((facts, expected))
        bound, selected = self.full_suite_core_inputs(facts, expected)
        self.assertEqual((facts, expected), before)
        self.assertEqual(bound["provenance"]["release_resolution"], facts["provenance"]["release_resolution"])
        self.assertEqual(bound["comparison"]["decisions"], [text])
        self.assertEqual(bound["parent_readers"][0]["argv"][-1], old["H"])
        for previous, current in zip(facts["parent_readers"], bound["parent_readers"]):
            index = previous["argv"].index("--head") + 1
            self.assertEqual(current["head"], selected["H"])
            self.assertEqual(current["argv"][index], selected["H"])
        after_reports = bound["carriage"]["candidate"]["reports"] + [
            row for group in groups for row in bound["carriage"][group]]
        for previous, current in zip(reports, after_reports):
            left, right = json.loads(previous["text"]), json.loads(current["text"])
            changed = self.full_suite_changed_paths(left, right)
            self.assertLessEqual(changed, {("revision",), ("checks", 0, "commit"), ("checks", 0, "evidence")})
            self.assertEqual(right["notes"], left["notes"])
            self.assertEqual(right["problems"], left["problems"])
            self.assertEqual(right["checks"][0]["commit"], selected["C"])
            self.assertEqual(right["revision"], current["member"] + " @ " + current["member"][:12])
        changed = self.full_suite_changed_paths(dict(facts=facts, expected=expected), dict(facts=bound, expected=selected))
        review_fields = ("head", "candidate", "tree", "parents", "source_sha256", "tests_sha256")
        allowed = {("facts", field) for field in ("H", "C", "C_tree", "C_parents")}
        allowed |= {("facts", "provenance", field) for field in ("anchor", "sole_active_member", "evidence")}
        for prefix in (("facts", "provenance", "review"), ("facts", "cross_family_review"), ("facts", "comparison"),
                       ("facts", "carriage", "candidate", "reports", "disposition")):
            allowed |= {prefix + (field,) for field in review_fields}
        allowed |= {("facts", "flat_parents", "candidate"), ("facts", "flat_parents", "new_ports"),
                    ("facts", "carriage", "candidate", "target"),
                    ("facts", "carriage", "candidate", "verify_audits", "target"),
                    ("facts", "carriage", "new_ports", "member"), ("facts", "carriage", "new_ports", "text"),
                    ("facts", "carriage", "original_probes", "text"),
                    ("facts", "parent_readers", "head"), ("facts", "parent_readers", "argv"),
                    ("expected", "audit", "protected", "commits"), ("expected", "port_pr", "head"),
                    ("expected", "full_suite_profile")}
        allowed |= {("facts", "carriage", "candidate", "reports", field)
                    for field in ("target", "target_tree", "ordered_parents", "text")}
        allowed |= {("expected", field) for field in ("H", "C", "C_tree", "C_parents", "source_sha256", "tests_sha256")}
        slots = set()
        for path in changed:
            if path[:1] == ("facts",) and len(path) > 1 and path[1] in ("composition_applicability",
                                                                       "composition_authority", "full_suite"):
                continue
            slots.add(tuple(part for part in path if type(part) is not int))
        self.assertLessEqual(slots, allowed, "a non-identity k2 fixture field was rebound")
        for key in ("publication", "published_identity", "accepted_c", "handoff", "reconciliation", "image",
                    "proposed_k11", "audit", "baseline_content", "dependencies", "switch_exclusion", "items"):
            self.assertEqual(bound[key], facts[key], key)
        self.assertEqual(bound["provenance"]["hunk_maps"], facts["provenance"]["hunk_maps"])

    def full_suite_core_inputs(self, facts, expected):
        """Bind declared identity slots only; catalog predicates, native prose and capture names are immutable."""
        suite, bindings = self.full_suite_inputs()
        old = self.k1_bindings()
        facts, expected = copy.deepcopy(facts), copy.deepcopy(expected)
        def scalar(record, field, identity):
            if record.get(field) == old[identity]:
                record[field] = bindings[identity]
        def members(record, field, identity):
            if type(record.get(field)) is list:
                record[field] = [bindings[identity] if value == old[identity] else value for value in record[field]]
        def identity(record):
            for field in ("H", "C", "C_tree", "source_sha256", "tests_sha256"):
                scalar(record, field, field)
            members(record, "C_parents", "H")
        def review(record):
            identity(record)
            for field, name in (("head", "H"), ("candidate", "C"), ("tree", "C_tree")):
                scalar(record, field, name)
            members(record, "parents", "H")
        for root in (facts, expected):
            identity(root)
            identity(root.get("bindings", {}))
            for role in root.get("roles", {}).values():
                identity(role)
            mapping = root.get("source_map", {})
            identity(mapping)
            identity(mapping.get("bindings", {}))
            identity(mapping.get("review", {}))
            for resolution in mapping.get("resolutions", []):
                identity(resolution.get("review", {}))
        for profile in facts.get("profiles", {}).values():
            identity(profile.get("bindings", {}))
            for row in profile.get("rows", []):
                for run in row.get("run_bindings", {}).values():
                    identity(run)
        for rows in facts.get("original_assertions", {}).values():
            for row in rows:
                for judgment in row.get("judgments", []):
                    for run in judgment.get("run_bindings", {}).values():
                        identity(run)
        scalar(facts.get("support", {}).get("candidate", {}), "revision", "C")
        # k2's compound input includes explicitly attributed source/review/parent identities.
        provenance = facts.get("provenance", {})
        scalar(provenance, "anchor", "H")
        scalar(provenance, "sole_active_member", "H")
        members(provenance, "evidence", "H")
        review(provenance.get("review", {}))
        parents = facts.get("flat_parents", {})
        members(parents, "candidate", "H")
        members(parents, "new_ports", "H")
        carriage = facts.get("carriage", {})
        candidate = carriage.get("candidate", {})
        scalar(candidate, "target", "C")
        for verdict in candidate.get("verify_audits", []):
            scalar(verdict, "target", "C")
        reports = candidate.get("reports", []) + carriage.get("new_ports", []) + carriage.get("original_probes", [])
        for report in reports:
            scalar(report, "member", "H")
            scalar(report, "target", "C")
            scalar(report, "target_tree", "C_tree")
            members(report, "ordered_parents", "H")
            review(report.get("disposition", {}))
            if "text" in report:
                native = json.loads(report["text"])
                check = native["checks"][0]
                target = bindings["C"] if check["commit"] == old["C"] else check["commit"]
                if check["commit"] == old["C"] or native["revision"] == old["H"] + " @ " + old["H"][:12]:
                    # Reuse the native-schema constructor; only revision/commit/object-evidence change.
                    report["text"] = self.inert_carriage_report(report["text"], report["member"], target, check["target"])
        for field in ("cross_family_review", "comparison"):
            review(facts.get(field, {}))
        for reader in facts.get("parent_readers", []):
            scalar(reader, "head", "H")
            argv = reader.get("argv", [])
            for index, argument in enumerate(argv[:-1]):
                if argument == "--head" and argv[index + 1] == old["H"]:
                    argv[index + 1] = bindings["H"]
        protected = expected.get("audit", {}).get("protected", {})
        members(protected, "commits", "C")
        scalar(expected.get("port_pr", {}), "head", "H")
        facts.update(suite)
        expected.update(bindings)
        return facts, expected

    def full_suite_rebind(self, facts, expected, receipt, inventory):
        """Seal INERT documents before their independent judgment; never a runtime receipt."""
        suite = facts["full_suite"]
        def bind_output(descriptor, raw):
            descriptor.update(bytes=len(raw), sha256=sha256(raw))
        for field in ("stdout", "stderr"):
            bind_output(receipt["commands"][-1][field], suite[field])
            suite["logs"]["suite." + field] = suite[field]
        rows = inventory.get("targets")
        targets = ({row["target"]: row for row in rows if type(row) is dict and type(row.get("target")) is str}
                   if type(rows) is list else {})
        for completion in receipt["completions"]:
            row = targets.get(completion["target"])
            if row is None:
                continue
            for stage, path in (("primary", row["target"]), ("checker", row["checker"])):
                if completion[stage] is not None and path in suite["logs"]:
                    bind_output(completion[stage]["output"], suite["logs"][path])
        bind_output(receipt["report"]["summary"], suite["logs"]["summary.log"])
        suite["inventory_raw"] = json.dumps(inventory, sort_keys=True).encode()
        suite["inventory"]["sha256"] = sha256(suite["inventory_raw"])
        receipt["inventory"] = copy.deepcopy(suite["inventory"])
        suite["receipt_raw"] = json.dumps(receipt, sort_keys=True).encode()
        suite["receipt"]["sha256"] = sha256(suite["receipt_raw"])
        expected["whole_suite_receipt"] = copy.deepcopy(suite["receipt"])
        judgment = facts["composition_applicability"]
        judgment["whole_suite_receipt"] = copy.deepcopy(suite["receipt"])
        judgment["full_suite"] = {field: copy.deepcopy(receipt[field]) for field in
                                 ("source_export", "build", "configuration", "inventory", "binary_sha256", "omissions")}

    def full_suite_make_data(self, inventory):
        """Synthetic resolved GNU Make data, including each selected rule's actual companion-stage recipe."""
        variables, targets = inventory["variables"], inventory["targets"]
        lines = [name + " := " + " ".join(value) for name, value in variables.items()
                 if name.isupper() and type(value) is list]
        lines += [subsystem + ": " + " ".join(row["target"] for row in targets if row["subsystem"] == subsystem)
                  for subsystem in dict.fromkeys(variables["SUBSYSTEMS"])]
        for row in targets:
            lines += [row["target"] + ": " + row["source"], '\t$(SHOW) "TEST ' + row["source"] + '"']
            if row["checker"] is not None:
                lines.append('\t$(coqchk) > "' + row["checker"] + '"')
        return ("\n".join(lines) + "\n").encode()

    def test_full_suite_fixed_composition(self):
        # The removed optional-member mode must not create a 39-parent receipt.
        with self.assertRaises(TypeError):
            self.full_suite_inputs(True)
        _, expected = self.full_suite_inputs()
        self.assertEqual(len(expected["C_parents"]), 38)

    def full_suite_inputs(self):
        """Strict synthetic plan-v40 receipt/inventory. No actual C inventory or native receipt exists yet.

        Each selected subsystem has neutral sample targets, not a claimed global test count.
        Empty successful checker logs deliberately occur in this positive input.
        """
        facts, expected = self.composition_inputs()
        def descriptor(name, data=b"INERT retained bytes"):
            return dict(ref="gs://inert/full-suite/" + name + "#17", sha256=sha256(data))
        def output(name, data):
            return dict(descriptor(name, data), bytes=len(data))
        main = ["rocq-runtime.install", "coq-core.install", "rocq-core.install",
                "coqide-server.install", "rocq-devtools.install"]
        subsystems = ("prerequisite success failure bugs bugs-nocoqchk output output-coqtop output-modulo-time "
                      "interactive complexity modules stm coqdoc ssr primitive/neutral ltac2 coqchk misc ide "
                      "output-coqchk coqwc coq-makefile precomputed-time-tests tools unit-tests").split()
        profile = dict(recipe_source=dict(path="kit/treebuild.sh", sha256=sha256(b"INERT recipe"),
                       recipe="tb_recipe_full", setup="tb_full_suite_deps", build="tb_build_full",
                       install_prefix="_build/install/default"), runtime_identity=dict(PRIMARY_RUNTIME),
                       build_identity_record="inert-complete-build",
                       binary_sha256=dict(expected["binary_sha256"], timelog2html=sha256(b"INERT libexec")))
        expected["full_suite_profile"] = profile
        targets, completions, logs, stdout = [], [], {}, []
        for subsystem in subsystems:
            kind = ("unit" if subsystem == "unit-tests" else "run" if subsystem == "coq-makefile" else
                    "sh" if subsystem == "misc" else "fake" if subsystem == "ide" else "v")
            source = (subsystem + "/nested/neutral.ml" if kind == "unit" else
                      subsystem + "/neutral/run.sh" if kind == "run" else subsystem + "/neutral." + kind)
            primary = (source.removesuffix("/run.sh") + ".log" if kind == "run" else
                       source.removesuffix(".sh") + ".log" if kind == "sh" else source + ".log")
            checked = subsystem in ("bugs", "ssr", "success", "failure", "stm", "modules", "ltac2", "coqchk",
                                    "output-coqchk", "primitive/neutral")
            checker = source.removesuffix(".v") + ".chk.log" if kind == "v" and checked else None
            targets.append(dict(target=primary, source=source, subsystem=subsystem, kind=kind, checker=checker))
            text = (b"TEST SUCCEEDED: neutral\n*** Ran 1 tests, with 1 successes and 0 failures ***\n"
                    if kind == "unit" else b"INERT primary log\n")
            logs[primary] = text + b"==========> SUCCESS <==========\n"
            completion = dict(target=primary, run_id="inert-job-uid",
                              primary=dict(exit=0, output=output(primary, logs[primary])), checker=None)
            stdout.append("TEST      " + (source.removesuffix("/run.sh") if kind == "run" else source))
            if checker:
                stdout.append("CHECK     " + source)
                logs[checker] = b""
                completion["checker"] = dict(exit=0, output=output(checker, b""))
            completions.append(completion)
        location = b"| line_nb: 2 | bol_pos: 52 | line_nb_last: 2 | bol_pos_last: 52 | bp: 58 | ep: 59 |\n"
        for program, log in (("lexer_recovery", b"fail lexer test passed: " + location),
                             ("resumption", b"split parsing test passed: true\n" + (b"locs\n" + location * 5) * 10)):
            source = "unit-tests/parsing/" + program + ".ml"
            target = source + ".log"
            targets.append(dict(target=target, source=source, subsystem="unit-tests", kind="unit", checker=None))
            logs[target] = log
            stdout.append("TEST      " + source)
            completions.append(dict(target=target, run_id="inert-job-uid",
                                    primary=dict(exit=0, output=output(target, log)), checker=None))
        stdout = ("\n".join(stdout) + "\nBUILDING SUMMARY FILE\nNO FAILURES\n").encode()
        logs["summary.log"] = b"INERT complete summary\n"
        config = dict(MAKEFLAGS="-j2 --jobserver-auth=3,4", generated=descriptor("test_suite_config.inc"),
                      rocq=descriptor("rocq-config"), effective_flags={}, libraries={
                          name: dict(version=version, path="/inert/lib/" + name, sha256=sha256(name.encode()))
                          for name, version in (("ounit2", "2.2.7"), ("yojson", "2.2.2"), ("camlzip", "1.11"),
                                                ("zlib", "inert-system-version"))})
        inventory = dict(schema_version=1, kind="rocq-full-suite-inventory", C=expected["C"],
                         source_sha256=expected["source_sha256"], config_sha256=config["generated"]["sha256"],
                         source_rules=descriptor("source-make-rules"), resolved_make=descriptor("resolved-make-data"),
                         variables=dict(SUBSYSTEMS=subsystems + ["ide", "coqchk"], VSUBSYSTEMS=subsystems[:17],
                                        DISABLED_SUBSYSTEMS=[], INTERACTIVE=["interactive"], UNIT_TESTS=["unit-tests"],
                                        COMPLEXITY=["complexity"], primitive_wildcard=["primitive/neutral"],
                                        MAIN_TARGETS=main, overrides={}, inherited_profiles=[]), targets=targets)
        make_data = self.full_suite_make_data(inventory)
        inventory["resolved_make"] = descriptor("resolved-make-data", make_data)
        rules = b"ifeq ($(bogomips),)\nifneq ($(NATIVE_COMPILER),yes)\nifneq ($(shell command -v pdflatex),)\n"
        inventory["source_rules"] = descriptor("source-make-rules", rules)
        material = self.full_suite_source_fixture(targets, rules)
        expected.update(copy.deepcopy(material["identities"]))
        facts["composition_applicability"].update(copy.deepcopy(material["identities"]))
        inventory.update(C=expected["C"], source_sha256=expected["source_sha256"])
        source_raw, tests_raw = (json.dumps(material[name], sort_keys=True).encode() for name in ("source", "tests"))
        job_raw = json.dumps(dict(apiVersion="batch/v1", kind="Job",
            metadata=dict(uid="inert-job-uid", name="inert-suite-job"),
            spec=dict(template=dict(spec=dict(containers=[dict(name="suite", image=expected["image"])]))),
            status=dict(active=0, failed=0, succeeded=1, completionTime="2000-01-01T00:00:01Z",
                        conditions=[dict(type="Complete", status="True")]))).encode()
        suite = dict(receipt=descriptor("tester-receipt-v2"), inventory=descriptor("inventory"), record={
                         "argv": ["make", "-j", "2", "-C", "test-suite", "all", "TIMED=", "PRINT_LOGS=1",
                                  "DISABLED_SUBSYSTEMS="], "exit": 0},
                     bindings=dict(self.k1_bindings(), **material["identities"], build_profile="complete-suite-developer",
                                   recipe_source=profile["recipe_source"], runtime_identity=profile["runtime_identity"],
                                   binary_sha256=profile["binary_sha256"], build_jobs=2),
                     stdout=stdout, stderr=b"", logs=logs,
                     retained={sha256(raw): raw for raw in
                         (make_data, rules, source_raw, tests_raw, job_raw, b"INERT retained bytes",
                          material["source_archive"], material["tests_archive"], *material["contents"].values())})
        facts["full_suite"] = suite
        commands = []
        for name, argv, data in (
                ("dependencies", ["ocamlfind", "query", "ounit2", "yojson", "camlzip"], b"INERT dependency resolution\n"),
                ("world", ["make", "world", "DUNEOPT=-j 2"], b"INERT complete world output\n"),
                ("suite", suite["record"]["argv"], stdout)):
            logs[name + ".stdout"] = data
            logs[name + ".stderr"] = b""
            commands.append(dict(argv=argv, exit=0, stdout=output(name + ".stdout", data),
                                 stderr=output(name + ".stderr", b"")))
        receipt = {field: copy.deepcopy(expected[field]) for field in
                   ("H", "C", "C_tree", "C_parents", "source_sha256", "tests_sha256", "tests_generation", "image", "ocaml")}
        receipt.update(schema_version=1, kind="rocq-full-suite-receipt", status="complete",
                       binary_sha256=profile["binary_sha256"], build_jobs=2, run_id="inert-job-uid", fresh_outputs=True,
                       source_export=dict(C=expected["C"], tree=expected["C_tree"], parents=expected["C_parents"],
                                          archive=dict(ref="gs://inert/source.tar.gz#17", sha256=expected["source_sha256"]),
                                          bytes=len(material["source_archive"]), extraction_manifest=descriptor("extraction-manifest", source_raw),
                                          tests_manifest=descriptor("tests-manifest", tests_raw)),
                       build=dict(profile="complete-suite-developer", recipe_source=profile["recipe_source"],
                                  runtime_identity=profile["runtime_identity"], main_targets=main, installed_targets=main,
                                  timelog2html=dict(path="_build/install/default/lib/rocq-devtools/timelog2html",
                                                   target="_build/default/dev/bench/rocqtimelog2html.exe",
                                                   sha256=profile["binary_sha256"]["timelog2html"])),
                       configuration=config, completions=completions, omissions=[], commands=commands,
                       job=dict(uid="inert-job-uid", name="inert-suite-job", image=expected["image"],
                                manifest=descriptor("job-manifest", job_raw), state="Complete"),
                       report=dict(completed=True, summary=output("summary.log", logs["summary.log"])))
        self.full_suite_rebind(facts, expected, receipt, inventory)
        return facts, expected

    def full_suite_capture(self, check, facts):
        """Put the synthetic documents through the production read_record transport, not a fixture mode."""
        suite = facts["full_suite"]
        root = self.tmpdir()
        inventory = root / "inventory.json"
        inventory.write_bytes(suite["inventory_raw"])
        inputs = {"/inert/inventory.json": inventory}
        for index, raw in enumerate(suite["retained"].values()):
            path = root / ("retained-" + str(index))
            path.write_bytes(raw)
            inputs["/inert/" + path.name] = path
        directory = self.transport(root / "suite", suite["stdout"], suite["stderr"], suite["record"]["exit"],
                                   suite["record"]["argv"], inputs={name: sha256(path.read_bytes()) for name, path in inputs.items()})
        record = json.loads((directory / "record.json").read_text())
        for name, data in dict(suite["logs"], **{"receipt.json": suite["receipt_raw"]}).items():
            path = directory / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            record["files"][name] = dict(path=str(path), bytes=len(data), sha256=sha256(data))
        (directory / "record.json").write_text(json.dumps(record))
        capture = check.capture_from_record(directory, input_paths=inputs)
        capture["bindings"] = copy.deepcopy(suite["bindings"])
        header = dict(check="k1", scope="pair", full_suite_run=dict(record="suite", receipt=suite["receipt"],
                                                                  inventory=suite["inventory"]))
        return header, capture

    def test_full_suite_receipt(self):
        check = self.check()
        self.assertTrue(callable(getattr(check, "validate_full_suite", None)), "missing full-suite validator")
        facts, expected = self.full_suite_inputs()
        self.assertEqual(check.validate_full_suite(facts, expected), [])
        self.assertTrue(set(check.FULL_SUITE_CONTROLS) <= check._known_cases("k1"))
        # Every selection/status row goes through the native required-record reader and the real owner.
        controls = {
            "full-suite-wrong-source": lambda r, i, s: r.update(C=expected["H"]),
            "full-suite-wrong-tree": lambda r, i, s: r.update(C_tree="0" * 40),
            "full-suite-wrong-parents": lambda r, i, s: r["C_parents"].reverse(),
            "full-suite-source-archive": lambda r, i, s: r["source_export"]["archive"].update(sha256="0" * 64),
            "full-suite-reduced-build": lambda r, i, s: r["build"]["installed_targets"].remove("rocq-devtools.install"),
            "full-suite-wrong-binary": lambda r, i, s: r["binary_sha256"].update(timelog2html="0" * 64),
            "full-suite-disabled-subsystem": lambda r, i, s: i["variables"].update(DISABLED_SUBSYSTEMS=["misc"]),
            "full-suite-unit-noop": lambda r, i, s: i["variables"].update(UNIT_TESTS=[]),
            "full-suite-partial-selection": lambda r, i, s: i["variables"]["SUBSYSTEMS"].remove("success"),
            "full-suite-empty-inventory": lambda r, i, s: i.update(targets=[]),
            "full-suite-missing-target": lambda r, i, s: r["completions"].pop(),
            "full-suite-missing-checker-stage": lambda r, i, s: r["completions"][1].update(checker=None),
            "full-suite-stale-logs": lambda r, i, s: r["completions"][0].update(run_id="inert-old-job"),
            "full-suite-unexplained-omission": lambda r, i, s: r["omissions"].append(dict(condition="unexplained")),
            "full-suite-nonzero-status": lambda r, i, s: r["commands"][0].update(exit=1),
            "full-suite-hidden-failure": lambda r, i, s: s["logs"].update({"summary.log": b"Error!\n"}),
            "full-suite-unit-failure": lambda r, i, s: s["logs"].update({
                "unit-tests/nested/neutral.ml.log": b"TEST FAILED: neutral\n*** Ran 1 tests, with 0 successes and 1 failures ***\n"}),
            "full-suite-empty-output": lambda r, i, s: s.update(stdout=b""),
            "full-suite-silent-zero": lambda r, i, s: s.update(stdout=b"NO FAILURES\n"),
            "full-suite-job-incomplete": lambda r, i, s: r["job"].update(state="Running"),
            "full-suite-truncated-output": lambda r, i, s: s.update(stdout=s["stdout"].replace(b"NO FAILURES\n", b"")),
            "full-suite-unbound-ci": lambda r, i, s: r.update(C=F)}
        reasons = dict(zip(controls, (
            "binding C", "binding C_tree", "binding C_parents", "full-suite-source-archive",
            "full-suite-reduced-build", "full-suite-wrong-binary", "full-suite-disabled-subsystem",
            "UNIT_TESTS", "full-suite-partial-selection", "full-suite-empty-inventory", "completion missing",
            "checker stage", "full-suite-stale-logs", "conditional omission", "full-suite-nonzero-status",
            "failed report", "full-suite-unit-failure", "full-suite-empty-output", "full-suite-silent-zero",
            "full-suite-job-incomplete", "full-suite-truncated-output", "binding C")))
        for control, change in controls.items():
            altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
            suite = altered["full_suite"]
            receipt, inventory = json.loads(suite["receipt_raw"]), json.loads(suite["inventory_raw"])
            change(receipt, inventory, suite)
            self.full_suite_rebind(altered, want, receipt, inventory)
            header, capture = self.full_suite_capture(check, altered)
            collected = {key: value for key, value in altered.items() if key != "full_suite"}
            check.authenticate_full_suite(header, {"suite": capture}, collected)
            with self.subTest(control=control):
                self.named_findings(check.validate_full_suite(collected, want), reasons[control])
        with self.subTest(control="full-suite-missing-receipt"):
            self.assertTrue(check.validate_full_suite({}, expected))
        for control, change in (
                ("full-suite-judgment-missing", lambda f: f.pop("composition_applicability")),
                ("full-suite-judgment-producer", lambda f: f["composition_applicability"].update(session="inert-producer")),
                ("full-suite-judgment-negative", lambda f: f["composition_applicability"].update(verdict="fail")),
                ("full-suite-judgment-other-composition", lambda f: f["composition_applicability"].update(C=expected["H"])),
                ("full-suite-judgment-stale-receipt-hash", lambda f: f["composition_applicability"]["whole_suite_receipt"].update(sha256="0" * 64)),
                ("full-suite-implementer-receipt-substituted", lambda f: f["full_suite"].update(receipt=expected["implementer_receipt"])),
                ("full-suite-selected-receipt-mismatch", lambda f: f["full_suite"]["receipt"].update(ref="gs://inert/diagnostic#17")),
                ("full-suite-rerun-review-stale", lambda f: f["composition_authority"].update(created_at="1999-01-01T00:00:00Z")),
                ("source-field-relabelled-h", lambda f: f["full_suite"]["bindings"].update(C=expected["H"]))):
            altered = copy.deepcopy(facts)
            change(altered)
            with self.subTest(control=control):
                self.assertTrue(check.validate_full_suite(altered, expected), control)
        for state in ("Cancelled", "OOMKilled", "DeadlineExceeded", "Running", "Failed", "", None, True):
            altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
            receipt = json.loads(altered["full_suite"]["receipt_raw"])
            receipt["job"]["state"] = state
            self.full_suite_rebind(altered, want, receipt, json.loads(altered["full_suite"]["inventory_raw"]))
            control = {"DeadlineExceeded": "deadline", "Cancelled": "cancelled", "OOMKilled": "oom",
                       "Running": "running"}.get(state, "job-incomplete")
            with self.subTest(control="full-suite-" + control, job_state=state):
                self.assertTrue(check.validate_full_suite(altered, want))
        for document in ("receipt_raw", "inventory_raw"):
            for value in (None, b"", b"\xff", b"{}", b"[]", b'{"schema_version":1,"schema_version":1}', b"null"):
                altered = copy.deepcopy(facts)
                altered["full_suite"][document] = value
                with self.subTest(document=document, value=value):
                    self.assertTrue(check.validate_full_suite(altered, expected))
        for field in ("schema_version", "kind", "status", "source_export", "build", "configuration", "commands",
                      "completions", "omissions", "job", "report", "fresh_outputs", "run_id", "build_jobs"):
            for state in ("absent", "empty", "wrong-type"):
                altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
                receipt = json.loads(altered["full_suite"]["receipt_raw"])
                if state == "absent":
                    receipt.pop(field)
                else:
                    receipt[field] = "" if state == "empty" else 1 if field == "fresh_outputs" else True
                # Preserve judgment bindings here: malformed evidence must fail, not the test fixture builder.
                raw = json.dumps(receipt).encode()
                altered["full_suite"]["receipt_raw"] = raw
                altered["full_suite"]["receipt"]["sha256"] = sha256(raw)
                want["whole_suite_receipt"] = copy.deepcopy(altered["full_suite"]["receipt"])
                with self.subTest(field=field, state=state):
                    self.assertTrue(check.validate_full_suite(altered, want))
        # Native receipt bytes exclude their later judgment. A new tester receipt needs a new exact-hash review.
        transitioned, want = copy.deepcopy(facts), copy.deepcopy(expected)
        receipt = json.loads(transitioned["full_suite"]["receipt_raw"])
        receipt["job"]["name"] = "inert-fresh-tester-job"
        receipt["job"]["uid"] = receipt["run_id"] = "inert-fresh-tester-uid"
        for completion in receipt["completions"]:
            completion["run_id"] = receipt["run_id"]
        retained = transitioned["full_suite"]["retained"]
        native_job = json.loads(retained[receipt["job"]["manifest"]["sha256"]])
        native_job["metadata"].update(uid=receipt["job"]["uid"], name=receipt["job"]["name"])
        native_raw = json.dumps(native_job).encode()
        receipt["job"]["manifest"]["sha256"] = sha256(native_raw)
        retained[sha256(native_raw)] = native_raw
        raw = json.dumps(receipt, sort_keys=True).encode()
        transitioned["full_suite"]["receipt_raw"] = raw
        transitioned["full_suite"]["receipt"]["sha256"] = sha256(raw)
        want["whole_suite_receipt"] = copy.deepcopy(transitioned["full_suite"]["receipt"])
        self.assertTrue(check.validate_full_suite(transitioned, want))
        self.full_suite_rebind(transitioned, want, receipt, json.loads(transitioned["full_suite"]["inventory_raw"]))
        with self.subTest(control="full-suite-honest-tester-transition"):
            self.assertNotEqual(want["whole_suite_receipt"], expected["whole_suite_receipt"])
            self.assertNotIn(b"composition_applicability", transitioned["full_suite"]["receipt_raw"])
            self.assertEqual(check.validate_full_suite(transitioned, want), [])
            root, header, selected = self.full_suite_native_bundle(check, transitioned, want)
            self.assertEqual(self.full_suite_native_findings(check, root, header, selected), [])

    def full_suite_native_bundle(self, check, facts=None, expected=None):
        """INERT native selector fixture for the mutation inverse, not a complete k1 release bundle."""
        if facts is None:
            facts, expected = self.full_suite_inputs()
        header, suite = self.full_suite_capture(check, facts)
        root = suite["directory"].parent
        binding = root / "binding.json"
        binding.write_text(json.dumps(suite["bindings"]))
        record = json.loads((suite["directory"] / "record.json").read_text())
        record["inputs"]["/inert/binding.json"] = sha256(binding.read_bytes())
        record["inputs_after"] = dict(record["inputs"])
        (suite["directory"] / "record.json").write_text(json.dumps(record))
        inputs = dict(suite["input_files"], **{"/inert/binding.json": binding})
        comment = dict(issue_key="BET-2522", author={"kind": "session", "id": "inert-independent-reader"},
                       created_at="2000-01-01T00:00:02+00:00",
                       body="```rocq-release-applicability\n" + json.dumps(facts["composition_applicability"]) + "\n```")
        receipt = suite["directory"] / "receipt.json"
        self.transport(root / "review", json.dumps({"comment": comment}).encode(),
                       argv=["dispatch", "api", "--path", "/inert/applicability"],
                       inputs={"/inert/binding.json": sha256(binding.read_bytes()),
                               "/inert/receipt.json": sha256(receipt.read_bytes())})
        header.update(collection_contract="bet2522-release-v2", expected=copy.deepcopy(expected),
                      evidence={"composition_applicability": {
                          "capture": "review", "parser": "dispatch-block:rocq-release-applicability", "pointer": ""}},
                      records={name: dict(path=name, kind="execution", bindings="binding.json", output="stdout.txt")
                               for name in ("suite", "review")},
                      input_paths={"suite": {name: path.relative_to(root).as_posix() for name, path in inputs.items()},
                                   "review": {"/inert/binding.json": "binding.json", "/inert/receipt.json": "suite/receipt.json"}})
        header["files"] = {path.relative_to(root).as_posix(): dict(bytes=path.stat().st_size, sha256=sha256(path.read_bytes()))
                           for path in root.rglob("*") if path.is_file()}
        return root, header, expected

    def full_suite_native_findings(self, check, root, header, expected):
        captures = {}
        for name, descriptor in header["records"].items():
            inputs = {original: root / relative for original, relative in header["input_paths"][name].items()}
            capture = check.capture_from_record(root / descriptor["path"], input_paths=inputs)
            capture["bindings"] = json.loads((root / descriptor["bindings"]).read_bytes())
            captures[name] = capture
        node = header["evidence"].get("composition_applicability")
        facts = ({"composition_applicability": check.capture_leaf(
            captures[node["capture"]], node["parser"], node["pointer"])} if node is not None else {})
        check.authenticate_composition_applicability(header, captures, facts)
        check.authenticate_full_suite(header, captures, facts)
        expected = copy.deepcopy(expected)
        if "full_suite_run" in header:
            expected["whole_suite_receipt"] = copy.deepcopy(header["full_suite_run"]["receipt"])
        return check.validate_full_suite(facts, expected)

    def test_full_suite_native_controls(self):
        check = self.check()
        for control in (None,) + tuple(check.FULL_SUITE_CONTROLS) + ("source-field-relabelled-h",):
            root, header, expected = self.full_suite_native_bundle(check)
            if control is not None:
                check._plant_full_suite_control(root, header, control)
            check._refresh_copy(root, header, root / "k1.json")
            with self.subTest(control=control):
                try:
                    findings = self.full_suite_native_findings(check, root, header, expected)
                except check.RecordError as error:
                    if control is None:
                        self.fail(error.reason)
                    self.assertTrue(error.reason)
                else:
                    self.assertEqual(not findings, control is None, (control, findings))
        root, header, _ = self.full_suite_native_bundle(check)
        with self.assertRaisesRegex(check.RecordError, "unknown full-suite control"):
            check._plant_full_suite_control(root, header, "full-suite-unknown")

    def test_full_suite_record_boundaries(self):
        check = self.check()
        facts, expected = self.full_suite_inputs()
        # These are the frozen fixture's lengths, not a guess at the future C suite's target count.
        receipt0 = json.loads(facts["full_suite"]["receipt_raw"])
        inventory0 = json.loads(facts["full_suite"]["inventory_raw"])
        for field in ("targets", "completions", "C_parents", "commands"):
            for delta in (-1, 0, 1):
                altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
                receipt, inventory = copy.deepcopy(receipt0), copy.deepcopy(inventory0)
                owner = inventory if field == "targets" else receipt
                if delta < 0:
                    owner[field].pop()
                elif delta > 0:
                    owner[field].append(copy.deepcopy(owner[field][-1]))
                self.full_suite_rebind(altered, want, receipt, inventory)
                with self.subTest(field=field, length=len(owner[field])):
                    self.assertEqual(not check.validate_full_suite(altered, want), delta == 0)
        for document in ("receipt_raw", "inventory_raw"):
            for raw, reason in ((b"\xff", "unreadable"), (b"", "empty"),
                                (b'{"schema_version":1,"schema_version":1}', "duplicate"),
                                (b'{"schema_version":2}', "fields"), (b"[]", "fields")):
                altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
                suite = altered["full_suite"]
                suite[document] = raw
                descriptor = "receipt" if document == "receipt_raw" else "inventory"
                suite[descriptor]["sha256"] = sha256(raw)
                if descriptor == "receipt":
                    want["whole_suite_receipt"] = copy.deepcopy(suite["receipt"])
                    altered["composition_applicability"]["whole_suite_receipt"] = copy.deepcopy(suite["receipt"])
                with self.subTest(document=document, raw=raw):
                    self.named_findings(check.validate_full_suite(altered, want), reason)
        for field in ("source_rules", "resolved_make", "variables", "targets", "schema_version", "kind"):
            for state in ("absent", "empty", "wrong-type", "unknown"):
                altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
                receipt, inventory = copy.deepcopy(receipt0), copy.deepcopy(inventory0)
                if state == "absent":
                    inventory.pop(field)
                elif state == "unknown":
                    inventory["unknown"] = field
                else:
                    inventory[field] = "" if state == "empty" else True
                self.full_suite_rebind(altered, want, receipt, inventory)
                with self.subTest(inventory_field=field, state=state):
                    self.assertTrue(check.validate_full_suite(altered, want))
        for flags, accepted in (("", True), ("-j2 -- DISABLED_SUBSYSTEMS= PRINT_LOGS=1 TIMED=", True),
                                ("MAIN_TARGETS=reduced", False), ("SUBSYSTEMS=misc", False),
                                ("VSUBSYSTEMS=success", False), ("UNIT_TESTS=", False),
                                ("DISABLED_SUBSYSTEMS=misc", False), ("-n", False), ("--question", False),
                                ("ks -j2 --jobserver-auth=3,4 -- DISABLED_SUBSYSTEMS=", True),
                                ("n -j2", False), ("kt -j2", False), ("-- SUBSYSTEMS=misc", False)):
            altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
            receipt = copy.deepcopy(receipt0)
            receipt["configuration"]["MAKEFLAGS"] = flags
            self.full_suite_rebind(altered, want, receipt, copy.deepcopy(inventory0))
            with self.subTest(makeflags=flags):
                self.assertEqual(not check.validate_full_suite(altered, want), accepted)
        for jobs in (0, 1, 2, 15, 16, 17, True, "2"):
            altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
            receipt = copy.deepcopy(receipt0)
            suite = altered["full_suite"]
            receipt["build_jobs"] = suite["bindings"]["build_jobs"] = jobs
            receipt["commands"][1]["argv"] = ["make", "world", "DUNEOPT=-j " + str(jobs)]
            argv = ["make", "-j", str(jobs), "-C", "test-suite", "all", "TIMED=", "PRINT_LOGS=1", "DISABLED_SUBSYSTEMS="]
            receipt["commands"][2]["argv"] = suite["record"]["argv"] = argv
            self.full_suite_rebind(altered, want, receipt, copy.deepcopy(inventory0))
            with self.subTest(jobs=jobs):
                self.assertEqual(not check.validate_full_suite(altered, want), type(jobs) is int and 1 <= jobs <= 16)
        for descriptor in ("extraction_manifest", "tests_manifest"):
            for fault in ("missing", "empty", "unreadable", "source", "tree", "archive", "member", "file-count"):
                altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
                receipt = copy.deepcopy(receipt0)
                suite = altered["full_suite"]
                ref = receipt["source_export"][descriptor]
                if fault == "missing":
                    suite["retained"].pop(ref["sha256"])
                else:
                    doc = json.loads(suite["retained"][ref["sha256"]])
                    if fault in ("empty", "unreadable"):
                        raw = b"" if fault == "empty" else b"\xff"
                    else:
                        if fault == "source":
                            doc["commit"] = F
                        elif fault == "tree":
                            if descriptor == "extraction_manifest":
                                doc["tree"] = "0" * 40
                            else:
                                doc["origin"]["test-suite/Makefile"]["blob"] = "0" * 40
                        elif fault == "archive":
                            doc["archive"]["sha256"] = "0" * 64
                        elif fault == "member":
                            doc["files"]["test-suite/Makefile"]["sha256"] = "0" * 64
                        else:
                            doc["file_count"] += 1
                        raw = json.dumps(doc).encode()
                    ref["sha256"] = sha256(raw)
                    suite["retained"][ref["sha256"]] = raw
                self.full_suite_rebind(altered, want, receipt, copy.deepcopy(inventory0))
                with self.subTest(source_manifest=descriptor, fault=fault):
                    self.assertTrue(check.validate_full_suite(altered, want))
        # Independent dispositions must match each exact source branch and its observed prerequisite.
        for condition, line, prerequisite in (("native-compiler", 2, "native_compiler"), ("pdflatex", 3, "pdflatex")):
            altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
            receipt = copy.deepcopy(receipt0)
            rules = altered["full_suite"]["retained"][inventory0["source_rules"]["sha256"]].decode().splitlines()
            omission = dict(condition=condition, branch=dict(path="test-suite/Makefile", line=line,
                            sha256=inventory0["source_rules"]["sha256"], expression=rules[line - 1]),
                            observed={prerequisite: None, "configuration_sha256": receipt["configuration"]["generated"]["sha256"]},
                            targets=["inert-" + condition + "-branch"], executed=False)
            receipt["omissions"] = [omission]
            self.full_suite_rebind(altered, want, receipt, copy.deepcopy(inventory0))
            with self.subTest(conditional_omission=condition, state="independently-accepted"):
                self.assertEqual(check.validate_full_suite(altered, want), [])
            for fault in ("no-review", "claimed-executed", "wrong-branch", "wrong-prerequisite", "wrong-config", "ocaml5"):
                broken, broken_expected = copy.deepcopy(altered), copy.deepcopy(want)
                doc = json.loads(broken["full_suite"]["receipt_raw"])
                if fault == "no-review":
                    broken["composition_applicability"]["full_suite"]["omissions"] = []
                else:
                    row = doc["omissions"][0]
                    if fault == "claimed-executed":
                        row["executed"] = True
                    elif fault == "wrong-branch":
                        row["branch"]["line"] = 1
                    elif fault == "wrong-prerequisite":
                        row["observed"][prerequisite] = "available"
                    elif fault == "wrong-config":
                        row["observed"]["configuration_sha256"] = "0" * 64
                    else:
                        row["observed"]["ocaml"] = "5.0.0"
                    self.full_suite_rebind(broken, broken_expected, doc, copy.deepcopy(inventory0))
                with self.subTest(conditional_omission=condition, fault=fault):
                    self.assertTrue(check.validate_full_suite(broken, broken_expected))
        # Missing bogomips is a source-defined omission, not a reason to claim complexity executed.
        altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
        receipt, inventory = copy.deepcopy(receipt0), copy.deepcopy(inventory0)
        variables = inventory["variables"]
        for name in ("SUBSYSTEMS", "VSUBSYSTEMS", "COMPLEXITY"):
            variables[name] = [value for value in variables[name] if value != "complexity"]
        inventory["targets"] = [row for row in inventory["targets"] if row["subsystem"] != "complexity"]
        receipt["completions"] = [row for row in receipt["completions"] if not row["target"].startswith("complexity/")]
        suite = altered["full_suite"]
        suite["stdout"] = b"\n".join(line for line in suite["stdout"].split(b"\n") if b"complexity/" not in line)
        make_data = self.full_suite_make_data(inventory)
        inventory["resolved_make"]["sha256"] = sha256(make_data)
        suite["retained"][sha256(make_data)] = make_data
        receipt["omissions"] = [dict(condition="complexity-bogomips", branch=dict(path="test-suite/Makefile", line=1,
            sha256=inventory["source_rules"]["sha256"], expression="ifeq ($(bogomips),)"),
            observed=dict(bogomips=None, configuration_sha256=receipt["configuration"]["generated"]["sha256"]),
            targets=["complexity/neutral.v.log"], executed=False)]
        self.full_suite_rebind(altered, want, receipt, inventory)
        self.assertEqual(check.validate_full_suite(altered, want), [])
        for status in (-1, 0, 1, None, True, "0"):
            for command in range(len(receipt0["commands"])):
                altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
                receipt = copy.deepcopy(receipt0)
                receipt["commands"][command]["exit"] = status
                self.full_suite_rebind(altered, want, receipt, copy.deepcopy(inventory0))
                with self.subTest(command=command, native_status=status):
                    self.assertEqual(not check.validate_full_suite(altered, want), type(status) is int and status == 0)
        for field, values in (("succeeded", (0, 1, 2, True)), ("active", (-1, 0, 1, True)),
                              ("failed", (-1, 0, 1, True))):
            for value in values:
                altered, want = copy.deepcopy(facts), copy.deepcopy(expected)
                receipt = copy.deepcopy(receipt0)
                manifest = receipt["job"]["manifest"]
                native = json.loads(altered["full_suite"]["retained"][manifest["sha256"]])
                native["status"][field] = value
                raw = json.dumps(native).encode()
                manifest["sha256"] = sha256(raw)
                altered["full_suite"]["retained"][sha256(raw)] = raw
                self.full_suite_rebind(altered, want, receipt, copy.deepcopy(inventory0))
                with self.subTest(native_job_field=field, value=value):
                    self.assertEqual(not check.validate_full_suite(altered, want),
                                     type(value) is int and value == (1 if field == "succeeded" else 0))
        # k1's public dispatcher must call this same owner in addition to all its existing predicates.
        core, bindings = self.inert_k1(), self.k1_expected()
        with mock.patch.object(check, "validate_full_suite", wraps=check.validate_full_suite) as owner:
            self.assertEqual(check.validate_evidence_facts("k1", core, bindings), [])
            owner.assert_called_once()
        core.pop("full_suite")
        self.named_findings(check.validate_evidence_facts("k1", core, bindings), "full-suite")
        core, bindings = self.full_suite_core_inputs(self.inert_facts("k2"), self.expected_bindings())
        with mock.patch.object(check, "validate_full_suite", wraps=check.validate_full_suite) as owner:
            self.assertEqual(check.validate_evidence_facts("k2", core, bindings), [])
            owner.assert_called_once()
        core.pop("full_suite")
        self.named_findings(check.validate_evidence_facts("k2", core, bindings), "full-suite")

    def test_public_catalog_fixture_identities(self):
        """The public tree holds exactly the approved catalog files, each under its own reviewed identity and
        beside no original."""
        rows = manifest_rows()
        publics = {public for public, _, _ in PUBLIC_FIXTURES.values()}
        approved = sorted(publics | set(STATIC_FIXTURES))
        self.assertEqual(sorted(p.name for p in (FIXTURES / "catalog").iterdir()), approved)
        self.assertEqual(sorted(path for path in rows if path.startswith("catalog/")),
                         ["catalog/" + name for name in approved])
        for name, (public, size, digest) in PUBLIC_FIXTURES.items():
            original = self.catalog_source_ref(name)
            with self.subTest(fixture=public):
                self.assertFalse((FIXTURES / "catalog" / name).exists(), "an original is in the public tree")
                self.assertNotEqual((size, digest), (original["bytes"], original["sha256"]))
                raw = self.catalog_bytes(name)
                document = json.loads(raw)
                canonical = json.dumps(document, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                                       allow_nan=False)
                self.assertEqual(raw, canonical.encode("utf-8") + b"\n")
                self.assertEqual(document["runtime_profiles"], [PRIMARY_RUNTIME])
                # The projection keeps the image as its digest alone: the only "sha256:" value and no
                # location-plus-digest form.
                self.assertEqual(raw.count(b"sha256:"), 1)
                self.assertEqual(raw.count(PRIMARY_RUNTIME["image"].encode()), 1)
                self.assertNotIn(b"@sha256:", raw)
                row = rows["catalog/" + public]
                self.assertEqual((row["bytes"], row["sha256"]), (str(size), digest))
                self.assertEqual(row["source"], original["ref"])
                for needle in (str(original["bytes"]) + " bytes", original["sha256"], "/runtime_profiles/0/image"):
                    self.assertIn(needle, row["provenance"])

    def catalog_consumers(self):
        """(label, call, original whose bytes the call authenticates first) for every catalog reader."""
        baseline, candidate, targets = (EXPANDED_ROSTER_FILES["baseline"], EXPANDED_ROSTER_FILES["candidate"],
                                        "original-assertion-targets-v4.json")
        return (
            ("expanded_roster/baseline", lambda module: module.expanded_roster("baseline"), baseline),
            ("expanded_roster/candidate", lambda module: module.expanded_roster("candidate"), candidate),
            ("r1_required/baseline", lambda module: module.r1_required("baseline"), baseline),
            ("r1_required/candidate", lambda module: module.r1_required("candidate"), candidate),
            ("validate_expanded_roster/baseline",
             lambda module: module.validate_expanded_roster("baseline", []), baseline),
            ("validate_expanded_roster/candidate",
             lambda module: module.validate_expanded_roster("candidate", []), candidate),
            ("original_assertion_targets", lambda module: module.original_assertion_targets(), targets),
            ("validate_original_assertion_map", lambda module: module.validate_original_assertion_map([]), targets))

    def production_tree(self, originals):
        """INERT private layout: the unmodified production file beside a fixtures tree whose catalog holds
        `originals` ({name: bytes}) at the ORIGINALS' logical paths. A changed original can only be staged this
        way, because no environment variable, file or option moves the real CLI to another source."""
        root = self.tmpdir().resolve() / "rocqchk_release"
        fixtures = root / "fixtures"
        fixtures.mkdir(parents=True)
        (root / "check.py").write_bytes(CHECK_PY.read_bytes())
        for child in FIXTURES.iterdir():
            if child.name != "catalog":
                (fixtures / child.name).symlink_to(child, target_is_directory=child.is_dir())
        (fixtures / "catalog").mkdir()
        for name in STATIC_FIXTURES:
            (fixtures / "catalog" / name).symlink_to(FIXTURES / "catalog" / name)
        for name, data in originals.items():
            (fixtures / "catalog" / name).write_bytes(data)
        return root

    def minimal_baseline_bundle(self):
        """INERT baseline-scope bundle for the real `r1` CLI: one INERT transport stands for all seven stages, so
        the native collector reaches its first catalog read. It holds no executions and is never release evidence."""
        root = self.tmpdir()
        common = self.k1_bindings()
        identity = {k: common[k] for k in ("B", "B_tree", "source_sha256", "binary_sha256", "tests_sha256",
                                           "tests_generation", "image", "ocaml")}
        build = {k: identity[k] for k in ("B", "B_tree", "source_sha256", "tests_sha256", "tests_generation",
                                          "image", "ocaml")}
        identity["build_profiles"] = {}  # Historical failed setup qualifies no measured profile.
        (root / "inputs").mkdir()
        data = (json.dumps(build, sort_keys=True) + "\n").encode()
        (root / "inputs" / "identity.json").write_bytes(data)
        self.transport(root / "stage", b"INERT stage output\n", b"INERT stage did not run\n", 1, ["make", "stage"],
                       {"/original/identity.json": sha256(data)})
        names = ("stage/record.json", "stage/argv.json", "stage/stdout.txt", "stage/stderr.txt",
                 "stage/status.txt", "inputs/identity.json")
        header = {"schema_version": 1, "collection_contract": "bet2522-release-v2",
                  "check": "k1", "B": B, "B_tree": BT, "scope": "baseline",
                  "identities": {"baseline": identity}, "expected": {}, "evidence": {},
                  "records": {"stage": {"path": "stage", "kind": "execution", "bindings": "inputs/identity.json",
                                        "output": "stdout.txt"}},
                  "input_paths": {"stage": {"/original/identity.json": "inputs/identity.json"}},
                  "files": {name: {"bytes": len((root / name).read_bytes()),
                                   "sha256": sha256((root / name).read_bytes())} for name in names},
                  "stages": {"baseline": {stage: "stage" for stage in
                                          ("tool", "job", "module", "compile", "forge", "readback", "reference")}},
                  "executions": {"baseline": {}}}
        (root / "k1.json").write_text(json.dumps(header))
        return root

    def test_public_catalog_production_boundary(self):
        """Ordinary imports and the CLI keep the ORIGINAL authority. An absent, changed or projected original is
        refused, and no public projection is read in its place."""
        injected = self.check()
        self.assertEqual(set(injected.CATALOG_FIXTURES), {"catalog/" + name for name in ORIGINAL_AUTHORITY})
        check = self.production_check()  # Created beside the injected instance; nothing leaked between them.
        self.assertEqual(check.CATALOG_ORIGINALS, {"catalog/" + name: pin for name, pin in ORIGINAL_AUTHORITY.items()})
        consumers = self.catalog_consumers()
        projections = {name: self.catalog_bytes(name) for name in ORIGINAL_AUTHORITY}
        for label, call, name in consumers:
            with self.subTest(state="absent", consumer=label):
                with self.assertRaises(check.RecordError) as error:
                    call(check)
                self.assertEqual(error.exception.reason, "missing " + str(check.FIXTURES / "catalog" / name))
        staged = {
            "projection-at-original-name": lambda name: projections[name],
            "empty": lambda name: b"",
            "truncated-projection": lambda name: projections[name][:len(projections[name]) // 2],
            "other-document": lambda name: projections[next(other for other in ORIGINAL_AUTHORITY if other != name)]}
        for state, content in staged.items():
            tree = self.production_tree({name: content(name) for name in ORIGINAL_AUTHORITY})
            with mock.patch.object(check, "FIXTURES", tree / "fixtures"):
                for label, call, name in consumers:
                    with self.subTest(state=state, consumer=label):
                        with self.assertRaises(check.RecordError) as error:
                            call(check)
                        self.assertEqual(error.exception.reason, "source authentication catalog/" + name)

        with self.subTest(state="stand-in-original-pins"):
            # INERT stand-in pins for the projections' bytes prove only that the original-authority branch reads
            # its logical path and refuses a size-only or a hash-only mismatch.
            tree = self.production_tree(projections)
            exact = {"catalog/" + name: (len(data), sha256(data)) for name, data in projections.items()}
            with mock.patch.object(check, "FIXTURES", tree / "fixtures"):
                with mock.patch.object(check, "CATALOG_ORIGINALS", exact):
                    self.assertEqual(check.expanded_roster("baseline"),
                                     self.catalog_json(EXPANDED_ROSTER_FILES["baseline"])["rows"])
                    self.assertEqual(check.expanded_roster("candidate"),
                                     self.catalog_json(EXPANDED_ROSTER_FILES["candidate"])["rows"])
                    self.assertEqual(check.original_assertion_targets(),
                                     self.catalog_json("original-assertion-targets-v4.json")["rows"])
                for kind, wrong in (("size", lambda size, digest: (size + 1, digest)),
                                    ("hash", lambda size, digest: (size, sha256(digest.encode())))):
                    pins = {logical: wrong(*pin) for logical, pin in exact.items()}
                    with mock.patch.object(check, "CATALOG_ORIGINALS", pins):
                        for label, call, name in consumers:
                            with self.subTest(pin=kind, consumer=label):
                                with self.assertRaises(check.RecordError) as error:
                                    call(check)
                                self.assertEqual(error.exception.reason, "source authentication catalog/" + name)

        with self.subTest(state="source-vs-public-identity"):
            # An original's size/hash never authenticates a projection, and a projection's never an original.
            for name, (public, size, digest) in PUBLIC_FIXTURES.items():
                physical = "catalog/" + public
                consumer = next(call for _, call, owner in consumers if owner == name)
                other = next(other for other in PUBLIC_FIXTURES if other != name)
                for kind, entry in (
                        ("original-identity", (physical,) + ORIGINAL_AUTHORITY[name]),
                        ("size-only", (physical, size + 1, digest)),
                        ("hash-only", (physical, size, sha256(digest.encode()))),
                        ("other-projection", ("catalog/" + PUBLIC_FIXTURES[other][0], size, digest))):
                    module = self.check()
                    with mock.patch.object(module, "CATALOG_FIXTURES",
                                           dict(module.CATALOG_FIXTURES, **{"catalog/" + name: entry})):
                        with self.subTest(fixture=public, mapping=kind):
                            with self.assertRaises(module.RecordError) as error:
                                consumer(module)
                            self.assertEqual(error.exception.reason, "source authentication " + entry[0])

        with self.subTest(state="real-cli"):
            # The real CLI file, unmodified, in a fresh interpreter. The INERT bundle is well formed up to the
            # native collector's first catalog read: with the explicit public context injected, the same module's
            # main gets past that read and refuses the empty execution map instead.
            records = self.minimal_baseline_bundle()
            argv = ["r1", "--records", records, "--role", "baseline", "--head", B]
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                status = injected.main([str(arg) for arg in argv])
            first = self.r1_required("baseline")[0]["key"]
            self.assertEqual((status, output.getvalue()), (2, "READ ERROR baseline raw rows missing %s\n" % first))
            baseline = EXPANDED_ROSTER_FILES["baseline"]
            for state, check_py, reason in (
                    ("absent", CHECK_PY, "missing " + str(FIXTURES / "catalog" / baseline)),
                    ("projection-at-original-name",
                     self.production_tree({name: projections[name] for name in ORIGINAL_AUTHORITY}) / "check.py",
                     "source authentication catalog/" + baseline),
                    ("empty", self.production_tree({name: b"" for name in ORIGINAL_AUTHORITY}) / "check.py",
                     "source authentication catalog/" + baseline)):
                with self.subTest(original=state):
                    proc = self.run_production(check_py, *argv)
                    self.assertEqual((proc.returncode, proc.stdout), (2, "READ ERROR " + reason + "\n"), proc.stderr)

    def build_profile_bundle(self, check_name="k1", role="candidate", profiles=None):
        """INERT schema-1 transports for the profile boundary, never a complete release PASS.

        The commands and attached runtime records have the kit v4 writer's shapes. Binary bytes, source
        identities and receipts are explicitly inert; only load/authentication and intended refusals are tested.
        """
        profiles = (("focused-developer",) if role == "baseline" else
                    ("focused-developer", "complete-suite-developer", "release-install")) if profiles is None else profiles
        root = self.tmpdir()
        phase = "release" if check_name in ("k2", "k3") else role
        common = self.k1_bindings()
        fields = ("B", "B_tree", "source_sha256", "tests_sha256", "tests_generation", "image", "ocaml")
        if role != "baseline":
            fields += ("H", "C", "C_tree", "C_parents")
        identity = {field: copy.deepcopy(common[field]) for field in fields}
        if check_name == "k3":
            identity.update(M="3" * 40, A="4" * 40, tag="bet/inert-profile")
        identity["binary_sha256"] = copy.deepcopy(common["binary_sha256"])
        identity["build_profiles"] = {}
        header = dict(schema_version=1, collection_contract="bet2522-release-v2", check=check_name,
                      B=B, B_tree=BT, scope=phase, identities={phase: identity}, expected={}, evidence={},
                      records={}, files={}, input_paths={}, executions={}, stages={})
        recipes = {
            "focused-developer": ("tb_recipe", "tb_ounit", "tb_build", "_build/install/default"),
            "complete-suite-developer": ("tb_recipe_full", "tb_full_suite_deps", "tb_build_full", "_build/install/default"),
            "release-install": ("tb_recipe_release", None, "tb_build_release", "release-prefix")}
        runtime = dict(PRIMARY_RUNTIME)
        source = dict(commit=common["B"] if role == "baseline" else common["C"],
                      tree=common["B_tree"] if role == "baseline" else common["C_tree"],
                      archive={"sha256": common["source_sha256"]})
        if role != "baseline":
            source["parents"] = common["C_parents"]
        shared = {}
        for name, document in (("source.json", source), ("tests.json", {"archive": {"sha256": common["tests_sha256"]}}),
                               ("tests-pin.json", {"generation": common["tests_generation"]})):
            target = root / "inputs" / name
            target.parent.mkdir(exist_ok=True)
            target.write_text(json.dumps(document))
            shared["/w/input/" + name] = target

        def attachment(directory, name, data):
            path = directory / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            record_path = directory / "record.json"
            record = json.loads(record_path.read_text())
            record["files"][name] = dict(path=str(path), bytes=len(data), sha256=sha256(data))
            record_path.write_text(json.dumps(record))

        def capture(identifier, bindings, argv):
            filename = "build-identity.json" if "binary_sha256" in bindings else "build-input.json"
            binding = "inputs/" + identifier + "/" + filename
            path = root / binding
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(bindings))
            original = "/w/out/" + filename
            inputs = {original: sha256(path.read_bytes())}
            header["input_paths"][identifier] = {original: binding}
            for source, target in shared.items():
                inputs[source] = sha256(target.read_bytes())
                header["input_paths"][identifier][source] = target.relative_to(root).as_posix()
            if "build_profile" in bindings:
                request_path = path.parent / "request.json"
                request_path.write_text(json.dumps(dict(mode="baseline" if role == "baseline" else "candidate",
                    commit=bindings["B"] if role == "baseline" else bindings["C"],
                    build_profile=bindings["build_profile"], recipe_source=bindings["recipe_source"])))
                request_original = "/w/input/request.json"
                inputs[request_original] = sha256(request_path.read_bytes())
                header["input_paths"][identifier][request_original] = request_path.relative_to(root).as_posix()
            directory = self.transport(root / identifier, b"INERT native output\n", argv=argv, inputs=inputs)
            header["records"][identifier] = dict(path=identifier, kind="execution", bindings=binding, output="stdout.txt")
            return directory

        for profile in profiles:
            recipe, setup, build, prefix = recipes[profile]
            source = dict(path="kit/treebuild.sh", sha256=sha256(b"INERT kit recipe source"),
                          recipe=recipe, setup=setup, build=build, install_prefix=prefix)
            binary = {name: sha256(("INERT " + profile + "/" + name).encode()) for name in ("rocq", "rocqchk")}
            if profile == "complete-suite-developer":
                binary["timelog2html"] = sha256(b"INERT complete-suite libexec")
            entry = dict(recipe_source=source, runtime_identity=runtime, build_identity_record="build-" + profile,
                         binary_sha256=binary)
            identity["build_profiles"][profile] = entry
            pre = {field: copy.deepcopy(identity[field]) for field in fields}
            pre.update(build_profile=profile, recipe_source=source, runtime_identity=runtime, build_jobs=2)
            directory = capture(entry["build_identity_record"], pre,
                                ["bash", "-c", '. "$1/treebuild.sh"; ' + build + ' "$W/out/build.log"', "treebuild", "/kit"])
            post = dict(pre, binary_sha256=binary)
            attachment(directory, "build-identity.json", json.dumps(post).encode())
            measured = {key: value for key, value in runtime.items() if key != "id"}
            attachment(directory, "runtime.json", json.dumps(measured).encode())
            probe = dict(schema_version=1, **{key: runtime[key] for key in
                         ("ocaml", "word_size", "last_non_constant_constructor_tag")})
            for name, stdout, argv in (
                    ("runtime-command", b"version: 4.14.2\nword_size: 64\n", ["ocamlfind", "ocamlopt", "-config"]),
                    ("runtime-compile", b"", ["ocamlfind", "ocamlopt", "-o", "/w/out/runtime-probe.exe",
                                              "/w/out/runtime-probe.ml"]),
                    ("runtime-run", json.dumps(probe).encode(), ["/w/out/runtime-probe.exe"])):
                nested = self.transport(root / (profile + "-" + name), stdout, argv=argv,
                                        inputs={source: sha256(target.read_bytes()) for source, target in shared.items()})
                for path in nested.iterdir():
                    attachment(directory, name + "/" + path.name, path.read_bytes())
            if phase != "release":
                run = "run-" + profile
                capture(run, post, ["/w/" + prefix + "/bin/rocqchk", "-norec", "T.X"])
                key = ("original2469/STD-rss-p-j1" if profile == "release-install" else
                       "UNIT/UT1" if profile == "focused-developer" else "crafted/H2-load-j1")
                header["executions"].setdefault(role, {})[key] = [run]
        if phase != "release":
            header["stages"] = {role: {name: "build-" + profiles[0] for name in
                                      ("tool", "job", "module", "compile", "forge", "readback", "reference")}}
        if "complete-suite-developer" in profiles:
            entry = identity["build_profiles"]["complete-suite-developer"]
            bindings = {field: copy.deepcopy(identity[field]) for field in fields}
            bindings.update(build_profile="complete-suite-developer", recipe_source=entry["recipe_source"],
                            runtime_identity=runtime, binary_sha256=entry["binary_sha256"], build_jobs=2)
            capture("whole-suite", bindings,
                    ["make", "-j", "2", "-C", "test-suite", "all", "TIMED=", "PRINT_LOGS=1", "DISABLED_SUBSYSTEMS="])
            header["full_suite_run"] = dict(record="whole-suite",
                receipt=dict(ref="dispatch://BET-2522/artifact/inert-suite-receipt@v1", sha256=sha256(b"INERT receipt")),
                inventory=dict(ref="gs://inert/suite-inventory.json#17", sha256=sha256(b"INERT inventory")))
        if check_name == "k3":
            release = {field: identity[field] for field in ("B", "B_tree", "H", "C", "C_tree", "C_parents", "M", "tag")}
            capture("api-create", release, ["gh", "api", "repos/inert/git/commits"])
            header["raw"] = {"api_create": "api-create"}
        for descriptor in header["records"].values():
            for path in (root / descriptor["path"]).rglob("*"):
                if path.is_file():
                    header["files"][path.relative_to(root).as_posix()] = {}
        for paths in header["input_paths"].values():
            for name in paths.values():
                header["files"][name] = {}
        header["files"] = {name: dict(bytes=len((root / name).read_bytes()), sha256=sha256((root / name).read_bytes()))
                           for name in header["files"]}
        path = root / (check_name + ".json")
        path.write_text(json.dumps(header))
        return path, header

    def test_build_profile_identity(self):
        check = self.check()
        path, header = self.build_profile_bundle()
        loaded, captures, blobs = check.load_bundle(path, "k1")
        profiles = loaded["identities"]["candidate"]["build_profiles"]
        self.assertEqual(set(profiles), {"focused-developer", "complete-suite-developer", "release-install"})
        for name, entry in profiles.items():
            post = json.loads(captures[entry["build_identity_record"]]["outputs"]["build-identity.json"])
            self.assertEqual((post["build_profile"], post["recipe_source"], post["runtime_identity"], post["binary_sha256"]),
                             (name, entry["recipe_source"], entry["runtime_identity"], entry["binary_sha256"]))
            self.assertNotIn("binary_sha256", captures[entry["build_identity_record"]]["bindings"])
            phase = loaded["identities"]["candidate"]
            expected = check._profile_expectation(phase, "candidate", name)
            setup = check._profile_expectation(phase, "candidate-build", name)
            capture = captures[entry["build_identity_record"]]
            self.assertEqual(check.identity_findings("candidate", post, expected), [])
            self.assertEqual(check.identity_findings("candidate-build", capture["bindings"], setup), [])
            self.assertIsNone(check._build_measurement(capture, "candidate", expected))
            facts = self.inert_r1("candidate")
            facts["bindings"] = post
            expected_report = dict(self.k1_expected(), roles={"candidate": phase})
            code, report = check.r1_report(facts, expected_report)
            self.assertEqual(code, 0, report)
            self.assertEqual(check.r1_stdout_problems(report, "candidate", expected_report), [])
        controls = PROFILE_FAILURE_ROWS
        needles = ("profile", "recipe", "binary_sha256", "profile", "binary_sha256", "source_sha256")
        for command in ("k1", "k2", "k3"):
            source, _ = self.build_profile_bundle(command)
            for case, needle in zip(controls, needles):
                with self.subTest(command=command, control=case):
                    self.assertIn(case, check._known_cases(command))
                    destination = self.tmpdir()
                    target = check._prepare_control_copy(command, case, source, destination)
                    output = io.StringIO()
                    with contextlib.redirect_stdout(output):
                        code = check.main([command, "--bundle", str(target)])
                    self.assertEqual(code, 2, output.getvalue())
                    self.assertIn(needle, output.getvalue())
                    self.assertNotIn("PASS", output.getvalue())
        causes = {"unknown": "unknown build profile", "empty-binary": "binary_sha256",
                  "nonhex-binary": "binary_sha256", "entry-source": "fields", "record-missing": "build_identity_record",
                  "record-duplicate": "build_identity_record", "other-profile-binary": "binary_sha256",
                  "wrong-record-hash": "build-identity.json", "future-setup-binary": "unexpected binary_sha256",
                  "wrong-row-profile": "frozen row profile", "historical-label-only": "recipe_source"}
        for state, cause in causes.items():
            path, header = self.build_profile_bundle()
            entry = header["identities"]["candidate"]["build_profiles"]["release-install"]
            directory = path.parent / entry["build_identity_record"]
            with self.subTest(state=state):
                if state == "unknown":
                    header["identities"]["candidate"]["build_profiles"]["unknown"] = entry
                elif state == "empty-binary":
                    entry["binary_sha256"] = {}
                elif state == "nonhex-binary":
                    entry["binary_sha256"]["rocqchk"] = "x" * 64
                elif state == "entry-source":
                    entry["source_sha256"] = "0" * 64
                elif state == "record-missing":
                    entry["build_identity_record"] = "absent"
                elif state == "record-duplicate":
                    entry["build_identity_record"] = "build-focused-developer"
                elif state == "other-profile-binary":
                    entry["binary_sha256"] = header["identities"]["candidate"]["build_profiles"]["complete-suite-developer"]["binary_sha256"]
                elif state == "wrong-record-hash":
                    # Deliberately do not refresh the authenticated post-build sidecar hash.
                    (directory / "build-identity.json").write_bytes(b"{}")
                elif state == "future-setup-binary":
                    binding = path.parent / header["records"][entry["build_identity_record"]]["bindings"]
                    pre = json.loads(binding.read_text())
                    pre["binary_sha256"] = entry["binary_sha256"]
                    binding.write_text(json.dumps(pre))
                elif state == "wrong-row-profile":
                    header["executions"]["candidate"]["original2469/STD-rss-p-j1"] = ["run-focused-developer"]
                else:
                    binding = path.parent / header["records"][entry["build_identity_record"]]["bindings"]
                    pre = json.loads(binding.read_text())
                    for field in ("recipe_source", "runtime_identity"):
                        del pre[field]
                    binding.write_text(json.dumps(pre))
                if state != "wrong-record-hash":
                    check._refresh_copy(path.parent, header, path)
                with self.assertRaises(check.RecordError) as error:
                    check.load_bundle(path, "k1")
                self.assertIn(cause, error.exception.reason)
                self.assertNotIn("baseline defect", error.exception.reason)
        for field, values in (("runtime_identity", (None, {}, [], dict(PRIMARY_RUNTIME, word_size=True),
                                                   dict(PRIMARY_RUNTIME, word_size=63), dict(PRIMARY_RUNTIME, word_size=65),
                                                   dict(PRIMARY_RUNTIME, last_non_constant_constructor_tag=244),
                                                   dict(PRIMARY_RUNTIME, last_non_constant_constructor_tag=246))),
                              ("recipe_source", (None, {}, [], "tb_build_release")),
                              ("build_identity_record", (None, "", [], True)),
                              ("binary_sha256", (None, "", [], {}, {"rocqchk": True}, {"rocqchk": "A" * 64},
                                                 {"rocqchk": "a" * 63}, {"rocqchk": "a" * 65}))):
            for value in values:
                with self.subTest(field=field, value=value):
                    path, header = self.build_profile_bundle()
                    header["identities"]["candidate"]["build_profiles"]["release-install"][field] = value
                    check._save_json(path, header)
                    with self.assertRaises(check.RecordError):
                        check.load_bundle(path, "k1")
        for field in ("recipe_source", "runtime_identity", "build_identity_record", "binary_sha256"):
            with self.subTest(field=field, state="absent"):
                path, header = self.build_profile_bundle()
                del header["identities"]["candidate"]["build_profiles"]["release-install"][field]
                check._save_json(path, header)
                with self.assertRaisesRegex(check.RecordError, "build profile.*fields"):
                    check.load_bundle(path, "k1")
        for state in ("empty", "unreadable", "duplicate", "native-runtime-mismatch", "native-runtime-source"):
            with self.subTest(post_build=state):
                path, header = self.build_profile_bundle()
                directory = path.parent / "build-release-install"
                if state == "native-runtime-mismatch":
                    self.rewrite_stream(directory / "runtime-run", "stdout.txt",
                                        b'{"schema_version":1,"ocaml":"4.14.2","word_size":32,'
                                        b'"last_non_constant_constructor_tag":245}')
                    cause = "native runtime probe"
                elif state == "native-runtime-source":
                    record_path = directory / "runtime-run" / "record.json"
                    native = json.loads(record_path.read_text())
                    native["inputs"]["/w/input/source.json"] = "0" * 64
                    native["inputs_after"] = dict(native["inputs"])
                    record_path.write_text(json.dumps(native))
                    cause = "runtime source.json"
                else:
                    post = directory / "build-identity.json"
                    if state == "empty":
                        post.write_bytes(b"")
                        cause = "empty"
                    elif state == "unreadable":
                        post.write_bytes(b"\xff")
                        cause = "unreadable"
                    else:
                        post.write_bytes(post.read_bytes()[:-1] + b',"build_profile":"release-install"}')
                        cause = "duplicate"
                check._refresh_copy(path.parent, header, path)
                with self.assertRaises(check.RecordError) as error:
                    check.load_bundle(path, "k1")
                self.assertIn(cause, error.exception.reason)
        path, header = self.build_profile_bundle(role="baseline")
        stage = header["stages"]["baseline"]["compile"]
        self.set_exit(path.parent / stage, 1)
        check._refresh_copy(path.parent, header, path)
        # A failed build cannot authenticate binaries or become a red-before defect.
        with self.assertRaisesRegex(check.RecordError, "setup.*build|build.*setup"):
            check.load_bundle(path, "k1")

    def test_capture_input_paths(self):
        check = self.check()
        path, header = self.build_profile_bundle()
        loaded, captures, blobs = check.load_bundle(path, "k1")
        original = "/w/out/build-input.json"
        builds = ["build-focused-developer", "build-complete-suite-developer", "build-release-install"]
        retained = [loaded["input_paths"][identifier][original] for identifier in builds]
        self.assertEqual(len(set(retained)), 3)
        raw = [captures[identifier]["inputs"][original] for identifier in builds]
        self.assertEqual(len(set(raw)), 3)
        for identifier, content in zip(builds, raw):
            self.assertEqual(json.loads(content), captures[identifier]["bindings"])
            self.assertEqual(sha256(content), captures[identifier]["record"]["inputs"][original])
        for state in ("missing-capture-entry", "foreign-input", "hash-mismatch", "unknown-capture", "flat-v1",
                      "missing-input", "extra-input"):
            with self.subTest(input_paths=state):
                path, header = self.build_profile_bundle()
                identifier = builds[-1]
                paths = header["input_paths"][identifier]
                if state == "missing-capture-entry":
                    del header["input_paths"][identifier]
                elif state == "foreign-input":
                    paths[original] = header["input_paths"][builds[0]][original]
                elif state == "hash-mismatch":
                    (path.parent / paths[original]).write_bytes(b"INERT changed bytes")
                elif state == "unknown-capture":
                    header["input_paths"]["absent"] = dict(paths)
                elif state == "flat-v1":
                    header["input_paths"] = {source: target for entry in header["input_paths"].values()
                                             for source, target in entry.items()}
                elif state == "missing-input":
                    del paths[original]
                else:
                    paths["/w/out/not-captured.json"] = paths[original]
                check._save_json(path, header)
                with self.assertRaises(check.RecordError) as error:
                    check.load_bundle(path, "k1")
                self.assertIn("file identity" if state == "hash-mismatch" else "input", error.exception.reason)
        path, header = self.build_profile_bundle()
        original = "build-release-install"
        saved = (path.parent / original / "record.json").read_bytes()
        clone = check._clone_recipe(path.parent, header, {"capture": original, "parser": "bindings", "pointer": ""})
        identifier = clone["capture"]
        cloned = json.loads((path.parent / header["records"][identifier]["path"] / "record.json").read_text())
        source = json.loads(saved)
        self.assertEqual(cloned["inputs"], source["inputs"])
        self.assertEqual(set(header["input_paths"][identifier]), set(source["inputs"]))
        self.assertNotEqual(header["input_paths"][identifier]["/w/out/build-input.json"],
                            header["input_paths"][original]["/w/out/build-input.json"])
        self.assertIn(header["records"][identifier]["path"] + "/runtime-run/record.json", header["files"])
        self.assertEqual((path.parent / original / "record.json").read_bytes(), saved)

    def test_collection_contract(self):
        check = self.check()
        controls = COLLECTION_FAILURE_ROWS
        for command in ("k1", "k2", "k3"):
            source, _ = self.build_profile_bundle(command)
            check.load_bundle(source, command)  # Positive grammar control, not a complete release validation.
            for case in controls:
                with self.subTest(command=command, control=case):
                    self.assertIn(case, check._known_cases(command))
                    target = check._prepare_control_copy(command, case, source, self.tmpdir())
                    output = io.StringIO()
                    with contextlib.redirect_stdout(output):
                        code = check.main([command, "--bundle", str(target)])
                    self.assertEqual(code, 2, output.getvalue())
                    self.assertIn("collection_contract", output.getvalue())
                    self.assertNotIn("PASS", output.getvalue())
                    with self.assertRaises(check.RecordError):
                        check.load_bundle(target, command)
                    altered = json.loads(target.read_text())
                    with self.assertRaisesRegex(check.RecordError, "collection_contract"):
                        check.collect_bundle(altered, {}, {})
            for value in (None, "", True, 1, [], {}, "bet2522-release-v1"):
                with self.subTest(command=command, contract=value):
                    path, header = self.build_profile_bundle(command)
                    header["collection_contract"] = value
                    check._save_json(path, header)
                    with self.assertRaisesRegex(check.RecordError, "collection_contract"):
                        check.load_bundle(path, command)
            path, header = self.build_profile_bundle(command)
            header["input_paths"] = {source: target for entry in header["input_paths"].values()
                                     for source, target in entry.items()}
            check._save_json(path, header)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                status = check.main([command, "--bundle", str(path)])
            self.assertEqual(status, 2, output.getvalue())
            self.assertIn("collection_contract", output.getvalue())
        for value in (None, [], "", True, {}):
            with self.subTest(full_suite_run=value):
                path, header = self.build_profile_bundle()
                header["full_suite_run"] = value
                check._save_json(path, header)
                with self.assertRaisesRegex(check.RecordError, "full_suite_run"):
                    check.load_bundle(path, "k1")
        for state in ("unknown-field", "extra-suite-key", "missing-receipt", "missing-inventory", "wrong-record",
                      "wrong-descriptor-type", "descriptor-extra", "descriptor-no-hash", "descriptor-floating",
                      "descriptor-empty", "descriptor-nonhex", "baseline-only", "missing-suite-metadata"):
            with self.subTest(state=state):
                path, header = self.build_profile_bundle(role="baseline" if state == "baseline-only" else "candidate")
                if state == "unknown-field":
                    header["placement_emissions"] = {}
                elif state == "baseline-only":
                    header["full_suite_run"] = {"record": "build-focused-developer", "receipt": {}, "inventory": {}}
                elif state == "missing-suite-metadata":
                    del header["full_suite_run"]
                else:
                    suite = header["full_suite_run"]
                    if state == "extra-suite-key":
                        suite["tester_result_id"] = "future"
                    elif state.startswith("missing-"):
                        del suite[state.removeprefix("missing-")]
                    elif state == "wrong-record":
                        suite["record"] = []
                    elif state == "wrong-descriptor-type":
                        suite["receipt"] = []
                    elif state == "descriptor-extra":
                        suite["receipt"]["authenticated"] = True
                    elif state == "descriptor-no-hash":
                        del suite["inventory"]["sha256"]
                    elif state == "descriptor-floating":
                        suite["receipt"]["ref"] = "dispatch://BET-2522/artifact/inert-suite-receipt"
                    elif state == "descriptor-empty":
                        suite["receipt"] = {}
                    elif state == "descriptor-nonhex":
                        suite["receipt"]["sha256"] = "g" * 64
                check._save_json(path, header)
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    status = check.main(["k1", "--bundle", str(path)])
                self.assertEqual(status, 2, output.getvalue())
                self.assertIn("collection" if state == "unknown-field" else "full_suite_run", output.getvalue())
        path, header = self.build_profile_bundle()
        raw = path.read_text()
        path.write_text(raw.rstrip()[:-1] + ',"collection_contract":"bet2522-release-v2"}')
        with self.assertRaisesRegex(check.RecordError, "duplicate.*collection_contract"):
            check.load_bundle(path, "k1")

    def test_runtime_profile_binding(self):
        """A native run binds to the independently frozen image and compiler, not to a copied string, a correct
        profile label or the baseline and candidate agreeing with each other."""
        check = self.check()
        common = self.k1_bindings()
        baseline = {k: copy.deepcopy(common[k]) for k in check.CAPTURE_FIELDS["baseline"]}
        candidate = {k: copy.deepcopy(common[k]) for k in check.CAPTURE_FIELDS["candidate"]}
        frozen = PRIMARY_RUNTIME["image"]
        self.assertEqual((baseline["image"], baseline["ocaml"]), (frozen, PRIMARY_RUNTIME["ocaml"]))
        wrong_images = {"unrelated": "sha256:" + "0" * 64,
                        "near-miss": frozen[:-1] + ("0" if frozen[-1] != "0" else "1")}

        def header(scope, **identities):
            return {"B": B, "B_tree": BT, "scope": scope, "identities": identities}

        self.assertEqual(check.bundle_identities(header("baseline", baseline=baseline)), {"baseline": baseline})
        self.assertEqual(check.bundle_identities(header("candidate", candidate=candidate)), {"candidate": candidate})
        for label, image in wrong_images.items():
            for role, identity in (("baseline", baseline), ("candidate", candidate)):
                with self.subTest(row="wrong-image", role=role, image=label):
                    altered = dict(copy.deepcopy(identity), image=image)
                    with self.assertRaisesRegex(check.RecordError, "^binding %s image$" % role):
                        check.bundle_identities(header(role, **{role: altered}))
            with self.subTest(row="shared-wrong-image", image=label):
                # Equal images satisfy the baseline/candidate commonality rule; only the frozen digest refuses.
                shared = {"baseline": dict(copy.deepcopy(baseline), image=image),
                          "candidate": dict(copy.deepcopy(candidate), image=image), "mutants": {}}
                with self.assertRaisesRegex(check.RecordError, "^binding baseline image$"):
                    check.bundle_identities(header("pair", **shared))
            with self.subTest(row="candidate-only-wrong-image", image=label):
                split = {"baseline": copy.deepcopy(baseline), "mutants": {},
                         "candidate": dict(copy.deepcopy(candidate), image=image)}
                with self.assertRaisesRegex(check.RecordError, "^binding candidate image$"):
                    check.bundle_identities(header("pair", **split))
        for role, identity in (("baseline", baseline), ("candidate", candidate)):
            with self.subTest(row="wrong-compiler", role=role):
                altered = dict(copy.deepcopy(identity), ocaml="5.3.0")
                with self.assertRaisesRegex(check.RecordError, "^no reviewed inventory for ocaml 5.3.0$"):
                    check.bundle_identities(header(role, **{role: altered}))
            for field, value in (("word_size", 32), ("last_non_constant_constructor_tag", 243)):
                with self.subTest(row="unadmitted-profile-claim", role=role, field=field):
                    altered = dict(copy.deepcopy(identity), **{field: value})
                    with self.assertRaisesRegex(check.RecordError, "^malformed %s identity unexpected %s$" % (role, field)):
                        check.bundle_identities(header(role, **{role: altered}))

        for label, image in (("wrong-image", wrong_images["near-miss"]), ("frozen-image", frozen)):
            with self.subTest(row="real-cli", image=label):
                path = self.minimal_baseline_bundle() / "k1.json"
                document = json.loads(path.read_text())
                document["identities"]["baseline"]["image"] = image
                path.write_text(json.dumps(document))
                proc = self.run_check("k1", "--bundle", path)
                self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
                self.assertNotIn("PASS", proc.stdout)
                if label == "wrong-image":
                    self.assertEqual(proc.stdout.splitlines()[-1], "READ ERROR binding baseline image")
                else:
                    # The same bundle with the frozen image gets past the image rule: the image was the cause.
                    self.assertNotIn("binding baseline image", proc.stdout)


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
        with self.subTest(capture="historical typed Type error diagnostic, not a raw checker stream"):
            rows = check.parse_forge_rows(self.fixture_text("representative/C/C1-forge-rows.txt"))
            code, diagnostic = rows["rocq-22760"]["base-chk"]
            self.assertEqual((code, diagnostic), (129, "Type error: ActualType"))
            outcome = {"exit": code, "signal": None, "timed_out": False, "output": None,
                       "diagnostic": diagnostic, "compare_out": None}
            self.assert_verdict(check, "o-schema", outcome, "pass", "type error")
            self.assert_verdict(check, "o-object", outcome, "fail", "type error")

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

    def test_unsupported_crafted_behavior_is_read_error(self):
        check = self.check()
        required = next(row for row in check.r1_required("baseline")
                        if row["kind"] == "behavior" and row["key"].startswith("crafted/"))
        key = required["key"]
        header = {"scope": "baseline", "executions": {"baseline": {key: ["crafted"]}},
                  "stages": {"baseline": {}}}
        records = self.tmpdir()
        (records / "k1.json").write_text("{}")
        # Crafted rows now have a native reader; a printed ok line is not its execution evidence.
        for argv, reason in ((["inert-checker"], "unsupported crafted native producer"),
                             (["bash", "misc/rocqchk_crafted.sh"], "missing/duplicate crafted native summary.json")):
            capture = self.inert_capture(check, "crafted", ("ok " + key + "\n").encode(), argv)
            capture.update(purpose="baseline",
                           bindings={field: value for field, value in self.k1_bindings().items()
                                     if field in check.CAPTURE_FIELDS["baseline"]})
            captures = {"crafted": capture}
            with self.subTest(producer=argv), mock.patch.object(check, "r1_required", return_value=[required]):
                profile = check.collect_execution_profile(header, captures, "baseline")
                self.assertEqual(profile["rows"][0]["status"], "fail")
                self.assertEqual(profile["rows"][0]["reason"], reason)
                self.assertEqual(profile["stages"], [{"name": "execution " + key, "status": "setup", "reason": reason}])
                verdict = check.profile_verdict(profile)
                self.assertEqual((verdict["status"], verdict["rows"], verdict["defect_rows"]),
                                 ("setup", {key: "not run"}, []))
                expected = "READ ERROR setup execution " + key + ": " + reason + "\n"
                self.assertEqual(check.r1_report(profile, {}), (2, expected))
                output = io.StringIO()
                with mock.patch.object(check, "load_bundle", return_value=(header, captures, {})), \
                        mock.patch.object(check, "_bundle_expected", return_value={}), \
                        mock.patch.object(check, "collect_bundle", side_effect=lambda h, c, b:
                                          {"profiles": {"baseline": check.collect_execution_profile(h, c, "baseline")}}), \
                        contextlib.redirect_stdout(output):
                    self.assertEqual(check.main(["r1", "--records", str(records), "--role", "baseline", "--head", B]), 2)
                self.assertEqual(output.getvalue(), expected)
                for missing in (("output",), ("bindings",), ("stdout",), ("stderr",), ("record",),
                                ("record", "argv"), ("record", "exit"), ("record", "files"),
                                ("record", "files", "stdout.txt"), ("record", "files", "stdout.txt", "sha256")):
                    altered = copy.deepcopy(capture)
                    parent = altered
                    for field in missing[:-1]:
                        parent = parent[field]
                    parent.pop(missing[-1])
                    with self.subTest(missing=missing):
                        with self.assertRaises(check.RecordError) as error:
                            check.collect_execution_profile(header, {"crafted": altered}, "baseline")
                        self.assertEqual(error.exception.reason, "missing capture crafted field " + missing[-1])

    def test_unsupported_behavior_key_is_read_error(self):
        check, root = self.check(), self.tmpdir()
        key = "BEHAVIOR/neutral-unsupported"
        case = root / "release-case.json"
        raw = json.dumps({"key": key}).encode()
        case.write_bytes(raw)
        directory = self.transport(root / "behavior", b"ok neutral-unsupported\n", argv=["inert-checker"],
                                   inputs={str(case): sha256(raw)})
        capture = check.capture_from_record(directory, input_paths={str(case): case})
        with self.assertRaises(check.RecordError) as error:
            check.behavior_execution(key, capture)
        self.assertEqual(error.exception.reason, "unsupported behavior key " + key)

    def test_cli_read_error_exceptions(self):
        check, records = self.check(), self.tmpdir()
        for exception in (RuntimeError, RecursionError, zlib.error, AssertionError, StopIteration):
            output = io.StringIO()
            with self.subTest(exception=exception.__name__), \
                    mock.patch.object(check, "collect_profile", side_effect=exception("inert read failure")), \
                    contextlib.redirect_stdout(output):
                self.assertEqual(check.main(["r1", "--records", str(records), "--role", "baseline", "--head", B]), 2)
            self.assertEqual(output.getvalue(), "READ ERROR inert read failure\n")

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
        # Stage results below are INERT typed inputs, never invented forge/reference transcripts.
        for stage in ("compile", "forge", "readback", "reference"):
            with self.subTest(row="failed-" + stage):
                facts = self.inert_r1("baseline")
                facts["rows"][0].update(status="fail", reason="behavior assertion")
                next(s for s in facts["stages"] if s["name"] == stage).update(status="setup", reason=stage + " failed")
                profile = check.profile_verdict(facts)
                self.assertEqual(profile["status"], "setup")
                self.assertIn(stage, profile["reason"])
                self.assertEqual(profile["defect_rows"], [])
                self.assertNotIn("fail", set(profile["rows"].values()))
                code, stdout = check.r1_report(facts, self.k1_expected())
                self.assertEqual(code, 2, stdout)
                self.assertIn(stage, stdout)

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
        unit_roster = self.fixture_json("derived/b-consumer-unit-names.json")
        for unit, count in CONSUMER_UNITS.items():
            with self.subTest(manifest="consumer:" + unit):
                names = unit_roster[unit]["names"]
                self.assertEqual(len(names), count)
                self.assertEqual(len(set(names)), count)
                self.assertEqual(list(check.manifest("consumer:" + unit)), names)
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
        root, check = self.tmpdir(), self.check()
        facts, expected = self.inert_k1(), self.k1_expected()
        for unit, count in CONSUMER_UNITS.items():
            native = self.fixture_text("native-support/units/" + unit + ".ml.log.txt")
            names = self.k1_rosters()["consumer:" + unit]
            with self.subTest(native_unit=unit, row="complete-authentic-B-log"):
                self.assertEqual(check.parse_native_unit_log(native), [(name, "succeeded") for name in names])
                self.assertEqual(check.unit_suite_records(unit, native), [(name, "succeeded") for name in names])
                self.assertEqual(check.consumer_log_findings(unit, native), [])
                cap = self.transport(self.tmpdir() / "native", native.encode())
                observed = check.capture_from_record(cap)
                self.assertEqual(check.capture_leaf(observed, "unit:" + unit),
                                 [{"id": name, "status": "succeeded"} for name in names])
                accepted, reason = check._raw_row("UNIT/" + unit + "/" + names[0], [observed])
                self.assertEqual((accepted, reason), (True, "unit assertion " + unit + "/" + names[0]))
            first = "TEST SUCCEEDED: " + names[0] + "\n"
            summary = "*** Ran %d tests, with %d successes and 0 failures ***" % (count, count)
            variants = {
                "missing": native.replace(first, "", 1),
                "duplicate": native.replace(first, first + first, 1),
                "substituted": native.replace(first, "TEST SUCCEEDED: INERT unexpected native label\n", 1),
                "failure-under-zero": native.replace(first, "TEST FAILED: " + names[0] + " (INERT failure)\n", 1),
                "did-not-succeed": native.replace(first, "TEST DID NOT SUCCEED: " + names[0] + " (INERT skip)\n", 1),
                "missing-summary": native.replace(summary + "\n", "", 1),
                "duplicate-summary": native.replace(summary, summary + "\n" + summary, 1),
                "contradictory-summary": native.replace(summary, "*** Ran %d tests, with %d successes and 1 failures ***" % (count, max(0, count-1)), 1),
                "wrong-total": native.replace(summary, "*** Ran %d tests, with %d successes and 0 failures ***" % (count+1, count+1), 1),
            }
            for state, changed in variants.items():
                with self.subTest(native_unit=unit, row=state):
                    self.assertNotEqual(changed, native)
                    findings = check.consumer_log_findings(unit, changed)
                    self.named_findings(findings, unit)
                    if state in ("missing", "duplicate", "substituted", "failure-under-zero", "did-not-succeed"):
                        self.named_findings(findings, names[0])
                    if state == "substituted":
                        self.named_findings(findings, "INERT unexpected native label")

        # Native SUPPORT raw rules. The rocqchk_name_library probe blocks are an authentic B excerpt, and each fault
        # below is an INERT one-fault plant of it. The private-include honest rows have no retained per-row records
        # until P1-F's retention runs: their inputs are INERT typed process records (argv/exit), never evidence.
        support_roster = {r["script"] + "/" + r["id"]: r["expected"]
                          for r in self.fixture_json("audited-reaching-map/misc-support-roster.json")["rows"]}
        probes = self.fixture_text("native-support/rocqchk_name_library-probes.log.txt")
        probe_argv = ["bash", "misc/rocqchk_name_library.sh"]
        for probe in ("c-admit-vmoff", "c-admit-vmon"):
            key = "SUPPORT/rocqchk_name_library/" + probe
            lines = probes.splitlines(keepends=True)
            header = next(i for i, l in enumerate(lines) if l.startswith("--- %s: " % probe))
            end = lines.index("--- end %s ---\n" % probe)
            at = next(i for i, l in enumerate(lines) if l.startswith("RESULT %s:" % probe))
            fatal = next(i for i in range(header, end) if lines[i].startswith("Fatal Error: "))

            def plant(*edits):
                changed = list(lines)
                for index, old, new in edits:
                    self.assertIn(old, changed[index])
                    changed[index] = changed[index].replace(old, new)
                return "".join(changed)
            with self.subTest(native_support=key, row="authentic-probe-block"):
                self.assertEqual(check._raw_row(key, [self.inert_capture(check, "probe", probes.encode(), probe_argv)]),
                                 (True, "name library probe rocqchk_name_library/" + probe))
                refused = self.inert_capture(check, "probe-rocqchk", b"", ["rocqchk", "-o", "BadNames.zqxlib"], 1)
                self.assertEqual(check._raw_row(key, [self.inert_capture(check, "probe", probes.encode(), probe_argv),
                                                      refused]),
                                 (True, "name library probe rocqchk_name_library/" + probe))
            vm = ((header, " -bytecode-compiler yes", "") if probe.endswith("-vmon") else
                  (header, ": rocqchk -o ", ": rocqchk -bytecode-compiler yes -o "))
            for row, text, needle in (
                    ("wrong-verdict", plant((at, "PASS-REFUSED", "FAIL-OTHER-ERROR")), "RESULT FAIL-OTHER-ERROR"),
                    ("raw-line-yes", plant((at, "raw line: no", "raw line: yes")), "raw line yes"),
                    ("exit-0", plant((header, "; exit 1 ---", "; exit 0 ---"), (at, "(exit 1,", "(exit 0,")),
                     "probe exit 0 is not a refusal"),
                    ("message-missing", "".join(lines[:fatal] + lines[fatal + 1:]), "expected message missing"),
                    ("duplicate-result", probes + lines[at], "probe RESULT count/form"),
                    ("vm-compute-arguments", plant(vm), "probe vm_compute arguments")):
                with self.subTest(native_support=key, row=row):
                    self.assertNotEqual(text, probes)
                    passed, reason = check._raw_row(key, [self.inert_capture(check, "probe-" + row, text.encode(),
                                                                             probe_argv)])
                    self.assertFalse(passed, reason)
                    self.assertIn(needle, reason)
            with self.subTest(native_support=key, row="rocqchk-record-exit-differs"):
                accepted = self.inert_capture(check, "probe-accepted", b"", ["rocqchk", "-o", "BadNames.zqxlib"], 0)
                passed, reason = check._raw_row(key, [self.inert_capture(check, "probe", probes.encode(), probe_argv),
                                                      accepted])
                self.assertFalse(passed, reason)
                self.assertIn("rocqchk record exit 0 differs from probe exit 1", reason)
            with self.subTest(native_support=key, row="unknown-expectation-refused"):
                known = support_roster["rocqchk_name_library/" + probe]
                self.assertEqual(set(known), {"result", "exit", "forged_raw_ib_line", "message", "occurrences"})
                for number, altered in enumerate((dict(known, extra=True), dict(known, result="PASS-STOPPED"),
                                                  dict(known, exit=1), dict(known, forged_raw_ib_line=0),
                                                  dict(known, occurrences=True),
                                                  {k: v for k, v in known.items() if k != "message"})):
                    with self.subTest(expectation=number):
                        with self.assertRaisesRegex(check.RecordError, "^unknown native support expectation " + key + "$"):
                            check.name_library_probe_findings(key, probe, [], probes, altered)
        inert_dir = "/inert/private-include"
        compile_argv = lambda m: ["rocq", "c", "-R", inert_dir, "PI", inert_dir + "/" + m + ".v"]
        check_argv = lambda m: ["rocqchk", "-o", "-bytecode-compiler", "yes", "-R", inert_dir, "PI", "-norec", "PI." + m]
        key = "SUPPORT/rocqchk_private_include/honest/Ctl"
        compiled = self.inert_capture(check, "honest-compile", b"", compile_argv("Ctl"))
        checked = self.inert_capture(check, "honest-check", b"", check_argv("Ctl"))
        with self.subTest(native_support=key, row="inert-typed-record-shape"):
            self.assertEqual(check._raw_row(key, [compiled, checked]),
                             (True, "honest control rocqchk_private_include/honest/Ctl"))

        def honest_binding_records(source="/new/Ctl.v", compile_mapping=("-R", "/new", "PI"),
                                   checker_mapping=("-R", "/new", "PI"),
                                   compile_cwd="/recorded/compile", checker_cwd="/recorded/check"):
            """INERT typed argv/cwd/exit inputs; not modified captures or observed honest-control runs."""
            records = copy.deepcopy([compiled, checked])
            records[0]["record"].update(argv=["rocq", "c", source] + list(compile_mapping), cwd=compile_cwd)
            records[1]["record"].update(argv=["rocqchk", "-o", "-bytecode-compiler", "yes", "-norec", "PI.Ctl"]
                                        + list(checker_mapping), cwd=checker_cwd)
            return records

        for row, records in (
                ("same-source-pi-and-check-directory", honest_binding_records()),
                ("relative-bindings-under-recorded-cwd",
                 honest_binding_records(source="./controls/Ctl.v", compile_mapping=("-R", "controls", "PI"),
                                        checker_mapping=("-R", "./build/controls", "PI"),
                                        compile_cwd="/remote/build", checker_cwd="/remote")),
                ("lexical-dot-dot-bindings",
                 honest_binding_records(source="../controls/./Ctl.v", compile_mapping=("-R", "../controls", "PI"),
                                        checker_mapping=("-R", "controls/unused/..", "PI"),
                                        compile_cwd="/remote/build", checker_cwd="/remote")),
                ("source-in-recorded-cwd",
                 honest_binding_records(source="Ctl.v", compile_mapping=("-R", ".", "PI"),
                                        checker_mapping=("-R", "controls", "PI"),
                                        compile_cwd="/remote/controls", checker_cwd="/remote")),
                ("unrelated-logical-mapping",
                 honest_binding_records(compile_mapping=("-R", "/unrelated", "Other", "-R", "/new", "PI")))):
            with self.subTest(native_support=key, binding=row):
                # These argv paths belong to the recorded machine, not this test's filesystem.
                with mock.patch.object(check.Path, "resolve", side_effect=AssertionError("recorded path resolved here")):
                    self.assertEqual(check._raw_row(key, records),
                                     (True, "honest control rocqchk_private_include/honest/Ctl"))
        for row, records, needle in (
                ("compile-check-directory-mismatch",
                 honest_binding_records(checker_mapping=("-R", "/old", "PI")),
                 "compile/check directory mismatch"),
                ("source-pi-mapping-mismatch",
                 honest_binding_records(compile_mapping=("-R", "/old", "PI"),
                                        checker_mapping=("-R", "/old", "PI")),
                 "source/PI mapping mismatch"),
                ("same-relative-spelling-different-recorded-cwd",
                 honest_binding_records(source="controls/Ctl.v", compile_mapping=("-R", "controls", "PI"),
                                        checker_mapping=("-R", "controls", "PI"),
                                        compile_cwd="/remote/new", checker_cwd="/remote/old"),
                 "compile/check directory mismatch")):
            with self.subTest(native_support=key, binding=row):
                passed, reason = check._raw_row(key, records)
                self.assertFalse(passed, reason)
                self.assertIn(key + " " + needle, reason)
        for role in ("compile", "check"):
            for row, mapping, finding in (
                    ("missing-pi-mapping", (), "missing honest %s PI mapping"),
                    ("other-logical-mapping-only", ("-R", "/new", "Other"), "missing honest %s PI mapping"),
                    ("duplicate-identical-pi-mapping", ("-R", "/new", "PI", "-R", "/new", "PI"),
                     "ambiguous honest %s PI mapping"),
                    ("duplicate-different-pi-mapping", ("-R", "/old", "PI", "-R", "/new", "PI"),
                     "ambiguous honest %s PI mapping"),
                    ("empty-pi-directory", ("-R", "", "PI"), "malformed honest %s PI mapping"),
                    ("truncated-r-flag", ("-R",), "malformed honest %s PI mapping"),
                    ("truncated-r-directory", ("-R", "/new"), "malformed honest %s PI mapping"),
                    ("empty-logical-name", ("-R", "/new", ""), "malformed honest %s PI mapping"),
                    ("conflicting-q-same-directory", ("-R", "/new", "PI", "-Q", "/new", "PI"),
                     "ambiguous honest %s PI mapping"),
                    ("conflicting-q-different-directory", ("-R", "/new", "PI", "-Q", "/old", "PI"),
                     "ambiguous honest %s PI mapping"),
                    ("q-instead-of-r", ("-Q", "/new", "PI"), "honest %s PI mapping uses -Q, not -R")):
                with self.subTest(native_support=key, binding=row, invocation=role):
                    records = honest_binding_records(**{("compile_mapping" if role == "compile" else "checker_mapping"): mapping})
                    passed, reason = check._raw_row(key, records)
                    self.assertFalse(passed, reason)
                    self.assertIn(key + " " + finding % role, reason)
            for cwd in (None, "", "relative/cwd"):
                with self.subTest(native_support=key, binding="malformed-recorded-cwd", invocation=role, cwd=cwd):
                    records = honest_binding_records(**{("compile_cwd" if role == "compile" else "checker_cwd"): cwd})
                    passed, reason = check._raw_row(key, records)
                    self.assertFalse(passed, reason)
                    self.assertIn("%s malformed honest %s recorded cwd" % (key, role), reason)
        for row, records, needle in (
                ("missing-compile", [checked], "honest compile count 0"),
                ("compile-exit-1", [self.inert_capture(check, "honest-compile-1", b"", compile_argv("Ctl"), 1), checked],
                 "honest compile target/exit mismatch"),
                ("missing-checker", [compiled], "honest check count 0"),
                ("checker-exit-1", [compiled, self.inert_capture(check, "honest-check-1", b"", check_argv("Ctl"), 1)],
                 "honest check target/exit mismatch"),
                ("wrong-library", [self.inert_capture(check, "honest-compile-lib", b"", compile_argv("Lib")),
                                   self.inert_capture(check, "honest-check-lib", b"", check_argv("Lib"))],
                 "honest compile target/exit mismatch"),
                ("duplicate-record", [compiled, checked, checked], "honest check count 2"),
                ("extra-record", [compiled, checked,
                                  self.inert_capture(check, "honest-forge", b"",
                                                     ["ocaml", "misc/rocqchk-private-include/forge.ml"])],
                 "unexpected honest-control record ocaml"),
                ("refusal-sentence", [compiled, self.inert_capture(check, "honest-check-said",
                                                                   b"rocqchk refused the honest Ctl.vo\n",
                                                                   check_argv("Ctl"))],
                 "rocqchk refused the honest Ctl.vo")):
            with self.subTest(native_support=key, row=row):
                passed, reason = check._raw_row(key, records)
                self.assertFalse(passed, reason)
                self.assertIn(needle, reason)
        with self.subTest(native_support=key, row="unknown-expectation-refused"):
            known = support_roster["rocqchk_private_include/honest/Ctl"]
            self.assertEqual(known, {"exit": 0, "fixture_compiles": True, "occurrences": 1})
            for number, (module, altered) in enumerate((("Ctl", dict(known, extra=True)),
                                                        ("Ctl", dict(known, exit=True)),
                                                        ("Ctl", dict(known, fixture_compiles=1)), ("Other", known))):
                with self.subTest(expectation=number):
                    with self.assertRaisesRegex(check.RecordError, "^unknown native support expectation " + key + "$"):
                        check.honest_include_findings(key, module, [compiled, checked], "", altered)
        key = "SUPPORT/rocqchk_alias_label/honest/grader"
        with self.subTest(native_support=key, row="checker-record-not-first-record"):
            self.assertEqual(support_roster["rocqchk_alias_label/honest/grader"],
                             {"outcome": "accept", "diagnostic_regex": None, "occurrences": 1})
            grader = ["rocqchk", "-o", "-bytecode-compiler", "yes", "-R", "/inert/alias-label/honest", "LabelAlias",
                      "-norec", "LabelAlias.Lib", "-norec", "LabelAlias.Client"]
            forge = self.inert_capture(check, "alias-forge", b"", ["ocaml", "misc/rocqchk-alias-label/forge.ml"])
            refused = self.inert_capture(check, "alias-refused", b"", grader, 1)
            accepted = self.inert_capture(check, "alias-accepted", b"", grader, 0)
            self.assertEqual(check._raw_row(key, [forge, refused]),
                             (False, "checker support rocqchk_alias_label/honest/grader"))
            self.assertEqual(check._raw_row(key, [forge, accepted]),
                             (True, "checker support rocqchk_alias_label/honest/grader"))
        with self.subTest(native_support=key, row="ambiguous-checker-invocation"):
            with self.assertRaisesRegex(check.RecordError,
                                        "^ambiguous checker invocation " + re.escape(key) + ": 2 of 2 captures$"):
                check._raw_row(key, [accepted, refused])

        with self.subTest(row="pass"):
            self.assertEqual(check.validate_support_runs(facts, expected), [])
            for role in ("baseline", "candidate"):
                support = facts["support"][role]
                self.assertEqual(len(support["assertions"]), 268)
                self.assertEqual(sum(r["checker_runs"] for r in support["assertions"]), 241)
            self.assertEqual(check.vo_relevance_verdict(self.x1_dir(root / "pass")), ("pass", []))
        # INERT local record envelope around authentic bound-target log excerpts,
        # not a fabricated complete baseline/candidate execution bundle.
        compile_log = self.fixture_bytes("native-support/bugs/bug_22383.v.log.txt")
        checker_log = self.fixture_bytes("native-support/bugs/bug_22383.chk.log.txt")
        proof = self.native_proof_root("bug-log-failure-under-zero")
        original = self.transport(proof / "original", compile_log, argv=["make", "-j1", "bugs/bug_22383.v.log"])
        metadata = json.loads((original / "record.json").read_text())
        for name, data in (("bug_22383.v.log", compile_log), ("bug_22383.chk.log", checker_log)):
            (original / name).write_bytes(data)
            metadata["files"][name] = {"path":str(original / name), "bytes":len(data), "sha256":sha256(data)}
        (original / "record.json").write_text(json.dumps(metadata))
        native = check.capture_from_record(original)
        self.assertEqual(check.target_run_findings("BUG/bug_22383", [native]), [])
        for state in ("compiler-failure", "checker-missing", "compiler-target", "checker-target", "checker-incomplete"):
            with self.subTest(native_bug=state):
                altered = copy.deepcopy(native)
                if state == "compiler-failure":
                    altered["outputs"]["bug_22383.v.log"] = compile_log.replace(b"SUCCESS", b"FAILURE")
                elif state == "checker-missing":
                    del altered["outputs"]["bug_22383.chk.log"]
                elif state == "compiler-target":
                    altered["outputs"]["bug_22383.v.log"] = compile_log.replace(b"bug_22383", b"wrong_target")
                elif state == "checker-target":
                    altered["outputs"]["bug_22383.chk.log"] = checker_log.replace(b"bug_22383", b"wrong_target")
                else:
                    altered["outputs"]["bug_22383.chk.log"] = checker_log.replace(b"Modules were successfully checked\n", b"")
                self.named_findings(check.target_run_findings("BUG/bug_22383", [altered]), "BUG/bug_22383")
        with self.subTest(native_bug="duplicate-compiler-and-checker-member"):
            self.named_findings(check.target_run_findings("BUG/bug_22383", [native, native]),
                                "compiler member count 2", "checker member count 2")
        before = {p.name:p.read_bytes() for p in original.iterdir()}
        shutil.copytree(original, proof / "mutated")
        capture = check.capture_from_record(proof / "mutated", output="bug_22383.v.log")
        check.plant_capture_leaf(capture, "text", "", compile_log.decode().replace("SUCCESS", "FAILURE"))
        self.assertEqual(check.read_record(proof / "mutated", "execution")["exit"], 0)
        status, output = self.invoke_native_validator(check, proof, "bug")
        self.assertEqual(status, 1, output)
        self.assertIn("BUG/bug_22383", output)
        self.assertIn("SUCCESS", output)
        self.assertEqual({p.name:p.read_bytes() for p in original.iterdir()}, before)

        for row in SUPPORT_CONTROLS:
            with self.subTest(row=row):
                altered = self.k1_control(check, row, facts, expected, owner="validate_support_runs")
                self.assertEqual(altered["profiles"], facts["profiles"], "support plant changed an unrelated profile")
        # Native summaries are parser inputs only, not retained per-checker invocation claims.
        for script in SUPPORT_SCRIPTS:
            with self.subTest(native=script):
                text = self.fixture_text("native-support/" + script + ".log.txt")
                self.assertEqual(check.support_script_findings(script, text), [])
                cut = "".join(l for l in text.splitlines(keepends=True) if "SUCCESS" not in l)
                self.named_findings(check.support_script_findings(script, cut), script)
                self.named_findings(check.support_script_findings(script, text.replace("SUCCESS", "FAILURE")), script)
        for unit in CONSUMER_UNITS:
            with self.subTest(consumer=unit):
                text = self.fixture_text("representative/C/C2-named-suite-lines.txt")
                self.named_findings(check.consumer_log_findings(unit, text), unit)
                for role in ("baseline", "candidate"):
                    for state in ("short", "extra", "duplicate", "substituted", "summary-missing", "missing", "empty"):
                        altered = copy.deepcopy(facts)
                        rows = next(r for r in altered["support"][role]["units"] if r["id"] == unit)
                        old = rows["cases"][-1]["id"]
                        if state == "short":
                            rows["cases"].pop()
                        elif state == "extra":
                            rows["cases"].append({"id": "unexpected-case", "status": "succeeded"})
                        elif state == "duplicate":
                            rows["cases"].append(copy.deepcopy(rows["cases"][0]))
                        elif state == "substituted":
                            rows["cases"][-1]["id"] = "unexpected-case"
                        elif state == "summary-missing":
                            rows["summary"] = False
                        else:
                            rows["log_state"] = state
                        findings = check.validate_support_runs(altered, expected)
                        self.named_findings(findings, unit)
                        if state == "substituted":
                            self.named_findings(findings, old, "unexpected-case")
        for role in ("baseline", "candidate"):
            for bug in KERNEL_BUGS:
                for member in ("compile", "checker"):
                    for state in ("missing", "empty", "failed"):
                        with self.subTest(bug=bug, member=member, state=state, role=role):
                            altered = copy.deepcopy(facts)
                            next(r for r in altered["support"][role]["bugs"] if r["id"] == bug)[member] = state
                            self.named_findings(check.validate_support_runs(altered, expected), bug)
            for log in CONSUMER_MISC_LOGS:
                for state in ("missing", "empty", "failed"):
                    with self.subTest(log=log, state=state, role=role):
                        altered = copy.deepcopy(facts)
                        row = next(r for r in altered["support"][role]["misc"] if r["id"] == log)
                        if state == "failed":
                            row["success"] = False
                        else:
                            row["log_state"] = state
                        self.named_findings(check.validate_support_runs(altered, expected), log)
            with self.subTest(row="cached-twin-is-not-checker-invocation", role=role):
                altered = copy.deepcopy(facts)
                altered["support"][role]["cached_twins"][0]["checker_runs"] = 1
                self.named_findings(check.validate_support_runs(altered, expected), "cached")
        # Authentic X1 FILE/PACKET streams with inert local transport after public projection.
        for label in ("three", "five", "duplicate", "substituted", "refused-count", "REFUSE", "ERROR", "nonzero",
                      "unknown-line", "setup-compile", "missing-ocamlfind"):
            with self.subTest(external=label):
                x1 = self.x1_dir(root / label)
                raw = (x1 / "run" / "stdout.txt").read_bytes()
                lines = raw.splitlines(keepends=True)
                file_indices = [i for i, l in enumerate(lines) if l.startswith(b"FILE\t")]
                self.assertEqual(len(file_indices), 4)
                last = file_indices[-1]
                if label == "three":
                    del lines[last]
                elif label in ("five", "duplicate"):
                    lines.append(lines[last])
                elif label == "substituted":
                    lines[last] = lines[last].replace(b"Init/Nat.vo", b"Init/Unknown.vo")
                elif label in ("refused-count", "REFUSE"):
                    i = file_indices[1]
                    fields = lines[i].rstrip(b"\n").split(b"\t")
                    fields[-2 if label == "refused-count" else -1] = b"1" if label == "refused-count" else b"REFUSE"
                    lines[i] = b"\t".join(fields) + b"\n"
                elif label == "ERROR":
                    lines.append(b"ERROR\tinert negative protocol state\n")
                elif label == "unknown-line":
                    lines.append(self.fixture_bytes("raw-refusal/captures/S1-sum-rec.scan-off/stdout.bin"))
                elif label == "nonzero":
                    self.set_exit(x1 / "run", 2)
                else:
                    self.set_exit(x1 / "compile", 127 if label == "missing-ocamlfind" else 2)
                changed = b"".join(lines)
                if label not in ("nonzero", "setup-compile", "missing-ocamlfind"):
                    self.assertNotEqual(raw, changed, "negative protocol plant made no change")
                    self.rewrite_stream(x1 / "run", "stdout.txt", changed)
                status, findings = check.vo_relevance_verdict(x1)
                self.assertEqual(status, "setup" if label in ("setup-compile", "missing-ocamlfind") else "fail", findings)
                self.assertTrue(findings, label)
                if label == "ERROR":
                    self.named_findings(findings, "ERROR")
                if label.startswith("setup") or label == "missing-ocamlfind":
                    self.named_findings(findings, "compile")

    # ================================================================== R1 runner (plan 940-966)

    def test_r1_runner_states(self):
        check, expected = self.check(), self.k1_expected()
        expected["roles"] = {role: self.k1_bindings() for role in ("baseline", "candidate")}
        candidate, baseline = self.inert_r1("candidate"), self.inert_r1("baseline")

        def stdout(role, failed=None):
            """Independent COMPLETE expected output, not normalization of the result under test."""
            failed = {} if failed is None else failed
            rows = self.r1_required(role)
            if role == "baseline":
                lines = ["baseline %s tree %s" % (B, BT)]
            else:
                lines = ["head " + "1" * 40,
                         "candidate %s tree %s parents %d" % ("2" * 40, "5" * 40,
                                                             len(expected["C_parents"]))]
            n = N_AT_B if role == "baseline" else N_AT_H
            self.assertEqual(len(rows), n)
            self.assertEqual(len({r["key"] for r in rows}), n)
            lines.append("cases required: %d" % n)
            lines += [("FAIL %s (path %s): %s" % (r["key"], r["path"], failed[r["key"]])
                       if r["key"] in failed else "ok " + r["key"]) for r in rows]
            lines.append("cases passed: %d" % (n - len(failed)))
            return "\n".join(lines) + "\n"

        first = baseline["rows"][0]["key"]
        baseline["rows"][0].update(status="fail", reason="behavior assertion")
        with self.subTest(state="b-defect"):
            self.assertEqual(check.r1_report(baseline, expected), (1, stdout("baseline", {first: "behavior assertion"})))
            self.assertEqual(check.validate_baseline_pair(baseline, candidate, expected), [])
        with self.subTest(state="h-pass"):
            self.assertEqual(check.r1_report(candidate, expected), (0, stdout("candidate")))
        with self.subTest(state="h-fail"):
            facts = copy.deepcopy(candidate)
            key = facts["rows"][-1]["key"]
            facts["rows"][-1].update(status="fail", reason="inert assertion failed")
            self.assertEqual(check.r1_report(facts, expected), (1, stdout("candidate", {key: "inert assertion failed"})))
        with self.subTest(state="setup"):
            for stage in ("tool", "job", "module", "compile", "forge", "readback", "reference"):
                facts = copy.deepcopy(baseline)  # Even beside an assertion failure, setup wins.
                next(s for s in facts["stages"] if s["name"] == stage).update(status="setup", reason=stage + " failed")
                code, text = check.r1_report(facts, expected)
                self.assertEqual((code, text), (2, "READ ERROR setup %s: %s failed\n" % (stage, stage)))
                self.named_findings(check.validate_baseline_pair(facts, candidate, expected), stage)
            for job in (self.nmh4r_job, lambda d: self.f_plant_job(d, "bet2469-r1-7psnt"), self.failed_x1_job):
                records = self.tmpdir()
                job(records)
                proc = self.run_check("r1", "--records", records, "--role", "baseline", "--head", B)
                self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)

        def behavior_capture(key, stdout, stderr, code, argv):
            """INERT schema-v1 envelope around authentic streams, bound to its release case as production binds it."""
            where = self.tmpdir()
            case = where / "release-case.json"
            case.write_text(json.dumps({"key": key}))
            run = self.transport(where / "run", stdout, stderr, code, argv, {str(case): sha256(case.read_bytes())})
            return check.capture_from_record(run, input_paths={str(case): case})

        refusal = "raw-refusal/captures/S1-sum-rec.scan-off/"
        invocation = self.fixture_json(refusal + "invocation.json")
        streams = (self.fixture_bytes(refusal + "stdout.bin"), self.fixture_bytes(refusal + "stderr.bin"))
        behavior_key = "BEHAVIOR/S1-sum-rec"
        self.assertIn(behavior_key, [r["key"] for r in self.r1_required("baseline")])
        with self.subTest(state="behavior-authentic-refusal-is-a-verdict"):
            capture = behavior_capture(behavior_key, *streams, invocation["exit"], invocation["argv"])
            self.assertEqual(check.behavior_execution(behavior_key, capture), (None, True, "fatal object refusal"))
        for code in (127, 126):
            with self.subTest(state="behavior-missing-tool-exit-%d-is-setup" % code):
                # INERT one-fault plant of the authentic refusal's transport: only its recorded exit changes.
                capture = behavior_capture(behavior_key, *streams, code, invocation["argv"])
                stage, passed, reason = check.behavior_execution(behavior_key, capture)
                self.assertEqual(stage, {"name": "execution " + behavior_key, "status": "setup",
                                         "reason": "missing tool exit %d" % code})
                self.assertEqual((passed, reason), (False, "not run: missing tool exit %d" % code))
                facts = self.inert_r1("baseline")
                next(r for r in facts["rows"] if r["key"] == behavior_key).update(status="fail", reason=reason)
                facts["stages"].append(stage)
                profile = check.profile_verdict(facts)
                self.assertEqual((profile["status"], profile["defect_rows"]), ("setup", []))
                self.assertEqual(check.r1_report(facts, expected),
                                 (2, "READ ERROR setup execution %s: missing tool exit %d\n" % (behavior_key, code)))
                self.named_findings(check.validate_baseline_pair(facts, candidate, expected),
                                    "setup execution " + behavior_key)
        with self.subTest(state="behavior-timeout-stays-a-verdict"):
            timeout_case = "gcs/BET-2469/baseline-O/cases/C4-rec-o-j1."
            record = self.fixture_json(timeout_case + "json")
            self.assertEqual((record["exit"], record["signal"]), (124, "timeout"))
            capture = behavior_capture(behavior_key, self.fixture_bytes(timeout_case + "out"), b"", record["exit"],
                                       record["argv"])
            self.assertEqual(check.behavior_execution(behavior_key, capture), (None, False, "timeout"))
        with self.subTest(state="binding"):
            for field, value in (("B", O), ("B_tree", "0" * 40), ("H", F), ("C", F),
                                 ("C_tree", "0" * 40), ("C_parents", list(reversed(expected["C_parents"]))),
                                 ("source_sha256", "0" * 64), ("tests_sha256", "0" * 64),
                                 ("tests_generation", "987654321"), ("image", "sha256:" + "0" * 64),
                                 ("ocaml", "5.3.0")):
                with self.subTest(field=field):
                    facts = copy.deepcopy(candidate)
                    facts["bindings"][field] = value
                    self.assertEqual(check.r1_report(facts, expected), (2, "READ ERROR binding %s\n" % field))
            for binary in ("rocqchk", "rocq"):
                facts = copy.deepcopy(candidate)
                facts["bindings"]["binary_sha256"][binary] = "0" * 64
                self.assertEqual(check.r1_report(facts, expected),
                                 (2, "READ ERROR binding binary_sha256/%s\n" % binary))
        with self.subTest(state="b-all-pass"):
            all_pass = self.inert_r1("baseline")
            self.assertEqual(check.r1_report(all_pass, expected), (0, stdout("baseline")))
            self.named_findings(check.validate_baseline_pair(all_pass, candidate, expected), "negative control")
        with self.subTest(state="preserved-failure-is-not-defect-proof"):
            wrong = self.inert_r1("baseline")
            row = next(r for r in wrong["rows"] if r["key"].startswith("CMP/"))
            row.update(status="fail", reason="preserved regression failed")
            self.named_findings(check.validate_baseline_pair(wrong, candidate, expected), row["key"])
        for state in ("missing-file", "empty", "silence", "partial", "skipped"):
            with self.subTest(state="plant-" + state):
                original = copy.deepcopy(candidate)
                altered = check.plant_fault("r1", state, candidate)
                self.assertEqual(candidate, original)
                wanted = copy.deepcopy(candidate)
                wanted["rows"][0].update(status="fail", reason=state)
                self.assertEqual(altered, wanted, "plant must change the deciding row, not add a marker")
                self.assertEqual(check.r1_report(altered, expected),
                                 (1, stdout("candidate", {candidate["rows"][0]["key"]: state})))
        with self.subTest(state="without"):
            path = "checker/marshalScan.ml"
            altered = check.plant_fault("r1", "without=" + path, candidate)
            wanted = copy.deepcopy(candidate)
            omitted = {r["key"]: "without " + path for r in wanted["rows"] if r["path"] == path}
            for row in wanted["rows"]:
                if row["key"] in omitted:
                    row.update(status="fail", reason=omitted[row["key"]])
            self.assertTrue(omitted)
            self.assertEqual(altered, wanted)
            self.assertEqual(check.r1_report(altered, expected), (1, stdout("candidate", omitted)))
        with self.subTest(state="stdout-form"):
            good = stdout("candidate")
            self.assertEqual(check.r1_stdout_problems(good, "candidate", expected), [])
            self.assertEqual(check.r1_report(candidate, expected), check.r1_report(candidate, expected))
            lines = good.splitlines(keepends=True)
            malformed = {
                "second-count": good.replace("cases required: %d\n" % N_AT_H,
                                             ("cases required: %d\n" % N_AT_H) * 2),
                "wrong-count": good.replace("cases required: %d\n" % N_AT_H,
                                            "cases required: %d\n" % (N_AT_H - 1)),
                "unsolicited": good + "inert unsolicited stdout\n",
                "reordered": "".join(lines[:3] + [lines[4], lines[3]] + lines[5:]),
                "missing": "".join(lines[:3] + lines[4:]),
                "duplicate": "".join(lines[:4] + [lines[3]] + lines[4:]),
                "substituted": good.replace("ok BEHAVIOR/S1-sum-rec\n", "ok BEHAVIOR/unexpected\n", 1)}
            for state, text in malformed.items():
                with self.subTest(form=state):
                    self.assertNotEqual(text, good)
                    self.assertTrue(check.r1_stdout_problems(text, "candidate", expected), state)
            for state in ("short", "duplicate", "reordered", "substituted"):
                facts = copy.deepcopy(candidate)
                if state == "short":
                    facts["rows"].pop()
                elif state == "duplicate":
                    facts["rows"].append(copy.deepcopy(facts["rows"][0]))
                elif state == "reordered":
                    facts["rows"][:2] = reversed(facts["rows"][:2])
                else:
                    facts["rows"][0]["key"] = "BEHAVIOR/unexpected"
                self.named_findings(check.validate_r1_rows(facts, expected), "row")
            for job in ("r1-F/bet2469-r1-7psnt", "r1-mutant/bet2469-r1-9fcpl"):
                text = self.fixture_text("gcs/BET-2469/%s/r1-block.txt" % job)
                self.assertIn("cases required: 151\n", text)
                problems = check.r1_stdout_problems(text, "baseline", expected)
                self.named_findings(problems, "151", "R4 map")
        # INERT identity-policy inputs, never serialized as captured executions or successful bundles.
        # Each purpose's identity set as check.py's one wire format and the P1 record schema state it, written
        # here independently of check.CAPTURE_FIELDS: a field dropped from a production tuple cannot also drop
        # its own positive and missing-field rows below.
        purpose_fields = {
            "baseline": ("B", "B_tree", "source_sha256", "binary_sha256",
                         "tests_sha256", "tests_generation", "image", "ocaml"),
            "candidate": ("B", "B_tree", "H", "C", "C_tree", "C_parents", "source_sha256", "binary_sha256",
                          "tests_sha256", "tests_generation", "image", "ocaml"),
            "baseline-build": ("B", "B_tree", "source_sha256", "tests_sha256", "tests_generation", "image", "ocaml"),
            "candidate-build": ("B", "B_tree", "H", "C", "C_tree", "C_parents", "source_sha256",
                                "tests_sha256", "tests_generation", "image", "ocaml"),
            "mutant-build": ("H", "C", "C_tree", "C_parents", "source_sha256",
                             "tests_sha256", "tests_generation", "image", "ocaml", "mutant", "patch_sha256"),
            "mutant-assertion": ("H", "C", "C_tree", "C_parents", "source_sha256", "binary_sha256",
                                 "tests_sha256", "tests_generation", "image", "ocaml", "mutant", "patch_sha256"),
            "release-read": ("B", "B_tree", "H", "C", "C_tree", "C_parents"),
            "publication-create": ("B", "B_tree", "H", "C", "C_tree", "C_parents", "M", "tag"),
            "publication-read": ("B", "B_tree", "H", "C", "C_tree", "C_parents", "M", "A", "tag")}
        with self.subTest(identity_purpose="all", row="production-field-sets-equal-contract"):
            self.assertEqual(check.CAPTURE_FIELDS, purpose_fields)
        common = self.k1_bindings()
        b_identity = {k:copy.deepcopy(common[k]) for k in purpose_fields["baseline"]}
        b_identity["source_sha256"] = "6" * 64
        b_identity["binary_sha256"] = {"rocqchk":"7" * 64, "rocq":"8" * 64}
        c_identity = {k:copy.deepcopy(common[k]) for k in purpose_fields["candidate"]}
        mutant_identity = {k:copy.deepcopy(c_identity[k]) for k in purpose_fields["mutant-assertion"]
                           if k in c_identity}
        mutant_identity.update(mutant="mu-w1-opaques", patch_sha256="9" * 64,
                               binary_sha256={"rocqchk":"a" * 64, "rocq":"b" * 64})
        release_values = dict(c_identity, M="3" * 40, A="4" * 40, tag="bet/inert-unit")
        policies = {
            "baseline": b_identity,
            "candidate": c_identity,
            "baseline-build": {k:b_identity[k] for k in purpose_fields["baseline-build"]},
            "candidate-build": {k:c_identity[k] for k in purpose_fields["candidate-build"]},
            "mutant-build": {k:mutant_identity[k] for k in purpose_fields["mutant-build"]},
            "mutant-assertion": mutant_identity,
            "release-read": {k:release_values[k] for k in purpose_fields["release-read"]},
            "publication-create": {k:release_values[k] for k in purpose_fields["publication-create"]},
            "publication-read": {k:release_values[k] for k in purpose_fields["publication-read"]}}
        for purpose, independent in policies.items():
            with self.subTest(identity_purpose=purpose, row="exact"):
                self.assertEqual(check.identity_findings(purpose, copy.deepcopy(independent), independent), [])
            for field in independent:
                with self.subTest(identity_purpose=purpose, row="missing-" + field):
                    observed = copy.deepcopy(independent)
                    del observed[field]
                    self.named_findings(check.identity_findings(purpose, observed, independent), field)
            for field, value in (("source_sha256", "0" * 64), ("tests_sha256", "0" * 64),
                                 ("tests_generation", "987654321"), ("C", F), ("H", F),
                                 ("patch_sha256", "0" * 64), ("ocaml", "5.3.0")):
                if field in independent:
                    with self.subTest(identity_purpose=purpose, row="wrong-" + field):
                        observed = copy.deepcopy(independent)
                        observed[field] = value
                        self.named_findings(check.identity_findings(purpose, observed, independent), field)
            for field, values in (("tests_generation", (True, 0, "", "0", "01", "1.0", None)),
                                  ("binary_sha256", ({}, [], None, {"rocqchk":True}, {"rocqchk":"F" * 64},
                                                     {"wrong name":"a" * 64}))):
                if field in independent:
                    for value in values:
                        with self.subTest(identity_purpose=purpose, row="typed-" + field, value=value):
                            observed = copy.deepcopy(independent)
                            observed[field] = value
                            self.named_findings(check.identity_findings(purpose, observed, independent), field)
            if "binary_sha256" in independent:
                with self.subTest(identity_purpose=purpose, row="wrong-phase-binary"):
                    observed = copy.deepcopy(independent)
                    observed["binary_sha256"] = copy.deepcopy(c_identity["binary_sha256"] if purpose != "candidate"
                                                              else b_identity["binary_sha256"])
                    self.named_findings(check.identity_findings(purpose, observed, independent), "binary_sha256")
        for purpose in ("baseline-build", "candidate-build", "mutant-build"):
            with self.subTest(identity_purpose=purpose, row="no-future-binary"):
                observed = dict(policies[purpose], binary_sha256=copy.deepcopy(c_identity["binary_sha256"]))
                self.named_findings(check.identity_findings(purpose, observed, policies[purpose]),
                                    "unexpected binary_sha256")
                self.named_findings(check.identity_findings(purpose, policies[purpose], policies[purpose],
                                    argv=["/sealed/rocqchk", "-norec", "T.X"]), "purpose/command")
        for purpose in ("baseline", "candidate", "mutant-assertion"):
            with self.subTest(identity_purpose=purpose, row="read-is-not-a-test"):
                self.named_findings(check.identity_findings(purpose, policies[purpose], policies[purpose],
                                    argv=["dispatch", "api", "--path", "/api/v1/issues/BET-2522"]), "purpose/command")
        with self.subTest(identity_purpose="publication-create", row="no-post-write-measurements-in-input"):
            observed = dict(policies["publication-create"], A="4" * 40, I="sha256:" + "5" * 64)
            self.named_findings(check.identity_findings("publication-create", observed, policies["publication-create"]),
                                "unexpected A", "unexpected I")
        for purpose, expected_post in (("baseline", b_identity), ("candidate", c_identity),
                                       ("mutant-assertion", mutant_identity)):
            with self.subTest(identity_purpose=purpose, row="post-build-output-not-pre-build-input"):
                cap = {"record":{"exit":0}, "outputs":{"build-identity.json":json.dumps(expected_post).encode()}}
                self.assertIsNone(check._build_measurement(cap, purpose, expected_post))
                changed = copy.deepcopy(expected_post)
                changed["binary_sha256"]["rocqchk"] = "0" * 64
                cap["outputs"]["build-identity.json"] = json.dumps(changed).encode()
                with self.assertRaisesRegex(check.RecordError, "post-build.*binary_sha256"):
                    check._build_measurement(cap, purpose, expected_post)
                with self.assertRaisesRegex(check.RecordError, "missing post-build"):
                    check._build_measurement({"record":{"exit":0}, "outputs":{}}, purpose, expected_post)

        with self.subTest(identity_purpose="baseline", row="no-future-candidate"):
            observed = dict(b_identity, H=common["H"], C=common["C"])
            self.named_findings(check.identity_findings("baseline", observed, b_identity), "unexpected H", "unexpected C")
        with self.subTest(identity_purpose="baseline", row="baseline-only-report"):
            facts = self.inert_r1("baseline")
            facts["bindings"] = b_identity
            key = facts["rows"][0]["key"]
            facts["rows"][0].update(status="fail", reason="behavior assertion")
            bound = dict(self.k1_expected(), roles={"baseline":b_identity, "candidate":c_identity})
            self.assertEqual(check.r1_report(facts, bound), (1, stdout("baseline", {key:"behavior assertion"})))
            header = {"B":B, "B_tree":BT, "scope":"baseline", "identities":{"baseline":b_identity}}
            self.assertEqual(check.bundle_identities(header), {"baseline":b_identity})
            with self.assertRaisesRegex(check.RecordError, "population"):
                check.bundle_identities(dict(header, identities={"baseline":b_identity, "candidate":c_identity}))
        with self.subTest(identity_purpose="candidate", row="candidate-only-report"):
            facts = self.inert_r1("candidate")
            facts["bindings"] = c_identity
            bound = dict(self.k1_expected(), roles={"candidate":c_identity})
            self.assertEqual(check.r1_report(facts, bound), (0, stdout("candidate")))
        with self.subTest(identity_purpose="pair", row="both-role-and-mutant-identities"):
            mutants = {}
            for name in self.plan_mutants():
                identity = copy.deepcopy(mutant_identity)
                identity["mutant"] = name
                mutants[name] = identity
            header = {"B":B, "B_tree":BT, "scope":"pair", "identities":{
                      "baseline":b_identity, "candidate":c_identity, "mutants":mutants}}
            self.assertEqual(check.bundle_identities(header), header["identities"])
            altered = copy.deepcopy(header)
            altered["identities"]["baseline"]["tests_sha256"] = "0" * 64
            with self.assertRaisesRegex(check.RecordError, "common tests_sha256"):
                check.bundle_identities(altered)
        # An authentic transport is not a successful release bundle. These deliberately
        # malformed metadata plants must stop at the live identity boundary, not count rows.
        for field, value in (("source_sha256", False), ("binary_sha256", {}), ("tests_generation", "0")):
            with self.subTest(raw_cli_binding=field):
                path = self.minimal_baseline_bundle() / "k1.json"
                document = json.loads(path.read_text())
                document["identities"]["baseline"][field] = value
                path.write_text(json.dumps(document))
                proc = self.run_check("k1", "--bundle", path)
                self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
                self.assertIn(field, proc.stdout)
                self.assertNotIn("PASS", proc.stdout)


    # ================================================================== record states (plan 740-771)

    K1_FAILURE_ROWS = ("missing-file", "empty-output", "silent-zero", "skipped-one", "skipped-all", "short-count",
                       "unmapped-path", "duplicate-case", "substituted-case", "failed-unit-with-zero-make-exit",
                       "missing-unit-summary", "wrong-source", "wrong-tests", "wrong-runtime",
                       "setup-failure") + SUPPORT_CONTROLS
    # Permanent tests exercise the same post-reader core; P3 repeats every mutation on strict real bundles.
    RECORD_STATE_ROWS = {"k1": K1_FAILURE_ROWS + NATIVE_COLLECTION_FAILURE_ROWS,
                         "k2": K2_FAILURE_ROWS + NATIVE_COLLECTION_FAILURE_ROWS,
                         "k3": K3_FAILURE_ROWS + NATIVE_COLLECTION_FAILURE_ROWS, "k4": delivery_controls()}
    # check -> [(manifest name, N, independent source roster or historical capture)].
    COUNT_ROWS = {"k1": [(name, n, name) for name, n in (
        ("behavior", 137), ("cyclic-strict", 136), ("unit-marshalScan", 10), ("diff", 1), ("python-judges", 14),
        ("honest-fixtures", 15), ("lazy-full", 283), ("compare", 532), ("forge", 9), ("support-records", 268),
        ("support:rocqchk_name_parts", 235), ("support:rocqchk_private_include", 24),
        ("support:rocqchk_alias_label", 4), ("support:rocqchk_name_library", 2),
        ("support:rocqchk_admitted_summary", 3), ("support-scripts", 5), ("support-fixed-log", 27),
        ("support-checker", 241), ("kernel-bug-pairs", 3), ("consumer:checkWorkers_test", 35),
        ("consumer:validate_tags_test", 1), ("consumer:checkDischarged_capture_test", 18),
        ("consumer:name_slots_test", 8), ("consumer-misc-logs", 9), ("vo_relevance-files", 4))],
        "k2": [("k2-items", 9, "k2-items"),
               ("parent-reports-baseline", 37, "baseline-report-ids"),
               ("parent-reports-candidate", 37, "candidate-report-ids"),
               ("verify-baseline", 1, "baseline-verify-id"), ("verify-candidate", 1, "candidate-verify-id"),
               ("baseline-positive", 28, "baseline-positive"),
               ("baseline-non-positive", 9, "baseline-non-positive"),
               ("audit-historical-problems", 39, "audit-historical-problems"),
               ("audit-historical-findings", 39, "audit-historical-findings")],
        "k3": [("k3-items", 7, "k3-items")]}
    # Shared-reader row -> words its RecordError reason holds (lower case, '-' and '_' read as spaces).
    SHARED_READER_ROWS = {"no-data": ("missing",), "empty": ("empty",), "unreadable": ("unreadable",),
                          "tool-failure": ("tool", "fail"), "malformed-json": ("malformed",),
                          "unknown-version": ("unknown", "version"), "silence": ("silence",),
                          "skipped": ("skipped",), "partial": ("partial",),
                          "contradictory-metadata": ("contradictory",), "stream-mismatch": ("contradictory",)}

    def observed_from_capture(self, check, source):
        """Independent identity inputs for counts; raw parser fidelity has separate authentic tests."""
        rosters = self.k1_rosters()
        if source in rosters:
            return list(rosters[source])
        if source in ("audit-historical-problems", "audit-historical-findings"):
            report, entries = self.historical_audit()
            return (list(report["problems"]) if source.endswith("problems") else
                    [json.dumps(row["finding"], sort_keys=True) for row in entries])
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
        raise AssertionError("unknown count source: " + source)

    def test_record_states(self):
        root = self.tmpdir()
        check = self.check()

        for name, rows in self.RECORD_STATE_ROWS.items():
            native = [case for case in rows if case in NATIVE_COLLECTION_FAILURE_ROWS]
            if native:
                source, _ = self.build_profile_bundle(name)
                causes = dict(zip(NATIVE_COLLECTION_FAILURE_ROWS, ("profile", "recipe", "binary_sha256", "profile",
                    "binary_sha256", "source_sha256", "collection_contract", "collection_contract", "collection_contract")))
                for case in native:
                    with self.subTest(check=name, native_collection=case):
                        self.assertIn(case, check._known_cases(name))
                        target = check._prepare_control_copy(name, case, source, self.tmpdir())
                        output = io.StringIO()
                        with contextlib.redirect_stdout(output):
                            status = check.main([name, "--bundle", str(target)])
                        self.assertEqual(status, 2, output.getvalue())
                        self.assertIn(causes[case], output.getvalue())
            rows = [case for case in rows if case not in NATIVE_COLLECTION_FAILURE_ROWS]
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
            facts, expected = self.inert_k1(), self.k1_expected()
            self.assertEqual(check.validate_evidence_facts("k1", facts, expected), [])
            for row in rows:
                with self.subTest(check=name, row=row):
                    if row in set(COMMON_FAILURE_ROWS) - {"short-count"}:
                        self.raw_required_record_state(check, row, run=self.x1_dir(self.tmpdir()) / "run")
                    else:
                        self.k1_control(check, row, facts, expected)
            with self.subTest(check=name, row="unknown-core-case"):
                with self.assertRaisesRegex(ValueError, "no-such-case"):
                    check.plant_fault("k1", "no-such-case", facts)
            with self.subTest(check=name, row="authentic-raw-reader-boundary"):
                raw = self.x1_dir(root / "raw-cli") / "run"
                proc = self.run_check("k1", "--bundle", raw / "record.json")
                self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
                self.assertEqual(proc.stdout.splitlines()[-1], "READ ERROR missing B", proc.stdout + proc.stderr)
                proc = self.run_check("mutate", "--check", "k1", "--case", "no-such-case",
                                      "--bundle", raw / "record.json", "--out", root / "k1-unknown")
                self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
                self.assertIn("unknown", (proc.stdout + proc.stderr).lower())
                self.assertIn("no-such-case", proc.stdout + proc.stderr)

        for name, rows in self.COUNT_ROWS.items():
            for manifest, n, source in rows:
                with self.subTest(check=name, count=manifest, n=n):
                    observed = self.observed_from_capture(check, source)
                    self.assertEqual(len(observed), n)
                    self.assertEqual(check.validate_inventory(manifest, observed), [])
                    short = check.validate_inventory(manifest, observed[:-1])
                    self.assertTrue(any(observed[-1] in f for f in short), short)
                    duplicate = check.validate_inventory(manifest, observed + [observed[0]])
                    self.assertTrue(any(observed[0] in f and "duplicate" in f.lower() for f in duplicate), duplicate)
                    extra = check.validate_inventory(manifest, observed + ["unexpected-row-key"])
                    self.assertTrue(any("unexpected-row-key" in f for f in extra), extra)
                    replaced = check.validate_inventory(manifest, observed[:-1] + ["unexpected-row-key"])
                    self.named_findings(replaced, observed[-1], "unexpected-row-key")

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
                elif row == "stream-mismatch":
                    stream = run / "stdout.txt"
                    stream.write_bytes(stream.read_bytes() + b"\n")
                    self.assertEqual((run / "record.json").read_bytes(), raw, "hash-mismatch control refreshed metadata")
                if row in ("empty", "unreadable", "tool-failure", "malformed-json", "unknown-version", "silence",
                           "contradictory-metadata"):
                    self.assertNotEqual((run / "record.json").read_bytes(), raw, "the plant of %s took no effect" % row)
                with self.assertRaises(check.RecordError) as raised:
                    check.read_record(path, kind)
                reason = raised.exception.reason.lower().replace("-", " ").replace("_", " ")
                for word in words:
                    self.assertIn(word, reason)

        # An extra native sidecar is hashed in streams; a lazily read retained file is re-authenticated.
        sidecar_run = root / "reader-sidecar"
        shutil.copytree(x1 / "run", sidecar_run)
        metadata = json.loads((sidecar_run / "record.json").read_text())
        data = (sidecar_run / "stdout.txt").read_bytes()
        (sidecar_run / "native.log").write_bytes(data)
        metadata["files"]["native.log"] = {"path": str(sidecar_run / "native.log"), "bytes": len(data),
                                           "sha256": sha256(data)}
        (sidecar_run / "record.json").write_text(json.dumps(metadata))
        self.assertEqual(check.read_record(sidecar_run, "tool")["files"]["native.log"]["sha256"], sha256(data))
        for row, word in (("sidecar-missing", "partial"), ("sidecar-mismatch", "contradictory")):
            with self.subTest(reader=row):
                run = root / ("reader-" + row)
                shutil.copytree(sidecar_run, run)
                if row == "sidecar-missing":
                    (run / "native.log").unlink()
                else:
                    (run / "native.log").write_bytes(data + b"\n")
                with self.assertRaises(check.RecordError) as raised:
                    check.read_record(run, "tool")
                self.assertIn(word, raised.exception.reason)
                self.assertIn("native.log", raised.exception.reason)
        with self.subTest(reader="retained-bytes-changed-after-authentication"):
            retained = root / "retained.bin"
            retained.write_bytes(data)
            index = check.CaptureBytes({"retained": retained}, {"retained": sha256(data)})
            self.assertEqual(index["retained"], data)
            retained.write_bytes(data + b"\n")
            with self.assertRaisesRegex(check.RecordError, "contradictory retained bytes"):
                index["retained"]

        def refresh_layout(name):
            """INERT private mutation-copy layout: the authentic X1 run plus one retained pre-command input."""
            copyroot = root / name
            shutil.copytree(x1 / "run", copyroot / "run")
            identity = copyroot / "inputs" / "identity.json"
            identity.parent.mkdir()
            identity.write_text('{"description":"INERT local parser identity, not release evidence"}\n')
            record = json.loads((copyroot / "run" / "record.json").read_text())
            record["inputs"] = record["inputs_after"] = {"/original/identity.json": "0" * 64}
            (copyroot / "run" / "record.json").write_text(json.dumps(record))
            files = ("run/record.json", "run/stdout.txt", "run/stderr.txt", "inputs/identity.json")
            header = {"collection_contract": "bet2522-release-v2",
                      "records": {"run": {"path": "run", "kind": "tool", "bindings": "inputs/identity.json",
                                          "output": "stdout.txt"}},
                      "input_paths": {"run": {"/original/identity.json": "inputs/identity.json"}},
                      "files": {path: {"bytes": 0, "sha256": "0" * 64} for path in files}}
            return copyroot, header
        with self.subTest(reader="mutation-copy-rebinds-by-streaming"):
            copyroot, header = refresh_layout("refresh")
            planted = data + b"INERT planted line\n"
            (copyroot / "run" / "stdout.txt").write_bytes(planted)
            whole = check._bytes

            def record_only(path):
                self.assertEqual(Path(path).name, "record.json", "a retained file was read whole to hash it")
                return whole(path)
            with mock.patch.object(check, "_bytes", record_only):
                check._refresh_copy(copyroot, header, copyroot / "bundle.json")
            run = (copyroot / "run").resolve()
            identity = lambda p: {"bytes": len(p.read_bytes()), "sha256": sha256(p.read_bytes())}
            refreshed = check.read_record(copyroot / "run", "tool")
            self.assertEqual(refreshed["inputs"],
                             {"/original/identity.json": sha256((copyroot / "inputs/identity.json").read_bytes())})
            self.assertEqual(refreshed["files"], {name: dict(path=str(run / name), **identity(run / name))
                                                  for name in ("argv.json", "stdout.txt", "stderr.txt", "status.txt")})
            self.assertEqual(refreshed["files"]["stdout.txt"]["sha256"], sha256(planted))
            self.assertEqual(header["files"], {path: identity(copyroot / path) for path in header["files"]})
            self.assertEqual(json.loads((copyroot / "bundle.json").read_text()), header)
        with self.subTest(reader="mutation-copy-missing-retained-output"):
            copyroot, header = refresh_layout("refresh-missing")
            (copyroot / "run" / "stderr.txt").unlink()
            with self.assertRaisesRegex(check.RecordError, "^missing .*stderr.txt$"):
                check._refresh_copy(copyroot, header, copyroot / "bundle.json")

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
        for case, parser, pointer, replacement, needle, kind, code in (
                ("unit-failure-under-make-zero", "unit", "/3/status", "failed", "UT4", "unit", 1),
                ("unit-summary-removed", "unit-summary", "", False, "summary", "unit", 1),
                ("exit-derived-setup", "status", "", "setup", "forge", "setup", 2)):
            with self.subTest(raw_inverse=case):
                root = self.native_proof_root(case)
                original = self.transport(root / "original", good.encode())
                saved = {p.name: p.read_bytes() for p in original.iterdir()}
                shutil.copytree(original, root / "mutated")
                capture = check.capture_from_record(root / "mutated")
                check.plant_capture_leaf(capture, parser, pointer, replacement)
                actual = check.capture_leaf(check.capture_from_record(root / "mutated"), parser, pointer)
                self.assertEqual(actual, replacement)
                if kind == "unit":
                    self.assertEqual(check.read_record(root / "mutated", "execution")["exit"], 0)
                status, output = self.invoke_native_validator(check, root, kind)
                self.assertEqual(status, code, output)
                self.assertIn(needle, output)
                self.assertEqual({p.name: p.read_bytes() for p in original.iterdir()}, saved)
        for case in ("failed-unit-with-zero-make-exit", "missing-unit-summary"):
            with self.subTest(composed_raw_inverse=case):
                root = self.native_proof_root("composed-" + case)
                identity = root / "identity.json"
                identity.write_text('{"description":"INERT local parser identity, not release evidence"}\n')
                original = self.transport(root / "original", good.encode(),
                                          inputs={str(identity):sha256(identity.read_bytes())})
                saved = {p.name:p.read_bytes() for p in original.iterdir()}
                shutil.copytree(original, root / "mutated")
                capture = check.capture_from_record(root / "mutated")
                before = {"unit":{"make_exit":0, "summary":check.capture_leaf(capture, "unit-summary"),
                                  "cases":check.capture_leaf(capture, "unit")}}
                # This in-memory isolated recipe is deliberately NOT a CLI bundle.
                header = {"collection_contract":"bet2522-release-v2",
                          "records":{"unit":{"path":"mutated", "kind":"execution", "output":"stdout.txt",
                                             "bindings":"identity.json"}},
                          "input_paths":{"unit":{str(identity):"identity.json"}},
                          "evidence":{"unit":{
                              "cases":{"capture":"unit", "parser":"unit", "pointer":""},
                              "summary":{"capture":"unit", "parser":"unit-summary", "pointer":""},
                              "make_exit":{"capture":"unit", "parser":"record", "pointer":"/exit"}}}}
                altered = check.plant_fault("k1", case, before)
                check._plant_captured_facts(root, header, before, altered)
                parsed = check.capture_from_record(root / "mutated")
                self.assertEqual(check.capture_leaf(parsed, "unit"), altered["unit"]["cases"])
                self.assertEqual(check.capture_leaf(parsed, "unit-summary"), altered["unit"]["summary"])
                status, output = self.invoke_native_validator(check, root, "unit")
                self.assertEqual(status, 1, output)
                self.assertIn("UT4" if case.startswith("failed-") else "summary", output)
                self.assertEqual({p.name:p.read_bytes() for p in original.iterdir()}, saved)

        make = ["make", "unit-tests/checker/marshalScan_test.ml.log"]
        consumer = self.fixture_text("native-support/units/checkWorkers_test.ml.log.txt")
        consumer_make = ["make", "unit-tests/checker/checkWorkers_test.ml.log"]
        name = self.k1_rosters()["consumer:checkWorkers_test"][0]
        with self.subTest(row="authentic-success-under-make-exit-0"):
            self.assertEqual(check._raw_row("UNIT/UT1", [self.inert_capture(check, "unit", good.encode(), make)]),
                             (True, "unit assertion UT1"))
            self.assertEqual(check._raw_row("UNIT/checkWorkers_test/" + name,
                                            [self.inert_capture(check, "unit", consumer.encode(), consumer_make)]),
                             (True, "unit assertion checkWorkers_test/" + name))
        for code in (1, 2):
            for unit, key, text, argv in (("marshalScan_test", "UNIT/UT1", good, make),
                                          ("checkWorkers_test", "UNIT/checkWorkers_test/" + name, consumer, consumer_make)):
                with self.subTest(row="authentic-success-under-make-exit-%d" % code, unit=unit):
                    self.assertEqual(check._raw_row(key, [self.inert_capture(check, "unit", text.encode(), argv, code)]),
                                     (False, "unit assertion %s: %s make exit %d" % (key.removeprefix("UNIT/"), unit, code)))
        with self.subTest(row="make-invocation-from-execution-map"):
            other = self.inert_capture(check, "unit", b"", ["inert-transport", "authentic-stream"])
            self.assertEqual(check._raw_row("UNIT/UT1", [other, self.inert_capture(check, "unit", good.encode(), make)]),
                             (True, "unit assertion UT1"))
            self.assertEqual(check._raw_row("UNIT/UT1", [other, self.inert_capture(check, "unit", good.encode(), make, 2)]),
                             (False, "unit assertion UT1: marshalScan_test make exit 2"))
        transport_argv = ["inert-transport", "authentic-stream"]
        for records, count in (([self.inert_capture(check, "unit", b"", transport_argv),
                                 self.inert_capture(check, "unit", good.encode(), transport_argv)], 0),
                               ([self.inert_capture(check, "unit", good.encode(), make),
                                 self.inert_capture(check, "unit", b"", make)], 2)):
            with self.subTest(row="ambiguous-make-invocation", count=count):
                with self.assertRaisesRegex(check.RecordError,
                                            "^ambiguous make invocation UNIT/UT1: %d of 2 captures$" % count):
                    check._raw_row("UNIT/UT1", records)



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
        # Authentic full-532 native B log, not current release or sealed-T evidence.
        full = self.fixture_text("native-support/compare-532.log.txt")
        self.assertEqual(check.parse_compare_log(full), {"ok": 532, "skipped": 0, "held": 532})
        expected = self.k1_rosters()["compare"]
        self.assertEqual(check.compare_run_keys(full), expected)
        self.assertEqual(check.compare_verdict(full), (True, "532 ok, 0 skipped, 532 held"))
        forgeries = [line for line in full.splitlines() if line.startswith("  ok forgeries/")]
        self.assertEqual(len(forgeries), 6)
        self.assertTrue(all("the challenge does not compile" in line for line in forgeries))
        # Held assertions include compile guards; the parser must not relabel them comparator executions.
        classified = check.compare_run_kinds(full)
        self.assertEqual({key: kind for key, kind in classified.items() if key.startswith("forgeries/")},
                         {"forgeries/" + name: "challenge-compile-guard" for name in
                          ("os-22378", "os-22383", "os-22391", "os-22675", "os-vm357", "os-parray630")})
        for state, changed in (
                ("missing", full.replace("ok sha256\n", "", 1)),
                ("duplicate", full.replace("ok sha256\n", "ok sha256\nok sha256\n", 1)),
                ("substituted", full.replace("ok sha256\n", "ok unexpected-compare-key\n", 1))):
            with self.subTest(row=state):
                accepted, reason = check.compare_verdict(changed)
                self.assertFalse(accepted, reason)
                self.assertIn("sha256", reason)
        with self.subTest(row="one-verdict-per-comparison-text"):
            # INERT schema-v1 envelopes around the authentic full log and its one-fault duplicate plant above.
            captures = {state: self.inert_capture(check, state, data.encode(), ["bash", "misc/compare.sh"])
                        for state, data in (("full", full),
                                            ("duplicate", full.replace("ok sha256\n", "ok sha256\nok sha256\n", 1)))}
            cache = {}
            with mock.patch.object(check, "compare_verdict", wraps=check.compare_verdict) as verdict:
                rows = {state: [check._raw_row("CMP/" + key, [capture], cache) for key in expected]
                        for state, capture in captures.items()}
            self.assertEqual(verdict.call_count, 2)
            self.assertEqual(len(cache), 2)
            self.assertEqual(rows["full"], [(True, "compare held assertion " + key) for key in expected])
            self.assertEqual(rows["duplicate"], [(False, "compare held assertion " + key) for key in expected])

    # ================================================================== source-path and inherited maps (plan 331-416)

    def combined_source_census(self):
        """Independent immutable O..F/O..G union, including both reviewed drops and EQ preservation."""
        f = self.fixture_json("derived/o-f-hunks.json")
        g = self.fixture_json("derived/o-g-hunks.json")
        paths = {}
        for label, source in (("F", f), ("G", g)):
            for row in source["paths"]:
                path = row["path"]
                merged = paths.setdefault(path, {"path": path, "O_blob": row["O_blob"], "hunks": [],
                                                 "disposition": "dropped-by-resolution" if path in DROPPED_PATHS
                                                                else "kept"})
                self.assertEqual(merged["O_blob"], row["O_blob"])
                merged[label + "_blob"] = row[label + "_blob"]
                for hunk in row["hunks"]:
                    item = dict(hunk, origin=source[label])
                    if label == "G":
                        item["id"] = "G:" + item["id"]
                    merged["hunks"].append(item)
        blobs = self.ls_tree("derived/b-inherited-ls-tree.txt")
        for row in self.fixture_tsv("derived/inherited-conflicts.tsv"):
            path = row["path"]
            if path not in ADAPT_PATHS:
                self.assertNotIn(path, paths)
                paths[path] = {"path": path, "B_blob": blobs[path], "hunks": [], "disposition": "byte-equal"}
        return {"O": O, "F": F, "G": G, "paths": [paths[path] for path in sorted(paths)]}

    def source_map_inputs(self):
        """Source-derived expectations and INERT reviewed-target facts; no future file or approval needed."""
        census = self.combined_source_census()
        kinds = {r["path"]: "ADAPT" if r["path"] in ADAPT_PATHS else "EQ"
                 for r in self.fixture_tsv("derived/inherited-conflicts.tsv")}
        b_blobs = self.ls_tree("derived/b-inherited-ls-tree.txt")
        fixed_bindings = self.k1_bindings()
        bindings = {k: fixed_bindings[k] for k in ("B", "H", "C", "C_tree", "C_parents")}
        audited = self.audited_map()["rows"]
        evidence = []
        for row in audited:
            path = row["path"]
            kind = "build/API" if path.endswith(".mli") else "claim-review" if path.endswith((".md", ".rst")) else "runtime"
            evidence.append({"path": path, "kind": kind, "entry": row["evidence_and_entry"],
                             "call_chain": row["call_chain"],
                             "required": row["expected_behavior_and_retained_record"]})
        # Plan v40 lines 814-815,821 replace only these base audit preservation claims.
        updates = {
            "checker/checkNames.ml": (
                "ADAPT + runtime. Retain the two actual name-library reader cases and separate eight census regressions.",
                "Bound CheckNames.quote at 1024 bytes on the existing compiled-name mismatch/printer chain; retain "
                "MISC/rocqchk_name_library/c-admit-vmoff and c-admit-vmon, UT-cut n1023/n1024/n1025 and "
                "quote-under/over, H1-names, and exact reviewed B..C hunks; name_slots_test is not CheckNames execution."),
            "checker/checkNames.mli": (
                "ADAPT + build/API. Keep the real B clients and the objFile_test compile.",
                "Retain B quote_kn, quote_id, name_parts, mind_parts and quote_dirpath; export the 1024-byte bound "
                "and bounded quote signature; retain API/checker/checkNames.mli, BUILD/developer and exact B..C hunks."),
            "checker/mod_checking.mli": (
                "ADAPT + build/API. Compile the migrated CheckLibrary callback, opaque consumers and objFile_test.",
                "Migrate indirect_accessor to Constant.t -> opaque -> opaque_proofterm while retaining with_library, "
                "registration, module-error and library-context exports; retain API/checker/mod_checking.mli, "
                "BUILD/developer, cook/release consumers and exact reviewed B..C hunks.")}
        for row in evidence:
            if row["path"] in updates:
                row["entry"], row["required"] = updates[row["path"]]
                if row["path"] == "checker/mod_checking.mli":
                    row["call_chain"] = ("CheckLibrary registration -> Mod_checking indirect_accessor; "
                                         "existing Safe_checking with_library/module/error clients compile")
        # G-only reaching records and all candidate targets/reviews below are strict synthetic shapes.
        # They establish no source call chain, sentence review, approval or execution at a future C.
        for row in census["paths"]:
            path = row["path"]
            if path in DROPPED_PATHS or any(e["path"] == path for e in evidence):
                continue
            kind = ("build/API" if path.endswith(".mli") else "claim-review" if path.endswith((".md", ".rst"))
                    else "support" if path == ".gitignore" else "runtime")
            evidence.append({"path": path, "kind": kind, "entry": "INERT entry for " + path,
                             "call_chain": "INERT path-specific reader for " + path,
                             "required": "INERT retained member records for " + path})
        for row in evidence:
            if row["kind"] == "claim-review":
                row["sentences"] = [{"sentence": "INERT reviewed sentence for " + row["path"],
                                     "source": row["path"], "cases": ["INERT/claim-case"], "reviewed": True}]
        for path in HARNESS_PATHS:
            support = path in HARNESS_PATHS[:6]
            evidence.append({"path": path, "kind": "runtime",
                             "entry": "complete native support runs, default and retained" if support else
                                      "release predicate tests through misc harness",
                             "call_chain": "native script -> retained assertion coordinates" if support else
                                           "rocqchk_release_contract.sh -> test_check.py -> production core",
                             "required": "five scripts / 268 assertions at B and C" if support else
                                         "all ReleaseCheckTests; fixture manifest; no copied validator"})
        hunks = []
        for path in census["paths"]:
            for source in path["hunks"]:
                dropped = path["path"] in DROPPED_PATHS
                target = None if dropped else {
                    "path": path["path"], "start": source["new_start"], "count": source["new_count"],
                    "body_sha256": sha256(("INERT reviewed target " + source["id"]).encode())}
                hunks.append({"source": copy.deepcopy(source), "path": path["path"], "target": target,
                              "disposition": "dropped-by-resolution" if dropped else
                                             "adapted" if path["path"] in ADAPT_PATHS else "ported"})
        review = dict(bindings, approved=True, hunk_ids=[h["source"]["id"] for h in hunks],
                      target_sha256=sha256(json.dumps([h["target"] for h in hunks], sort_keys=True).encode()))
        resolutions = [{"path": path, "kind": kind, "B_blob": b_blobs[path],
                        "C_blob": b_blobs[path] if kind == "EQ" else
                                  sha256(("INERT reviewed ADAPT blob " + path).encode())[:40],
                        "disposition": "byte-equal" if kind == "EQ" else "reviewed-adaptation",
                        "review": copy.deepcopy(review)} for path, kind in kinds.items()]
        facts = {"description": "INERT correspondence/resolution facts, not actual C source or review",
                 "bindings": bindings, "paths": copy.deepcopy(census["paths"]), "hunks": hunks,
                 "candidate_paths": [r["path"] for r in evidence], "conflicts": list(kinds),
                 "harness_paths": list(HARNESS_PATHS), "evidence": evidence,
                 "resolutions": resolutions, "review": review}
        # Constructed independently of any mutated observation. The hunk census is the immutable source oracle.
        expected = {"O": O, "F": F, **bindings, "source_census": census, "inherited": kinds,
                    "B_blobs": b_blobs, "evidence": copy.deepcopy(evidence),
                    "target_hunks": copy.deepcopy(hunks), "resolution_blobs": {r["path"]: r["C_blob"] for r in resolutions},
                    "review": copy.deepcopy(review)}
        return facts, expected

    def test_known_source_path_inventory(self):
        lines = self.fixture_text("derived/o-f-name-status.txt").splitlines()
        self.assertEqual(len(lines), 44)
        self.assertEqual(collections.Counter(l.split("\t")[0] for l in lines), {"A": 30, "M": 14})
        f = self.fixture_json("derived/o-f-hunks.json")
        g = self.fixture_json("derived/o-g-hunks.json")
        self.assertEqual((f["O"], f["F"], g["O"], g["G"]), (O, F, O, G))
        self.assertEqual((len(f["paths"]), len(g["paths"])), (44, 63))
        kept = ({r["path"] for r in f["paths"]} | {r["path"] for r in g["paths"]}) - set(DROPPED_PATHS)
        facts, expected = self.source_map_inputs()
        eq = {p for p, kind in expected["inherited"].items() if kind == "EQ"}
        paths = sorted(kept | set(DROPPED_PATHS) | eq)
        self.assertEqual((len(kept), len(eq), len(paths)), (97, 17, 116))
        self.assertEqual([r["path"] for r in facts["paths"]], paths)
        self.assertEqual(len(facts["hunks"]), sum(len(p["hunks"]) for d in (f, g) for p in d["paths"]))
        self.assertEqual(len({h["source"]["id"] for h in facts["hunks"]}), len(facts["hunks"]))
        self.assertEqual(sorted(r["path"] for r in self.audited_map()["rows"] if r["source_delta"]),
                         sorted(self.source_paths()))
        check = self.check()
        self.assertTrue(callable(getattr(check, "source_hunk_census", None)), "missing combined hunk census")
        self.assertEqual(check.source_hunk_census(), expected["source_census"])
        self.assertEqual(check.manifest("source-kept-paths"), sorted(kept))
        self.assertEqual(check.manifest("known-source-paths"), paths)
        for population, keys in (("source-kept-paths", sorted(kept)), ("known-source-paths", paths)):
            for state in ("short", "extra", "duplicate", "substituted"):
                with self.subTest(population=population, row=state):
                    changed = list(keys)
                    if state == "short":
                        changed.pop()
                    elif state == "extra":
                        changed.append("checker/neutral_extra.ml")
                    elif state == "duplicate":
                        changed.append(keys[0])
                    else:
                        changed[-1] = "checker/neutral_extra.ml"
                    self.assertTrue(check.validate_inventory(population, changed))
        self.assertEqual(check.validate_hunk_map(facts, expected), [])
        for state in ("missing", "extra", "duplicate", "substituted"):
            with self.subTest(row=state):
                altered = copy.deepcopy(facts)
                if state == "missing":
                    altered["paths"].pop()
                elif state == "duplicate":
                    altered["paths"].append(copy.deepcopy(altered["paths"][0]))
                elif state == "extra":
                    altered["paths"].append({"path": "checker/values.ml", "hunks": []})
                else:
                    altered["paths"][-1]["path"] = "checker/values.ml"
                self.named_findings(check.validate_hunk_map(altered, expected),
                                    paths[0] if state == "duplicate" else
                                    "checker/values.ml" if state == "extra" else paths[-1])


    def test_candidate_path_inventory(self):
        facts, expected = self.source_map_inputs()
        audited_paths = [r["path"] for r in self.audited_map()["rows"]]
        self.assertEqual(len(audited_paths), 64)  # Historical base authority, not the combined census.
        kept = {r["path"] for r in facts["paths"] if r["path"] not in DROPPED_PATHS}
        self.assertEqual(len(kept), 114)
        self.assertEqual(set(facts["candidate_paths"]), kept | set(HARNESS_PATHS))
        self.assertEqual(len(facts["conflicts"]), 24)
        self.assertEqual(len(facts["harness_paths"]), 10)
        check = self.check()
        self.assertEqual(sorted(check.HARNESS_PATHS), sorted(HARNESS_PATHS))
        self.assertEqual(check.validate_path_map(facts, expected), [])
        # Plan v40 lines 721,756,842: the kept evidence map is the authenticated 114-path union. A map whose
        # facts and alleged oracle agree on the 64 historical audit rows, or on 113 kept paths, is incomplete.
        g_only = sorted(kept - set(audited_paths))
        self.assertEqual(len(g_only), 50)
        for path in g_only:
            with self.subTest(row="combined-map-short", path=path):
                altered, wanted = copy.deepcopy(facts), copy.deepcopy(expected)
                altered["candidate_paths"].remove(path)
                for doc in (altered, wanted):
                    doc["evidence"] = [r for r in doc["evidence"] if r["path"] != path]
                self.named_findings(check.validate_path_map(altered, wanted), path)
        with self.subTest(row="historical-64-path-map"):
            keep = set(audited_paths) | set(HARNESS_PATHS)
            altered, wanted = copy.deepcopy(facts), copy.deepcopy(expected)
            altered["candidate_paths"] = [p for p in altered["candidate_paths"] if p in keep]
            for doc in (altered, wanted):
                doc["evidence"] = [r for r in doc["evidence"] if r["path"] in keep]
            self.assertEqual(len(wanted["evidence"]), 74)
            self.named_findings(check.validate_path_map(altered, wanted), *g_only)
        for path in facts["candidate_paths"]:
            for state in ("missing-evidence", "empty-entry", "empty-chain", "empty-required", "wrong-kind"):
                with self.subTest(path=path, row=state):
                    altered = copy.deepcopy(facts)
                    row = next(r for r in altered["evidence"] if r["path"] == path)
                    if state == "missing-evidence":
                        altered["evidence"].remove(row)
                    elif state == "wrong-kind":
                        row["kind"] = "claim-review" if row["kind"] != "claim-review" else "runtime"
                    else:
                        row[{"empty-entry": "entry", "empty-chain": "call_chain", "empty-required": "required"}[state]] = ""
                    self.named_findings(check.validate_path_map(altered, expected), path)
        for field in ("candidate_paths", "conflicts", "harness_paths"):
            for state in ("missing", "duplicate", "substituted"):
                with self.subTest(field=field, row=state):
                    altered = copy.deepcopy(facts)
                    key = altered[field][-1]
                    if state == "missing":
                        altered[field].pop()
                    elif state == "duplicate":
                        altered[field].append(key)
                    else:
                        altered[field][-1] = "checker/unknown-path.ml"
                    self.named_findings(check.validate_path_map(altered, expected), key)
        extra = copy.deepcopy(facts)
        extra["candidate_paths"].append("checker/values.ml")
        self.named_findings(check.validate_path_map(extra, expected), "unmapped", "checker/values.ml")


    def test_source_map_record_states(self):
        check = self.check()
        facts, expected = self.source_map_inputs()
        owners = ((check.validate_path_map, "evidence"), (check.validate_hunk_map, "paths"),
                  (check.validate_inherited_resolution, "resolutions"), (check.validate_port_hunks, "hunks"))
        for owner, field in owners:
            for value in (None, "", {}, 0, True, [None], [{}], [{"path": []}],
                          [{"hunk": "checker/analyze.ml#h1"}]):
                with self.subTest(owner=owner.__name__, row=repr(value)):
                    changed = copy.deepcopy(facts)
                    changed[field] = value
                    self.assertTrue(owner(changed, expected))
            with self.subTest(owner=owner.__name__, row="absent"):
                changed = copy.deepcopy(facts)
                del changed[field]
                self.assertTrue(owner(changed, expected))
        for path in ("checker/checkNames.mli", "dev/doc/critical-bugs.md"):
            with self.subTest(row="runtime-is-not-interface-or-prose", path=path):
                changed, wanted = copy.deepcopy(facts), copy.deepcopy(expected)
                for doc in (changed, wanted):
                    next(r for r in doc["evidence"] if r["path"] == path)["kind"] = "runtime"
                self.named_findings(check.validate_path_map(changed, wanted), path)
        prose = "dev/doc/critical-bugs.md"
        for state in ("absent", "empty", "wrong-type", "duplicate", "unreviewed", "empty-source", "empty-cases"):
            with self.subTest(row="sentence-review-" + state):
                changed = copy.deepcopy(facts)
                row = next(r for r in changed["evidence"] if r["path"] == prose)
                if state == "absent":
                    del row["sentences"]
                elif state in ("empty", "wrong-type"):
                    row["sentences"] = [] if state == "empty" else {}
                elif state == "duplicate":
                    row["sentences"].append(copy.deepcopy(row["sentences"][0]))
                else:
                    row["sentences"][0][{"unreviewed": "reviewed", "empty-source": "source",
                                         "empty-cases": "cases"}[state]] = False if state == "unreviewed" else ""
                self.named_findings(check.validate_path_map(changed, expected), prose)
        # A producer cannot erase a known G-only path from both its facts and its alleged oracle.
        path = "lib/objFile.ml"
        changed, wanted = copy.deepcopy(facts), copy.deepcopy(expected)
        changed["paths"] = [r for r in changed["paths"] if r["path"] != path]
        wanted["source_census"]["paths"] = copy.deepcopy(changed["paths"])
        self.named_findings(check.validate_hunk_map(changed, wanted), path)
        changed["evidence"] = [r for r in changed["evidence"] if r["path"] != path]
        changed["candidate_paths"].remove(path)
        wanted["evidence"] = copy.deepcopy(changed["evidence"])
        self.named_findings(check.validate_path_map(changed, wanted), path)

        for state in ("absent", "empty", "wrong-type", "unapproved", "wrong-bound-candidate"):
            with self.subTest(row="candidate-review-" + state):
                changed, wanted = copy.deepcopy(facts), copy.deepcopy(expected)
                if state == "absent":
                    changed.pop("review")
                elif state in ("empty", "wrong-type"):
                    changed["review"] = {} if state == "empty" else []
                elif state == "unapproved":
                    changed["review"]["approved"] = wanted["review"]["approved"] = False
                else:
                    changed["review"]["C"] = wanted["review"]["C"] = B
                self.named_findings(check.validate_port_hunks(changed, wanted), "review")
        extra = "checker/neutral_added.ml"
        changed, wanted = copy.deepcopy(facts), copy.deepcopy(expected)
        evidence = {"path": extra, "kind": "runtime", "entry": "INERT selected invocation",
                    "call_chain": "INERT concrete reader", "required": "INERT exact retained member"}
        for doc in (changed, wanted):
            doc["evidence"].append(copy.deepcopy(evidence))
            doc.setdefault("conflicts", list(expected["inherited"])).append(extra)
            doc.setdefault("harness_paths", list(HARNESS_PATHS)).append(extra)
        changed["candidate_paths"].append(extra)
        self.assertEqual(check.validate_path_map(changed, wanted), [])
        changed["evidence"].pop()
        self.named_findings(check.validate_path_map(changed, wanted), extra)

    def test_inherited_resolution_bytes(self):
        facts, expected = self.source_map_inputs()
        kinds = expected["inherited"]
        self.assertEqual(len(kinds), 24)
        self.assertEqual(collections.Counter(kinds.values()), {"EQ": 17, "ADAPT": 7})
        self.assertEqual(sorted(p for p, k in kinds.items() if k == "ADAPT"), list(ADAPT_PATHS))
        self.assertEqual(sorted(r["path"] for r in self.audited_map()["rows"] if r["inherited_conflict"]), sorted(kinds))
        check = self.check()
        self.assertEqual(dict(check.INHERITED_RESOLUTION), kinds)
        self.assertEqual(check.validate_inherited_resolution(facts, expected), [])
        o_blobs = self.ls_tree("derived/o-inherited-ls-tree.txt")
        for path, kind in kinds.items():
            for state in ("missing", "wrong-blob", "wrong-kind", "no-disposition", "no-review", "wrong-tree",
                          "wrong-parents", "wrong-hunks", "wrong-head", "wrong-candidate", "unapproved"):
                with self.subTest(path=path, row=state):
                    altered = copy.deepcopy(facts)
                    row = next(r for r in altered["resolutions"] if r["path"] == path)
                    if state == "missing":
                        altered["resolutions"].remove(row)
                    elif state == "wrong-blob":
                        # A genuine distinct O blob where O has the path; seven inherited paths are absent at O,
                        # so those use an explicitly inert wrong blob instead.
                        o_blob = o_blobs.get(path)
                        row["C_blob"] = (o_blob if o_blob is not None and o_blob != expected["resolution_blobs"][path]
                                         else "0" * 40)
                    elif state == "wrong-kind":
                        row["kind"] = "ADAPT" if kind == "EQ" else "EQ"
                    elif state == "no-disposition":
                        row["disposition"] = ""
                    elif state == "no-review":
                        row["review"] = None
                    elif state == "wrong-tree":
                        row["review"]["C_tree"] = "0" * 40
                    elif state == "wrong-parents":
                        row["review"]["C_parents"].reverse()
                    elif state == "wrong-head":
                        row["review"]["H"] = F
                    elif state == "wrong-candidate":
                        row["review"]["C"] = B
                    elif state == "unapproved":
                        row["review"]["approved"] = False
                    else:
                        row["review"]["hunk_ids"] = []
                    self.named_findings(check.validate_inherited_resolution(altered, expected), path)
        path = "kernel/inferCumulativity.ml"
        self.assertNotEqual(o_blobs[path], expected["B_blobs"][path])
        altered = copy.deepcopy(facts)
        next(r for r in altered["resolutions"] if r["path"] == path)["C_blob"] = o_blobs[path]
        self.named_findings(check.validate_inherited_resolution(altered, expected),
                            path, o_blobs[path], expected["B_blobs"][path])


        for state in ("duplicate", "extra"):
            with self.subTest(row="resolution-" + state):
                altered = copy.deepcopy(facts)
                extra = copy.deepcopy(altered["resolutions"][0])
                if state == "extra":
                    extra["path"] = "checker/unknown-resolution.ml"
                altered["resolutions"].append(extra)
                self.named_findings(check.validate_inherited_resolution(altered, expected), extra["path"])

    def test_port_hunk_correspondence(self):
        audited = self.audited_map()
        self.assertEqual((audited["B"], audited["F"]), (B, F))
        self.assertEqual(audited["distinct_path_count"], len(audited["rows"]))  # Preserve the base audit.
        facts, expected = self.source_map_inputs()
        check = self.check()
        self.assertEqual(check.validate_port_hunks(facts, expected), [])
        # Plan v40 lines 756,842: the required census is 97 kept + 2 dropped + 17 EQ inherited paths. A hunk
        # map whose facts and alleged oracle agree on BET-2469's O..F census alone is incomplete.
        f_only = self.fixture_json("derived/o-f-hunks.json")
        with self.subTest(row="F-only-hunk-census"):
            altered, wanted = copy.deepcopy(facts), copy.deepcopy(expected)
            altered["paths"] = copy.deepcopy(f_only["paths"])
            wanted["source_census"] = copy.deepcopy(f_only)
            self.named_findings(check.validate_hunk_map(altered, wanted),
                                "lib/objFile.ml", "checker/loadRefusal.ml", "kernel/subtyping.ml")
        for path in ("lib/objFile.ml", "checker/loadRefusal.ml", "kernel/subtyping.ml"):
            with self.subTest(row="combined-census-short", path=path):
                altered, wanted = copy.deepcopy(facts), copy.deepcopy(expected)
                altered["paths"] = [r for r in altered["paths"] if r["path"] != path]
                wanted["source_census"]["paths"] = [r for r in wanted["source_census"]["paths"] if r["path"] != path]
                self.named_findings(check.validate_hunk_map(altered, wanted), path)
        with self.subTest(row="F-only-port-correspondence"):
            altered, wanted = copy.deepcopy(facts), copy.deepcopy(expected)
            altered["hunks"] = [h for h in altered["hunks"] if not h["source"]["id"].startswith("G:")]
            wanted["target_hunks"] = copy.deepcopy(altered["hunks"])
            self.assertEqual(len(altered["hunks"]), sum(len(p["hunks"]) for p in f_only["paths"]))
            review = dict(altered["review"], hunk_ids=[h["source"]["id"] for h in altered["hunks"]],
                          target_sha256=sha256(json.dumps([h["target"] for h in altered["hunks"]],
                                                          sort_keys=True).encode()))
            altered["review"], wanted["review"] = review, copy.deepcopy(review)
            self.named_findings(check.validate_port_hunks(altered, wanted),
                                "G:lib/objFile.ml#h1", "G:checker/loadRefusal.ml#h1")
        with self.subTest(row="dropped-hunk-ported"):
            altered, wanted = copy.deepcopy(facts), copy.deepcopy(expected)
            for hunks in (altered["hunks"], wanted["target_hunks"]):
                for h in hunks:
                    if h["path"] in DROPPED_PATHS:
                        h["disposition"] = "ported"
                        h["target"] = {"path": h["path"], "start": h["source"]["new_start"],
                                       "count": h["source"]["new_count"], "body_sha256": "1" * 64}
            self.named_findings(check.validate_port_hunks(altered, wanted),
                                "G:checker/loadRefusal.ml#h1", "dropped-by-resolution")
        for i, hunk in enumerate(facts["hunks"]):
            for state in ("missing", "duplicate", "unexpected", "source-range", "source-bytes", "target-range",
                          "target-bytes", "unknown-disposition"):
                with self.subTest(hunk=hunk["source"]["id"], row=state):
                    altered = copy.deepcopy(facts)
                    row = altered["hunks"][i]
                    if state == "missing":
                        altered["hunks"].pop(i)
                    elif state == "duplicate":
                        altered["hunks"].append(copy.deepcopy(row))
                    elif state == "unexpected":
                        row["source"]["id"] = "checker/unknown.ml#h1"
                    elif state == "source-range":
                        row["source"]["new_start"] += 1
                    elif state == "source-bytes":
                        row["source"]["body_sha256"] = "0" * 64
                    elif state == "target-range":
                        if row["target"] is None:
                            row["target"] = {"start": 1}
                        else:
                            row["target"]["start"] += 1
                    elif state == "target-bytes":
                        if row["target"] is None:
                            row["target"] = {"body_sha256": "0" * 64}
                        else:
                            row["target"]["body_sha256"] = "0" * 64
                    else:
                        row["disposition"] = "unreviewed-unknown-kind"
                    self.named_findings(check.validate_port_hunks(altered, expected), hunk["source"]["id"])
        for field, wrong in (("H", F), ("C", B), ("C_tree", "0" * 40),
                             ("C_parents", list(reversed(expected["C_parents"]))),
                             ("hunk_ids", []), ("target_sha256", "0" * 64), ("approved", False)):
            with self.subTest(review=field):
                altered = copy.deepcopy(facts)
                altered["review"][field] = wrong
                self.named_findings(check.validate_port_hunks(altered, expected), field)
        for kind in ("claim-review", "build/API"):
            with self.subTest(row="runtime-mapped-only-to-" + kind):
                altered = copy.deepcopy(facts)
                next(r for r in altered["evidence"] if r["path"] == "checker/marshalScan.ml")["kind"] = kind
                self.named_findings(check.validate_port_hunks(altered, expected), "checker/marshalScan.ml", "runtime")


    # ================================================================== source mutants (plan 508-547)

    def test_mutant_inventory(self):
        kit = self.fixture_tsv("derived/kit-v7-mutants.tsv")
        kit_names = [r["mutant"] for r in kit]
        self.assertEqual(len(kit_names), 44)
        self.assertEqual(len(set(kit_names)), 44)
        plan = self.plan_mutants()
        crafted_names = [r["mutant"] for r in self.fixture_tsv("derived/kit-v17-mutants.tsv")]
        self.assertEqual((len(crafted_names), len(set(crafted_names)), len(plan)), (30, 30, 76))
        self.assertEqual(set(plan), set(kit_names) | set(PORT_MUTANTS) | set(crafted_names))
        literal = {i for i, _, _ in self.f_inventory()}
        literal.update("crafted/" + line.split("\t")[0] for line in
                       self.fixture_text("catalog/bet2483-kit-v17-inventory.tsv").splitlines())
        units = self.fixture_json("derived/kit-v17-unit-rows.json")
        literal.update("crafted/" + group + ":" + name for group, names in units.items() for name in names)
        sources = self.catalog_json("original-assertion-targets-v4.json")["rows"]
        refs = []
        for row in sources:
            expect = row["source_predicate"].get("expect")
            if row["issue"] == "BET-2483" and type(expect) is dict and any(
                    expect.get(field, "").startswith('Fatal Error: User error: Corrupted file ') and
                    ": library " in expect[field] for field in ("last", "worker")):
                refs.append("crafted/" + row["case_id"])
        self.assertEqual(plan["mu-w4-explain"], refs)
        self.assertNotIn("crafted/UT-w1:w1-index-block", plan["mu-w1"])
        self.assertIn("crafted/UT-w1:w1-index-block", plan["mu-w2-index"])
        self.assertNotIn("crafted/WK-1023-j2", plan["mu-w11"])
        self.assertNotIn("crafted/WK-1024-j2", plan["mu-w11"])
        self.assertIn("crafted/WK-1025-j2", plan["mu-w11"])
        for name, red in plan.items():
            self.assertEqual(len(red), len(set(red)), name)
            for cid in red:
                self.assertTrue(cid in literal or cid in NON_CYCLIC_RED, "%s: unknown required red %s" % (name, cid))
        self.assertEqual(plan["mu-w8-grey-black"][:31], expand_slashes(BEHAVIOR_31, "; "))
        self.assertEqual(len(plan["mu-w10-u1-rec"]), 14)
        self.assertEqual(len(plan["mu-w10-u1-depval"]), 13)
        self.assertEqual(len(plan["mu-w10-u3-chal"]), 6)
        check = self.check()
        bindings = check.MUTANT_BINDINGS
        self.assertEqual({group: list(names) for group, names in check.CRAFTED_UNIT_ROWS.items()}, units)
        self.assertTrue(callable(getattr(check, "crafted_unit_labels", None)), "missing shared unit-label derivation")
        self.assertEqual(check.crafted_unit_labels(),
                         [group + ":" + str(i) + ":" + name for group, names in units.items()
                          for i, name in enumerate(names)])
        self.assertEqual(sorted(bindings), sorted(plan))
        for name, red in plan.items():
            with self.subTest(mutant=name):
                self.assertEqual(sorted(bindings[name]["red"]), sorted(red))
                self.assertEqual(bindings[name]["kind"], "compile" if name in COMPILE_MUTANTS else "runtime")
        self.assertEqual(collections.Counter(row["kind"] for row in bindings.values()),
                         {"runtime": 75, "compile": 1})
        self.assertTrue(callable(getattr(check, "validate_mutant_inventory", None)), "missing mutant inventory owner")
        self.assertEqual(check.validate_mutant_inventory(bindings), [])
        for state in ("short", "extra", "substituted", "red-short", "red-extra", "red-duplicate", "wrong-kind"):
            with self.subTest(row=state):
                changed = copy.deepcopy(bindings)
                name = next(iter(changed))
                if state == "short":
                    changed.pop(name)
                elif state == "extra":
                    changed["mu-unknown"] = copy.deepcopy(changed[name])
                elif state == "substituted":
                    changed["mu-unknown"] = changed.pop(name)
                elif state == "red-short":
                    changed[name]["red"].pop()
                elif state == "red-extra":
                    changed[name]["red"].append("INERT/unknown")
                elif state == "red-duplicate":
                    changed[name]["red"].append(changed[name]["red"][0])
                else:
                    changed[name]["kind"] = "compile"
                self.named_findings(check.validate_mutant_inventory(changed), "mutant")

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
        with self.subTest(row="other-patch-bytes"):
            job = self.mutant_job(root / "other-patch")
            patch = job / "inputs" / "mu-w1-opaques.patch"
            patch.write_bytes(patch.read_bytes() + b"\n# INERT different patch identity\n")
            self.assertEqual(check.mutant_red_verdict("mu-w1-opaques", job, MUTANT_BASE)[0], "binding")
        kit_patches = {r["mutant"]: r["sha256"] for r in self.fixture_tsv("derived/kit-v7-mutants.tsv")}
        kit_patches.update({r["mutant"]: r["sha256"] for r in self.fixture_tsv("derived/kit-v17-mutants.tsv")})
        # Plan v40 lines 933-969: 44 kit-v7 + 2 port + 30 kit-v17 crafted identities. Exactly one, the
        # stock-signature consumer compile, is compile-red; the other 75 must build and fail behavior assertions.
        plan = self.plan_mutants()
        self.assertEqual(len(plan), 76)
        self.assertEqual({name: sorted(row["red"]) for name, row in check.MUTANT_BINDINGS.items()},
                         {name: sorted(red) for name, red in plan.items()})
        self.assertEqual(collections.Counter(row["kind"] for row in check.MUTANT_BINDINGS.values()),
                         {"runtime": 75, "compile": 1})

        def red_row(name, key, kind):
            return {"id": key, "status": "compile-failed" if kind == "compile" else "assertion-failed",
                    "failure_kind": "type-compatibility" if kind == "compile" else "behavior-assertion",
                    "assertion": "consumer-compile" if kind == "compile" else
                                 "guided-display" if name == "mu-port-votour-cycles" else "behavior",
                    "reason": "INERT labelled deciding assertion"}
        # Earlier over-broad selections from W labels, each refused even when facts agree with them.
        for name, wrong_key in (("mu-w1", "crafted/UT-w1:w1-index-block"), ("mu-w11", "crafted/WK-1023-j2"),
                                ("mu-w11", "crafted/WK-1024-j2"), ("mu-w9-catchall", "crafted/T7-sumpos-hdr-rec-j1"),
                                ("mu-w8", "crafted/S7-maxeof-sum-dep-j1")):
            with self.subTest(row="wrongly-selected-red", mutant=name, key=wrong_key):
                self.assertNotIn(wrong_key, plan[name])
                required = plan[name] + [wrong_key]
                expected = {"name": name, "head": "2" * 40, "patch_sha256": kit_patches[name], "kind": "runtime",
                            "required_red": required}
                facts = {"bindings": {"name": name, "head": "2" * 40, "patch_sha256": kit_patches[name]},
                         "stages": [{"name": stage, "status": "ok"} for stage in ("setup", "apply", "build")],
                         "results": [red_row(name, key, "runtime") for key in required]}
                self.named_findings(check.validate_mutant_red(facts, expected), "required red/kind", name)
        for name, required in self.plan_mutants().items():
            with self.subTest(mutant=name):
                compile_only = name == "mu-port-stock-signature"
                # Original kit patch hashes are authentic source identities, not adapted P2/C execution evidence.
                # The two not-yet-written port patch identities alone are explicitly INERT.
                patch_sha = kit_patches.get(name, sha256(("INERT P2 port patch " + name).encode()))
                expected = {"name": name, "head": "2" * 40, "patch_sha256": patch_sha,
                            "kind": "compile" if compile_only else "runtime", "required_red": list(required)}
                facts = {"description": "INERT required-red predicate input, not a mutant execution",
                         "bindings": {"name": name, "head": "2" * 40, "patch_sha256": patch_sha},
                         "stages": [{"name": stage, "status": "ok"} for stage in ("setup", "apply", "build")],
                         "results": [{"id": key, "status": "compile-failed" if compile_only else "assertion-failed",
                                      "failure_kind": "type-compatibility" if compile_only else "behavior-assertion",
                                      "assertion": "guided-display" if name == "mu-port-votour-cycles" else
                                                   "consumer-compile" if compile_only else "behavior",
                                      "reason": "INERT labelled deciding assertion"} for key in required]}
                self.assertEqual(check.validate_mutant_red(facts, expected), [])
                for field, wrong in (("name", "mu-unknown"), ("head", B), ("patch_sha256", "0" * 64)):
                    with self.subTest(binding=field):
                        altered = copy.deepcopy(facts)
                        altered["bindings"][field] = wrong
                        self.named_findings(check.validate_mutant_red(altered, expected), "binding", field)
                for stage in ("setup", "apply", "build"):
                    with self.subTest(stage=stage):
                        altered = copy.deepcopy(facts)
                        next(s for s in altered["stages"] if s["name"] == stage)["status"] = "failed"
                        self.named_findings(check.validate_mutant_red(altered, expected), "setup", stage)
                for i, key in enumerate(required):
                    for state in ("passed", "not-run", "setup-failed", "missing", "duplicate", "substituted",
                                  "wrong-failure-kind"):
                        with self.subTest(required=key, state=state):
                            altered = copy.deepcopy(facts)
                            row = altered["results"][i]
                            if state == "missing":
                                altered["results"].pop(i)
                            elif state == "duplicate":
                                altered["results"].append(copy.deepcopy(row))
                            elif state == "substituted":
                                row["id"] = "INERT/unexpected-case"
                            elif state == "wrong-failure-kind":
                                row["status"] = "compile-failed"
                                row["failure_kind"] = "missing-dependency" if compile_only else "compile-error"
                            else:
                                row["status"] = state
                            self.named_findings(check.validate_mutant_red(altered, expected), key)
                for state in ("red-short", "red-extra", "red-substituted", "wrong-kind"):
                    with self.subTest(expected_contract=state):
                        wrong = copy.deepcopy(expected)
                        if state == "red-short":
                            wrong["required_red"].pop()
                        elif state == "red-extra":
                            wrong["required_red"].append("INERT/unselected-case")
                        elif state == "red-substituted":
                            wrong["required_red"][-1] = "INERT/unselected-case"
                        else:
                            wrong["kind"] = "runtime" if compile_only else "compile"
                        altered = copy.deepcopy(facts)
                        altered["results"] = [red_row(name, key, wrong["kind"]) for key in wrong["required_red"]]
                        self.named_findings(check.validate_mutant_red(altered, wrong), "required red/kind", name)
                if compile_only:
                    self.assertEqual(required, ["EXT/compile", "UT10"])
                    for i, key in enumerate(required):
                        for fault in ("missing-tool", "missing-dependency"):
                            with self.subTest(required=key, setup=fault):
                                altered = copy.deepcopy(facts)
                                altered["results"][i]["failure_kind"] = fault
                                self.named_findings(check.validate_mutant_red(altered, expected), key, "setup")
                elif name == "mu-port-votour-cycles":
                    altered = copy.deepcopy(facts)
                    altered["results"][0]["assertion"] = "unrelated-startup-exit"
                    self.named_findings(check.validate_mutant_red(altered, expected), "VOTOUR/cyclic-summary")

    def votour_mutant_capture(self, check, state="red"):
        """INERT native transports/objects; no compiler, forger or guided utility executes."""
        capture = self.inert_capture(check, "votour-mutant",
                                     b"FAIL VOTOUR/cyclic-summary: guided summary display missing\n",
                                     ["inert-transport", "guided-summary-assertion"], 1)
        compiler, utility, interpreter = "/neutral/bin/rocq", "/neutral/bin/votour", "/neutral/bin/ocaml"
        source, honest, cyclic = "/neutral/src/X.v", "/neutral/src/X.vo", "/neutral/cyclic/X.vo"
        stdin = "/neutral/votour.stdin"
        forger = "/neutral/test-suite/misc/rocqchk_cyclic/forge.ml"
        helper = "/neutral/test-suite/misc/rocqchk_forge_lib.ml"
        capture["bindings"] = {"binary_sha256": {"rocq": "3" * 64, "votour": "4" * 64}}
        capture["inputs"] = {source: (TEST_SUITE / "misc/rocqchk_cyclic/src/X.v").read_bytes(),
                             forger: (TEST_SUITE / "misc/rocqchk_cyclic/forge.ml").read_bytes(),
                             helper: (TEST_SUITE / "misc/rocqchk_forge_lib.ml").read_bytes(),
                             stdin: b"1\nx\n" if state != "wrong-segment" else b"0\nx\n"}
        capture["record"]["inputs"] = {path: sha256(data) for path, data in capture["inputs"].items()}
        capture["record"]["inputs"].update({compiler: "3" * 64, utility: "4" * 64, interpreter: "5" * 64})
        capture["record"]["inputs_after"] = dict(capture["record"]["inputs"])
        honest_bytes, cyclic_bytes = b"INERT compiled object", b"INERT m6 object"

        def attach(stage, argv, text, code, inputs, produced=None):
            prefix = "votour-" + stage
            dest = self.transport(capture["directory"] / prefix, text, exit_code=code, argv=argv, inputs=inputs)
            doc = json.loads((dest / "record.json").read_text())
            order = {"compile": 0, "forge": 2, "guided": 4}[stage]
            doc.update(cwd="/neutral/test-suite", started="2000-01-01T00:00:0%d+00:00" % order,
                       finished="2000-01-01T00:00:0%d+00:00" % (order + 1))
            if produced is not None:
                (dest / "X.vo").write_bytes(produced)
                doc["files"]["X.vo"] = {"path": str(dest / "X.vo"), "bytes": len(produced), "sha256": sha256(produced)}
            (dest / "record.json").write_text(json.dumps(doc))
            for path in dest.iterdir():
                raw = path.read_bytes()
                name = prefix + "/" + path.name
                capture["outputs"][name] = raw
                capture["record"]["files"][name] = {"path": str(path), "bytes": len(raw), "sha256": sha256(raw)}

        inputs = capture["record"]["inputs"]
        attach("compile", [compiler, "c", "-native-compiler", "no", "-R", "/neutral/src", "T", source],
               b"fixture compile failed\n" if state == "fixture-compile-failed" else b"",
               1 if state == "fixture-compile-failed" else 0, {compiler: inputs[compiler], source: inputs[source]}, honest_bytes)
        forge_text = ("verified m6: " + cyclic +
                      ": md_info (summary field 3, Any) is a block whose one field is the block itself\n").encode()
        if state == "wrong-readback":
            forge_text = b"verified m5: INERT non-cyclic fixture\n"
        attach("forge", [interpreter, "misc/rocqchk_cyclic/forge.ml", "summary", "m6", honest, cyclic],
               forge_text, 1 if state == "forge-failed" else 0,
               {interpreter: inputs[interpreter], forger: inputs[forger], helper: inputs[helper],
                honest: sha256(honest_bytes) if state != "broken-object-chain" else "0" * 64}, cyclic_bytes)
        if state != "missing-guided":
            prelude = (b"\nWelcome to votour !\nEnjoy your guided tour of a Rocq .vo or .vi file\n"
                       b"Object sizes are in words (64 bits)\nInput h for help\n\n"
                       b"File format: 1\nThe file has 2 segments, choose the one to visit:\n"
                       b"  0: library, starting at byte 8 (size 2w)\n"
                       b"  1: summary, starting at byte 16 (size 8w)\n# ")
            ending = b"Fatal error: exception Coq_checklib.MarshalScan.Load_refused(_)\n"
            code = 2
            if state == "wrong-assertion":
                ending, code = b"FAIL VOTOUR/cyclic-summary: unrelated startup assertion\n", 1
            elif state == "plain-pass":
                ending, code = b"\nDepth 0 Pos  Context \n-------------\nHere: summary (size 8w), 5 children\nGoodbye!\n", 0
            elif state == "startup-only":
                prelude, ending, code = prelude.split(b"File format:")[0], b"Goodbye!\n", 0
            argv = ["bash", "-c", 'exec "$1" "$2" < "$3"', "_", utility, cyclic, stdin]
            if state == "wrong-invocation":
                argv[4] = "/neutral/bin/rocqchk"
            attach("guided", argv, prelude + ending, code,
                   {utility: inputs[utility], cyclic: sha256(cyclic_bytes), stdin: inputs[stdin]})
        return capture

    def test_votour_mutant_native_assertion(self):
        check = self.check()
        key = "VOTOUR/cyclic-summary"
        # A FAIL label is not proof that fixture setup or the guided display ran.
        for code in (0, 1):
            raw = self.inert_capture(check, "votour-setup-label",
                                    b"FAIL VOTOUR/cyclic-summary: fixture compile failed\n",
                                    ["inert-transport", "setup-only"], code)
            self.assertFalse(check.mutant_assertion_red(key, raw))
        self.assertTrue(check.mutant_assertion_red(key, self.votour_mutant_capture(check)))
        for state in ("fixture-compile-failed", "forge-failed", "wrong-readback", "broken-object-chain",
                      "missing-guided", "wrong-invocation", "wrong-segment", "startup-only",
                      "wrong-assertion", "plain-pass"):
            with self.subTest(row=state):
                self.assertFalse(check.mutant_assertion_red(key, self.votour_mutant_capture(check, state)))

    def test_crafted_unit_roster_derivation(self):
        check = self.check()
        # INERT dependency control: both normal and mutant judgments derive counts/labels from one roster.
        # Production always loads the complete authenticated seven-group/81-row fixture.
        with mock.patch.object(check, "CRAFTED_UNIT_ROWS", {"UT-namelen": ["zero"]}):
            passed = "TEST SUCCEEDED: UT-namelen:0:zero\n*** Ran 1 tests, with 1 successes and 0 failures ***\n"
            failed = "TEST FAILED: UT-namelen:0:zero (INERT assertion)\n*** Ran 1 tests, with 0 successes and 1 failures ***\n"
            self.assertEqual(check.crafted_unit_names("UT-namelen"), ["zero"])
            self.assertEqual(check.crafted_unit_findings("UT-namelen", passed, 0), [])
            capture = self.inert_capture(check, "derived-unit", failed.encode(), ["make", "unit-tests/lib/objFile_test.ml.log"])
            self.assertTrue(check.mutant_assertion_red("crafted/UT-namelen:zero", capture))
            for text in (passed.replace("Ran 1", "Ran 81"), passed.replace(":0:zero", ":1:zero")):
                self.assertTrue(check.crafted_unit_findings("UT-namelen", text, 0))

    def test_mutant_native_assertions(self):
        check = self.check()
        self.assertTrue(callable(getattr(check, "mutant_assertion_red", None)), "missing native mutant red owner")
        group, name = "UT-namelen", "left+1"
        labels = [g + ":" + str(i) + ":" + n for g, names in check.CRAFTED_UNIT_ROWS.items()
                  for i, n in enumerate(names)]
        chosen = group + ":" + str(check.CRAFTED_UNIT_ROWS[group].index(name)) + ":" + name
        lines = [("TEST FAILED: " + label + " (INERT intended assertion)" if label == chosen else
                  "TEST SUCCEEDED: " + label) for label in labels]
        text = "\n".join(lines + ["*** Ran 81 tests, with 80 successes and 1 failures ***"]) + "\n"
        capture = self.inert_capture(check, "unit", text.encode(), ["make", "unit-tests/lib/objFile_test.ml.log"])
        key = "crafted/" + group + ":" + name
        self.assertTrue(check.mutant_assertion_red(key, capture))
        retained = copy.deepcopy(capture)
        retained["stdout"], retained["stderr"] = b"", b""
        retained.setdefault("outputs", {})["unit-tests/lib/objFile_test.ml.log"] = text.encode()
        self.assertTrue(check.mutant_assertion_red(key, retained))
        self.assertEqual(check._mutant_assertion_text(key, retained), text)
        for state in ("empty", "missing", "duplicate", "unknown", "passed", "bad-summary", "setup-exit"):
            with self.subTest(row=state):
                altered = copy.deepcopy(capture)
                changed = text
                if state == "empty":
                    changed = ""
                elif state == "missing":
                    changed = changed.replace("TEST FAILED: " + chosen + " (INERT intended assertion)\n", "")
                elif state == "duplicate":
                    changed += "TEST FAILED: " + chosen + " (INERT intended assertion)\n"
                elif state == "unknown":
                    changed = changed.replace(chosen, "UT-namelen:3:unknown")
                elif state == "passed":
                    changed = changed.replace("TEST FAILED: " + chosen + " (INERT intended assertion)",
                                              "TEST SUCCEEDED: " + chosen)
                elif state == "bad-summary":
                    changed = changed.replace("80 successes", "81 successes")
                else:
                    altered["record"]["exit"] = 127
                altered["stdout"], altered["stderr"] = changed.encode(), b""
                self.assertFalse(check.mutant_assertion_red(key, altered))
        # Strict synthetic sidecars for one native crafted assertion. No successful execution is implied.
        captured = self.crafted_native_capture(check, "candidate")
        captured["record"]["exit"] = 1
        captured["purpose"] = "mutant-assertion"
        cid, root = "O1-empty-j1", "out/crafted/"
        captured["outputs"][root + cid + ".out"] = b"INERT wrong diagnostic\n"
        summary = json.loads(captured["outputs"][root + "summary.json"])
        next(row for row in summary["rows"] if row["id"] == cid).update(
            outcome="fail", reasons=["INERT intended assertion"])
        summary["counts"].update(behavior_failures=1, ok=0)
        captured["outputs"][root + "summary.json"] = json.dumps(summary).encode()
        self.assertTrue(check.mutant_assertion_red("crafted/" + cid, captured))
        for state in ("missing-argv", "missing-status", "setup-exit", "missing-raw"):
            with self.subTest(row="crafted-prerequisite-" + state):
                altered = copy.deepcopy(captured)
                if state == "setup-exit":
                    altered["record"]["exit"] = 127
                else:
                    suffix = {"missing-argv": ".argv.json", "missing-status": ".status.json",
                              "missing-raw": ".out"}[state]
                    altered["outputs"].pop(root + cid + suffix)
                self.assertFalse(check.mutant_assertion_red("crafted/" + cid, altered))
        for state in ("missing", "empty", "summary-only"):
            with self.subTest(row="crafted-native-" + state):
                raw = b"" if state != "summary-only" else b"FAIL O1-empty-j1 (path W1): INERT assertion\n"
                altered = self.inert_capture(check, "crafted", raw, ["bash", "misc/rocqchk_crafted.sh"])
                if state == "missing":
                    altered.pop("outputs", None)
                self.assertFalse(check.mutant_assertion_red("crafted/O1-empty-j1", altered))

    # ================================================================== k2 content and carriage (220-290, 685-699)

    def named_findings(self, findings, *needles):
        self.assertTrue(findings, "a planted fault was accepted")
        for needle in needles:
            self.assertTrue(any(needle in str(f) for f in findings), (needle, findings))

    def historical_audit(self):
        """Derive every exact tuple from authenticated source bytes, with no prefix/count-only allowance."""
        raw = self.fixture_bytes("audit/historical-object-gap-v1.json")
        self.assertEqual(sha256(raw), "6b7a72ca9ab25078274d22988ff155606147346832c41207099f300b89d18a09")
        report = json.loads(raw)
        problems = report["problems"]
        drift = [f for f in report["findings"] if f["kind"] == "release-drift"]
        self.assertEqual((len(problems), len(drift)), (39, 39))
        self.assertTrue(all(n == 1 for n in collections.Counter(problems).values()))
        self.assertTrue(all(n == 1 for n in collections.Counter(json.dumps(f, sort_keys=True) for f in drift).values()))
        entries = []
        for problem in problems:
            match = re.fullmatch(
                r"could not compare publish remote (\S+) at ([0-9a-f]+) with its recorded writes: "
                r"could not resolve revision `([0-9a-f]{40})`: Revision `\3` doesn't exist", problem)
            self.assertIsNotNone(match, problem)
            branch, published, missing = match.groups()
            subject = {"bookmark": {"Remote": {"branch": branch, "remote": "release"}}}
            matches = [f for f in drift if f["subject"] == subject and re.fullmatch(
                re.escape("publish remote %s is at %s but its newest recorded " % (branch, published)) +
                r"(?:cut|edit)" + re.escape(" names " + missing[:12]), f["detail"])]
            self.assertEqual(len(matches), 1, (problem, matches))
            entries.append({"branch": branch, "published_identifier": published, "missing_sha": missing,
                            "problem": problem, "finding": copy.deepcopy(matches[0])})
        tuples = [(e["branch"], e["published_identifier"], e["missing_sha"]) for e in entries]
        self.assertTrue(all(n == 1 for n in collections.Counter(tuples).values()))
        self.assertEqual(collections.Counter(json.dumps(e["finding"], sort_keys=True) for e in entries),
                         collections.Counter(json.dumps(f, sort_keys=True) for f in drift))
        return report, entries

    def audit_expected(self):
        _, entries = self.historical_audit()
        return {"historical_source_sha256": "6b7a72ca9ab25078274d22988ff155606147346832c41207099f300b89d18a09",
                "historical_entries": entries,
                "protected": {"branches": ["release/9.2/2026-12-08-speed-8.1.4", "bet-2522/base", "legion/BET-2522"],
                              "commits": [B, "2" * 40], "pull_requests": [999]},
                "tool_sha256": "343e583d4af642f9af819b0311fb40824b51cf03205b114fab3e245c46765a93"}

    def audit_facts(self):
        report, _ = self.historical_audit()
        # Native exit 3: Main's retained proper-shell result, "Auditing before pushing member branch".
        # No historical record.py envelope existed, and none is manufactured here.
        return {"argv": ["knives", "audit", "rocq", "--json"], "native_exit": 3, "completed": True,
                "read_state": "ok", "operational_errors": [], "github_reconciliation": "complete",
                "tool_sha256": "343e583d4af642f9af819b0311fb40824b51cf03205b114fab3e245c46765a93",
                "report": report, "unexplained": [], "false_parent_lines": [],
                "resolution_guard": {"unconflicted_edits": []}}

    def expected_bindings(self):
        """Independent, fixed unit-test expectations; never read from the facts under test."""
        parents = self.fixture_text("baseline-carriage/parents.txt").splitlines()
        return {**self.composition_inputs()[1], "whole_suite_receipt": self.full_suite_inputs()[1]["whole_suite_receipt"],
                "audit": self.audit_expected(), "B": B, "F": F, "H": "1" * 40, "C": "2" * 40, "M": "3" * 40, "A": "4" * 40,
                "C_tree": "5" * 40, "I": "sha256:" + "6" * 64,
                "B_parents": parents, "C_parents": parents + ["1" * 40],
                "source_paths": self.source_paths(),
                "ledger_owner_session": "inert-ledger-owner", "tree_session": "inert-tree-session",
                "k3_tester_session": "inert-k3-tester",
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

    def inert_facts(self, name):
        """In-memory core inputs only: never a measured bundle or a CLI-readable evidence format."""
        h, c, m, a, tree, image = "1" * 40, "2" * 40, "3" * 40, "4" * 40, "5" * 40, "sha256:" + "6" * 64
        parents = self.fixture_text("baseline-carriage/parents.txt").splitlines()
        data = {"description": "INERT typed core input; not release evidence",
                "B": B, "H": h, "C": c, "C_tree": tree, "C_parents": parents + [h],
                "F": F, "M": m, "A": a, "I": image,
                "items": [{"id": "%s/%d" % (name, i)} for i in range(1, {"k2": 10, "k3": 8, "k4": 3}[name])]}
        # INERT served-model envelope shape (requested/served/fallback); no actual review is claimed.
        review = {"head": h, "candidate": c, "tree": tree, "parents": parents + [h], "verdict": "pass",
                  "author_family": "openai", "served_model": "openai/gpt-6.1-sol-flex",
                  "completion_envelope": {"requested": "openai/gpt-6.1-sol-flex", "served": "openai/gpt-6.1-sol-flex",
                                          "fallback": False},
                  "ports": [F, G], "release_resolution": list(range(1, 7)),
                  "implementer_family": "anthropic", "open_blockers": 0, "session": "inert-reviewer"}
        baseline = self.baseline_roster()
        audit = self.own_lines()
        paired, reports = [], self.baseline_reports()
        for row, member in zip(baseline["parents"], audit["audit"]["members"]):
            paired.append({"member": row["parent"], "target": c, "target_tree": tree,
                           "ordered_parents": parents + [h],
                           "text": self.inert_carriage_report(reports[row["parent"]]["text"], row["parent"], c,
                                                              INERT_RELEASE),
                           "exit": row["carries"]["exit"], "fork_point": member["fork_point"],
                           "witnesses": {k: member[k] for k in ("lost", "held_by_words")},
                           "disposition": dict(review, parent=row["parent"], baseline=B,
                                               kind="inherited-content", witnesses=copy.deepcopy(member))})
        audited_paths = {row["path"]: row for row in self.audited_map()["rows"]}
        data.update(
            baseline_content={"B": B, "direct_read": True, "comparison_base": O, "censuses": [
                {"original": F, "source_paths": self.source_paths(), "dropped_paths": [],
                 "blob_census": self.ls_tree("baseline-content/source-ls-tree.txt")},
                {"original": G, "source_paths": self.g_source_paths(), "dropped_paths": list(DROPPED_PATHS),
                 "blob_census": self.ls_tree("baseline-content/source-g-ls-tree.txt")}]},
            dependencies={"subject": "legion/BET-2522", "requirements": [
                "bet-895/member/compare-bet1269-bet1291-bet1356-bet60-bet1505-bet895-bet1602-merge9",
                "9.2/record-timeouts", "9.2/upstream-22408", "bet-895/member/private-include-2",
                "9.2/flat/refused-include-parameter-name", "bet-895/pin/bet1893-7dde1ee1",
                "bet-895/pin/bet1892-94eb6a87", "bet-1269/member/crafted-vo-fixes"]},
            provenance={"subject": "legion/BET-2522", "kind": "note", "anchor": h, "originals": [F, G],
                        "evidence": [h, F, G], "hunk_maps": self.inert_hunk_maps(audited_paths),
                        "release_resolution": [{"item": i, "plan_sha256": RESOLUTION_PLAN_SHA256,
                                                "evidence": "INERT reviewed release-resolution item %d" % i}
                                               for i in range(1, 7)],
                        "legacy_exclusions": {original: {"base": O, "paths": ["kernel/indmerge.ml", "kernel/indmerge.mli"]}
                                              for original in (F, G)},
                        "sole_active_member": h, "exclusions": [F, G],
                        "untouched": ["bet-2469/base", F, "bet-2483/base", G], "review": review},
            flat_parents={"baseline": parents, "candidate": parents + [h], "new_ports": [h]},
            switch_exclusion={"files": {"kernel/indmerge.ml": None, "kernel/indmerge.mli": None},
                              "restored_calls": []},
            carriage={"tool": baseline["tool"], "baseline": {"target": B, "roster": baseline,
                      "reports": self.baseline_reports(), "audit": audit},
                      "candidate": {"target": c, "reports": paired,
                                    "verify_audits": [{"id": "candidate/verify", "target": c}]},
                      "new_ports": [{"member": h, "text": self.inert_carriage_report(
                          self.native_carries("K2-carries-c8b")[0], h, c, INERT_RELEASE), "exit": 0}],
                      "original_probes": [{"member": F, "text": self.inert_carriage_report(
                          self.native_carries("K4-carries-f89-final")[0], F, c, INERT_RELEASE), "exit": 1}]},
            audit=self.audit_facts(),
            cross_family_review=review,
            comparison=dict(review, owner_session="inert-ledger-owner", consumer_head="8" * 40,
                            consumer_binary_sha256="9" * 64, decisions=["scanner object reread changed"]),
            # Root R3 is the separately staged v61 run with its explicit provenance-owner input; v60 serves the rest.
            parent_readers=[{"name": "k%d" % n, "head": h, "reader_sha256": V61_SHA256 if n == 3 else V60_SHA256,
                             "exit": 0, "verdict": "PASS", "owner_session": "inert-ledger-owner",
                             "argv": ["python3", "bet790_reads_r3_v61.py" if n == 3 else "bet790_reads.py", "k%d" % n,
                                      "--head", h] + (["--owner-sessions", "owner-sessions.txt"] if n in (2, 3) else [])
                                     + (["--provenance-owner-sessions", "r3-provenance-owner-sessions.txt"] if n == 3 else []),
                             **({"provenance_owners_sha256": R3_OWNERS_SHA256} if n == 3 else {})}
                            for n in range(1, 6)])
        forge = self.fixture_text("baseline-content/B/test-suite/misc/rocqchk-private-include/forge.ml")
        data["no_restored_defect"] = {"forge_baseline": forge, "forge_candidate": forge,
                                      "indmerge_files": {"kernel/indmerge.ml": None, "kernel/indmerge.mli": None}}
        before, after = self.publication_records(published=True, production=True)
        data["publication"] = {"before": before, "after": after}
        data["published_identity"] = {"commit": a, "tree": tree, "parents": parents + [h],
                                      "verification": {"verified": True}, "branch_target": a,
                                      "tag_target": a, "tag_type": "tag", "tag_signature": "unsigned"}
        # INERT accepted-C publication evidence: the C/tree/ordered parents bound by the selected S_acc receipt.
        data["accepted_c"] = {"C": c, "C_tree": tree, "C_parents": parents + [h],
                              "whole_suite_receipt": self.full_suite_inputs()[1]["whole_suite_receipt"]}
        data["pointer"] = {"child_writes": [], "later_writes": [{"owner": "BET-2240", "target": a}]}
        fields = {"A": a, "H": h, "C": c, "tag": "bet/inert-unit-release", "diff": "inert diff receipt",
                  "carriage": "inert paired report receipt", "provenance": "inert notch receipt"}
        data["handoff"] = dict(fields, issue="BET-2240", mentions=["BET-2240:architect", "BET-790:architect"])
        data["reconciliation"] = self.reconciliation_notices()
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
            data["delivery"] = {"rows": rows, "table_id": TABLE_ID,
                "document": {"issue": "BET-783", "artifact": "spec", "version": 1268,
                             "snapshot_sha256": REGISTER_SHA256},
                "reader_sha256": K7_SHA256, "delivery_input_sha256": DELIVERY_SHA256,
                "children": ["BET-2469", "BET-2483", "BET-2522"],
                "children_bytes": "BET-2469\nBET-2483\nBET-2522\n",
                "sessions_source": "BET-790 record.architect.session", "session": "inert-tree-session",
                "reader_result": {"exit": 0, "verdict": "PASS"},
                # Expected gh pr-list bindings: PR26/PR27 are the originals; 999 is an INERT future port number.
                "body_reads": [{"child": child, "repo": "sjawhar/rocq", "headRefName": "legion/" + child,
                                "number": number} for child, number in
                               (("BET-2469", 26), ("BET-2483", 27), ("BET-2522", 999))]}
        if name == "k2":
            data.update(self.composition_inputs()[0])
            data["composition_applicability"]["whole_suite_receipt"] = self.full_suite_inputs()[1]["whole_suite_receipt"]
            # Item 8: the review binds the same immutable inputs as the independent applicability judgment.
            judgment = data["composition_applicability"]
            review.update({field: copy.deepcopy(judgment[field]) for field in (
                "source_sha256", "tests_sha256", "tests_generation", "binary_sha256", "whole_suite_receipt",
                "assertion_mapping", "expanded_rosters")})
        return data


    def core_controls(self, name, cases, facts=None, expected=None, owner=None):
        """The real pure plant helper and owners; no inert state ever crosses the raw-file boundary."""
        check = self.check()
        facts = self.inert_facts(name) if facts is None else facts
        expected = self.expected_bindings() if expected is None else expected
        original = copy.deepcopy(facts)
        for case in cases:
            with self.subTest(row=case):
                altered = check.plant_fault(name, case, facts, expected)
                self.assertEqual(facts, original, "plant_fault modified its input")
                self.assertNotEqual(altered, facts, "plant_fault planted no fault")
                findings = (getattr(check, owner)(altered, expected) if owner else
                            check.validate_evidence_facts(name, altered, expected))
                self.named_findings(findings, CONTROL_FINDINGS.get(case, case))

    def core_rule(self, name, owner, cases=()):
        check = self.check()
        facts, expected = self.inert_facts(name), self.expected_bindings()
        with self.subTest(row="in-memory-core-input"):
            self.assertEqual(getattr(check, owner)(facts, expected), [])
        self.core_controls(name, cases, facts=facts, expected=expected, owner=owner)

    def raw_required_record_state(self, check, state, run=None):
        """Plant raw-reader faults in authentic streams; never an inert complete bundle."""
        run = self.capture_run("preedit/x5-k2", self.tmpdir() / "reader") if run is None else Path(run)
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

    # The three captured native report classes the carriage matrix mutates: (fixture, queried member, exit).
    NATIVE_BASES = {"pos": ("K2-carries-c8b", "c8bc272b6516aa17eb8606b63ae1ecdcbe64cf93", "carried-exact", 0),
                    "met": ("K3-carries-41c", "41c0230962e76ac0a36f998c1c023fc959ba2544", "merged-then-edited", 3),
                    "dia": ("K4-carries-f89-final", F, "conflicted", 1)}

    # Plan v40's measured knives v6.1.24 binary. Unit transports below describe this measurement synthetically;
    # they retain no downloaded executable and claim no actual knives invocation.
    KNIVES_BINARY_SHA256 = "343e583d4af642f9af819b0311fb40824b51cf03205b114fab3e245c46765a93"
    KNIVES_EXECUTABLE = "/neutral/tools/knives"

    def inert_carriage_capture(self, check, name, stdout, argv, exit_code=0):
        """INERT recorder envelope: an absolute knives argv plus that executable's pre/post input digest.

        Production load_bundle verifies every retained input against these measured digests. This unit fixture
        tests the reader's digest/argv join, not executable bytes or a measured release report.
        """
        argv = [self.KNIVES_EXECUTABLE] + list(argv[1:])
        run = self.transport(self.tmpdir() / name, stdout, b"", exit_code, argv,
                             inputs={self.KNIVES_EXECUTABLE: self.KNIVES_BINARY_SHA256})
        return check.capture_from_record(run)

    def g_source_paths(self):
        return [row["path"] for row in self.fixture_json("derived/o-g-hunks.json")["paths"]]

    @staticmethod
    def native_variant(text, change):
        """A changed copy of one native --carries report (an INERT mutation, never a measured report)."""
        record = json.loads(text)
        change(record)
        return json.dumps(record, indent=2) + "\n"

    def inert_carriage_report(self, text, member, target, name):
        """INERT rebinding of an authentic native --carries report to another queried member and target.

        Only revision, the check's target name/commit and evidence naming the old member or target change; role,
        notes, problems, edited_since and verdict keep their captured values. Never a measured C report."""
        def rebind(record):
            check = record["checks"][0]
            if check["evidence"] == record["revision"].split(" ")[0]:
                check["evidence"] = member
            elif check["evidence"] == check["commit"]:
                check["evidence"] = target
            record["revision"] = member + " @ " + member[:12]
            check.update(target=name, commit=target)
        return self.native_variant(text, rebind)

    def inert_hunk_maps(self, audited_paths):
        """Strict synthetic per-original hunk maps of the plan's declared notch record; G's two loadRefusal paths are
        dropped by release-resolution item 1. Not a reviewed H correspondence."""
        maps = {}
        for original, rel in ((F, "derived/o-f-hunks.json"), (G, "derived/o-g-hunks.json")):
            maps[original] = {}
            for row in self.fixture_json(rel)["paths"]:
                path, dropped = row["path"], row["path"] in DROPPED_PATHS
                maps[original][path] = {"original": original, "comparison_base": O, "target": None if dropped else path,
                                        "disposition": "dropped-by-resolution" if dropped else "ported",
                                        "evidence": audited_paths.get(path, "INERT reviewed hunk correspondence " + path)}
        return maps

    def k2_release_header(self, c_parents=None, **changes):
        """The INERT independent k2 request of test_audit_and_resolution_guard's live subcase."""
        independent = self.expected_bindings()
        del independent["audit"]
        if c_parents is not None:
            independent["C_parents"] = list(c_parents)
        independent.update(changes)
        release = {"B": B, "B_tree": BT, "H": independent["H"], "C": independent["C"],
                   "C_tree": independent["C_tree"], "C_parents": independent["C_parents"]}
        independent["consumer_base"] = CONSUMER_BASE
        independent["consumer_runtime"] = {
            stage: {"consumer_sha": independent["consumer_base" if stage == "baseline" else "consumer_head"],
                    "harness_sha256": "d" * 64, "binary_sha256_by_group": self.consumer_group_binaries()}
            for stage in ("baseline", "repair")}
        return {"B": B, "B_tree": BT, "check": "k2", "scope": "release",
                "identities": {"release": release}, "expected": independent}

    def native_carriage_roots(self, check, facts, expected):
        """INERT raw roots around the inert k2 carriage: real B report bytes, rebound C/H/probe reports, and the
        real K5 --verify object at B and rebound to C. Transports are local envelopes, not observed executions."""
        c, h = expected["C"], expected["H"]
        carriage = facts["carriage"]
        def members(name, *args):
            return ["knives", "release", "--repo", "rocq", "--series", "9.2", "members", name] + list(args)
        captures, raw = {}, {"baseline_reports": {}, "candidate_reports": {}}
        for role, name, target in (("baseline", BASELINE_RELEASE, B), ("candidate", INERT_RELEASE, c)):
            verify = dict(carriage["baseline"]["audit"], commit=target)
            captures[role + "-verify"] = self.inert_capture(check, role + "-verify", json.dumps(verify).encode(),
                                                            members(name, "--verify", "--json"))
            raw[role + "_verify"] = role + "-verify"
        for parent, report in carriage["baseline"]["reports"].items():
            captures["b-" + parent] = self.inert_carriage_capture(check, "b-" + parent, report["text"].encode(),
                members(BASELINE_RELEASE, "--carries", parent, "--json"), report["exit"])
            raw["baseline_reports"][parent] = "b-" + parent
        for row in carriage["candidate"]["reports"]:
            captures["c-" + row["member"]] = self.inert_carriage_capture(check, "c-" + row["member"], row["text"].encode(),
                members(INERT_RELEASE, "--carries", row["member"], "--json"), row["exit"])
            raw["candidate_reports"][row["member"]] = "c-" + row["member"]
        port = carriage["new_ports"][0]
        captures["port"] = self.inert_carriage_capture(check, "port", port["text"].encode(),
                                              members(INERT_RELEASE, "--carries", h, "--json"), port["exit"])
        raw["port_report"] = "port"
        raw["original_probes"] = {}
        for probe in carriage["original_probes"]:
            captures["probe-" + probe["member"]] = self.inert_carriage_capture(check, "probe-" + probe["member"],
                probe["text"].encode(), members(INERT_RELEASE, "--carries", probe["member"], "--json"), probe["exit"])
            raw["original_probes"][probe["member"]] = "probe-" + probe["member"]
        return raw, captures

    def native_matrix(self):
        """The shared plan v40 carriage matrix: (control, base, change, exit, outcome). outcome is the accepted
        native classification, or the native-* rule a FAIL must name. Changes are INERT report mutations."""
        def check_fields(**fields):
            return lambda record: record["checks"][0].update(fields)
        def top(**fields):
            return lambda record: record.update(fields)
        def drop(*path):
            def change(record):
                for key in path[:-1]:
                    record = record[key]
                record.pop(path[-1])
            return change
        def duplicate_check(record):
            record["checks"].append(copy.deepcopy(record["checks"][0]))
        rows = [("native-positive-exact", "pos", None, 0, "positive"),
                ("native-positive-rewritten", "pos", check_fields(verdict="carried-rewritten"), 0, "positive"),
                ("native-positive-rebased", "pos", check_fields(verdict="carried-rebased"), 0, "positive"),
                ("inherited-disposition-positive", "met", None, 3, "non-positive"),
                ("native-diagnostic-conflicted", "dia", None, 1, "diagnostic"),
                ("native-diagnostic-not-carried", "dia", check_fields(verdict="not-carried"), 1, "diagnostic")]
        rows += [("native-bare-alias", "pos", check_fields(verdict=alias), 0, "native-bare-alias")
                 for alias in ("rewritten", "rebased")]
        rows += [("native-positive-nonzero", "pos", check_fields(verdict=spelling), code, "native-positive-nonzero")
                 for spelling in ("carried-exact", "carried-rewritten", "carried-rebased") for code in (1, 2, 3, -9, 17)]
        rows += [("native-status-type", "pos", None, code, "native-status-type") for code in (None, True, False, "0", 0.0)]
        rows += [("native-carriage-binding", "pos", change, 0, "native-carriage-binding") for change in (
            drop("repo"), top(repo="coq"), top(repo=None), drop("revision"),
            lambda record: record.update(revision=record["revision"].split(" ")[0]),
            lambda record: record.update(revision=record["revision"][:12]),
            lambda record: record.update(revision=record["revision"].split(" ")[0] + " @ " + O[:12]),
            top(revision=O + " @ " + O[:12]), drop("checks", 0, "target"),
            check_fields(target="release/9.2/inert-rehearsal"), drop("checks", 0, "commit"), check_fields(commit=O))]
        rows += [("native-carriage-checks", "pos", change, 0, "native-carriage-checks") for change in (
            drop("checks"), top(checks=[]), duplicate_check, top(checks={}), top(checks=["carried-exact"]),
            drop("checks", 0, "role"), check_fields(evidence=None))]
        rows += [("native-carriage-problems", "pos", change, 0, "native-carriage-problems") for change in (
            drop("problems"), top(problems=None), top(problems=False), top(problems={}), top(problems=""),
            top(problems="INERT problem"), top(problems=["INERT problem"]))]
        rows += [("native-unknown-verdict", "pos", change, 0, "native-unknown-verdict") for change in (
            drop("checks", 0, "verdict"), check_fields(verdict=None), check_fields(verdict=""),
            check_fields(verdict="unknown"), check_fields(verdict="Carried-Exact"), check_fields(verdict=True),
            check_fields(verdict=["carried-exact"]))]
        rows += [("native-nonexistent-missing", "dia", check_fields(verdict="missing"), 1, "native-nonexistent-missing")]
        rows += [("native-diagnostic-status", base, change, code, "native-diagnostic-status") for base, change, code in (
            ("met", None, 0), ("met", None, 1), ("dia", None, 0), ("dia", None, 3),
            ("dia", check_fields(verdict="not-carried"), 0))]
        rows += [("native-carriage-shape", "pos", change, 0, "native-carriage-shape") for change in (
            top(inert_unknown_field=[]), drop("notes"), top(notes="INERT"))]
        return rows

    def native_case(self, text, base, change):
        """Re-express a matrix row on another report of the same queried member: its base verdict, then its change."""
        text = text if base == "pos" else self.native_variant(
            text, lambda record: record["checks"][0].update(verdict=self.NATIVE_BASES[base][2]))
        return text if change is None else self.native_variant(text, change)

    def test_baseline_content_inventory(self):
        """k2 item 1: direct published-B censuses of BOTH O..F (44) and O..G (63 = 61 kept + 2 dropped)."""
        check = self.check()
        census = self.ls_tree("baseline-content/source-ls-tree.txt")
        self.assertEqual(len(self.source_paths()), 44)
        self.assertEqual(len(census), 14)
        for path in census:
            data = self.fixture_bytes("baseline-content/B/" + path)
            self.assertEqual(hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest(), census[path], path)
        self.assertEqual(len(set(self.source_paths()) - set(census)), 30)
        g_paths, g_census = self.g_source_paths(), self.ls_tree("baseline-content/source-g-ls-tree.txt")
        self.assertEqual((len(g_paths), len([p for p in g_paths if p not in DROPPED_PATHS])), (63, 61))
        self.assertEqual([p for p in g_paths if p in DROPPED_PATHS], list(DROPPED_PATHS))
        self.assertEqual(len(g_census), 17)
        self.assertLessEqual(set(g_census), set(g_paths))
        self.assertFalse(set(g_census) & set(DROPPED_PATHS), "B holds no dropped loadRefusal file")
        for path in set(g_census) & set(census):
            self.assertEqual(g_census[path], census[path], path)
        self.assertEqual((len(set(g_paths) & set(self.source_paths())), len(set(g_paths) | set(self.source_paths()))),
                         (8, 99))
        self.core_rule("k2", "validate_baseline_content", ("content-path-missing", "content-hunk-missing"))
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        kept = g_paths[0]
        for row, change, needles in (
                ("only-F-census", lambda c: c["censuses"].pop(), ("content-original-missing",)),
                ("only-G-census", lambda c: c["censuses"].pop(0), ("content-original-missing",)),
                ("censuses-reordered", lambda c: c["censuses"].reverse(), ("content-original-missing",)),
                ("census-duplicated", lambda c: c["censuses"].append(copy.deepcopy(c["censuses"][1])),
                 ("content-original-missing",)),
                ("censuses-absent", lambda c: c.pop("censuses"), ("content-original-missing",)),
                ("censuses-empty", lambda c: c.update(censuses=[]), ("content-original-missing",)),
                ("censuses-wrong-type", lambda c: c.update(censuses={F: {}, G: {}}), ("content-original-missing",)),
                ("G-paths-N-1", lambda c: c["censuses"][1]["source_paths"].pop(), ("content-path-missing", G)),
                ("G-paths-N+1", lambda c: c["censuses"][1]["source_paths"].append("checker/inert-unknown.ml"),
                 ("content-path-missing", "checker/inert-unknown.ml")),
                ("G-path-duplicated", lambda c: c["censuses"][1]["source_paths"].append(kept), ("content-path-missing", kept)),
                ("G-paths-wrong-type", lambda c: c["censuses"][1].update(source_paths="all"), ("content-path-missing",)),
                ("G-dropped-unrecorded", lambda c: c["censuses"][1].update(dropped_paths=[]), ("content-dropped-paths", G)),
                ("G-kept-recorded-dropped", lambda c: c["censuses"][1]["dropped_paths"].append(kept),
                 ("content-dropped-paths", G)),
                ("F-claims-dropped", lambda c: c["censuses"][0].update(dropped_paths=list(DROPPED_PATHS)),
                 ("content-dropped-paths", F)),
                ("G-blob-changed", lambda c: c["censuses"][1]["blob_census"].update({"lib/objFile.ml": "0" * 40}),
                 ("content-hunk-missing", "lib/objFile.ml")),
                ("G-blob-missing", lambda c: c["censuses"][1]["blob_census"].pop("lib/objFile.ml"),
                 ("content-hunk-missing", "lib/objFile.ml")),
                ("G-dropped-file-inferred-present", lambda c: c["censuses"][1]["blob_census"].update(
                    {DROPPED_PATHS[0]: "1" * 40}), ("content-hunk-missing", "blob population", G)),
                ("G-census-wrong-type", lambda c: c["censuses"][1].update(blob_census=[]), ("content-hunk-missing", G)),
                ("inferred-not-direct", lambda c: c.update(direct_read=False), ("baseline content binding",)),
                ("other-comparison-base", lambda c: c.update(comparison_base=F), ("baseline content binding",)),
                ("rehearsal-not-B", lambda c: c.update(B=O), ("baseline content binding",))):
            with self.subTest(row=row):
                altered = copy.deepcopy(facts)
                change(altered["baseline_content"])
                self.named_findings(check.validate_baseline_content(altered, expected), *needles)

    def test_dependency_set(self):
        check = self.check()
        historical = self.fixture_json("representative/K/K7-recorded-requirements.json")
        subject = "9.2/flat/print-assumptions-functor-reentry"
        self.assertEqual(list(check.fold_requirements(historical, subject)),
                         ["origin:sjawhar/rocq:9.2/print-assumptions-shared-cache"])
        self.assertEqual(list(check.fold_requirements(historical, "legion/BET-2522")), [])
        self.core_rule("k2", "validate_dependencies",
                         ("dependency-missing", "dependency-old-release", "dependency-pr26-history",
                          "dependency-pr27-history"))
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        with self.subTest(row="exact-set-order-free"):
            altered = copy.deepcopy(facts)
            altered["dependencies"]["requirements"].reverse()
            self.assertEqual(check.validate_dependencies(altered, expected), [])
        for row, requirement, code in (
                ("old-release-tip", O, "dependency-old-release"), ("old-release-abbreviated", "origin@" + O[:12],
                 "dependency-old-release"), ("old-release-branch", "release/9.2/2026-12-05-speed-8.1.1",
                 "dependency-old-release"),
                ("pr26-tip", F, "dependency-pr26-history"), ("pr26-pull-request", "sjawhar/rocq#26",
                 "dependency-pr26-history"), ("pr26-branch", "bet-2469/base", "dependency-pr26-history"),
                ("pr26-abbreviated", "origin@" + F[:12], "dependency-pr26-history"),
                ("pr27-tip", G, "dependency-pr27-history"), ("pr27-pull-request", "sjawhar/rocq#27",
                 "dependency-pr27-history"), ("pr27-branch", "BET-2483/member/inert", "dependency-pr27-history"),
                ("pr27-abbreviated", "origin@" + G[:12], "dependency-pr27-history")):
            with self.subTest(row=row):
                altered = copy.deepcopy(facts)
                altered["dependencies"]["requirements"].append(requirement)
                self.named_findings(check.validate_dependencies(altered, expected), code, "dependency-missing")
        for row, change, needle in (
                ("N-1", lambda d: d["requirements"].pop(0), "dependency-missing"),
                ("N+1-unknown-flat-branch", lambda d: d["requirements"].append("9.2/flat/inert-unrelated"),
                 "dependency-missing"),
                ("duplicate", lambda d: d["requirements"].append(d["requirements"][0]), "dependency-missing"),
                ("wrong-type", lambda d: d.update(requirements="all"), "dependency-missing"),
                ("empty", lambda d: d.update(requirements=[]), "dependency-missing"),
                ("other-subject", lambda d: d.update(subject="bet-2469/base"), "dependency subject")):
            with self.subTest(row=row):
                altered = copy.deepcopy(facts)
                change(altered["dependencies"])
                self.named_findings(check.validate_dependencies(altered, expected), needle)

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
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        maps = facts["provenance"]["hunk_maps"]
        kept = {p for hunks in maps.values() for p, hunk in hunks.items() if hunk["disposition"] != "dropped-by-resolution"}
        dropped = sorted(p for p, hunk in maps[G].items() if hunk["disposition"] == "dropped-by-resolution")
        self.assertEqual((len(maps[F]), len(maps[G]), len(kept), dropped), (44, 63, 97, sorted(DROPPED_PATHS)))
        port = next(p for p in maps[G] if p not in DROPPED_PATHS)
        for row, change, needles in (
                ("one-original", lambda p: p.update(originals=[F]), ("provenance-original-missing",)),
                ("originals-reordered", lambda p: p.update(originals=[G, F]), ("provenance-original-missing",)),
                ("note-evidence-without-G", lambda p: p["evidence"].remove(G), ("provenance-original-missing",)),
                ("note-evidence-without-H", lambda p: p["evidence"].remove(expected["H"]), ("provenance-original-missing",)),
                ("anchor-not-H", lambda p: p.update(anchor=F), ("provenance note identity",)),
                ("event-not-note", lambda p: p.update(kind="event"), ("provenance note identity",)),
                ("G-map-absent", lambda p: p["hunk_maps"].pop(G), ("provenance-hunk-missing",)),
                ("maps-wrong-type", lambda p: p.update(hunk_maps=[]), ("provenance-hunk-missing",)),
                ("G-map-N-1", lambda p: p["hunk_maps"][G].pop(port), ("provenance-hunk-missing", G, port)),
                ("G-map-N+1", lambda p: p["hunk_maps"][G].update({"checker/inert-extra.ml": copy.deepcopy(
                    p["hunk_maps"][G][port])}), ("provenance-hunk-missing", "checker/inert-extra.ml")),
                ("dropped-claimed-ported", lambda p: p["hunk_maps"][G][DROPPED_PATHS[0]].update(
                    disposition="ported", target=DROPPED_PATHS[0]), ("provenance-hunk-missing", DROPPED_PATHS[0])),
                ("kept-claimed-dropped", lambda p: p["hunk_maps"][G][port].update(
                    disposition="dropped-by-resolution", target=None), ("provenance-hunk-missing", port)),
                ("hunk-other-original", lambda p: p["hunk_maps"][G][port].update(original=F),
                 ("provenance-hunk-missing", port)),
                ("hunk-other-base", lambda p: p["hunk_maps"][G][port].update(comparison_base=B),
                 ("provenance-hunk-missing", port)),
                ("hunk-unreviewed", lambda p: p["hunk_maps"][G][port].update(evidence=""), ("provenance-hunk-missing", port)),
                ("hunk-wrong-type", lambda p: p["hunk_maps"][G].update({port: "ported"}), ("provenance-hunk-missing", port)),
                ("resolution-N-1", lambda p: p["release_resolution"].pop(), ("provenance-resolution-missing",)),
                ("resolution-N+1", lambda p: p["release_resolution"].append(dict(p["release_resolution"][0], item=7)),
                 ("provenance-resolution-missing",)),
                ("resolution-reordered", lambda p: p["release_resolution"].reverse(), ("provenance-resolution-missing",)),
                ("resolution-duplicated", lambda p: p["release_resolution"].__setitem__(
                    5, copy.deepcopy(p["release_resolution"][4])), ("provenance-resolution-missing",)),
                ("resolution-other-plan", lambda p: p["release_resolution"][0].update(plan_sha256="0" * 64),
                 ("provenance-resolution-missing",)),
                ("resolution-unreviewed", lambda p: p["release_resolution"][2].update(evidence=""),
                 ("provenance-resolution-missing",)),
                ("resolution-absent", lambda p: p.pop("release_resolution"), ("provenance-resolution-missing",)),
                ("resolution-wrong-type", lambda p: p.update(release_resolution="1-6"), ("provenance-resolution-missing",)),
                ("legacy-G-absent", lambda p: p["legacy_exclusions"].pop(G), ("provenance-legacy-exclusion",)),
                ("legacy-other-base", lambda p: p["legacy_exclusions"][F].update(base=B), ("provenance-legacy-exclusion", F)),
                ("legacy-switch-interface-kept", lambda p: p["legacy_exclusions"][G]["paths"].remove("kernel/indmerge.mli"),
                 ("provenance-legacy-exclusion", G)),
                ("legacy-excludes-a-port", lambda p: p["legacy_exclusions"][G]["paths"].append(port),
                 ("provenance-legacy-exclusion", G)),
                ("legacy-wrong-type", lambda p: p["legacy_exclusions"][F].update(paths="kernel/indmerge.ml"),
                 ("provenance-legacy-exclusion", F)),
                ("untouched-without-bet2483-base", lambda p: p["untouched"].remove("bet-2483/base"),
                 ("provenance sole active member/exclusions",)),
                ("G-not-excluded", lambda p: p.update(exclusions=[F]), ("provenance sole active member/exclusions",)),
                ("F-still-active", lambda p: p.update(sole_active_member=F), ("provenance sole active member/exclusions",)),
                ("review-absent", lambda p: p.pop("review"), ("provenance-review-missing",)),
                ("review-other-head", lambda p: p.update(review=dict(p["review"], head=F)), ("provenance-review-missing",)),
                ("review-blocking", lambda p: p.update(review=dict(p["review"], verdict="changes-requested")),
                 ("provenance-review-missing",))):
            with self.subTest(row=row):
                altered = copy.deepcopy(facts)
                change(altered["provenance"])
                self.named_findings(check.validate_provenance(altered, expected), *needles)

    def test_flat_parent_inventory(self):
        """k2 item 4: exactly B's 37 ordered parents then combined H; no optional member, F/G/B/O never direct."""
        check = self.check()
        parents = [p["sha"] for p in self.fixture_json("representative/G/G1-commit.json")["parents"]]
        self.assertEqual(parents, self.fixture_text("baseline-carriage/parents.txt").splitlines())
        self.assertEqual(len(parents), 37)
        for original in (F, G, O):
            self.assertNotIn(original, parents)
        self.core_rule("k2", "validate_flat_parents",
                         ("original-fix-direct-parent", "original-fix-direct-parent-pr26",
                          "original-fix-direct-parent-pr27", "parent-missing", "parent-reordered",
                          "old-release-direct-parent", "new-port-missing"))
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        h = expected["H"]
        self.assertEqual(expected["C_parents"], parents + [h])
        for row, change, needles in (
                ("37-H-missing", lambda p: p["candidate"].pop(), ("parent-missing", h)),
                ("39-optional-member", lambda p: p["candidate"].append("e" * 40), ("parent-missing", "e" * 40)),
                ("H-first", lambda p: p.update(candidate=[h] + parents), ("parent-reordered",)),
                ("F-instead-of-H", lambda p: p["candidate"].__setitem__(37, F), ("original-fix-direct-parent-pr26",)),
                ("G-instead-of-H", lambda p: p["candidate"].__setitem__(37, G), ("original-fix-direct-parent-pr27",)),
                ("old-release-O", lambda p: p["candidate"].append(O), ("old-release-direct-parent", O)),
                ("H-duplicated", lambda p: p["candidate"].append(h), ("parent-missing", "duplicate")),
                ("wrong-type", lambda p: p.update(candidate="all"), ("parent-missing",)),
                ("optional-new-port", lambda p: p["new_ports"].append("e" * 40), ("new-port-missing",)),
                ("baseline-other", lambda p: p["baseline"].pop(), ("baseline parent binding",))):
            with self.subTest(row=row):
                altered = copy.deepcopy(facts)
                change(altered["flat_parents"])
                self.named_findings(check.validate_flat_parents(altered, expected), *needles)
        with self.subTest(row="independent-expectation-with-optional-member"):
            altered = dict(expected, C_parents=parents + [h, "e" * 40])
            self.named_findings(check.validate_flat_parents(facts, altered), "binding fixed ordered release composition")
        # The bundle expectation has no optional-member path: exactly 37+H, whatever an expectation claims.
        with self.subTest(row="bundle-exact-38"):
            live = check._bundle_expected(self.k2_release_header())
            self.assertEqual(live["C_parents"], parents + [h])
            self.assertEqual(live["B_parents"], parents)
        for row, c_parents, changes in (
                ("bundle-optional-port", parents + [h, "e" * 40], {"include_optional": True, "optional_port": "e" * 40}),
                ("bundle-G-direct-member", parents + [h, G], {}),
                ("bundle-F-instead-of-H", parents + [F], {}),
                ("bundle-H-missing", parents, {})):
            with self.subTest(row=row):
                with self.assertRaisesRegex(check.RecordError, "binding fixed ordered release composition"):
                    check._bundle_expected(self.k2_release_header(c_parents, **changes))

    def test_switch_exclusion(self):
        self.core_rule("k2", "validate_switch_exclusion",
                         ("indmerge-present", "indmerge-interface-present", "indmerge-call-restored"))

    def test_carriage_dispositions(self):
        """k2 item 6: 37 paired B/C reports, both own-lines audits, frozen B witnesses, adapted hunks, H's own
        positive report and separate optional F/G diagnostic probes."""
        check = self.check()
        roster = self.baseline_roster()
        self.assertEqual((roster["target"]["commit"], roster["target"]["name"]), (B, BASELINE_RELEASE))
        self.assertEqual(roster["counts"], {"reports": 37, "positive": 28, "non_positive": 9,
                                           "lost": 17438, "held_by_words": 1395, "carried_forward": 17})
        self.core_rule("k2", "validate_parent_carriage",
                         ("port-not-carried", "adapted-disposition-missing", "unknown-carriage-shape"))
        for path in ("checker/checkNames.ml", "checker/checkNames.mli", "checker/mod_checking.ml", "checker/mod_checking.mli"):
            self.assertEqual(check.INHERITED_RESOLUTION[path], "ADAPT", path)
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        c = expected["C"]
        g_probe = {"member": G, "text": self.inert_carriage_report(
            self.native_carries("K4-carries-f89-final")[0], G, c, INERT_RELEASE), "exit": 1}
        exact = lambda text: self.native_variant(text, lambda r: r["checks"][0].update(verdict="carried-exact"))
        for row, change in (
                ("no-probe", lambda d: d.pop("original_probes")),
                ("F-and-G-probes", lambda d: d["original_probes"].append(copy.deepcopy(g_probe))),
                ("positive-probe-stays-separate", lambda d: d["original_probes"][0].update(
                    text=exact(d["original_probes"][0]["text"]), exit=0))):
            with self.subTest(row=row):
                altered = copy.deepcopy(facts)
                change(altered["carriage"])
                self.assertEqual(check.validate_parent_carriage(altered, expected), [])
        other_target = lambda text: self.native_variant(text, lambda r: r["checks"][0].update(commit=B))
        for row, change, needles in (
                ("probe-other-member", lambda d: d["original_probes"][0].update(member=O), ("original-probe-binding",)),
                ("probe-duplicated", lambda d: d["original_probes"].append(copy.deepcopy(d["original_probes"][0])),
                 ("original-probe-binding",)),
                ("probes-wrong-type", lambda d: d.update(original_probes={F: d["original_probes"][0]}),
                 ("original-probe-binding",)),
                ("probe-unreadable", lambda d: d["original_probes"][0].update(text="{"), ("original-probe-unreadable",)),
                ("probe-other-target", lambda d: d["original_probes"][0].update(text=other_target(
                    d["original_probes"][0]["text"])), ("original-probe-unreadable", "native-carriage-binding")),
                ("probe-as-paired-report", lambda d: d["candidate"]["reports"].append(
                    dict(copy.deepcopy(d["candidate"]["reports"][0]), member=F)),
                 ("original-probe-not-separate", "parent-report-extra")),
                ("probe-as-H-positive", lambda d: d.update(new_ports=copy.deepcopy(d["original_probes"])),
                 ("port-not-carried", "original-probe-not-separate")),
                ("candidate-verify-missing", lambda d: d["candidate"].update(verify_audits=[]), ("verify-candidate",)),
                ("candidate-verify-duplicated", lambda d: d["candidate"]["verify_audits"].append(
                    copy.deepcopy(d["candidate"]["verify_audits"][0])), ("verify-candidate",)),
                ("candidate-verify-other-target", lambda d: d["candidate"]["verify_audits"][0].update(target=B),
                 ("parent-report-misbound",)),
                ("baseline-verify-other-commit", lambda d: d["baseline"]["audit"].update(commit=O),
                 ("rehearsal-target-substituted",)),
                ("frozen-witness-changed", lambda d: d["baseline"]["audit"]["audit"]["members"][0]["lost"].pop(),
                 ("witness",)),
                ("tool-substituted", lambda d: d.update(tool=dict(d["tool"], knives="v6.1.25")), ("parent-report-misbound",))):
            with self.subTest(row=row):
                altered = copy.deepcopy(facts)
                change(altered["carriage"])
                self.named_findings(check.validate_parent_carriage(altered, expected), *needles)

    def test_audit_and_resolution_guard(self):
        """v32 item 7 only: an authentic bounded audit positive, never a full k2/current pass."""
        check = self.check()
        facts, expected = self.audit_facts(), self.audit_expected()
        raw = self.fixture_bytes("audit/historical-object-gap-v1.json")
        pinned = expected["historical_source_sha256"]
        self.assertEqual(check.audit_historical_entries(raw, pinned), expected["historical_entries"])

        def exact_report_lines(report):
            return (["known historical problems: 39"] + ["problem: " + p for p in report["problems"]] +
                    ["finding: " + json.dumps(f, sort_keys=True) for f in report["findings"]] +
                    ["note: " + n for n in report["notes"]] +
                    ["branch: " + json.dumps(b, sort_keys=True) for b in report["branches"]])

        with self.subTest(row="audit-pinned-historical-positive"):
            accepted, findings, lines = check.audit_item_verdict(facts, expected)
            self.assertEqual((accepted, findings), (True, []))
            self.assertEqual(lines, exact_report_lines(facts["report"]))
            self.assertEqual(len(facts["report"]["problems"]), 39)
            self.assertEqual(collections.Counter(f["kind"] for f in facts["report"]["findings"]),
                             {"release-drift": 39, "zombie-branch": 544, "remote-drift": 8})
            self.assertEqual(facts["native_exit"], 3)
            self.assertEqual(check.validate_audit_and_resolution(self.inert_facts("k2"), self.expected_bindings()), [])
        with self.subTest(row="order-is-not-identity"):
            altered = copy.deepcopy(facts)
            altered["report"]["problems"].reverse()
            altered["report"]["findings"].reverse()
            accepted, findings, lines = check.audit_item_verdict(altered, expected)
            self.assertEqual((accepted, findings), (True, []))
            self.assertEqual(lines, exact_report_lines(altered["report"]))
        self.core_controls("k2", ("audit-unreadable", "audit-no-github", "audit-new-problem",
                                  "audit-bet2522-finding", "resolution-unconflicted-edit", "false-parent-lines"),
                           owner="validate_audit_and_resolution")

        def reject(altered, *needles):
            accepted, findings, _ = check.audit_item_verdict(altered, expected)
            self.assertFalse(accepted, findings)
            self.named_findings(findings, *needles)

        for state in ("missing", "empty", "unreadable", "malformed", "incomplete", "authentication", "network", "parse"):
            with self.subTest(row="audit-unreadable", state=state):
                altered = copy.deepcopy(facts)
                if state == "incomplete":
                    altered["completed"] = False
                elif state in ("authentication", "network", "parse"):
                    altered["operational_errors"].append("INERT %s read failure" % state)
                else:
                    altered["read_state"] = state
                reject(altered, "audit-unreadable", state)
        for label, data, digest in (("missing", None, pinned), ("empty", b"", pinned),
                                    ("unreadable", b"\xff", sha256(b"\xff")),
                                    ("malformed", b"{", sha256(b"{")), ("wrong-digest", raw, "0" * 64)):
            with self.subTest(row="audit-unreadable", source=label):
                with self.assertRaises(check.RecordError):
                    check.audit_historical_entries(data, digest)
        for state in ("argv", "skipped-reconciliation"):
            with self.subTest(row="audit-no-github", state=state):
                altered = copy.deepcopy(facts)
                if state == "argv":
                    altered["argv"].append("--no-github")
                else:
                    altered["github_reconciliation"] = "skipped"
                reject(altered, "audit-no-github")
        entries = expected["historical_entries"]
        for entry in entries:
            for state in ("missing-pair", "missing-problem", "missing-finding", "duplicate-problem",
                          "duplicate-finding", "duplicate-equal-count", "duplicate-findings-equal-count",
                          "subject", "published-identifier",
                          "missing-sha-tail", "problem-text", "finding-text", "unmatched-pair"):
                with self.subTest(row="audit-new-problem", branch=entry["branch"], state=state):
                    altered = copy.deepcopy(facts)
                    report = altered["report"]
                    problem = entry["problem"]
                    finding = next(f for f in report["findings"] if f == entry["finding"])
                    if state in ("missing-pair", "missing-problem"):
                        report["problems"].remove(problem)
                    if state in ("missing-pair", "missing-finding"):
                        report["findings"].remove(finding)
                    elif state == "duplicate-problem":
                        report["problems"].append(problem)
                    elif state == "duplicate-finding":
                        report["findings"].append(copy.deepcopy(finding))
                    elif state == "duplicate-equal-count":
                        other = next(p for p in report["problems"] if p != problem)
                        report["problems"][report["problems"].index(other)] = problem
                    elif state == "duplicate-findings-equal-count":
                        other = next(f for f in report["findings"] if f["kind"] == "release-drift" and f != finding)
                        report["findings"][report["findings"].index(other)] = copy.deepcopy(finding)
                    elif state == "subject":
                        finding["subject"]["bookmark"]["Remote"]["branch"] += "-changed"
                    elif state in ("published-identifier", "missing-sha-tail", "problem-text"):
                        if state == "published-identifier":
                            changed = problem.replace(entry["published_identifier"], "0" * len(entry["published_identifier"]))
                        elif state == "missing-sha-tail":
                            missing = entry["missing_sha"]
                            changed = problem.replace(missing, missing[:-1] + ("1" if missing[-1] == "0" else "0"))
                        else:
                            changed = problem + "."
                        self.assertNotEqual(changed, problem)
                        report["problems"][report["problems"].index(problem)] = changed
                    elif state == "finding-text":
                        finding["detail"] += "."
                    elif state == "unmatched-pair":
                        finding["detail"] = next(e["finding"]["detail"] for e in entries if e != entry)
                    reject(altered, "audit-new-problem")
        with self.subTest(row="audit-new-problem", state="extra-unclassified-problem"):
            altered = copy.deepcopy(facts)
            altered["report"]["problems"].append("INERT unexpected new audit problem")
            reject(altered, "audit-new-problem")
        protected = expected["protected"]
        subjects = ([{"branch": branch} for branch in protected["branches"]] +
                    [{"bookmark": {"Remote": {"branch": branch, "remote": "origin"}}}
                     for branch in protected["branches"]] +
                    [{"commit": commit} for commit in protected["commits"]] +
                    [{"pull-request": pr} for pr in protected["pull_requests"]])
        for kind in ("zombie-branch", "remote-drift"):
            for subject in subjects:
                with self.subTest(row="audit-bet2522-finding", kind=kind, subject=subject):
                    altered = copy.deepcopy(facts)
                    next(f for f in altered["report"]["findings"] if f["kind"] == kind)["subject"] = subject
                    reject(altered, "audit-bet2522-finding")
        for token in protected["branches"] + protected["commits"] + ["#999", "8.1.4"]:
            for location in ("problem", "finding"):
                with self.subTest(row="audit-bet2522-finding", token=token, location=location):
                    altered = copy.deepcopy(facts)
                    if location == "problem":
                        altered["report"]["problems"].append("INERT protected problem: " + token)
                    else:
                        next(f for f in altered["report"]["findings"] if f["kind"] == "zombie-branch")[
                            "detail"] += " INERT protected " + token
                    reject(altered, "audit-bet2522-finding")
        for kind in ("forbidden", "release-drift", "misplaced-ref", "broken-claim", "unadopted", "unknown-structural"):
            with self.subTest(row="structural-or-forbidden-anywhere", kind=kind):
                altered = copy.deepcopy(facts)
                altered["report"]["findings"].append(
                    {"kind": kind, "subject": {"branch": "unrelated/inert-foreign-branch"}, "detail": "INERT " + kind})
                reject(altered, kind)
        with self.subTest(row="optional-scan-absence-is-not-empty"):
            self.assertTrue(all("forbidden" not in b for b in facts["report"]["branches"]))
            altered = copy.deepcopy(facts)
            altered["report"]["branches"][0]["forbidden"] = []
            accepted, findings, lines = check.audit_item_verdict(altered, expected)
            self.assertEqual((accepted, findings), (True, []))
            self.assertEqual(lines, exact_report_lines(altered["report"]))
            self.assertNotEqual(lines, exact_report_lines(facts["report"]))
        with self.subTest(row="forbidden-hit-on-unrelated-branch"):
            altered = copy.deepcopy(facts)
            altered["report"]["branches"][-1]["forbidden"] = ["INERT forbidden hit"]
            reject(altered, "forbidden")
        with self.subTest(row="caller-cannot-redefine-historical-allowance"):
            for mutation in ("remove", "change", "append"):
                altered = copy.deepcopy(expected)
                if mutation == "remove":
                    altered["historical_entries"].pop()
                elif mutation == "change":
                    altered["historical_entries"][0]["problem"] += " changed"
                else:
                    altered["historical_entries"].append(copy.deepcopy(altered["historical_entries"][0]))
                accepted, findings, _ = check.audit_item_verdict(facts, altered)
                self.assertEqual(accepted, False)
                self.named_findings(findings, "pinned source")
            self.assertEqual(check.pinned_audit_entries(), expected["historical_entries"])
        with self.subTest(row="raw-nested-native-audit-mutation"):
            root = self.native_proof_root("audit-new-problem")
            original = self.transport(root / "original", raw, exit_code=3,
                                      argv=["knives", "audit", "rocq", "--json"])
            before = {p.name: p.read_bytes() for p in original.iterdir()}
            shutil.copytree(original, root / "mutated")
            capture = check.capture_from_record(root / "mutated")
            problems = check.capture_leaf(capture, "json", "/problems")
            problems.append("INERT new audit problem")
            check.plant_capture_leaf(capture, "json", "/problems", problems)
            self.assertEqual(check.capture_leaf(check.capture_from_record(root / "mutated"), "json", "/problems"), problems)
            status, output = self.invoke_native_validator(check, root, "audit", expected=expected)
            self.assertEqual(status, 1, output)
            self.assertIn("audit-new-problem", output)
            self.assertIn("INERT new audit problem", output)
            self.assertEqual({p.name: p.read_bytes() for p in original.iterdir()}, before)
        with self.subTest(row="live-audit-protection-and-source-derived-entries"):
            independent = self.expected_bindings()
            del independent["audit"]
            release = {"B":B, "B_tree":BT, "H":independent["H"], "C":independent["C"],
                       "C_tree":independent["C_tree"], "C_parents":independent["C_parents"]}
            # The reviewed consumer execution binding pins both sources; source_commit is census provenance only.
            independent["consumer_base"] = CONSUMER_BASE
            independent["consumer_runtime"] = {
                stage:{"consumer_sha":independent["consumer_base" if stage == "baseline" else "consumer_head"],
                       "harness_sha256":"d" * 64, "binary_sha256_by_group":self.consumer_group_binaries()}
                for stage in ("baseline", "repair")}
            header = {"B":B, "B_tree":BT, "check":"k2", "scope":"release",
                      "identities":{"release":release}, "expected":independent}
            live = check._bundle_expected(header)["audit"]
            self.assertEqual(live["historical_entries"], expected["historical_entries"])
            self.assertEqual(live["historical_source_sha256"], pinned)
            self.assertEqual(live["tool_sha256"], expected["tool_sha256"])
            self.assertEqual(live["protected"]["commits"], [B, independent["H"], independent["C"]])
            self.assertIn(independent["port_pr"]["branch"], live["protected"]["branches"])
            self.assertEqual(live["protected"]["pull_requests"], [independent["port_pr"]["number"]])
            forged = copy.deepcopy(header)
            forged["expected"]["audit"] = {"historical_entries":[]}
            with self.assertRaisesRegex(check.RecordError, "pinned source"):
                check._bundle_expected(forged)

            def consumer_pins(base=CONSUMER_BASE, baseline_sha=None, drop=()):
                altered = copy.deepcopy(header)
                altered["expected"]["consumer_base"] = base
                altered["expected"]["consumer_runtime"]["baseline"]["consumer_sha"] = (
                    base if baseline_sha is None else baseline_sha)
                for field in drop:
                    del altered["expected"][field]
                return altered
            for field in ("consumer_base", "consumer_head"):
                with self.subTest(consumer_source="missing-" + field):
                    with self.assertRaisesRegex(check.RecordError, "^missing independently expected " + field + "$"):
                        check._bundle_expected(consumer_pins(drop=(field,)))
            for value in (CONSUMER_BASE.upper(), CONSUMER_BASE[:-1], CONSUMER_BASE + "0", int(CONSUMER_BASE[:8], 16),
                          None, [CONSUMER_BASE]):
                with self.subTest(consumer_source="malformed-consumer_base", value=value):
                    with self.assertRaisesRegex(check.RecordError, "^malformed independently expected consumer_base$"):
                        check._bundle_expected(consumer_pins(base=value))
            with self.subTest(consumer_source="base-equals-head"):
                with self.assertRaisesRegex(check.RecordError, "^binding consumer_base equals consumer_head$"):
                    check._bundle_expected(consumer_pins(base=independent["consumer_head"]))
            with self.subTest(consumer_source="baseline-binding-is-not-consumer_base"):
                with self.assertRaisesRegex(check.RecordError, "^binding consumer source baseline$"):
                    check._bundle_expected(consumer_pins(base="7" * 40, baseline_sha=CONSUMER_BASE))
            with self.subTest(consumer_source="reviewed-base-other-than-census-commit"):
                consumer = check._bundle_expected(consumer_pins(base="7" * 40))["consumer"]
                self.assertEqual({c["consumer_sha"] for c in consumer["baseline"]["cases"].values()}, {"7" * 40})
                self.assertEqual({c["consumer_sha"] for c in consumer["repair"]["cases"].values()},
                                 {independent["consumer_head"]})


    def test_cross_family_review_identity(self):
        """k2 item 8: the actual served-model cross-family review binds both ports, plan28 items 1-6, the exact C
        composition, identities, selected receipt and both mappings that the applicability judgment covers."""
        self.core_rule("k2", "validate_cross_family_review",
                         ("review-same-family", "review-model-missing", "review-wrong-head",
                          "review-wrong-candidate-tree", "review-wrong-parents", "review-blocking"))
        check = self.check()
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        rows = [("label-without-envelope", lambda r: r.pop("completion_envelope"), "review-model-missing"),
                ("requested-label-substituted", lambda r: r.update(
                    served_model="anthropic/inert-implementer-model", completion_envelope={
                        "requested": "anthropic/inert-implementer-model", "served": "openai/gpt-6.1-sol-flex",
                        "fallback": True}),
                 "review-model-missing"),
                ("envelope-served-empty", lambda r: r["completion_envelope"].update(served=""), "review-model-missing"),
                ("envelope-fallback-wrong-type", lambda r: r["completion_envelope"].update(fallback="no"),
                 "review-model-missing"),
                ("envelope-wrong-type", lambda r: r.update(completion_envelope="openai/gpt-6.1-sol-flex"),
                 "review-model-missing"),
                ("served-implementer-family", lambda r: r.update(served_model="anthropic/inert-implementer-model",
                    completion_envelope={"requested": "anthropic/inert-implementer-model",
                                         "served": "anthropic/inert-implementer-model", "fallback": False}),
                 "review-same-family"),
                ("author-family-unknown", lambda r: r.pop("author_family"), "review-same-family"),
                ("one-port", lambda r: r.update(ports=[F]), "review-wrong-ports"),
                ("ports-reordered", lambda r: r.update(ports=[G, F]), "review-wrong-ports"),
                ("ports-absent", lambda r: r.pop("ports"), "review-wrong-ports"),
                ("resolution-N-1", lambda r: r.update(release_resolution=list(range(1, 6))), "review-release-resolution"),
                ("resolution-N+1", lambda r: r.update(release_resolution=list(range(1, 8))), "review-release-resolution"),
                ("resolution-absent", lambda r: r.pop("release_resolution"), "review-release-resolution"),
                ("optional-39-parents", lambda r: r.update(parents=r["parents"] + ["e" * 40]), "review-wrong-parents"),
                ("mapping-stale", lambda r: r.update(assertion_mapping=dict(r["assertion_mapping"], sha256="0" * 64)),
                 "review-wrong-mapping assertion_mapping"),
                ("rosters-absent", lambda r: r.pop("expanded_rosters"), "review-wrong-mapping expanded_rosters"),
                ("blockers-bool", lambda r: r.update(open_blockers=False), "review-blocking"),
                ("blockers-string", lambda r: r.update(open_blockers="0"), "review-blocking")]
        for field in ("source_sha256", "tests_sha256", "tests_generation", "binary_sha256", "whole_suite_receipt"):
            rows += [(field + "-absent", lambda r, field=field: r.pop(field), "review-wrong-composition " + field),
                     (field + "-wrong-type", lambda r, field=field: r.update({field: {"INERT": True}}),
                      "review-wrong-composition " + field)]
        for row, change, needle in rows:
            with self.subTest(row=row):
                altered = copy.deepcopy(facts)
                change(altered["cross_family_review"])
                self.named_findings(check.validate_cross_family_review(altered, expected), needle)

    def test_ledger_comparison_identity(self):
        """k2 item 9: BET-59's comparison binds the repaired consumer head/binary, exact H/C and decisions."""
        self.core_rule("k2", "validate_ledger_comparison",
                         ("comparison-missing", "comparison-blocking", "comparison-wrong-owner",
                          "comparison-wrong-head", "comparison-wrong-consumer-binary"))
        check = self.check()
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        for row, change, needle in (
                ("decisions-duplicated", lambda r: r["decisions"].append(r["decisions"][0]), "comparison-decisions"),
                ("decisions-wrong-type", lambda r: r.update(decisions="scanner object reread changed"),
                 "comparison-decisions"),
                ("decision-empty", lambda r: r.update(decisions=[""]), "comparison-decisions"),
                ("decisions-empty", lambda r: r.update(decisions=[]), "comparison-blocking"),
                ("blockers-bool", lambda r: r.update(open_blockers=False), "comparison-blocking"),
                ("blockers-absent", lambda r: r.pop("open_blockers"), "comparison-blocking"),
                ("verdict-partial", lambda r: r.update(verdict="partial"), "comparison-blocking"),
                ("other-consumer-head", lambda r: r.update(consumer_head="7" * 40), "comparison-wrong-head"),
                ("other-C", lambda r: r.update(candidate=F), "comparison-wrong-head"),
                ("optional-39-parents", lambda r: r.update(parents=r["parents"] + ["e" * 40]), "comparison-wrong-head")):
            with self.subTest(row=row):
                altered = copy.deepcopy(facts)
                change(altered["comparison"])
                self.named_findings(check.validate_ledger_comparison(altered, expected), needle)
        # The consumer slice's evidence reader supplies the repair-stage binary map; the comparison binds one of them.
        bound = {"repair": {"binary_sha256_by_group": {"C": {"lean-reader": "9" * 64, "rocq-twin": "a" * 64}, "isolated": {}}}}
        other = {"repair": {"binary_sha256_by_group": {"C": {"lean-reader": "a" * 64, "rocq-twin": "b" * 64}, "isolated": {}}}}
        with self.subTest(row="repaired-consumer-binary-bound"):
            self.assertEqual(check.validate_ledger_comparison(facts, dict(expected, consumer=bound)), [])
        with self.subTest(row="binary-not-from-consumer-evidence"):
            self.named_findings(check.validate_ledger_comparison(facts, dict(expected, consumer=other)),
                                "comparison-wrong-consumer-binary")

    def test_parent_report_operational_failure(self):
        check = self.check()
        parent = self.baseline_roster()["parents"][-1]["parent"]
        for name, member in (("K1-carries-aef", parent), ("K1-carries-aef-retry", parent),
                             ("K4-carries-f89", F)):
            with self.subTest(row=name):
                text, code = self.native_carries(name)
                cls, findings = check.native_carriage_verdict(text, code, member, B, BASELINE_RELEASE)
                self.assertEqual(cls, "operational", findings)
                self.assertTrue(findings)
        text, code = self.native_carries("K2-carries-c8b")
        for row, altered, status in (("silent", "", code), ("usage", text, 2), ("crash", text, -11),
                                     ("parse", text[:-4], code)):
            with self.subTest(row=row):
                cls, findings = check.native_carriage_verdict(altered, status,
                    "c8bc272b6516aa17eb8606b63ae1ecdcbe64cf93", B, BASELINE_RELEASE)
                self.assertEqual(cls, "operational", findings)
                self.assertTrue(findings)
        with self.subTest(row="identified-exit-3-diagnostic-is-not-an-operational-error"):
            text, code = self.native_carries("K3-carries-41c")
            self.assertEqual(check.native_carriage_verdict(text, code, "41c0230962e76ac0a36f998c1c023fc959ba2544", B,
                                                           BASELINE_RELEASE), ("non-positive", []))
        # The raw authenticator: each operational state of one retained report fails, naming that parent.
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        raw, captures = self.native_carriage_roots(check, facts, expected)
        report = facts["carriage"]["baseline"]["reports"][parent]
        argv = ["knives", "release", "--repo", "rocq", "--series", "9.2", "members", BASELINE_RELEASE,
                "--carries", parent, "--json"]
        for row, stdout, status in (
                ("transport-error", self.native_carries("K1-carries-aef")[0].encode(), 3),
                ("unresolved-target", self.native_carries("K1-carries-aef-retry")[0].encode(), 3),
                ("silent", b"", report["exit"]), ("usage", report["text"].encode(), 2),
                ("crash", report["text"].encode(), -11), ("parse", report["text"].encode()[:-4], report["exit"]),
                ("rehearsal-target", self.native_variant(report["text"], lambda r: r["checks"][0].update(
                    target="release/9.2/inert-rehearsal")).encode(), report["exit"])):
            with self.subTest(row="raw-" + row):
                altered = dict(captures, **{raw["baseline_reports"][parent]:
                                           self.inert_carriage_capture(check, row, stdout, argv, status)})
                with self.assertRaisesRegex(check.RecordError, "^parent-report-unreadable " + parent):
                    check.authenticate_native_carriage(raw, altered, facts, expected)
        with self.subTest(row="raw-unreadable-bytes"):
            altered = dict(captures, **{raw["baseline_reports"][parent]:
                                       self.inert_carriage_capture(check, "bytes", b"\xff", argv, 3)})
            with self.assertRaisesRegex(check.RecordError, "unreadable"):
                check.authenticate_native_carriage(raw, altered, facts, expected)
        for row, change, needle in (
                ("raw-candidate-missing", lambda r, f: r["candidate_reports"].pop(parent), "candidate raw carriage missing"),
                ("raw-candidate-substituted", lambda r, f: r["candidate_reports"].update({"0" * 40: r["candidate_reports"].pop(parent)}),
                 "candidate raw carriage"),
                ("normalized-candidate-not-raw", lambda r, f: f["carriage"]["candidate"]["reports"][-1].update(
                    text=f["carriage"]["candidate"]["reports"][-1]["text"] + "\n"), "contradictory candidate parent"),
                ("normalized-baseline-not-raw", lambda r, f: f["carriage"]["baseline"]["reports"][parent].update(exit=0),
                 "contradictory baseline parent"),
                ("candidate-verify-other-target", lambda r, f: r.update(candidate_verify=r["baseline_verify"]),
                 "binding native candidate verify target"),
                ("probe-not-raw-authenticated", lambda r, f: r.update(original_probes={}), "contradictory diagnostic probes"),
                ("probe-other-member", lambda r, f: r.update(original_probes={O: r["original_probes"][F]}),
                 "diagnostic probe binding")):
            with self.subTest(row=row):
                altered_raw, altered_facts = copy.deepcopy(raw), dict(facts, carriage=copy.deepcopy(facts["carriage"]))
                change(altered_raw, altered_facts)
                with self.assertRaisesRegex(check.RecordError, needle):
                    check.authenticate_native_carriage(altered_raw, captures, altered_facts, expected)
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
        with self.subTest(row="rehearsal-target-name"):
            altered = copy.deepcopy(reports)
            parent = roster["parents"][1]["parent"]
            altered[parent]["text"] = self.native_variant(altered[parent]["text"], lambda r: r["checks"][0].update(
                target="release/9.2/inert-rehearsal"))
            self.named_findings(check.validate_baseline_carriage(roster, altered, audit),
                                "parent-report-unreadable " + parent, "native-carriage-binding target name", "frozen report")
        self.core_controls("k2", ("parent-report-missing-baseline", "parent-report-missing-candidate",
                                   "parent-report-extra", "parent-report-duplicate", "parent-substituted",
                                   "rehearsal-target-substituted"))

    def test_parent_positive_stays_positive(self):
        """A B-positive parent stays exact-positive at integer exit 0 at C; no disposition waives the pairing."""
        self.core_rule("k2", "validate_parent_carriage", ("positive-without-baseline-positive-candidate",))
        check = self.check()
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        positives = [r["parent"] for r in self.baseline_roster()["parents"] if r["class"] == "positive"]
        self.assertEqual(len(positives), 28)
        index = {r["member"]: i for i, r in enumerate(facts["carriage"]["candidate"]["reports"])}
        def with_report(parent, verdict, code):
            altered = dict(facts, carriage=copy.deepcopy(facts["carriage"]))
            row = altered["carriage"]["candidate"]["reports"][index[parent]]
            self.assertIsInstance(row["disposition"], dict, "every candidate row keeps its reviewed disposition")
            row.update(text=self.native_variant(row["text"], lambda r: r["checks"][0].update(verdict=verdict)), exit=code)
            return check.validate_parent_carriage(altered, expected)
        parent = positives[0]
        for spelling in ("carried-exact", "carried-rewritten", "carried-rebased"):
            with self.subTest(row="exact-positive", spelling=spelling):
                self.assertEqual(with_report(parent, spelling, 0), [])
            for code in (1, 2, 3, -9, 17):
                with self.subTest(row="native-positive-nonzero", spelling=spelling, exit=code):
                    self.named_findings(with_report(parent, spelling, code),
                                        "positive-without-baseline-positive-candidate " + parent, "native-positive-nonzero")
        for verdict, code in (("merged-then-edited", 3), ("conflicted", 1), ("not-carried", 1), ("rewritten", 0)):
            with self.subTest(row="disposition-cannot-waive", verdict=verdict):
                self.named_findings(with_report(parent, verdict, code), "positive-without-baseline-positive-candidate " + parent)
        for each in positives:
            with self.subTest(row="each-B-positive-parent", parent=each):
                self.named_findings(with_report(each, "merged-then-edited", 3),
                                    "positive-without-baseline-positive-candidate " + each)

    def test_inherited_disposition_binding(self):
        self.core_rule("k2", "validate_parent_carriage",
                         ("disposition-review-other-head", "disposition-review-other-diagnostic",
                          "inherited-disposition-missing", "inherited-disposition-wrong-baseline"))
        check = self.check()
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        non_positive = [r["parent"][:8] for r in self.baseline_roster()["parents"] if r["class"] == "non-positive"]
        self.assertEqual(non_positive, ["f231b89c", "0b60a090", "51818644", "01d11926", "2d3f4dda", "7dde1ee1",
                                        "94eb6a87", "41c02309", "aef865c8"])
        parent = "41c0230962e76ac0a36f998c1c023fc959ba2544"
        index = {r["member"]: i for i, r in enumerate(facts["carriage"]["candidate"]["reports"])}
        row = facts["carriage"]["candidate"]["reports"][index[parent]]
        with self.subTest(row="inherited-disposition-positive"):
            # A fully evidenced word-held-line disposition is accepted; the report stays non-positive carriage.
            self.assertEqual(check.native_carriage_verdict(row["text"], row["exit"], parent, expected["C"], INERT_RELEASE),
                             ("non-positive", []))
            self.assertEqual(check.validate_parent_carriage(facts, expected), [])
            altered = dict(facts, carriage=copy.deepcopy(facts["carriage"]))
            altered["carriage"]["new_ports"][0].update(text=self.native_variant(
                altered["carriage"]["new_ports"][0]["text"], lambda r: r["checks"][0].update(verdict="merged-then-edited")),
                exit=3)
            self.named_findings(check.validate_parent_carriage(altered, expected), "port-not-carried", "non-positive")
        for spelling in ("carried-exact", "carried-rewritten", "carried-rebased"):
            for code in (1, 2, 3, -9, 17):
                with self.subTest(row="native-positive-nonzero-at-B-non-positive-parent", spelling=spelling, exit=code):
                    altered = dict(facts, carriage=copy.deepcopy(facts["carriage"]))
                    changed = altered["carriage"]["candidate"]["reports"][index[parent]]
                    changed.update(text=self.native_variant(changed["text"], lambda r, s=spelling: r["checks"][0].update(
                        verdict=s)), exit=code)
                    self.named_findings(check.validate_parent_carriage(altered, expected),
                                        "unknown-carriage-shape " + parent, "native-positive-nonzero")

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
        self.assertEqual(check.native_carriage_verdict(text, code, parent, B, BASELINE_RELEASE), ("non-positive", []))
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
        """A new port never inherits a disposition: H's own raw report and its normalized copy must be positive."""
        self.core_rule("k2", "validate_parent_carriage", ("port-not-carried",))
        check = self.check()
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        h, c = expected["H"], expected["C"]
        port = facts["carriage"]["new_ports"][0]
        self.assertEqual(check.native_carriage_verdict(port["text"], 0, h, c, INERT_RELEASE), ("positive", []))
        def with_port(text, code, member=h):
            return dict(facts, carriage=dict(facts["carriage"], new_ports=[{"member": member, "text": text, "exit": code}]))
        for row, ports, needle in (("H-absent", [], "new ports missing " + h),
                                   ("optional-extra-port", [port, dict(port, member="e" * 40)], "new ports unexpected " + "e" * 40),
                                   ("H-duplicated", [port, port], "new ports duplicate " + h)):
            with self.subTest(row=row):
                altered = dict(facts, carriage=dict(facts["carriage"], new_ports=copy.deepcopy(ports)))
                self.named_findings(check.validate_parent_carriage(altered, expected), needle)
        argv = ["knives", "release", "--repo", "rocq", "--series", "9.2", "members", INERT_RELEASE, "--carries", h, "--json"]
        def raw_port(text, code=0):
            return {"port_report": "port"}, {"port": self.inert_carriage_capture(check, "port", text.encode(), argv, code)}
        def rebind(**fields):
            return self.native_variant(port["text"], lambda r: r["checks"][0].update(fields))
        raw, captures = raw_port(port["text"])
        with self.subTest(row="authenticated-raw-H-positive"):
            self.assertIsNone(check.authenticate_port_carriage(raw, captures, facts, expected))
        for spelling in ("carried-rewritten", "carried-rebased"):
            with self.subTest(row="raw-H-" + spelling):
                text = rebind(verdict=spelling)
                self.assertIsNone(check.authenticate_port_carriage(*raw_port(text), with_port(text, 0), expected))
        stale = self.inert_carriage_report(port["text"], "7" * 40, c, INERT_RELEASE)
        for row, roots, normalized, needle in (
                ("new-port-raw-missing", ({}, captures), facts, "^new-port-raw-missing"),
                ("new-port-raw-missing-unknown-capture", ({"port_report": "absent"}, captures), facts, "^new-port-raw-missing"),
                ("new-port-raw-missing-wrong-type", ({"port_report": ["port"]}, captures), facts, "^new-port-raw-missing"),
                ("new-port-raw-binding-stale-H", raw_port(stale), facts, "^new-port-raw-binding"),
                ("new-port-raw-binding-other-commit", raw_port(rebind(commit=B)), facts, "^new-port-raw-binding"),
                ("new-port-raw-binding-other-release", raw_port(rebind(target=BASELINE_RELEASE)), facts,
                 "^new-port-raw-binding"),
                ("new-port-raw-binding-normalized-text", (raw, captures), with_port(rebind(verdict="carried-rebased"), 0),
                 "^new-port-raw-binding"),
                ("new-port-raw-binding-normalized-exit", (raw, captures), with_port(port["text"], "0"),
                 "^new-port-raw-binding"),
                ("new-port-raw-binding-normalized-member", (raw, captures), with_port(port["text"], 0, member=F),
                 "^new-port-raw-binding"),
                ("port-not-carried-raw-conflicted", raw_port(rebind(verdict="conflicted"), 1), facts, "^port-not-carried"),
                ("port-not-carried-raw-merged", raw_port(rebind(verdict="merged-then-edited"), 3), facts, "^port-not-carried"),
                ("port-not-carried-raw-not-carried", raw_port(rebind(verdict="not-carried"), 1), facts, "^port-not-carried"),
                ("port-not-carried-raw-nonzero", raw_port(port["text"], 3), facts, "native-positive-nonzero"),
                ("port-not-carried-raw-bare-alias", raw_port(rebind(verdict="rebased")), facts, "native-bare-alias")):
            with self.subTest(row=row):
                with self.assertRaisesRegex(check.RecordError, needle):
                    check.authenticate_port_carriage(roots[0], roots[1], normalized, expected)
        with self.subTest(row="full-roots-authenticate-H-own-report"):
            full_raw, full_captures = self.native_carriage_roots(check, facts, expected)
            self.assertIsNone(check.authenticate_native_carriage(full_raw, full_captures, facts, expected))
            full_raw.pop("port_report")
            with self.assertRaisesRegex(check.RecordError, "^new-port-raw-missing"):
                check.authenticate_native_carriage(full_raw, full_captures, facts, expected)
        with self.subTest(row="new-port-raw-binding-plant"):
            planted = check.plant_fault("k2", "new-port-raw-binding", facts, expected)
            self.named_findings(check.validate_parent_carriage(planted, expected), "port-not-carried",
                                "native-carriage-binding")
            with self.assertRaisesRegex(check.RecordError, "^new-port-raw-binding"):
                check.authenticate_port_carriage(*raw_port(planted["carriage"]["new_ports"][0]["text"]), planted, expected)
        with self.subTest(row="mutation-roster"):
            known = check._known_cases("k2")
            self.assertLessEqual(set(NATIVE_CARRIAGE_FAILURE_ROWS) | {
                "new-port-raw-missing", "new-port-raw-binding", "port-not-carried", "original-fix-direct-parent-pr26",
                "original-fix-direct-parent-pr27", "dependency-pr27-history"}, known)
            self.assertNotIn("optional-port-not-carried", known)
            with self.assertRaisesRegex(ValueError, "optional-port-not-carried"):
                check.plant_fault("k2", "optional-port-not-carried", facts)

    def test_no_restored_defect(self):
        self.core_rule("k2", "validate_parent_carriage",
                         ("d2-comment-restored", "indmerge-present", "indmerge-interface-present"))

    # ================================================================== real native parsers (556-585)

    def test_native_carriage_verdicts(self):
        """The one native_carriage_verdict owner: the shared plan v40 matrix at the text, raw-capture,
        normalized-parent and new-port (H) boundaries. Changed reports are INERT mutations of real captures."""
        check = self.check()
        for name, member, code, expected in (
                ("K1-carries-aef-final", "aef865c8cfd84c53d3ae6f5998a9d083ff8f027e", 3, "non-positive"),
                ("K3-carries-41c", "41c0230962e76ac0a36f998c1c023fc959ba2544", 3, "non-positive"),
                ("K2-carries-c8b", "c8bc272b6516aa17eb8606b63ae1ecdcbe64cf93", 0, "positive"),
                ("K4-carries-f89-final", F, 1, "diagnostic")):
            with self.subTest(row=name):
                text, exit_code = self.native_carries(name)
                self.assertEqual(exit_code, code)
                self.assertEqual(check.native_carriage_verdict(text, code, member, B, BASELINE_RELEASE), (expected, []))
                for wrong in ((member, F, BASELINE_RELEASE), (O, B, BASELINE_RELEASE), (member, B, INERT_RELEASE)):
                    cls, findings = check.native_carriage_verdict(text, code, *wrong)
                    self.assertEqual(cls, "operational")
                    self.named_findings(findings, "native-carriage-binding")
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        index = {r["member"]: i for i, r in enumerate(facts["carriage"]["candidate"]["reports"])}
        accepted = ("positive", "non-positive", "diagnostic")
        for control, base, change, code, outcome in self.native_matrix():
            fixture, member = self.NATIVE_BASES[base][:2]
            captured = self.native_carries(fixture)[0]
            text = captured if change is None else self.native_variant(captured, change)
            argv = ["knives", "release", "--repo", "rocq", "--series", "9.2", "members", BASELINE_RELEASE,
                    "--carries", member, "--json"]
            with self.subTest(boundary="text", control=control, base=base, exit=code):
                cls, findings = check.native_carriage_verdict(text, code, member, B, BASELINE_RELEASE)
                if outcome in accepted:
                    self.assertEqual((cls, findings), (outcome, []))
                else:
                    self.assertEqual(cls, "operational", findings)
                    self.named_findings(findings, outcome)
            with self.subTest(boundary="raw", control=control, base=base, exit=code):
                if type(code) is int:
                    capture = self.inert_carriage_capture(check, "raw", text.encode(), argv, code)
                    self.assertEqual(check.native_carriage_capture(capture, member, B, BASELINE_RELEASE),
                                     check.native_carriage_verdict(text, code, member, B, BASELINE_RELEASE) + (text, code))
                else:
                    # record.py retains an integer process status; any other status is refused before parsing.
                    run = self.transport(self.tmpdir() / "raw", text.encode(), b"", 0, argv)
                    record = json.loads((run / "record.json").read_text())
                    if code is None:
                        del record["exit"]
                    else:
                        record["exit"] = code
                    (run / "record.json").write_text(json.dumps(record))
                    with self.assertRaises(check.RecordError):
                        check.capture_from_record(run)
            # B-positive c8b carries the pos rows; B-non-positive 41c carries the merged/diagnostic rows.
            parent = "c8bc272b6516aa17eb8606b63ae1ecdcbe64cf93" if base == "pos" else "41c0230962e76ac0a36f998c1c023fc959ba2544"
            with self.subTest(boundary="normalized-parent", control=control, base=base, exit=code):
                altered = dict(facts, carriage=copy.deepcopy(facts["carriage"]))
                row = altered["carriage"]["candidate"]["reports"][index[parent]]
                row.update(text=self.native_case(row["text"], base, change), exit=code)
                findings = check.validate_parent_carriage(altered, expected)
                if outcome in accepted:
                    # The unchanged reviewed disposition admits both diagnostics, without making them positive.
                    self.assertEqual(findings, [])
                else:
                    self.named_findings(findings, "unknown-carriage-shape " + parent, outcome)
            with self.subTest(boundary="new-port", control=control, base=base, exit=code):
                altered = dict(facts, carriage=copy.deepcopy(facts["carriage"]))
                port = altered["carriage"]["new_ports"][0]
                port.update(text=self.native_case(port["text"], base, change), exit=code)
                findings = check.validate_parent_carriage(altered, expected)
                if outcome == "positive":
                    self.assertEqual(findings, [])
                else:
                    self.named_findings(findings, "port-not-carried", *(() if outcome in accepted else (outcome,)))
        with self.subTest(row="one-owner"):
            literals = collections.Counter(node.value for node in ast.walk(ast.parse(CHECK_PY.read_text()))
                                           if isinstance(node, ast.Constant) and type(node.value) is str)
            self.assertEqual([literals[s] for s in ("carried-exact", "carried-rewritten", "carried-rebased", "rebased")],
                             [1, 1, 1, 0], "the native spelling table has one owner and no bare-alias allowlist")
            with mock.patch.object(check, "native_carriage_verdict", wraps=check.native_carriage_verdict) as owner:
                self.assertEqual(check.validate_parent_carriage(facts, expected), [])
                self.assertEqual(owner.call_count, 37 + 37 + 1 + 1)
                raw, captures = self.native_carriage_roots(check, facts, expected)
                owner.reset_mock()
                self.assertIsNone(check.authenticate_native_carriage(raw, captures, facts, expected))
                self.assertEqual(owner.call_count, 37 + 37 + 1 + 1)

    def test_native_carriage_capture_identity(self):
        """Native-shaped stdout is not carriage evidence without the exact measured knives invocation.

        These are strict synthetic recorder input measurements, not captured executable bytes. The same raw
        predicate protects H, both original-parent maps and the separate diagnostic probes.
        """
        check = self.check()
        facts, expected = self.inert_facts("k2"), self.expected_bindings()
        raw, captures = self.native_carriage_roots(check, facts, expected)
        self.assertEqual(facts["carriage"]["tool"]["binary_sha256"], self.KNIVES_BINARY_SHA256)
        self.assertIsNone(check.authenticate_native_carriage(raw, captures, facts, expected))
        parent = self.NATIVE_BASES["pos"][1]
        contexts = (
            ("H", raw["port_report"], expected["H"], expected["C"], INERT_RELEASE),
            ("baseline-parent", raw["baseline_reports"][parent], parent, B, BASELINE_RELEASE),
            ("candidate-parent", raw["candidate_reports"][parent], parent, expected["C"], INERT_RELEASE),
            ("diagnostic-probe", raw["original_probes"][F], F, expected["C"], INERT_RELEASE))

        def argument(index, value):
            return lambda capture: capture["record"]["argv"].__setitem__(index, value)

        def measurement(value):
            def change(capture):
                for field in ("inputs", "inputs_after"):
                    capture["record"][field][self.KNIVES_EXECUTABLE] = value
            return change

        def label_without_measurement(capture):
            capture["bindings"] = {"binary_sha256": {"knives": self.KNIVES_BINARY_SHA256}}
            capture["record"].update(inputs={}, inputs_after={})

        controls = (
            ("native-carriage-binary-different", measurement("0" * 64), "native-carriage-tool"),
            ("native-carriage-binary-absent", lambda c: c["record"].update(inputs={}, inputs_after={}),
             "native-carriage-tool"),
            ("native-carriage-binary-mistyped", measurement({"knives": self.KNIVES_BINARY_SHA256}),
             "native-carriage-tool"),
            ("native-carriage-binary-changed-during-run", lambda c: c["record"]["inputs_after"].update(
                {self.KNIVES_EXECUTABLE: "0" * 64}), "native-carriage-tool"),
            ("native-carriage-binary-unrelated-path", lambda c: c["record"].update(
                inputs={"/neutral/unrelated/knives": self.KNIVES_BINARY_SHA256},
                inputs_after={"/neutral/unrelated/knives": self.KNIVES_BINARY_SHA256}), "native-carriage-tool"),
            ("native-carriage-binary-label-only", label_without_measurement, "native-carriage-tool"),
            ("native-carriage-command-missing", lambda c: c["record"].pop("argv"), "native-carriage-command"),
            ("native-carriage-command-empty", lambda c: c["record"].update(argv=[]), "native-carriage-command"),
            ("native-carriage-command-null", lambda c: c["record"].update(argv=None), "native-carriage-command"),
            ("native-carriage-command-string", lambda c: c["record"].update(argv="knives release"),
             "native-carriage-command"),
            ("native-carriage-command-mistyped", argument(9, None), "native-carriage-command"),
            ("native-carriage-command-path-search", argument(0, "knives"), "native-carriage-command"),
            ("native-carriage-command-repo", argument(3, "neutral"), "native-carriage-command"),
            ("native-carriage-command-series", argument(5, "9.3"), "native-carriage-command"),
            ("native-carriage-command-target", argument(7, "release/9.2/inert-other"), "native-carriage-command"),
            ("native-carriage-command-member", argument(9, O), "native-carriage-command"),
            ("native-carriage-command-short-member", lambda c: c["record"]["argv"].__setitem__(
                9, c["record"]["argv"][9][:12]), "native-carriage-command"),
            ("native-carriage-command-missing-member", lambda c: c["record"]["argv"].pop(9), "native-carriage-command"),
            ("native-carriage-command-extra-query", lambda c: c["record"]["argv"].extend(["--carries", O]),
             "native-carriage-command"),
            ("native-carriage-command-no-json", lambda c: c["record"]["argv"].pop(), "native-carriage-command"),
            ("native-carriage-command-verify-not-carries", argument(8, "--verify"), "native-carriage-command"),
            ("native-carriage-helper", lambda c: c["record"].update(
                argv=["/neutral/tools/python3", "neutral_report.py"]), "native-carriage-command"),
            ("native-carriage-helper-same-basename", argument(0, "/neutral/helper/knives"), "native-carriage-tool"),
            ("native-carriage-selected-sidecar", lambda c: c.update(output="neutral-report.json"), "native-carriage-stdout"),
            ("native-carriage-substituted-stdout", lambda c: c.update(stdout=c["stdout"] + b"\n"), "native-carriage-stdout"))
        for boundary, identifier, member, target, target_name in contexts:
            original = captures[identifier]
            native = check.native_carriage_verdict(
                original["stdout"].decode(), original["record"]["exit"], member, target, target_name)
            self.assertIn(native[0], ("positive", "diagnostic"))
            for control, change, needle in controls:
                with self.subTest(boundary=boundary, control=control):
                    altered = dict(original, record=copy.deepcopy(original["record"]))
                    change(altered)
                    # Leave every native JSON field, the normalized report and carriage.tool unchanged.
                    cls, findings, text, code = check.native_carriage_capture(altered, member, target, target_name)
                    self.assertEqual(check.native_carriage_verdict(text, code, member, target, target_name), native)
                    self.assertEqual(cls, "operational", findings)
                    self.named_findings(findings, needle)
                    with self.assertRaisesRegex(check.RecordError, re.escape(needle)):
                        check.authenticate_native_carriage(raw, dict(captures, **{identifier: altered}), facts, expected)
        with self.subTest(row="measured-executable-at-another-absolute-path"):
            # The join uses the invoked path, not one special installation directory or a basename search.
            original = captures[raw["port_report"]]
            alternate = dict(original, record=copy.deepcopy(original["record"]))
            alternate["record"]["argv"][0] = "/neutral/alternate/knives"
            for field in ("inputs", "inputs_after"):
                alternate["record"][field]["/neutral/alternate/knives"] = alternate["record"][field].pop(
                    self.KNIVES_EXECUTABLE)
            self.assertEqual(check.native_carriage_capture(alternate, expected["H"], expected["C"], INERT_RELEASE)[:2],
                             ("positive", []))
        with self.subTest(row="unrelated-knives-input-does-not-select-the-tool"):
            original = captures[raw["port_report"]]
            extra = dict(original, record=copy.deepcopy(original["record"]))
            for field in ("inputs", "inputs_after"):
                extra["record"][field]["/neutral/unrelated/knives"] = "0" * 64
            self.assertIsNone(check.authenticate_port_carriage(raw, dict(captures, **{raw["port_report"]: extra}),
                                                              facts, expected))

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
        # Isolated typed transport around an authentic public result excerpt;
        # not an observed call of this endpoint and not a complete live bundle.
        for argv in (["dispatch", "api", "--path", "/api/v1/issues/BET-2469/handoffs/test/latest"],
                     ["dispatch", "results", "--issue", "BET-2469", "--json"]):
            with self.subTest(native_json_reader=argv[1]):
                directory = self.transport(self.tmpdir() / "result", self.fixture_bytes("representative/D/D1-result.json"),
                                           argv=argv)
                observed = check.capture_leaf(check.capture_from_record(directory), "json")
                self.assertEqual(observed, result)
                self.assertEqual(check.review_result_findings(observed, F, result["session"]), [])
        for argv in (["python3", "normalized-facts.py"],
                     ["dispatch", "api", "--path", "/api/v1/issues/BET-2469", "--jq", "{verdict:\"pass\"}"],
                     ["dispatch", "api", "--path", "/api/v1/issues/BET-2469/comments", "--method", "POST"],
                     ["dispatch", "api", "--path-file", "route.txt"]):
            with self.subTest(refused_json_reader=argv):
                directory = self.transport(self.tmpdir() / "not-native", self.fixture_bytes("representative/D/D1-result.json"),
                                           argv=argv)
                with self.assertRaises(check.RecordError):
                    check.capture_leaf(check.capture_from_record(directory), "json")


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

    def native_slice_header(self, check, name):
        """Strict synthetic release transports for native boundary tests, never observed release evidence."""
        root, expected = self.tmpdir(), self.expected_bindings()
        purpose = "publication-read" if name == "k3" else "release-read"
        identity = {key: copy.deepcopy(BT if key == "B_tree" else expected["release_tag"] if key == "tag" else expected[key])
                    for key in check.CAPTURE_FIELDS[purpose]}
        identity["build_profiles"] = {}
        header = dict(schema_version=1, collection_contract="bet2522-release-v2", check=name, B=B, B_tree=BT,
                      scope="release", identities={"release": identity}, expected=expected, evidence={},
                      raw={}, records={}, input_paths={}, files={}, executions={}, stages={})
        return root, header

    def native_slice_capture(self, check, root, header, name, stdout, argv, inputs=None, create=False):
        """Retain each input's real test bytes and all five native transport sidecars."""
        purpose = "publication-create" if create else "publication-read" if header["check"] == "k3" else "release-read"
        binding = {key: header["identities"]["release"][key] for key in check.CAPTURE_FIELDS[purpose]}
        files = dict(inputs or {})
        files["/w/identities/" + name + ".json"] = json.dumps(binding, sort_keys=True).encode()
        paths = {}
        for index, (original, raw) in enumerate(files.items()):
            relative = "inputs/" + name + "/" + str(index)
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            paths[original] = relative
        self.transport(root / name, stdout, argv=argv,
                       inputs={original: sha256(raw) for original, raw in files.items()})
        header["records"][name] = dict(path=name, kind="execution",
            bindings=paths["/w/identities/" + name + ".json"], output="stdout.txt")
        header["input_paths"][name] = paths
        return {"capture": name, "parser": "json", "pointer": ""}

    def finish_native_slice(self, check, root, header):
        header["files"] = {p.relative_to(root).as_posix(): check._file_identity(p)
                           for p in root.rglob("*") if p.is_file()}
        path = root / (header["check"] + ".json")
        check._save_json(path, header)
        return path

    def test_parent_reader_invoked_input(self):
        check = self.check()
        pinned, changed = b"INERT pinned reader bytes\n", b"INERT other reader bytes\n"
        for invocation in (["python3", "/work/bet790_reads.py", "k1"],
                           ["prlimit", "--as=2147483648", "python3", "/work/bet790_reads.py", "k1"],
                           ["/work/bet790_reads.py", "k1"], ["python3", "bet790_reads.py", "k1"]):
            with self.subTest(control="parent-reader-invoked-copy", invocation=invocation):
                root, header = self.native_slice_header(check, "k2")
                self.native_slice_capture(check, root, header, "reader", b"PASS\n", invocation,
                    inputs={"/kit/bet790_reads.py": pinned, "/work/bet790_reads.py": changed})
                record_path = root / "reader" / "record.json"
                record = json.loads(record_path.read_text())
                record["cwd"] = "/work"
                record_path.write_text(json.dumps(record))
                path = self.finish_native_slice(check, root, header)
                _, captures, _ = check.load_bundle(path, "k2")
                observed = check.capture_leaf(captures["reader"], "reader")
                self.assertEqual(observed["reader_sha256"], sha256(changed))
                self.assertNotEqual(observed["reader_sha256"], sha256(pinned))
                # A pinned /kit input cannot authorize a different invoked /work copy.
                with mock.patch.dict(check.PARENT_READERS, k1=("bet790_reads.py", sha256(pinned))):
                    self.named_findings(check.parent_reader_identity_findings("k1", observed), "reader digest k1")
        for argv in (["python3", "-c", "pass", "/kit/bet790_reads.py", "k1"],
                     ["python3", "-m", "inert", "/kit/bet790_reads.py", "k1"],
                     ["sh", "-c", "python3 /kit/bet790_reads.py k1"],
                     ["env", "python3", "/kit/bet790_reads.py", "k1"]):
            with self.subTest(unsupported=argv):
                capture = self.inert_capture(check, "reader", b"PASS\n", argv)
                capture["record"]["inputs"] = {"/kit/bet790_reads.py": sha256(pinned)}
                with self.assertRaisesRegex(check.RecordError, "reader invocation"):
                    check.capture_leaf(capture, "reader")
        root, header = self.native_slice_header(check, "k2")
        self.native_slice_capture(check, root, header, "reader", b"PASS\n",
            ["python3", "/work/bet790_reads.py", "k1"], inputs={"/kit/bet790_reads.py": pinned})
        _, captures, _ = check.load_bundle(self.finish_native_slice(check, root, header), "k2")
        with self.assertRaisesRegex(check.RecordError, "invoked reader input"):
            check.capture_leaf(captures["reader"], "reader")

    def test_parent_reader_native_controls(self):
        check = self.check()
        sources = {60: b"INERT v60 reader\n", 61: b"INERT v61 reader\n"}
        owners = b"inert-provenance-owner\n"
        pins = {name: ("bet790_reads_r3_v61.py", sha256(sources[61])) if name == "k3" else
                      ("bet790_reads.py", sha256(sources[60])) for name in ("k1", "k2", "k3", "k4", "k5")}
        root, header = self.native_slice_header(check, "k2")
        context = {"comment": {"body": '```rocq-release-slice-context\n{"owner_session":"inert-ledger-owner"}\n```'}}
        self.native_slice_capture(check, root, header, "context", json.dumps(context).encode(),
                                  ["dispatch", "api", "--path", "/inert/context"])
        rows, header["raw"]["parent_readers"] = [], {}
        for name, (filename, _) in pins.items():
            argv = ["prlimit", "--as=2147483648", "python3", "/kit/" + filename, name,
                    "--head", header["expected"]["H"]]
            inputs = {"/kit/" + filename: sources[61 if name == "k3" else 60]}
            if name in ("k2", "k3"):
                argv += ["--owner-sessions", "/w/owner-sessions.txt"]
                inputs["/w/owner-sessions.txt"] = b"inert-ledger-owner\n"
            if name == "k3":
                argv += ["--provenance-owner-sessions", "/w/provenance-owners.txt"]
                inputs["/w/provenance-owners.txt"] = owners
            self.native_slice_capture(check, root, header, name, b"PASS\n", argv, inputs)
            row = {key: dict(capture=name, parser="reader", pointer="/" + key)
                   for key in ("head", "argv", "exit", "reader_sha256", "provenance_owners_sha256")}
            row.update(name=dict(capture=name, parser="reader-name", pointer=""),
                       verdict=dict(capture=name, parser="reader-verdict", pointer="/verdict"),
                       owner_session=dict(capture="context", parser="dispatch-block:rocq-release-slice-context",
                                          pointer="/owner_session"))
            rows.append(row)
            header["raw"]["parent_readers"][name] = name
        header["evidence"]["parent_readers"] = rows
        source = self.finish_native_slice(check, root, header)
        original = {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
        # This is a parent-reader-only native collection, not a full k2 carriage/consumer acceptance fixture.
        # Only the unrelated applicability collector is omitted. Loading, input authentication, mutation
        # preparation, recollection and the shared parent-reader rule are the real implementations.
        with mock.patch.multiple(check, V60_SHA256=sha256(sources[60]), V61_SHA256=sha256(sources[61]),
                                 R3_OWNERS_SHA256=sha256(owners), PARENT_READERS=pins), \
                mock.patch.object(check, "authenticate_composition_applicability"):
            loaded, captures, blobs = check.load_bundle(source, "k2")
            self.assertEqual(check.validate_parent_reader_runs(check.collect_bundle(loaded, captures, blobs),
                                                               header["expected"]), [])
            for case in PARENT_READER_V61_CONTROLS:
                with self.subTest(control=case):
                    target = check._prepare_control_copy("k2", case, source, self.tmpdir())
                    loaded, captures, blobs = check.load_bundle(target, "k2")
                    facts = check.collect_bundle(loaded, captures, blobs)
                    self.named_findings(check.validate_parent_reader_runs(facts, header["expected"]), case)
                    row = next(r for r in facts["parent_readers"] if r["name"] ==
                               ("k1" if case == "parent-reader-v61-outside-k3" else "k3"))
                    for problem in check.parent_reader_identity_findings(row["name"], row):
                        self.assertIn(problem, check.validate_parent_reader_runs(facts, header["expected"]))
                    self.assertFalse((target.parent.parent / "preparation.json").exists())
        self.assertEqual({p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()},
                         original)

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
        # These retained X4/X5 forms are historical v60 runs: none passes the root-R3 provenance-owner input.
        self.assertNotIn("--provenance-owner-sessions", argv)
        return {"head": head, "argv": argv, "exit": record["exit"],
                "stdout": (run / "stdout.txt").read_text(), "stderr": (run / "stderr.txt").read_text(),
                "reader_sha256": readers[0], "provenance_owners_sha256": None}

    def test_parent_records_inventory(self):
        check = self.check()
        # v60 k1/k2/k4/k5 and v61 root k3 own the label grammar; v61 k3 reads the same three R3 labels.
        self.assertEqual(set(check.reader_labels()), set(V60_LABELS))
        self.assertEqual(len(list(check.reader_labels())), len(V60_LABELS))
        with self.subTest(row="R4-map-and-R5-case-populations"):
            # R4 map: 114 distinct kept source-and-conflict paths (97 kept + 17 EQ inherited) plus harness paths.
            kept = [r["path"] for r in check.source_hunk_census()["paths"] if r["disposition"] in ("kept", "byte-equal")]
            self.assertEqual((len(kept), len(set(kept))), (114, 114))
            self.assertEqual(tuple(check.HARNESS_PATHS), HARNESS_PATHS)
            self.assertFalse(set(kept) & set(HARNESS_PATHS))
            # R5 cases: the frozen 2486-key candidate roster.
            self.assertEqual(len(check.r1_required("candidate")), N_AT_H)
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
                if name == "k3":
                    # X4's k3 rows are historical v60 forms; they cannot establish v61 root-R3 behavior.
                    self.named_findings(findings, "reader digest k3", "provenance-owner-sessions missing")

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
                if name == "k3":
                    # Historical v60 root-k3 output form: PASS/0, but v60 has no current R3 authority.
                    self.assertEqual(facts["stdout"].splitlines()[-1], "PASS")
                    self.assertEqual(status, "fail")
                    self.assertEqual(findings, check.parent_reader_identity_findings("k3", facts))
                    self.named_findings(findings, "reader digest k3", "provenance-owner-sessions missing")
                else:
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
        # INERT normalized v61 root-k3 run of plan v40 line 1669; no actual v61 capture exists yet.
        v61 = {"head": "1" * 40, "exit": 0, "stdout": "PASS\n", "stderr": "", "reader_sha256": V61_SHA256,
               "provenance_owners_sha256": R3_OWNERS_SHA256,
               "argv": ["bet790_reads_r3_v61.py", "k3", "--pr", "999", "--pr-repo", "sjawhar/rocq", "--issue", "BET-2522",
                        "--owner-sessions", "owner-sessions.txt",
                        "--provenance-owner-sessions", "r3-provenance-owner-sessions.txt"]}
        h = self.expected_bindings()["H"]
        with self.subTest(row="v61-root-k3-PASS/0-at-H"):
            self.assertEqual(check.parent_reader_verdict("k3", v61, h), ("pass", []))
            self.assertEqual(check.parent_reader_identity_findings("k3", v61), [])
        flags = v61["argv"][-4:]
        for row, edit, name, needle in (
                ("k3-on-v60-digest", lambda f: f.update(reader_sha256=V60_SHA256), "k3", "reader digest k3"),
                ("k3-on-k7-candidate", lambda f: f.update(reader_sha256=K7_SHA256), "k3", "reader digest k3"),
                ("k3-v60-file-name", lambda f: f["argv"].__setitem__(0, "bet790_reads.py"), "k3", "reader file k3"),
                ("v61-for-k1", lambda f: f["argv"].__setitem__(1, "k1"), "k1", "reader digest k1"),
                ("v61-for-k4", lambda f: f["argv"].__setitem__(1, "k4"), "k4", "reader digest k4"),
                ("k3-command-mismatch", lambda f: f["argv"].__setitem__(1, "k2"), "k3", "reader command k3"),
                ("owners-flag-missing", lambda f: f.update(argv=f["argv"][:-2], provenance_owners_sha256=None), "k3",
                 "provenance-owner-sessions missing"),
                ("owners-flag-repeated", lambda f: f["argv"].extend(flags[2:]), "k3", "provenance-owner-sessions missing"),
                ("owners-digest-unauthenticated", lambda f: f.update(provenance_owners_sha256=None), "k3",
                 "provenance-owner-sessions digest"),
                ("owners-digest-wrong", lambda f: f.update(provenance_owners_sha256="0" * 64), "k3",
                 "provenance-owner-sessions digest"),
                ("owners-is-the-ledger-file", lambda f: f["argv"].__setitem__(-1, "owner-sessions.txt"), "k3",
                 "provenance-owner-sessions conflated"),
                ("ledger-owner-sessions-missing", lambda f: f.update(argv=f["argv"][:-4] + flags[2:]), "k3",
                 "owner-sessions missing"),
                ("v61-provenance-read-error", lambda f: f.update(exit=2, stdout="READ ERROR R3 provenance [K3_OWNER_INPUT]: "
                 "explicit --provenance-owner-sessions FILE is required\n"), "k3", "READ ERROR R3 provenance"),
                ("v61-blocking-fail", lambda f: f.update(exit=1, stdout="FAIL R3 open blocking findings\n"), "k3", "FAIL"),
                ("v61-another-head", lambda f: f.update(head=F), "k3", "reader head")):
            with self.subTest(v61=row):
                altered = copy.deepcopy(v61)
                edit(altered)
                status, findings = check.parent_reader_verdict(name, altered, h)
                self.assertEqual(status, "fail")
                self.named_findings(findings, needle)
        self.core_rule("k2", "validate_parent_reader_runs",
                       ("parent-reader-missing", "parent-reader-wrong-head", "parent-reader-wrong-owner-session")
                       + PARENT_READER_V61_CONTROLS)

    # ================================================================== consumer observations (606-667)

    def consumer_rosters(self):
        proposed = self.fixture_json("consumer/proposed-cases-roster.json.gz")
        existing = self.fixture_json("consumer/existing-controls-roster.json")
        typed = self.fixture_json("consumer/e-typed-expectations-v5.public.json")
        check = self.check()
        self.assertEqual((typed["schema_version"],typed["table_version"]),(1,5))
        source_ids = [row["node"]+"["+row["case"]+"]" for row in proposed["cases"] if row["section"]=="E"]
        self.assertEqual(typed["case_ids"],source_ids)
        self.assertEqual(len(source_ids),68)
        definitions = {row["case_id"]:row for row in typed["rows"]}
        self.assertEqual((len(definitions),len(typed["rows"])),(68,68))
        self.assertEqual(set(definitions),set(source_ids))
        for row in proposed["cases"]:
            if row["section"]=="E":
                definition = definitions[row["node"]+"["+row["case"]+"]"]
                for stage in ("before","after"):
                    row["observations"][stage] = self.consumer_e_observations(definition,typed,stage)
                self.assertIs(type(definition["changed"]),bool)
                # E binds the complete emitted projection; this checks transition metadata, not ordinary status.
                self.assertEqual(not check._same(row["observations"]["before"],row["observations"]["after"]),
                                 definition["changed"])
        return proposed,existing

    def _json_pointer(self, document, pointer):
        self.assertTrue(pointer.startswith("/"), pointer)
        current = document
        for token in pointer[1:].split("/"):
            key = token.replace("~1", "/").replace("~0", "~")
            self.assertIsInstance(current, dict)
            self.assertIn(key, current)
            current = current[key]
        return current

    def assert_allowance_predicate(self, name, operands, value):
        self.assertEqual(set(operands), {"allowance", "started", "now", "result"})
        self.assertIs(type(operands["allowance"]), int)
        self.assertIs(type(operands["result"]), int)
        self.assertIsInstance(operands["started"], (int, float))
        self.assertNotIsInstance(operands["started"], bool)
        self.assertIsInstance(operands["now"], (int, float))
        self.assertNotIsInstance(operands["now"], bool)
        self.assertTrue(math.isfinite(operands["started"]) and math.isfinite(operands["now"]))
        self.assertGreaterEqual(operands["now"], operands["started"])
        self.assertEqual(operands["result"], operands["allowance"] - math.ceil(operands["now"] - operands["started"]))
        self.assertIs(type(value), int)
        self.assertEqual(value, operands["result"])
        if name == "remaining_whole_seconds_of_300":
            self.assertEqual(operands["allowance"], 300)
            self.assertTrue(1 <= value <= 300)
        else:
            self.assertEqual(name, "positive_whole_seconds_remaining_in_the_callers_allowance")
            self.assertGreaterEqual(value, 1)

    def consumer_e_observations(self, definition, source, stage):
        """Instantiate source-only typed fields and verify payload-root operand context."""
        self.assertIn(stage, ("before", "after"))
        context_uses = []

        def value(expected, path):
            if isinstance(expected, dict):
                if "predicate" in expected:
                    self.assertEqual(set(expected) - {"predicate", "operands"}, set())
                    name = expected["predicate"]
                    self.assertIn(name, source["predicates"])
                    witness = copy.deepcopy(source["inert_predicate_values"][name])
                    if "operands" in expected:
                        context_uses.append((path, name, expected["operands"], witness))
                    return witness
                return {key: value(child, path + (key,)) for key, child in expected.items()}
            if isinstance(expected, list):
                return [value(child, path + (index,)) for index, child in enumerate(expected)]
            return expected

        observations = {}
        for field in definition["fields"]:
            name = field["name"]
            if "pointer" in field:
                parts = field["pointer"].split("/")
                self.assertEqual(parts[:2], ["", "observations"])
                self.assertEqual(len(parts), 3)
                name = parts[2].replace("~1", "/").replace("~0", "~")
                self.assertEqual(name, field["name"])
            self.assertNotIn(name, observations)
            observations[name] = value(field[stage], (name,))
        payload = {"observations": observations}
        for _path, name, operand_pointer, witness in context_uses:
            self.assertTrue(operand_pointer.startswith("/observations/"), operand_pointer)
            operands = self._json_pointer(payload, operand_pointer)
            self.assert_allowance_predicate(name, operands, witness)
        return observations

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
        check = self.check()
        rows = []
        for row in proposed["cases"]:
            group = next(g for g, nodes in execution["groups"].items() if row["node"] in nodes)
            changed = check._consumer_changed(row)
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
            identity = {key:value for key,value in expected.items() if key!="observations"}
            self.assertEqual(check._scanner_observation_identity_findings(record,identity),[])
            wrong_value = dict(record,observations={"independent-value-regression":999})
            self.assertEqual(check._scanner_observation_identity_findings(wrong_value,identity),[])
            self.assertEqual(check.scanner_observation_findings(wrong_value,expected),["observations"])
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
        # INERT typed parser/join inputs, not manufactured JUnit XML, collection output or release evidence.
        # An existing control has no scanner_observed property, so this never substitutes a schema for E's
        # blocked typed observations. The raw authenticator calls this exact owner after authenticating JUnit.
        key = expected["existing"][0]
        binding = {key: {"group": "isolated", "nodeid": "INERT-nodeid", "junit_id": "INERT-junit-id"}}
        native = [{"collected_id": "INERT-junit-id", "status": "passed", "scanner_observed": None}]
        normalized = {key: {"case_id": key, "status": "passed"}}
        lines = collections.Counter({"INERT-nodeid": 1})
        with self.subTest(row="consumer-parsed-row-join"):
            self.assertEqual(check.authenticate_consumer_group("isolated", binding, native, lines, normalized, {}),
                             {key: True})
        for row, runs, counts, states, reason in (
                ("missing-normalized-row", native, lines, {}, "missing normalized consumer row " + key),
                ("duplicate-junit-id", native + native, lines, normalized, "duplicate JUnit identity isolated"),
                ("missing-junit-id", [], lines, normalized, "missing JUnit execution " + key),
                ("missing-collected-id", native, collections.Counter(), normalized, "missing collected pytest ID " + key),
                ("duplicate-collected-id", native, collections.Counter({"INERT-nodeid": 2}), normalized,
                 "missing collected pytest ID " + key),
                ("contradictory-junit-status", [dict(native[0], status="failed")], lines, normalized,
                 "contradictory JUnit status " + key),
                ("extra-junit-row", native + [dict(native[0], collected_id="INERT-extra-id")], lines, normalized,
                 "unexpected JUnit executions isolated")):
            with self.subTest(row=row):
                with self.assertRaisesRegex(check.RecordError, "^" + re.escape(reason) + "$"):
                    check.authenticate_consumer_group("isolated", binding, runs, counts, states, {})

    def test_consumer_e_symbol_source_boundary(self):
        """E uses typed symbol templates and exact literals, never ordinary resolver context selection."""
        check = self.check()
        test = self
        template_path = "/inert/source[0].vo"
        replacement_path = "/inert/other/B.vo"
        q_text = 'INERT refusal "/inert/source[0].vo": proof context.'
        p_text = 'INERT refusal "/inert/source[0].vo".'
        literal = " (in library T.Swap)"
        symbol_table = {
            "Q": [{"text": q_text, "applies_to": {"path": template_path}},
                  {"text": "INERT fixed proof Q", "applies_to": "all"}],
            "P": [{"text": p_text, "applies_to": {"path": template_path}}]}

        class BoundaryResolver:
            def __init__(self):
                self.table = copy.deepcopy(symbol_table)
                self.calls = []

            def select(self, symbol, row):
                if row["section"] == "E":
                    test.fail("E must not call Resolver.select")
                self.calls.append(("select", symbol))
                return self.table[symbol][0]["text"]

            def key(self, key, row, path, stage):
                if row["section"] == "E":
                    test.fail("E must not call Resolver.key")
                self.calls.append(("key", key))
                return key

            def value(self, value, row, stage):
                if row["section"] == "E":
                    test.fail("E must not call Resolver.value")
                self.calls.append(("value", stage))
                if type(value) is str and value in self.table:
                    return self.select(value, row)
                if type(value) is dict:
                    return {self.key(key, row, (), stage): self.value(child, row, stage)
                            for key, child in value.items()}
                if type(value) is list:
                    return [self.value(child, row, stage) for child in value]
                return copy.deepcopy(value)

        class BoundaryReader:
            SYMBOLS = frozenset(("Q", "P"))

            def __init__(self):
                self.calls = []

            def classify(self, section, path, value):
                if section == "E":
                    raise AssertionError("E leaves are not reviewed by classify")
                self.calls.append((section, path, value))
                return "literal", "INERT non-E literal"

        def sources(before_symbol, after_symbol, before_text, after_text, section="E"):
            row = {"section": section, "node": "inert/test_e.py::test_symbol", "case": "inert-symbol",
                   "params": {}, "observations": {
                       "before": {"report": {"fatal_error": before_symbol, "rlt_fatal_where": literal}},
                       "after": {"report": {"fatal_error": after_symbol, "rlt_fatal_where": literal}}}}
            binding = {"case_id": row["node"] + "[" + row["case"] + "]", "changed": False, "fields": [
                {"name": "report", "type": "object",
                 "before": {"fatal_error": before_text, "rlt_fatal_where": literal},
                 "after": {"fatal_error": after_text, "rlt_fatal_where": literal}}]}
            return row, binding

        for spelling in ("template", "substituted-quoted-path"):
            before = q_text if spelling == "template" else q_text.replace(template_path, replacement_path)
            after = p_text if spelling == "template" else p_text.replace(template_path, replacement_path)
            for after_symbol, after_value, changed in (("P", after, True), ("Q", before, False)):
                row, binding = sources("Q", after_symbol, before, after_value)
                resolver, reader = BoundaryResolver(), BoundaryReader()
                with self.subTest(E_symbol=spelling, after_symbol=after_symbol):
                    self.assertIs(check._consumer_changed(row, binding, resolver, reader), changed)
                    self.assertEqual(resolver.calls, [])
                    self.assertEqual(reader.calls, [])
        with self.subTest(E_symbol="non-first-exact-entry"):
            row, binding = sources("Q", "Q", "INERT fixed proof Q", "INERT fixed proof Q")
            self.assertFalse(check._consumer_changed(row, binding, BoundaryResolver(), BoundaryReader()))

        invalid = (
            ("different-symbol-text", p_text),
            ("altered-template", q_text.replace("refusal", "different refusal")),
            ("unquoted-path", q_text.replace('"'+template_path+'"', replacement_path)),
            ("empty-quoted-path", q_text.replace(template_path, "")),
            ("extra-quoted-text", q_text.replace(template_path, '/inert/A.vo" extra "/inert/B.vo')),
            ("null", None), ("Boolean", False), ("integer", 0), ("array", []), ("object", {}))
        for fault, bound in invalid:
            row, binding = sources("Q", "P", bound, p_text)
            with self.subTest(E_symbol_conflict=fault):
                with self.assertRaisesRegex(check.RecordError, "^consumer source conflict "):
                    check._consumer_changed(row, binding, BoundaryResolver(), BoundaryReader())
        with self.subTest(E_symbol_conflict="missing-authenticated-symbol"):
            row, binding = sources("Q", "P", q_text, p_text)
            resolver = BoundaryResolver()
            resolver.table.pop("Q")
            with self.assertRaisesRegex(check.RecordError, "^consumer source conflict "):
                check._consumer_changed(row, binding, resolver, BoundaryReader())

        row, binding = sources("Q", "P", q_text, p_text)
        binding["fields"][0]["after"]["rlt_fatal_where"] = literal + " "
        with self.subTest(E_literal="space-containing-mismatch"):
            with self.assertRaisesRegex(check.RecordError, "^consumer source conflict "):
                check._consumer_changed(row, binding, BoundaryResolver(), BoundaryReader())

        # Other sections retain context selection and classification, without E's template substitution rule.
        row, binding = sources("Q", "P", q_text, p_text, section="B")
        resolver, reader = BoundaryResolver(), BoundaryReader()
        with self.subTest(non_E="ordinary-resolution"):
            self.assertTrue(check._consumer_changed(row, binding, resolver, reader))
            for method in ("value", "key", "select"):
                self.assertTrue(any(call[0] == method for call in resolver.calls), method)
            self.assertTrue(reader.calls)
        binding["fields"][0]["before"]["fatal_error"] = q_text.replace(template_path, replacement_path)
        with self.subTest(non_E="no-template-waiver"):
            with self.assertRaisesRegex(check.RecordError, "^consumer source conflict "):
                check._consumer_changed(row, binding, BoundaryResolver(), BoundaryReader())

    def test_consumer_nested_typed_assertion_population(self):
        """Typed nested objects supply values but cannot add an ordinary AFTER assertion."""
        check = self.check()
        q_text = "INERT authenticated refusal"

        class SymbolResolver:
            table = {"Q": [{"text": q_text}]}

        class SymbolReader:
            SYMBOLS = ("Q",)

        source = {"report": {"fatal_error": "Q"}}
        for case, before_extra, after_extra in (
                ("emitted-change", {"extra": 0}, {"extra": 1}),
                ("emitted-after-only", {}, {"extra": 1}),
                ("before-only-source", {"before_only": 0}, {"before_only": 1})):
            row = {"section": "E", "node": "inert/test_nested.py::test_report", "case": case,
                   "observations": {"before": copy.deepcopy(source), "after": copy.deepcopy(source)}}
            if case == "before-only-source":
                row["observations"]["before"]["report"]["before_only"] = 0
            binding = {"changed": True, "fields": [
                {"name": "report", "before": dict(before_extra, fatal_error=q_text),
                 "after": dict(after_extra, fatal_error=q_text)}]}
            with self.subTest(case=case):
                self.assertFalse(check._consumer_changed(row, binding, SymbolResolver(), SymbolReader()))
        for stage in ("before", "after"):
            binding = {"changed": False, "fields": [
                {"name": "report", "before": {"fatal_error": q_text}, "after": {"fatal_error": q_text}}]}
            binding["fields"][0][stage] = {"extra": 1}
            row = {"section": "E", "node": "inert/test_nested.py::test_report", "case": "missing-asserted-key",
                   "observations": {"before": copy.deepcopy(source), "after": copy.deepcopy(source)}}
            with self.subTest(missing=stage), self.assertRaisesRegex(check.RecordError, "^consumer source conflict "):
                check._consumer_changed(row, binding, SymbolResolver(), SymbolReader())

        nested = {"report": {"nested": {"fatal_error": "Q"}, "items": [{"fatal_error": "Q"}]}}
        row = {"section": "E", "node": "inert/test_nested.py::test_report", "case": "recursive-population",
               "observations": {"before": copy.deepcopy(nested), "after": copy.deepcopy(nested)}}
        field = {"name": "report"}
        for index, stage in enumerate(("before", "after")):
            field[stage] = {"nested": {"fatal_error": q_text, "extra": index},
                            "items": [{"fatal_error": q_text, "extra": index}]}
        binding = {"changed": True, "fields": [field]}
        self.assertFalse(check._consumer_changed(row, binding, SymbolResolver(), SymbolReader()))

    def test_consumer_prose_dict_distinct_typed_keys(self):
        """Prose description dicts bind whole typed values; literal leaves still require overlap."""
        check = self.check()
        source = {"ending": "(L, cpu_time)", "vm_off_unfinished": "no",
                  "raw_parser": "ran true; ...", "post_host": "ran true; ..."}

        class ProseReader:
            def classify(self, section, path, value):
                return {"ending": "compound", "vm_off_unfinished": "prose",
                        "raw_parser": "compound", "post_host": "prose"}.get(path[-1], "literal"), "INERT source leaf"

        for typed_changed, other_changed in ((False, False), (False, True), (True, False), (True, True)):
            changed = typed_changed or other_changed
            row = {"section": "B", "node": "grading-tools/tests/test_compare.py::test_bet2522_scanner_refusal_preserves_comparator_ending",
                   "case": "CP-table-cpu-table-worker-1-none-true-0-vm_on",
                   "observations": {
                       "before": {"comparator_ending": copy.deepcopy(source), "value": 0},
                       "after": {"comparator_ending": copy.deepcopy(source), "value": int(other_changed)}}}
            binding = {"changed": False, "fields": [{
                "name": "comparator_ending", "before": {"verdict_present": False, "no_verdict": True},
                "after": {"verdict_present": typed_changed, "no_verdict": not typed_changed}}]}
            for stage in ("before", "after"):
                with self.subTest(typed_changed=typed_changed, other_changed=other_changed, stage=stage):
                    self.assertIs(check._consumer_asserted_projection(source, binding["fields"][0][stage]),
                                  binding["fields"][0][stage])
                    self.assertTrue(check._consumer_source_overlap(
                        source, source, binding["fields"][0][stage], row, ProseReader(), None, stage,
                        {"observations": row["observations"][stage]}, ("comparator_ending",)))
            with self.subTest(typed_changed=typed_changed, other_changed=other_changed):
                self.assertIs(check._consumer_changed(row, binding, reader=ProseReader()), changed)
            for stage in ("before", "after"):
                altered = copy.deepcopy(row)
                altered["observations"][stage]["comparator_ending"]["literal"] = "exact"
                with self.subTest(typed_changed=typed_changed, other_changed=other_changed, missing_literal=stage), \
                        self.assertRaisesRegex(check.RecordError, "^consumer source conflict "):
                    check._consumer_changed(altered, binding, reader=ProseReader())

    def test_consumer_list_source_overlap(self):
        check = self.check()
        row = {"section": "E", "node": "inert/test_lists.py::test_errors", "case": "symbol-list",
               "observations": {"before": {"errors": ["Q"]}, "after": {"errors": ["P"]}}}

        class SymbolResolver:
            table = {"Q": [{"text": "INERT Q"}], "P": [{"text": "INERT P"}]}

        class SymbolReader:
            SYMBOLS = ("Q", "P")

        binding = {"changed": False, "fields": [{"name": "errors", "before": ["INERT Q"], "after": ["INERT P"]}]}
        self.assertTrue(check._consumer_changed(row, binding, SymbolResolver(), SymbolReader()))
        for label, value in (("wrong-symbol", ["INERT Q"]), ("short", []), ("long", ["INERT P", "extra"])):
            altered = copy.deepcopy(binding)
            altered["fields"][0]["after"] = value
            with self.subTest(list_binding=label), self.assertRaisesRegex(check.RecordError, "^consumer source conflict "):
                check._consumer_changed(row, altered, SymbolResolver(), SymbolReader())
        self.assertFalse(check._consumer_source_overlap(
            ["Q"], [], ["INERT Q"], row, SymbolReader(), SymbolResolver(), "before", {}))

        predicate = {"predicate": "non_negative_finite_number"}
        paths = []

        class ListReader:
            def classify(self, section, path, value):
                paths.append(path)
                return ("prose" if " " in value else "literal"), "INERT list leaf"

            def compare(self, expected, observed, payload):
                if expected != predicate or type(observed) is not int or observed < 0:
                    yield (), "predicate_not_satisfied", expected, observed

        raw = [predicate, "reviewed source prose"]
        row = dict(row, section="N", case="predicate-list",
                   observations={"before": {"errors": raw}, "after": {"errors": raw}})
        binding = {"changed": True, "fields": [{"name": "errors", "before": [0, "bound prose"],
                                               "after": [0, "other prose"]}]}
        self.assertTrue(check._consumer_changed(row, binding, reader=ListReader()))
        self.assertIn(("errors", 1), paths)
        binding["fields"][0]["after"][0] = -1
        with self.assertRaisesRegex(check.RecordError, "^consumer source conflict "):
            check._consumer_changed(row, binding, reader=ListReader())
        self.assertTrue(check._consumer_source_overlap(
            ["E"], [1, 2], [1, 2], row, ListReader(), None, "before", {}))
        self.assertFalse(check._consumer_source_overlap(
            ["E"], [1, 2], [1], row, ListReader(), None, "before", {}))

    def test_consumer_resolved_symbol_key_pointer(self):
        check, calls = self.check(), []

        class KeyResolver:
            def key(self, name, row, path, stage):
                calls.append((name, path, stage))
                return "bound-tag" if name == "TAG" else name

            def value(self, value, row, stage, path=()):
                if type(value) is dict:
                    return {self.key(name, row, path, stage): self.value(child, row, stage, path + (name,))
                            for name, child in value.items()}
                if type(value) is list:
                    return [self.value(child, row, stage, path + (index,)) for index, child in enumerate(value)]
                return value

        row = {"section": "G", "node": "inert/test_keys.py::test_tag", "case": "symbol-key",
               "observations": {"before": {"TAG": {"rows": [{"value": 0}]}},
                                "after": {"TAG": {"rows": [{"value": 1}]}}}}
        binding = {"changed": False, "fields": [
            {"name": "value", "pointer": "/bound-tag/rows/0/value", "before": 0, "after": 1}]}
        self.assertTrue(check._consumer_changed(row, binding, KeyResolver()))
        self.assertIn(("rows", ("TAG",), "BEFORE"), calls)
        binding["fields"][0]["after"] = 2
        with self.assertRaisesRegex(check.RecordError, "^consumer source conflict "):
            check._consumer_changed(row, binding, KeyResolver())

    def test_consumer_whole_projection_nested_pointers(self):
        check = self.check()
        row = {"section": "E", "node": "inert/test_projection.py::test_nested", "case": "prose-pointers",
               "observations": {"before": "reviewed BEFORE projection", "after": "reviewed AFTER projection"}}
        binding = {"part": "engine", "changed": False, "fields": [
            {"name": "value", "pointer": "/observations/left/value", "before": 0, "after": 1},
            {"name": "value", "pointer": "/observations/right/value", "before": 0, "after": 0}]}
        self.assertTrue(check._consumer_changed(row, binding))
        binding["fields"][0]["after"] = 0
        self.assertFalse(check._consumer_changed(row, binding))

    def test_consumer_pinned_source_errors(self):
        check = self.check()
        predicate = {"predicate": "non_negative_finite_number"}
        for operation in ("value", "classify", "compare-overlap", "compare-classification"):
            for exception in (AssertionError, KeyError, ValueError, TypeError):
                row = {"section": "N", "node": "inert/test_source.py::test_error", "case": operation,
                       "observations": {"before": {"value": 0}, "after": {"value": 0}}}
                binding = None

                class FailingResolver:
                    def value(self, value, row, stage):
                        if operation == "value":
                            raise exception("inert resolver failure")
                        return copy.deepcopy(value)

                class FailingReader:
                    def classify(self, section, path, value):
                        raise exception("inert classify failure")

                    def compare(self, expected, observed, payload):
                        yield from ()
                        raise exception("inert compare failure")

                if operation == "classify":
                    row["observations"] = {stage: {"value": "unreviewed source prose"} for stage in ("before", "after")}
                    binding = {"changed": False, "fields": [
                        {"name": "value", "before": "bound prose", "after": "bound prose"}]}
                elif operation.startswith("compare"):
                    row["observations"]["before"]["value"] = predicate
                    if operation == "compare-overlap":
                        row["observations"]["after"]["value"] = predicate
                        binding = {"changed": False, "fields": [{"name": "value", "before": 0, "after": 0}]}
                with self.subTest(operation=operation, exception=exception.__name__), \
                        self.assertRaises(check.RecordError) as error:
                    check._consumer_changed(row, binding, FailingResolver(), FailingReader())
                self.assertIn(row["node"] + "[" + operation + "]", str(error.exception))
                self.assertIsInstance(error.exception.__cause__, exception)

    def test_consumer_change_classification(self):
        """Ordinary AFTER assertions determine status; every stage still checks its complete values."""
        check = self.check()

        class LiteralResolver:
            def value(self, value, row, stage):
                return copy.deepcopy(value)

        resolver = LiteralResolver()

        def source(case, before, after, changed_fields):
            return {
                "section": "N", "node": "inert/test_ordinary.py::test_ordinary", "case": case,
                "observations": {
                    "before": before, "after": after, "changed_fields": changed_fields,
                    "asserted_before_only": sorted(before.keys() - after.keys()),
                    "asserted_after_only": sorted(after.keys() - before.keys())}}

        shared = source("unchanged-shared", {"value": 0}, {"value": 0}, [])
        absence = source("before-only-absence",
                         {"value": 0, "wire.object_reread": {"$absent": True}}, {"value": 0}, [])
        changed = source("changed-after", {"value": 0}, {"value": 1}, ["value"])
        flat = source("literal-dotted-key", {"value": 0, "post_host.target": None},
                      {"value": 0, "post_host.target": "Lib.A"}, ["post_host.target"])
        typed_value = source("Boolean-is-not-integer", {"value": True}, {"value": 1}, ["value"])
        arrays = source("array-order-and-types", {"value": [1, True]}, {"value": [True, 1]}, ["value"])
        nullable = source("absent-is-not-null", {"value": {"$absent": True}}, {"value": None}, ["value"])
        undeclared_shared = copy.deepcopy(absence)
        undeclared_shared["case"] = "resolved-shared-without-declaration"
        del undeclared_shared["observations"]["changed_fields"]
        undeclared_changed = copy.deepcopy(changed)
        undeclared_changed["case"] = "resolved-change-without-declaration"
        del undeclared_changed["observations"]["changed_fields"]
        specimens = ((shared, False), (absence, False), (changed, True), (flat, True), (arrays, True),
                     (nullable, True), (typed_value, True), (undeclared_shared, False), (undeclared_changed, True))

        def normalized(row, stage, status, binding=None):
            cid = row["node"] + "[" + row["case"] + "]"
            control_node = "inert/test_ordinary.py::test_existing"
            expectation = {
                "stage": stage, "cases": {cid: self.scanner_case_expected(row, "isolated", stage)},
                "proposed_roster": {"cases": [copy.deepcopy(row)]},
                "existing_roster": {"selectors": [
                    {"function": control_node, "cases": [{"id": "kept"}]}]},
                "groups": {"isolated": [row["node"]]},
                "binary_sha256_by_group": self.consumer_group_binaries()}
            facts = {"stage": stage, "groups": ["isolated"], "rows": [
                {"case_id": cid, "group": "isolated", "status": status,
                 "scanner_observed": self.scanner_record(row, "isolated", stage)},
                {"case_id": control_node + "[kept]", "group": "isolated", "status": "passed"}]}
            if binding is not None:
                expectation["typed_rows"] = {cid: copy.deepcopy(binding)}
                values = expectation["cases"][cid]["observations"]
                for field in binding["fields"]:
                    values[field["name"]] = copy.deepcopy(field["before" if stage == "baseline" else "after"])
                facts["rows"][0]["scanner_observed"]["observations"] = copy.deepcopy(values)
            return facts, expectation

        for row, changes_after in specimens:
            label = row["case"]
            with self.subTest(classification=label):
                self.assertIs(check._consumer_changed(row, None, resolver), changes_after)
            for stage in ("baseline", "repair"):
                wanted = "failed" if stage == "baseline" and changes_after else "passed"
                with self.subTest(classification=label, stage=stage, outcome="required"):
                    facts, expectation = normalized(row, stage, wanted)
                    self.assertNotIn("scanner_observed", facts["rows"][1])
                    self.assertEqual(check.validate_consumer_observations(facts, expectation, stage), [])
                # Actual pytest status cannot decide whether an independent source assertion changed.
                for status in ("passed", "failed", "error", "skipped", "not run"):
                    if status == wanted:
                        continue
                    with self.subTest(classification=label, stage=stage, outcome=status):
                        facts, expectation = normalized(row, stage, status)
                        self.named_findings(check.validate_consumer_observations(facts, expectation, stage),
                                            row["case"])
                for fault in ("wrong-value", "missing-observation", "missing-row"):
                    with self.subTest(classification=label, stage=stage, observation=fault):
                        facts, expectation = normalized(row, stage, wanted)
                        if fault == "wrong-value":
                            facts["rows"][0]["scanner_observed"]["observations"]["value"] = 999
                        elif fault == "missing-observation":
                            del facts["rows"][0]["scanner_observed"]
                        else:
                            facts["rows"].pop(0)
                        self.named_findings(check.validate_consumer_observations(facts, expectation, stage),
                                            row["case"])

        # A preserved ordinary outcome does not waive the exact BEFORE absence assertion or add it to AFTER.
        for stage in ("baseline", "repair"):
            with self.subTest(classification="before-only-absence", stage=stage, observation="wrong-shape"):
                facts, expectation = normalized(absence, stage, "passed")
                observations = facts["rows"][0]["scanner_observed"]["observations"]
                if stage == "baseline":
                    del observations["wire.object_reread"]
                else:
                    observations["wire.object_reread"] = {"$absent": True}
                self.named_findings(check.validate_consumer_observations(facts, expectation, stage),
                                    "before-only-absence", "observations")

        # Typed transitions and annotation-only transitions preserve the ordinary assertion population.
        comparator = source("typed-extra-emitted-field", {"value": 0, "ending": "TIMEOUT"},
                            {"value": 0, "ending": "TIMEOUT"}, [])
        binding_fixture = {"query": {"issued": []}, "decision": {"status": "unavailable"}}
        unavailable = source("typed-annotation-only", {"value": 0, "binding_fixture": binding_fixture},
                             {"value": 0, "binding_fixture": binding_fixture}, [])
        typed_classes = (
            (shared, False, [{"name": "value", "type": "integer", "before": 0, "after": 0}]),
            (comparator, False, [
                {"name": "ending", "type": "string", "before": "TIMEOUT", "after": "TIMEOUT"},
                {"name": "post_host.target", "type": "string|null", "before": None, "after": "Lib.A"},
                {"name": "post_host.target_key", "type": "string|null", "before": None, "after": "theories/A.vo"}]),
            (unavailable, False, [{"name": "binding_fixture", "type": "object",
                                  "before": binding_fixture, "after": binding_fixture}]),
            (changed, True, [{"name": "value", "type": "integer", "before": 0, "after": 1}]))
        for row, changes_after, fields in typed_classes:
            cid = row["node"] + "[" + row["case"] + "]"
            for annotation in (False, True):
                binding = {"case_id": cid, "changed": annotation, "fields": fields,
                           "why_changed": "An emitted counter changes outside the ordinary assertion projection."}
                with self.subTest(classification=row["case"], annotation=annotation):
                    self.assertIs(check._consumer_changed(row, binding, resolver), changes_after)
                for stage in ("baseline", "repair"):
                    wanted = "failed" if stage == "baseline" and changes_after else "passed"
                    with self.subTest(classification=row["case"], annotation=annotation, stage=stage):
                        facts, expectation = normalized(row, stage, wanted, binding)
                        self.assertEqual(check.validate_consumer_observations(facts, expectation, stage), [])
                        if row is unavailable:
                            self.assertNotIn("object_reread_launches", facts["rows"][0]["scanner_observed"]["observations"])
                    for field in fields:
                        with self.subTest(classification=row["case"], stage=stage, wrong_typed_field=field["name"],
                                          annotation=annotation):
                            facts, expectation = normalized(row, stage, wanted, binding)
                            other = field["after" if stage == "baseline" else "before"]
                            own = field["before" if stage == "baseline" else "after"]
                            facts["rows"][0]["scanner_observed"]["observations"][field["name"]] = (
                                copy.deepcopy(other) if not check._same(own, other) else {"wrong-value": True})
                            self.named_findings(check.validate_consumer_observations(facts, expectation, stage),
                                                row["case"], "observations")
                        with self.subTest(classification=row["case"], stage=stage, wrong_typed_type=field["name"],
                                          annotation=annotation):
                            facts, expectation = normalized(row, stage, wanted, binding)
                            own = field["before" if stage == "baseline" else "after"]
                            wrong = False if type(own) is int else {"$absent": True} if own is None else []
                            facts["rows"][0]["scanner_observed"]["observations"][field["name"]] = wrong
                            self.named_findings(check.validate_consumer_observations(facts, expectation, stage),
                                                row["case"], "observations")
                    for fault in ("wrong-status", "incidental-exception", "skipped", "missing-observation",
                                  "missing-row", "duplicate-row"):
                        with self.subTest(classification=row["case"], stage=stage, inverse=fault, annotation=annotation):
                            facts, expectation = normalized(row, stage, wanted, binding)
                            native = facts["rows"][0]
                            if fault == "wrong-status":
                                native["status"] = "passed" if wanted == "failed" else "failed"
                            elif fault in ("incidental-exception", "skipped"):
                                native["status"] = "error" if fault == "incidental-exception" else "skipped"
                            elif fault == "missing-observation":
                                del native["scanner_observed"]
                            elif fault == "missing-row":
                                facts["rows"].pop(0)
                            else:
                                facts["rows"].append(copy.deepcopy(native))
                            self.named_findings(check.validate_consumer_observations(facts, expectation, stage),
                                                row["case"])
                    if row is comparator:
                        with self.subTest(classification="flat-keys-not-nested", stage=stage, annotation=annotation):
                            facts, expectation = normalized(row, stage, wanted, binding)
                            obs = facts["rows"][0]["scanner_observed"]["observations"]
                            obs["post_host"] = {"target": obs.pop("post_host.target"),
                                                "target_key": obs.pop("post_host.target_key")}
                            self.named_findings(check.validate_consumer_observations(facts, expectation, stage),
                                                row["case"], "observations")

        # A contradiction for the same field at either stage is still a source conflict, whatever the flag.
        for conflict_stage in ("before", "after"):
            cid = shared["node"] + "[" + shared["case"] + "]"
            field = {"name": "value", "type": "integer", "before": 0, "after": 0}
            field[conflict_stage] = 1
            binding = {"case_id": cid, "changed": True, "fields": [field]}
            with self.subTest(classification="same-field-source-conflict", stage=conflict_stage):
                with self.assertRaises(check.RecordError) as error:
                    check._consumer_changed(shared, binding, resolver)
                self.assertIn(cid, str(error.exception))
                facts, expectation = normalized(shared, "baseline", "passed", binding)
                with self.assertRaises(check.RecordError):
                    check.validate_consumer_observations(facts, expectation, "baseline")

        # A typed whole-projection binding resolves prose without consulting transition annotations.
        prose = dict(changed, observations={"before": "frozen BEFORE prose", "after": "frozen AFTER prose"})
        binding = {"case_id": prose["node"] + "[" + prose["case"] + "]", "changed": False,
                   "fields": [{"name": "value", "before": 0, "after": 1}]}
        self.assertTrue(check._consumer_changed(prose, binding, resolver))

        class PredicateReader:
            """INERT compare(expected, observed, payload) contract for two reviewed predicate relations."""
            def __init__(self):
                self.calls = []

            def compare(self, expected, observed, payload):
                self.calls.append((copy.deepcopy(expected), copy.deepcopy(observed), copy.deepcopy(payload)))
                if expected["predicate"] == "non_negative_finite_number":
                    valid = (type(observed) in (int, float) and math.isfinite(observed) and observed >= 0)
                else:
                    self_outer.assertEqual(expected["predicate"], "remaining_whole_seconds_of_300")
                    operands = self_outer._json_pointer(payload, expected["operands"])
                    valid = (type(observed) is int and operands["allowance"] == 300 and
                             observed == operands["result"] ==
                             operands["allowance"] - math.ceil(operands["now"] - operands["started"]) and
                             1 <= observed <= 300)
                if not valid:
                    yield (), "predicate_not_satisfied", expected, observed

        self_outer = self
        remaining = {"predicate": "remaining_whole_seconds_of_300",
                     "operands": "/observations/reread_allowance_operands"}
        non_negative = {"predicate": "non_negative_finite_number"}
        before_operands = {"allowance": 300, "started": 0.0, "now": 0.0, "result": 300}
        after_operands = {"allowance": 300, "started": 0.0, "now": 1.0, "result": 299}

        def predicate_source(case, before, after, before_ops=before_operands, after_ops=before_operands):
            row = source(case, {"value": before, "reread_allowance_operands": copy.deepcopy(before_ops)},
                         {"value": after, "reread_allowance_operands": copy.deepcopy(after_ops)}, [])
            del row["observations"]["changed_fields"]
            return row

        for case, old, new, changes_after in (
                ("identical-predicate", remaining, remaining, False),
                ("after-predicate-rejects-before-literal", 0, remaining, True),
                ("after-predicate-permits-before-literal", 300, remaining, False),
                ("before-predicate-rejects-after-literal", remaining, 0, True),
                ("before-predicate-rejects-after-Boolean", non_negative, False, True),
                ("after-predicate-rejects-before-absence", {"$absent": True}, remaining, True)):
            row = predicate_source(case, old, new)
            with self.subTest(classification=case):
                self.assertIs(check._consumer_changed(row, None, resolver, PredicateReader()), changes_after)

        for case, old, new in (
                ("before-predicate-permits-after-literal", remaining, 300),
                ("before-nonnegative-permits-zero", non_negative, 0.0),
                ("different-predicates", remaining, non_negative),
                ("predicate-before-object", remaining, {"nested": 0}),
                ("predicate-before-array", remaining, [0]),
                ("predicate-after-object", {"nested": 0}, remaining)):
            row = predicate_source(case, old, new)
            with self.subTest(classification=case), self.assertRaises(check.RecordError):
                check._consumer_changed(row, None, resolver, PredicateReader())

        with self.subTest(classification="before-predicate-uses-AFTER-operands"):
            row = predicate_source("AFTER-operands", remaining, 300, before_operands, after_operands)
            reader = PredicateReader()
            self.assertTrue(check._consumer_changed(row, None, resolver, reader))
            self.assertEqual(reader.calls[0][1], 300)
            self.assertEqual(reader.calls[0][2]["observations"]["reread_allowance_operands"], after_operands)
        with self.subTest(classification="permitted-AFTER-literal-only-undecidable"):
            row = predicate_source("permitted-AFTER-operands", remaining, 299, after_operands, after_operands)
            with self.assertRaisesRegex(check.RecordError, "^ambiguous consumer predicate assertions "):
                check._consumer_changed(row, None, resolver, PredicateReader())

        # A whole-projection prose binding has the same nested predicate leaves as the real E source.
        for seconds_after in (-1.0, 0.0):
            fields = [
                {"name": "report",
                 "before": {"object_reread": {"outcome": "read", "timeout_seconds": remaining, "seconds": non_negative}},
                 "after": {"object_reread": {"outcome": "refused", "timeout_seconds": 0, "seconds": seconds_after}}},
                {"name": "reread_allowance_operands", "before": before_operands, "after": after_operands}]
            binding = {"case_id": prose["node"] + "[" + prose["case"] + "]", "changed": False, "fields": fields}
            with self.subTest(classification="whole-projection-predicate-leaves", after_seconds=seconds_after):
                self.assertTrue(check._consumer_changed(prose, binding, resolver, PredicateReader()))
        with self.subTest(classification="whole-projection-only-undecidable"):
            binding = {"case_id": prose["node"] + "[" + prose["case"] + "]", "changed": True,
                       "fields": [{"name": "report", "before": {"seconds": non_negative}, "after": {"seconds": 0.0}}]}
            with self.assertRaisesRegex(check.RecordError, "^ambiguous consumer predicate assertions "):
                check._consumer_changed(prose, binding, resolver, PredicateReader())

        # A definite ordinary change decides the row, in either order; all leaves are still visited.
        for earlier in ("literal", "predicate"):
            for reverse in (False, True):
                old = [("definite", 0 if earlier == "literal" else remaining), ("uncertain", non_negative)]
                new = [("definite", 1 if earlier == "literal" else 0), ("uncertain", 0.0)]
                if reverse:
                    old.reverse()
                    new.reverse()
                old, new = dict(old), dict(new)
                old["reread_allowance_operands"] = new["reread_allowance_operands"] = before_operands
                row = source("row-aggregate-" + earlier, old, new, [])
                del row["observations"]["changed_fields"]
                with self.subTest(classification="definite-row-change", kind=earlier, reverse=reverse):
                    self.assertTrue(check._consumer_changed(row, None, resolver, PredicateReader()))
                row["observations"]["changed_fields"] = []
                with self.subTest(classification="declared-empty-source-conflict", kind=earlier, reverse=reverse):
                    with self.assertRaisesRegex(check.RecordError, "^consumer source conflict "):
                        check._consumer_changed(row, None, resolver, PredicateReader())
        row = predicate_source("declared-empty-only-undecidable", non_negative, 0.0)
        row["observations"]["changed_fields"] = []
        with self.subTest(classification="declared-empty-undecidable-not-conflict"):
            with self.assertRaisesRegex(check.RecordError, "^ambiguous consumer predicate assertions "):
                check._consumer_changed(row, None, resolver, PredicateReader())
        row = source("missing-key-not-masked", {"definite": 0}, {"definite": 1, "missing": None}, [])
        del row["observations"]["changed_fields"]
        with self.subTest(classification="missing-key-not-masked"), self.assertRaisesRegex(
                check.RecordError, "^missing consumer BEFORE assertion "):
            check._consumer_changed(row, None, resolver, PredicateReader())

        # Wrong-stage controls must select a genuine ordinary change, not a preserved projection-shape change.
        states, expectations = {}, {}
        for stage in ("baseline", "repair"):
            kept, expected_kept = normalized(absence, stage, "passed")
            delta, expected_delta = normalized(changed, stage, "failed" if stage == "baseline" else "passed")
            kept["rows"].insert(1, delta["rows"][0])
            expected_kept["cases"].update(expected_delta["cases"])
            expected_kept["proposed_roster"]["cases"].append(copy.deepcopy(changed))
            states[stage], expectations[stage] = kept, expected_kept
        original = copy.deepcopy(states)
        for control in ("consumer-observation-wrong-stage", "consumer-baseline-all-pass-no-change"):
            with self.subTest(classification="source-selected-inverse", control=control):
                altered = check.plant_fault("k2", control, {"consumer": states}, {"consumer": expectations})
                self.assertEqual(states, original)
                self.assertEqual(altered["consumer"]["baseline"]["rows"][0], states["baseline"]["rows"][0])
                self.assertEqual(altered["consumer"]["repair"]["rows"][0], states["repair"]["rows"][0])
                if control == "consumer-observation-wrong-stage":
                    self.assertEqual(altered["consumer"]["repair"]["rows"][1]["scanner_observed"]["observations"],
                                     {"value": 0})
                else:
                    self.assertEqual(altered["consumer"]["baseline"]["rows"][1]["status"], "passed")

        pointer_row = source("typed-array-pointer", {"value": 0, "rows": [{"answer": None}]},
                             {"value": 0, "rows": [{"answer": "Lib.A"}]}, ["rows"])
        pointer_binding = {
            "case_id": pointer_row["node"] + "[" + pointer_row["case"] + "]", "part": "A", "changed": False,
            "fields": [{"name": "answer", "pointer": "/rows/0/answer", "before": None, "after": "Lib.A"}]}
        with self.subTest(classification="array-pointer-source"):
            self.assertTrue(check._consumer_changed(pointer_row, pointer_binding, resolver))
        contradictory = copy.deepcopy(pointer_binding)
        contradictory["fields"][0]["before"] = False
        with self.subTest(classification="array-pointer-source-conflict"), self.assertRaises(check.RecordError):
            check._consumer_changed(pointer_row, contradictory, resolver)
        absent_parent = source("absent-parent-pointer", {"value": 0, "parent": {"$absent": True}},
                               {"value": 0, "parent": {"answer": None}}, ["parent"])
        parent_binding = {
            "case_id": absent_parent["node"] + "[" + absent_parent["case"] + "]", "part": "A", "changed": True,
            "fields": [{"name": "answer", "pointer": "/parent/answer", "before": {"$absent": True}, "after": None}]}
        with self.subTest(classification="absent-parent-pointer"):
            self.assertTrue(check._consumer_changed(absent_parent, parent_binding, resolver))
        contradictory = copy.deepcopy(parent_binding)
        contradictory["fields"][0]["before"] = None
        with self.subTest(classification="absent-parent-null-conflict"), self.assertRaises(check.RecordError):
            check._consumer_changed(absent_parent, contradictory, resolver)

        for annotation in (None, 1, "true"):
            binding = {"case_id": changed["node"] + "[" + changed["case"] + "]",
                       "changed": annotation,
                       "fields": [{"name": "value", "type": "integer", "before": 0, "after": 1}]}
            with self.subTest(classification="malformed-typed-declaration", value=annotation):
                with self.assertRaises(check.RecordError):
                    check._consumer_changed(changed, binding, resolver)
        with self.subTest(classification="missing-typed-declaration"):
            binding = {"case_id": changed["node"] + "[" + changed["case"] + "]",
                       "fields": [{"name": "value", "type": "integer", "before": 0, "after": 1}]}
            with self.assertRaises(check.RecordError):
                check._consumer_changed(changed, binding, resolver)

        for declaration in (None, True, "value", [1], [""], ["value", "value"], ["not-an-asserted-field"], []):
            row = copy.deepcopy(changed)
            row["observations"]["changed_fields"] = declaration
            with self.subTest(classification="malformed-ordinary-declaration", value=declaration):
                with self.assertRaises(check.RecordError):
                    check._consumer_changed(row, None, resolver)
        for stage in ("before", "after"):
            row = copy.deepcopy(shared)
            row["observations"][stage] = {}
            with self.subTest(classification="empty-assertion-source", stage=stage), self.assertRaises(check.RecordError):
                check._consumer_changed(row, None, resolver)
        for fault in ("missing-observations", "missing-before", "missing-after",
                      "non-object-before", "non-object-after"):
            row = copy.deepcopy(changed)
            if fault == "missing-observations":
                del row["observations"]
            elif fault.startswith("missing-"):
                del row["observations"][fault.removeprefix("missing-")]
            else:
                row["observations"][fault.removeprefix("non-object-")] = "unresolved source description"
            with self.subTest(classification="missing-or-unresolved-source", fault=fault):
                with self.assertRaises(check.RecordError):
                    check._consumer_changed(row, None, resolver)

        # Even a genuinely changed source row needs the intended assertion, not an incidental exception at
        # the same site, an assertion elsewhere, a contradictory failure type or a missing traceback.
        sites = {"inert/test_ordinary.py": {"test_ordinary": (40,)}}
        intended = {"failure_traceback": "inert/test_ordinary.py:40: AssertionError",
                    "failure_type": "AssertionError"}
        with mock.patch.object(check, "CONSUMER_AFTER_ASSERTIONS", sites):
            self.assertTrue(check._consumer_intended_failure(changed, intended))
            for fault, failure in (
                    ("incidental-exception", dict(intended, failure_type="KeyError",
                                                 failure_traceback="inert/test_ordinary.py:40: KeyError")),
                    ("wrong-assertion", dict(intended, failure_traceback="inert/test_ordinary.py:39: AssertionError")),
                    ("contradictory-type", dict(intended, failure_type="KeyError")),
                    ("missing-traceback", dict(intended, failure_traceback=""))):
                with self.subTest(classification="intended-failure-required", fault=fault):
                    self.assertFalse(check._consumer_intended_failure(changed, failure))

            # The legacy raw join must prove the same intended failure from its authenticated XML bytes.
            raw_facts, raw_expected = {}, {}
            header = {"consumer_runs": {}}
            captures = {}
            collected, runtime = {}, {}
            for stage in ("baseline", "repair"):
                wanted = "failed" if stage == "baseline" else "passed"
                facts, expectation = normalized(changed, stage, wanted)
                raw_facts[stage], raw_expected[stage] = facts, expectation
                tree = ET.Element("testsuite")
                descriptors = {}
                for native in facts["rows"]:
                    cid = native["case_id"]
                    node = ET.SubElement(tree, "testcase", classname="INERT", name=cid)
                    descriptors[cid] = {"group": "isolated", "nodeid": cid, "junit_id": "INERT::" + cid}
                    if native["status"] == "failed":
                        ET.SubElement(node, "failure", type="AssertionError", message="intended AFTER assertion").text = (
                            "inert/test_ordinary.py:40: AssertionError")
                    if "scanner_observed" in native:
                        ET.SubElement(ET.SubElement(node, "properties"), "property", name="scanner_observed",
                                      value=json.dumps(native["scanner_observed"]))
                collected[stage] = descriptors
                runtime[stage] = {"harness_sha256": "d" * 64, "binary_sha256_by_group": {"isolated": {}}}
                execution, collection = stage + "-execution", stage + "-collection"
                header["consumer_runs"][stage] = {
                    "isolated": {"execution": execution, "collection": collection, "junit": "inert.xml"}}
                captures[execution] = {
                    "record": {"exit": 1 if stage == "baseline" else 0, "inputs": {"/inert/harness": "d" * 64}},
                    "outputs": {"inert.xml": ET.tostring(tree)}}
                captures[collection] = {"record": {"exit": 0}, "stdout": ("\n".join(descriptors) + "\n").encode()}
            raw_bindings = {"consumer": raw_expected, "consumer_collected": collected, "consumer_runtime": runtime}
            with self.subTest(classification="legacy-authenticated-intended-failure"):
                check.authenticate_consumer(header, captures, {"consumer": raw_facts}, raw_bindings)
            for fault in ("incidental-exception", "wrong-assertion", "contradictory-type", "missing-traceback"):
                altered = copy.deepcopy(captures)
                tree = ET.fromstring(altered["baseline-execution"]["outputs"]["inert.xml"])
                failure = tree.find("./testcase/failure")
                if fault == "incidental-exception":
                    failure.set("type", "KeyError")
                    failure.text = "inert/test_ordinary.py:40: KeyError"
                elif fault == "wrong-assertion":
                    failure.text = "inert/test_ordinary.py:39: AssertionError"
                elif fault == "contradictory-type":
                    failure.set("type", "KeyError")
                else:
                    failure.text = ""
                altered["baseline-execution"]["outputs"]["inert.xml"] = ET.tostring(tree)
                with self.subTest(classification="legacy-authenticated-failure-inverse", fault=fault):
                    with self.assertRaisesRegex(check.RecordError, "^consumer baseline unintended failure "):
                        check.authenticate_consumer(header, altered, {"consumer": raw_facts}, raw_bindings)

            with self.subTest(classification="legacy-authenticated-setup-fault"):
                altered = copy.deepcopy(captures)
                altered["baseline-execution"]["record"]["exit"] = 126
                with self.assertRaisesRegex(check.RecordError, "^consumer setup baseline/isolated$"):
                    check.authenticate_consumer(header, altered, {"consumer": raw_facts}, raw_bindings)

            # A value inverse keeps unrelated native assertion provenance; it does not replace it with an
            # untyped empty <failure> whose rejection could hide the planted value error.
            directory = self.tmpdir()
            raw_xml = captures["baseline-execution"]["outputs"]["inert.xml"]
            self.transport(directory, raw_xml, b"INERT native JUnit transport\n", 1, ["INERT", "pytest"], {})
            capture = check.capture_from_record(directory, "stdout.txt")
            check.plant_capture_leaf(capture, "junit", "/0/scanner_observed/observations/value", 999)
            native = check._consumer_junit((directory / "stdout.txt").read_bytes(), "inert inverse")[0]
            self.assertTrue(check._consumer_intended_failure(changed, native))
            self.assertEqual(native["scanner_observed"]["observations"], {"value": 999})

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
        e_ids = [row["node"]+"["+row["case"]+"]" for row in proposed["cases"] if row["section"]=="E"]
        self.assertEqual(len(e_ids),68)
        e_id_set = set(e_ids)
        for stage in ("baseline","repair"):
            native = {row["case_id"]:row for row in states[stage]["rows"]}
            for cid in e_ids:
                self.assertIs(type(native[cid]["scanner_observed"]["observations"]),dict)
                self.assertIs(type(expected[stage]["cases"][cid]["observations"]),dict)
        baseline_e = {row["case_id"]:row for row in states["baseline"]["rows"] if row["case_id"] in e_id_set}
        self.assertEqual(collections.Counter(row["status"] for row in baseline_e.values()),{"failed":56,"passed":12})
        p1 = next(row for row in proposed["cases"] if row["case"]=="P1-nested-cycle")
        p1_before = self.scanner_case_expected(p1,"isolated","baseline")["observations"]
        p1_after = self.scanner_case_expected(p1,"isolated","repair")["observations"]
        self.assertEqual((p1_before["attributed_library"],p1_after["attributed_library"]),(None,"Lib.A.B.C"))
        self.assertEqual((p1_before["is_object_refusal"],p1_after["is_object_refusal"]),(False,True))
        self.assertEqual((p1_before["reread_launches"],p1_after["reread_launches"]),(0,1))
        p3 = next(row for row in proposed["cases"] if row["case"]=="P3-one")
        clock_record = self.scanner_record(p3,"isolated","repair")
        clock_expected = self.scanner_case_expected(p3,"isolated","repair")
        self.assertEqual(clock_expected["observations"]["reread_allowance_operands"],
                         {"allowance":300,"started":0.0,"now":0.0,"result":300})
        self.assertEqual(clock_expected["observations"]["report"]["object_reread"]["timeout_seconds"],300)
        for fault in ("prose","wrong-value","Boolean-integer","omitted","wrong-clock","wrong-timeout","Boolean-clock","NaN-clock"):
            altered = copy.deepcopy(clock_record)
            obs = altered["observations"]
            if fault=="prose":
                altered["observations"] = "source descriptions are not observed objects"
            elif fault=="wrong-value":
                obs["reread_launches"] = 2
            elif fault=="Boolean-integer":
                obs["reread_launches"] = True
            elif fault=="omitted":
                del obs["reread_launches"]
            elif fault=="wrong-clock":
                obs["reread_allowance_operands"]["now"] = 0.25
            elif fault=="wrong-timeout":
                obs["report"]["object_reread"]["timeout_seconds"] = 299
            elif fault=="Boolean-clock":
                obs["reread_allowance_operands"]["started"] = False
            else:
                obs["reread_allowance_operands"]["now"] = float("nan")
            with self.subTest(E_observations=fault):
                self.named_findings(check.scanner_observation_findings(altered,clock_expected),"observations")
        typed_e = self.fixture_json("consumer/e-typed-expectations-v5.public.json")
        self.assertNotIn("observations", typed_e)
        payloads = {stage: {row["case_id"]: row["scanner_observed"] for row in states[stage]["rows"]
                            if row["case_id"] in expected[stage]["cases"]}
                    for stage in ("baseline", "repair")}
        context_uses = 0
        for row_def in typed_e["rows"]:
            cid = row_def["case_id"]
            for stage_name, stage_key in (("before", "baseline"), ("after", "repair")):
                payload = payloads[stage_key][cid]
                def walk_operands(expected, path):
                    nonlocal context_uses
                    if isinstance(expected, dict):
                        if "predicate" in expected:
                            if "operands" in expected:
                                context_uses += 1
                                pointer = expected["operands"]
                                self.assertTrue(pointer.startswith("/observations/"), pointer)
                                operands = self._json_pointer(payload, pointer)
                                value = payload["observations"]
                                for step in path:
                                    value = value[step]
                                self.assert_allowance_predicate(expected["predicate"], operands, value)
                            return
                        for key, child in expected.items():
                            walk_operands(child, path + (key,))
                    elif isinstance(expected, list):
                        for index, child in enumerate(expected):
                            walk_operands(child, path + (index,))
                for field in row_def["fields"]:
                    walk_operands(field[stage_name], (field["name"],))
        self.assertEqual(context_uses, 19)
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
        with self.subTest(row="normalized-rows-indexed-once"):
            # INERT normalized rows: authenticate_consumer indexes each stage's rows once through this owner.
            rows = states["baseline"]["rows"]
            index = check._identity_index(rows, "case_id", "normalized consumer row")
            self.assertEqual(list(index), [r["case_id"] for r in rows])
            self.assertTrue(all(index[r["case_id"]] is r for r in rows))
            with self.assertRaisesRegex(check.RecordError,
                                        "^duplicate normalized consumer row " + re.escape(rows[0]["case_id"]) + "$"):
                check._identity_index(rows + rows[:1], "case_id", "normalized consumer row")
        facts, bindings = self.inert_facts("k2"), self.expected_bindings()
        facts["consumer"], bindings["consumer"] = states, expected
        self.core_controls("k2", ("consumer-baseline-all-pass-no-change", "consumer-repair-behavior-failure",
                                  "consumer-required-skip", "consumer-observation-missing",
                                  "consumer-wrong-source", "consumer-wrong-binary", "consumer-wrong-harness",
                                  "consumer-null-key-omitted", "consumer-observation-wrong-stage",
                                  "consumer-control-rejection-unobserved"), facts=facts, expected=bindings)

    def test_consumer_v40_authorities_and_packet(self):
        """Inert archives exercise reader decisions; none is retained release evidence."""
        check,root = self.check(),self.tmpdir()
        self.assertEqual(check.CONSUMER_BEFORE_BASE,"7d3ebc4d11e4f551fee378bb125e94700820f347")
        self.assertEqual(check.CONSUMER_AFTER_HEAD,"274af5bd3188081ce2ec94e523947500c876f033")
        self.assertEqual((check.CONSUMER_PACKET_BYTES,check.CONSUMER_PACKET_SHA256),
                         (2639096,"dc727ff8bf97aad5160accfe57f307c4738f4cd39f721b8652b822434ed2b2ca"))
        expected_pins = {
            "rosters-v4":(217265,"ed723112ea5d77a07d3a3fac1afe4381ee841afc4f057e78448207b4cd510a5a"),
            "supplement-v4":(258334,"fc5dae542fe9ae860f405a86e9893902b62f4c368f91f72d790bd36c602b86e6"),
            "bundle-v6":(932132,"436000bf9380fb7cd9ae67fefaa764c469effc980a7d338871f0e2ab746bd7ac")}
        self.assertEqual({k:(v["bytes"],v["sha256"]) for k,v in check.CONSUMER_AUTHORITIES.items()},expected_pins)
        expected_members = {
            "proposed-cases-roster.json":(10317285,"592fdbb6ad9231c7b6d70e4fedb6d0b47ff302c25b2069d4608e0f84bfe817f0"),
            "existing-controls-roster.json":(500497,"2d545f15ff9d5c34577d123d494c2911e779fa02669d9d1d92177e0baf9c5ce3"),
            "execution-plan.json":(3601,"78a5a2464e20ed85453750daead8a29195285f86cf9cfff9f5bde99ab00b9569"),
            "proof-supplement-v4/supplement-roster.json":(5036269,"1941eea8377cd4c3aeb682b1fa7eb03defef773b9e4ca3fe2f3052d9d59f9868"),
            "./source-authorities/proof-supplement-rosters-v4.tgz":(258334,"fc5dae542fe9ae860f405a86e9893902b62f4c368f91f72d790bd36c602b86e6"),
            "./checker/symbols.json":(160588,"e2ede41416634fa56232ac660b9293b5ac041fdfb503593acead2db3fe117c8c"),
            "./expectations/expectations.json":(4538098,"e0a18c058656782a4dff11e3b0789abb2b8e1b1d4a0deadafeb1277b14af0b59"),
            "./checker/leaves.json":(22629106,"61d2684cafcb3ed069b2d96fab72d3efbcd21e9c3d4904a23876320845568b55"),
            "./checker/resolve_check.py":(68149,"285b1fbc1d9bdc713fb2aa4b74629108646afdc366f2cea7d7a368fd428fe12c"),
            "./checker/inventory_gate.py":(13351,"bad592915bb7648bdbe7c3dcd0c1f2ab380b3147e126678d75ddf0257faad515"),
            "./checker/inventory_controls.py":(13225,"78812011d960697532ab8a8882266c6ead0545545447520f25947b9e1301addc"),
            "./checker/build_symbols.py":(33714,"4ebaabfa3b90c7834a701f6a24f7fe2aef2aa8907a70611f432a5364f4ec9a89")}
        self.assertEqual({k:v for a in check.CONSUMER_AUTHORITIES.values() for k,v in a["members"].items()},
                         expected_members)
        self.assertEqual(check.CONSUMER_SECTIONS,{
            "frozen-v4":{"A":113,"B":116,"C":36,"E":68,"G":30,"N":1710},
            "supplement-v4":{"A":55,"B":38,"C":2,"E":8,"G":10,"N":570}})
        self.assertEqual(check.CONSUMER_ENVIRONMENTS,{
            "frozen-v4":{"C":36,"isolated":1455,"real-beta":492,"rocq-check":90},
            "supplement-v4":{"C":2,"isolated":489,"real-beta":162,"rocq-check":30}})
        self.assertEqual(check.CONSUMER_PROPOSED_COUNTS,{"C":38,"isolated":1944,"real-beta":654,"rocq-check":120})
        self.assertEqual(check.CONSUMER_CONTROL_COUNTS,
                         {"controls-isolated":434,"controls-oracle":15,"controls-bet-grade":5})
        self.assertEqual((check.CONSUMER_TYPED_ROWS,check.CONSUMER_TYPED_FIELDS),(359,3682))
        c_row = {"node":"formal/tests/test_scanner_refusal_readers.py::test_scanner_table_uses_all_three_readers"}
        c_failure = {"failure_traceback":"formal/tests/test_scanner_refusal_readers.py:514: EvidenceError",
                     "failure_message":"test_scanner_refusal_readers.EvidenceError: the Lean parse_coqchk answer has no fatal_library or fatal_constant: []"}
        self.assertTrue(check._consumer_intended_failure(c_row,c_failure))
        self.assertFalse(check._consumer_intended_failure(c_row,dict(c_failure,
                         failure_message="test_scanner_refusal_readers.EvidenceError: oracle.shadow is not active")))
        self.assertFalse(check._consumer_intended_failure(c_row,dict(c_failure,failure_type="KeyError")))
        helper_row = {"node":"bet-grader/tests/test_be_cut_floor_faults.py::test_scanner_packaging_refusal_obeys_selected_caller_policy",
                      "record_change":[{"path":"observations.inert","before":None,"after":"inert"}]}
        helper_failure = {"failure_traceback":"grading-tools/tests/scanner_refusal_cases.py:308: AssertionError"}
        self.assertTrue(check._consumer_intended_failure(helper_row,helper_failure))
        self.assertFalse(check._consumer_intended_failure(dict(helper_row,record_change=[]),helper_failure))

        def encode(value):
            return json.dumps(value,sort_keys=True).encode()

        def archive(files, unsafe=None):
            stream = io.BytesIO()
            with tarfile.open(fileobj=stream,mode="w:gz") as tar:
                for name,raw in files.items():
                    member = tarfile.TarInfo(name)
                    member.size = len(raw)
                    tar.addfile(member,io.BytesIO(raw))
                if unsafe is not None:
                    tar.addfile(unsafe)
            return stream.getvalue()

        nodes = {
            "C":"inert/test_c.py::test_scanner_table_uses_all_three_readers",
            "C-negative":"inert/test_c.py::test_scanner_table_rejects_what_it_cannot_prove",
            "isolated":"inert/test_isolated.py::test_isolated",
            "real-beta":"inert/test_real.py::test_scanner_scaffold_recheck_obeys_selected_caller_policy",
            "rocq-check":"inert/test_check.py::test_rocq"}
        frozen,supplement = {"cases":[]},{"version":4,"cases":[]}
        row_groups = {}
        # These independent literals pin the complete inventory, not the table's 79-row subset.
        for cohort,roster,sections,env in (
                ("frozen",frozen,{"A":113,"B":116,"C":36,"E":68,"G":30,"N":1710},
                 {"C":36,"isolated":1455,"real-beta":492,"rocq-check":90}),
                ("supplement",supplement,{"A":55,"B":38,"C":2,"E":8,"G":10,"N":570},
                 {"C":2,"isolated":489,"real-beta":162,"rocq-check":30})):
            section_list = [s for s,n in sections.items() if s!="C" for _ in range(n)]
            offset = 0
            for group,count in env.items():
                for index in range(count):
                    section = "C" if group=="C" else section_list[offset]
                    if group!="C":
                        offset += 1
                    case = cohort+"-"+group+"-"+str(index)
                    if group=="real-beta":
                        case = ("PY-SCAFFOLD-" if index==0 else "LEAN-SCAFFOLD-")+case
                    node = nodes["C-negative"] if group=="C" and index==0 else nodes[group]
                    changed = index%2==1
                    row = dict(section=section,node=node,case=case,params={},
                               observations={"before":{"value":0},"after":{"value":1 if changed else 0}})
                    roster["cases"].append(row)
                    row_groups[node+"["+case+"]"] = group
        self.assertEqual((len(frozen["cases"]),len(supplement["cases"])),(2073,683))
        groups = {
            "C":[nodes["C"],nodes["C-negative"]],"isolated":[nodes["isolated"]],
            "real-beta":[nodes["real-beta"]],"rocq-check":[nodes["rocq-check"]]}
        existing = {"selectors":[
            {"function":"inert/test_controls.py::test_"+group.replace("-","_"),
             "cases":[{"id":str(i),"id_printable":True,"inputs":{}} for i in range(count)]}
            for group,count in (("controls-isolated",434),("controls-oracle",15),("controls-bet-grade",5))]}
        all_rows = frozen["cases"]+supplement["cases"]
        ordinary_changes = {r["node"]+"["+r["case"]+"]": check._consumer_changed(r) for r in all_rows}
        typed = {"schema_version":1,"table_version":5,"rows":[
            {"case_id":r["node"]+"["+r["case"]+"]",
             "changed":check._consumer_changed(r),
             "fields":[{"name":"value","before":0,"after":1 if r["observations"]["after"]["value"] else 0}
                       for _ in range(11 if i<92 else 10)]}
            for i,r in enumerate(all_rows[:359])]}
        # Source-defined synthetic checker: it checks the adapter's paths, fresh cache and raw data.
        # It deliberately does not replace the real v6 checker in external release validation.
        builder_source = (
            "import functools,json\nfrom pathlib import Path\n"
            "OUT=FIX=FROZEN=SUPPLEMENT=Path('/unwired-inert-authority')\n"
            "def read_json(path): raise AssertionError('strict reader not wired')\n"
            "@functools.cache\n"
            "def all_rows():\n"
            " return tuple((cohort,r) for cohort,path in [('frozen-v4',FROZEN),('supplement-v4',SUPPLEMENT)] "
            "for r in read_json(path)['cases'])\n"
            "def select_junits(): raise AssertionError('JUnit paths not wired')\n"
            "def emitted_records(path): raise AssertionError('strict XML reader not wired')\n")
        checker_source = (
            "import argparse,json\nfrom pathlib import Path\n"
            "from build_symbols import OUT,FIX,all_rows,read_json,select_junits,emitted_records\n"
            "from inventory_gate import marker\n"
            "DEFAULT_TABLE=FIX/'expectations.json'\n"
            "class Resolver:\n"
            " def __init__(self,symbols): pass\n"
            " def value(self,value,row,stage): return value\n"
            "def main():\n"
            " p=argparse.ArgumentParser(); p.add_argument('--expectations'); p.add_argument('--inventory'); "
            "p.add_argument('--output-dir'); p.add_argument('--stage'); a=p.parse_args()\n"
            " assert marker=='inert'; assert OUT==FIX==Path(a.output_dir)\n"
            " assert DEFAULT_TABLE==Path(a.expectations); assert len(all_rows())==2756\n"
            " assert read_json(OUT/'symbols.json')['_doc']['schema_version']==1\n"
            " assert read_json(a.inventory)=={'inert':True}\n"
            " missing=[]; mismatches=[]; ids=set(); fields=0\n"
            " source={r['node']+'['+r['case']+']':r for _,r in all_rows()}\n"
            " for group,path in select_junits():\n"
            "  assert path.parent==OUT\n"
            "  for _,payload,_status in emitted_records(path):\n"
            "   if payload is None: continue\n"
            "   cid=payload['case_id']; ids.add(cid)\n"
            "   if cid in source and payload['observations']!=source[cid]['observations'][a.stage]: "
            "mismatches.append({'case_id':cid})\n"
            " for row in read_json(a.expectations)['rows']:\n"
            "  if row['case_id'] in ids: fields+=len(row['fields'])\n"
            " result={'exit_status':0,'binding':{'failures':[],'unbound':[]},'table_lint':{},"
            "'mismatch_groups':mismatches,'not_emitted_at_seal3':[],"
            "'unbound_emitted_keys':[],'unobserved_rows':{},"
            "'per_section':{'all':{'typed_fields_equal':fields}}}\n"
            " (OUT/'resolve-results.json').write_text(json.dumps(result))\n"
            " print('INERT checker raw observations'); return 0\n")
        roster_files = {
            "proposed-cases-roster.json":encode(frozen),
            "existing-controls-roster.json":encode(existing),
            "execution-plan.json":encode({"groups":groups})}
        supplement_files = {"proof-supplement-v4/supplement-roster.json":encode(supplement)}
        supplement_raw = archive(supplement_files)
        bundle_files = {
            "./source-authorities/proof-supplement-rosters-v4.tgz":supplement_raw,
            "./checker/symbols.json":encode({"_doc":{"schema_version":1}}),
            "./expectations/expectations.json":encode(typed),
            "./checker/leaves.json":encode({"inert":True}),
            "./checker/resolve_check.py":checker_source.encode(),
            "./checker/inventory_gate.py":b"marker='inert'\n",
            "./checker/inventory_controls.py":b"# Inert authentication-only member.\n",
            "./checker/build_symbols.py":builder_source.encode()}
        member_sets = {"rosters-v4":roster_files,"supplement-v4":supplement_files,"bundle-v6":bundle_files}
        raws = {"rosters-v4":archive(roster_files),"supplement-v4":supplement_raw,"bundle-v6":archive(bundle_files)}
        pins = {name:{"bytes":len(raw),"sha256":sha256(raw),
                      "members":{m:(len(b),sha256(b)) for m,b in member_sets[name].items()}}
                for name,raw in raws.items()}
        paths = {name:root/(name+".tgz") for name in raws}
        for name,path in paths.items():
            path.write_bytes(raws[name])
        arguments = [paths[n] for n in ("rosters-v4","supplement-v4","bundle-v6")]
        before_commit,after_commit = "7d3ebc4d11e4f551fee378bb125e94700820f347","274af5bd3188081ce2ec94e523947500c876f033"
        bins = {"before":{"oracle_main":"a"*64,"bet_grade":"b"*64,"rocq_check":"c"*64},
                "after":{"oracle_main":"d"*64,"bet_grade":"e"*64,"rocq_check":"f"*64}}
        overlay = {"tar":{"sha256":"3c675603a6dba2c35a81fea42e21f60a09cd6382d2d355bd8bd2ef65e3049439"},
                   "manifest":{"sha256":"2"*64}}
        seal = dict(plan_version=23,plan_sha256="c17fbb638aebe0816e46bab66818203cba32cc3f2afa58a428733287495b2c0d",
                    harness_sha256="3"*64,overlay=overlay,consumer_head=after_commit,
                    supplement_archive_sha256=sha256(supplement_raw),
                    supplement_member_sha256=sha256(supplement_files["proof-supplement-v4/supplement-roster.json"]),
                    symbols_sha256=sha256(bundle_files["./checker/symbols.json"]),
                    unchanged_table_v5_sha256=sha256(bundle_files["./expectations/expectations.json"]),
                    checker_sha256=sha256(bundle_files["./checker/resolve_check.py"]),
                    leaves_sha256=sha256(bundle_files["./checker/leaves.json"]))
        packet_files = {"seal.json":encode(seal)}
        junit_paths = {}
        for stage,commit in (("before",before_commit),("after",after_commit)):
            params = dict(stage=stage,commit=commit,overlay=overlay,
                          binaries={name:{"sha256":digest} for name,digest in bins[stage].items()},
                          binary_provenance={name:{"commit":commit} for name in bins[stage]})
            packet_files[stage+"-params.json"] = encode(params)
            for group in ("C","isolated","real-beta","rocq-check"):
                tree = ET.Element("testsuites")
                suite = ET.SubElement(tree,"testsuite")
                for row in all_rows:
                    cid = row["node"]+"["+row["case"]+"]"
                    if row_groups[cid]!=group:
                        continue
                    path,function = row["node"].split("::")
                    tc = ET.SubElement(suite,"testcase",classname=path[:-3].replace("/","."),name=function+"["+row["case"]+"]")
                    if stage=="before" and check._consumer_changed(row):
                        ET.SubElement(tc,"failure",message="assert actual == expected").text = path+":40: AssertionError"
                    binary_map = {}
                    if group=="C" and row["node"]==nodes["C"]:
                        binary_map = {"bet-grade":bins[stage]["bet_grade"],"formal-oracle":bins[stage]["oracle_main"]}
                    elif group=="real-beta" and not row["case"].startswith("PY-SCAFFOLD-"):
                        binary_map = {"bet-grade":bins[stage]["bet_grade"]}
                    elif group=="rocq-check":
                        binary_map = {"rocq-check":bins[stage]["rocq_check"]}
                    payload = dict(schema_version=1,case_id=cid,producer_sha=F,consumer_sha=commit,
                                   harness_sha256="3"*64,binary_sha256=binary_map,
                                   observations=row["observations"][stage])
                    ET.SubElement(ET.SubElement(tc,"properties"),"property",name="scanner_observed",value=json.dumps(payload))
                name = "final-"+stage+"-seal8/collected/inert/"+group+".xml"
                junit_paths[stage,group] = name
                packet_files[name] = ET.tostring(tree)
            for group,selector in zip(("controls-isolated","controls-oracle","controls-bet-grade"),existing["selectors"]):
                tree = ET.Element("testsuite")
                path,function = selector["function"].split("::")
                for case in selector["cases"]:
                    ET.SubElement(tree,"testcase",classname=path[:-3].replace("/","."),name=function+"["+case["id"]+"]")
                name = "final-"+stage+"-seal8/collected/inert/"+group+".xml"
                junit_paths[stage,group] = name
                packet_files[name] = ET.tostring(tree)
        packet = root/"packet.tgz"

        def run_packet(files=None, unsafe=None, **kwargs):
            raw = archive(packet_files if files is None else files,unsafe)
            packet.write_bytes(raw)
            return check.validate_consumer_packet(packet,*arguments,packet_sha256=sha256(raw),
                                                  packet_bytes=len(raw),**kwargs)

        def alter_case(stage,group,edit):
            files = dict(packet_files)
            name = junit_paths[stage,group]
            tree = ET.fromstring(files[name])
            edit(tree)
            files[name] = ET.tostring(tree)
            return files

        def first_changed(tree):
            return next(tc for tc in tree.iter("testcase")
                        if ordinary_changes[json.loads(tc.find("./properties/property").get("value"))["case_id"]])

        def first_preserved(tree):
            return next(tc for tc in tree.iter("testcase")
                        if not ordinary_changes[json.loads(tc.find("./properties/property").get("value"))["case_id"]])

        def change_payload(tc,key,value):
            prop = tc.find("./properties/property")
            payload = json.loads(prop.get("value"))
            payload[key] = value
            prop.set("value",json.dumps(payload))

        inert_sites = {}
        for node in nodes.values():
            filename,function = node.split("::")
            inert_sites.setdefault(filename,{})[function] = (40,)
        with mock.patch.object(check,"CONSUMER_AUTHORITIES",pins),mock.patch.object(check,"CONSUMER_AFTER_ASSERTIONS",inert_sites):
            auth = check.authenticate_consumer_authorities(*arguments)
            self.assertEqual(auth["authority_hashes"],{k:sha256(v) for k,v in raws.items()})
            self.assertEqual(len(check.consumer_keys(frozen,existing,supplement)["proposed"]),2756)
            for fault in ("missing","duplicate","colliding","extra","79-row-subset"):
                changed_auth = dict(auth,supplement=copy.deepcopy(supplement))
                cases = changed_auth["supplement"]["cases"]
                if fault=="missing":
                    cases.pop()
                elif fault=="duplicate":
                    cases.append(copy.deepcopy(cases[0]))
                elif fault=="colliding":
                    cases[0] = copy.deepcopy(frozen["cases"][0])
                elif fault=="extra":
                    cases.append(dict(cases[0],case="unregistered-extra"))
                else:
                    changed_auth["supplement"]["cases"] = cases[:79]
                with self.subTest(authority_population=fault),self.assertRaises(check.RecordError):
                    check._consumer_population(changed_auth)
            for name in raws:
                for fault in ("missing","empty","wrong-size","wrong-hash","unreadable"):
                    with self.subTest(authority=name,fault=fault):
                        if fault=="missing":
                            paths[name].unlink()
                        elif fault=="unreadable":
                            paths[name].unlink()
                            paths[name].mkdir()
                        else:
                            raw = raws[name]
                            paths[name].write_bytes(b"" if fault=="empty" else raw+b"x" if fault=="wrong-size" else bytes([raw[0]^1])+raw[1:])
                        with self.assertRaises(check.RecordError):
                            check.authenticate_consumer_authorities(*arguments)
                        if fault=="unreadable":
                            paths[name].rmdir()
                        paths[name].write_bytes(raws[name])
            # Rebind only the inert archive pin to exercise each inner-member refusal.
            for authority,members in member_sets.items():
                for name in members:
                    for fault in ("missing","empty","size","hash"):
                        with self.subTest(member=name,fault=fault):
                            changed = dict(members)
                            raw = changed.pop(name)
                            if fault!="missing":
                                changed[name] = b"" if fault=="empty" else raw+b"x" if fault=="size" else bytes([raw[0]^1])+raw[1:]
                            altered_raw = archive(changed)
                            altered_pins = copy.deepcopy(pins)
                            altered_pins[authority].update(bytes=len(altered_raw),sha256=sha256(altered_raw))
                            paths[authority].write_bytes(altered_raw)
                            with mock.patch.object(check,"CONSUMER_AUTHORITIES",altered_pins):
                                with self.assertRaises(check.RecordError):
                                    check.authenticate_consumer_authorities(*arguments)
                            paths[authority].write_bytes(raws[authority])
            for bad_name,kind in (("../escape",tarfile.REGTYPE),("/escape",tarfile.REGTYPE),
                                  ("link",tarfile.SYMTYPE),("hard",tarfile.LNKTYPE)):
                member = tarfile.TarInfo(bad_name)
                member.type,member.linkname = kind,"../escape"
                with self.subTest(unsafe=bad_name):
                    altered = archive(roster_files,member)
                    altered_pins = copy.deepcopy(pins)
                    altered_pins["rosters-v4"].update(bytes=len(altered),sha256=sha256(altered))
                    paths["rosters-v4"].write_bytes(altered)
                    with mock.patch.object(check,"CONSUMER_AUTHORITIES",altered_pins):
                        with self.assertRaisesRegex(check.RecordError,"^unsafe tar member"):
                            check.authenticate_consumer_authorities(*arguments)
                    paths["rosters-v4"].write_bytes(raws["rosters-v4"])
            for version in (3,5,True,4.0,"4",None):
                changed = dict(supplement,version=version)
                altered_members = dict(supplement_files,**{"proof-supplement-v4/supplement-roster.json":encode(changed)})
                changed_supplement = archive(altered_members)
                changed_bundle = dict(bundle_files,**{"./source-authorities/proof-supplement-rosters-v4.tgz":changed_supplement})
                changed_sets = {"supplement-v4":altered_members,"bundle-v6":changed_bundle}
                altered_pins = copy.deepcopy(pins)
                for name,members in changed_sets.items():
                    raw = changed_supplement if name=="supplement-v4" else archive(members)
                    paths[name].write_bytes(raw)
                    altered_pins[name] = dict(bytes=len(raw),sha256=sha256(raw),
                                              members={k:(len(v),sha256(v)) for k,v in members.items()})
                with self.subTest(supplement_version=version),mock.patch.object(check,"CONSUMER_AUTHORITIES",altered_pins):
                    with self.assertRaisesRegex(check.RecordError,"^supplement version"):
                        check.authenticate_consumer_authorities(*arguments)
                for name in changed_sets:
                    paths[name].write_bytes(raws[name])
            for field,value,reason in (("table_version",4,"table_version"),("table_version",True,"table_version"),
                                       ("table_version",5.0,"table_version"),("schema_version",2,"schema_version"),
                                       ("rows",typed["rows"][:-1],"population")):
                members = dict(bundle_files)
                members["./expectations/expectations.json"] = encode(dict(typed,**{field:value}))
                raw = archive(members)
                altered_pins = copy.deepcopy(pins)
                altered_pins["bundle-v6"] = dict(bytes=len(raw),sha256=sha256(raw),
                                                members={k:(len(v),sha256(v)) for k,v in members.items()})
                paths["bundle-v6"].write_bytes(raw)
                with self.subTest(table_field=field,value=value),mock.patch.object(check,"CONSUMER_AUTHORITIES",altered_pins):
                    with self.assertRaisesRegex(check.RecordError,reason):
                        check.authenticate_consumer_authorities(*arguments)
                paths["bundle-v6"].write_bytes(raws["bundle-v6"])
            mismatched = dict(bundle_files,**{"./source-authorities/proof-supplement-rosters-v4.tgz":b"different inert bytes"})
            raw = archive(mismatched)
            altered_pins = copy.deepcopy(pins)
            altered_pins["bundle-v6"] = dict(bytes=len(raw),sha256=sha256(raw),
                                            members={k:(len(v),sha256(v)) for k,v in mismatched.items()})
            paths["bundle-v6"].write_bytes(raw)
            with mock.patch.object(check,"CONSUMER_AUTHORITIES",altered_pins):
                with self.assertRaisesRegex(check.RecordError,"^embedded supplement archive differs$"):
                    check.authenticate_consumer_authorities(*arguments)
            paths["bundle-v6"].write_bytes(raws["bundle-v6"])

            class InertResolver:
                def value(self,value,row,stage):
                    return value
            changed_row = {"node":"inert/test_isolated.py::test_isolated","case":"inert",
                           "observations":{"before":{"value":0},"after":{"value":1}}}
            preserved_row = dict(changed_row,observations={"before":{"value":0},"after":{"value":0}})
            self.assertTrue(check._consumer_changed(changed_row,None,InertResolver()))
            self.assertFalse(check._consumer_changed(preserved_row,None,InertResolver()))
            binding = {"case_id":"inert","changed":False,"fields":[{"name":"value","before":0,"after":1}]}
            self.assertTrue(check._consumer_changed(changed_row,binding,InertResolver()))
            binding = {"case_id":"inert","changed":True,"fields":[{"name":"value","before":0,"after":0}]}
            self.assertFalse(check._consumer_changed(preserved_row,binding,InertResolver()))
            with self.assertRaisesRegex(check.RecordError,"^non-Boolean typed changed binding"):
                check._consumer_changed(changed_row,dict(binding,changed=1),InertResolver())
            unknown = dict(changed_row,node="inert/test_c.py::test_unknown")
            with self.assertRaisesRegex(check.RecordError,"^unknown C consumer node"):
                check._consumer_binaries(unknown,"C",bins["before"])
            self.assertEqual(check._consumer_control_id({"function":"inert/test_controls.py::test_control"},
                {"id":"name-?-False","id_printable":False,"inputs":{
                    "name":{"source":"'name'"},"proc":{"source":"InertProcess()"},"flag":{"source":"False"}}},7),
                "inert.test_controls::test_control[name-proc7-False]")
            self.assertEqual(check._consumer_control_id({"function":"inert/test_controls.py::test_control"},
                {"id":"","id_printable":True,"inputs":{}},0),"inert.test_controls::test_control")
            for symbol_value in ({"_doc":{"schema_version":True}},{"_doc":{}},{"_doc":[]}):
                members = dict(bundle_files,**{"./checker/symbols.json":encode(symbol_value)})
                raw = archive(members)
                altered_pins = copy.deepcopy(pins)
                altered_pins["bundle-v6"] = dict(bytes=len(raw),sha256=sha256(raw),
                                                members={k:(len(v),sha256(v)) for k,v in members.items()})
                paths["bundle-v6"].write_bytes(raw)
                with mock.patch.object(check,"CONSUMER_AUTHORITIES",altered_pins):
                    with self.assertRaisesRegex(check.RecordError,"^symbols schema_version"):
                        check.authenticate_consumer_authorities(*arguments)
                paths["bundle-v6"].write_bytes(raws["bundle-v6"])
            saved_modules = {k:sys.modules.get(k) for k in ("build_symbols","inventory_gate","resolve_check")}
            saved_path,saved_argv,saved_bytecode = sys.path[:],sys.argv,sys.dont_write_bytecode
            report = run_packet(out_dir=root/"report")
            self.assertEqual((report["exit_code"],report["baseline"]["verdict"],report["repair"]["verdict"]),(0,"PASS","PASS"))
            self.assertEqual(report["full_c_comparison"],"separate-awaiting-candidate-C")
            self.assertEqual(report["baseline"]["counts"]["cohorts"],{"frozen-v4":2073,"supplement-v4":683})
            self.assertEqual(report["repair"]["counts"]["typed_fields_equal"],3682)
            self.assertEqual(json.loads((root/"report/consumer-packet-report.json").read_text()),report)
            self.assertEqual({k:sys.modules.get(k) for k in saved_modules},saved_modules)
            self.assertEqual((sys.path,sys.argv,sys.dont_write_bytecode),(saved_path,saved_argv,saved_bytecode))
            # Outer packet authority is independent, including the default reviewed descriptor.
            checker_root = root/"checker-cleanup"
            checker_root.mkdir()
            with self.assertRaisesRegex(check.RecordError,"^inert setup failure$"):
                with check._consumer_checker(auth,checker_root):
                    raise check.RecordError("inert setup failure")
            self.assertEqual({k:sys.modules.get(k) for k in saved_modules},saved_modules)
            self.assertEqual((sys.path,sys.argv,sys.dont_write_bytecode),(saved_path,saved_argv,saved_bytecode))
            self.assertEqual(run_packet(after_head=None)["exit_code"],2)
            files = dict(packet_files)
            for name in ("seal.json","before-params.json","after-params.json"):
                value = json.loads(files[name])
                value["overlay"] = {"tar":{"sha256":"0"*64},"manifest":{"sha256":"2"*64}}
                files[name] = encode(value)
            self.assertEqual(run_packet(files)["exit_code"],2)
            for kwargs in ({},{"packet_sha256":"0"*64,"packet_bytes":packet.stat().st_size},
                           {"packet_sha256":sha256(packet.read_bytes()),"packet_bytes":1},
                           {"packet_sha256":sha256(packet.read_bytes()),"packet_bytes":True}):
                self.assertEqual(check.validate_consumer_packet(packet,*arguments,**kwargs)["exit_code"],2)
            for fault in ("missing","empty","not-tar"):
                if fault=="missing":
                    packet.unlink()
                    bad = check.validate_consumer_packet(packet,*arguments)
                else:
                    raw = b"" if fault=="empty" else b"not a tarball"
                    packet.write_bytes(raw)
                    bad = check.validate_consumer_packet(packet,*arguments,packet_sha256=sha256(raw),packet_bytes=len(raw))
                self.assertEqual(bad["exit_code"],2)
            for missing in ("seal.json","before-params.json","after-params.json",junit_paths["before","C"]):
                files = dict(packet_files)
                del files[missing]
                self.assertEqual(run_packet(files)["exit_code"],2)
            files = dict(packet_files)
            files["final-before-seal8/collected/other/C.xml"] = files[junit_paths["before","C"]]
            self.assertEqual(run_packet(files)["exit_code"],2)
            for bad_name,kind in (("../escape",tarfile.REGTYPE),("link",tarfile.SYMTYPE)):
                member = tarfile.TarInfo(bad_name)
                member.type,member.linkname = kind,"../escape"
                self.assertEqual(run_packet(unsafe=member)["exit_code"],2)
            for stage in ("before","after"):
                for field in ("stage","commit","provenance","binary","overlay"):
                    files = dict(packet_files)
                    params = json.loads(files[stage+"-params.json"])
                    if field=="stage":
                        params["stage"] = "other"
                    elif field=="commit":
                        params["commit"] = "c8688e308ae91c42f06195b757e66d3f2f0f2834"
                    elif field=="provenance":
                        params["binary_provenance"]["bet_grade"]["commit"] = "0"*40
                    elif field=="binary":
                        params["binaries"]["oracle_main"]["sha256"] = "BAD"
                    else:
                        params["overlay"] = {"tar":{"sha256":"0"*64}}
                    files[stage+"-params.json"] = encode(params)
                    with self.subTest(stage=stage,identity=field):
                        self.assertEqual(run_packet(files)["exit_code"],2)
            for stage in ("before","after"):
                for binary in ("oracle_main","bet_grade","rocq_check"):
                    for fault in ("provenance","digest","missing-provenance","missing-binary"):
                        files = dict(packet_files)
                        params = json.loads(files[stage+"-params.json"])
                        if fault=="provenance":
                            params["binary_provenance"][binary]["commit"] = "0"*40
                        elif fault=="digest":
                            params["binaries"][binary]["sha256"] = "invalid"
                        elif fault=="missing-provenance":
                            del params["binary_provenance"][binary]
                        else:
                            del params["binaries"][binary]
                        files[stage+"-params.json"] = encode(params)
                        with self.subTest(stage=stage,binary=binary,fault=fault):
                            self.assertEqual(run_packet(files)["exit_code"],2)
            for field in ("harness_sha256","plan_sha256","supplement_archive_sha256","supplement_member_sha256",
                          "symbols_sha256","unchanged_table_v5_sha256","checker_sha256","leaves_sha256"):
                files = dict(packet_files)
                files["seal.json"] = encode(dict(seal,**{field:"BAD"}))
                self.assertEqual(run_packet(files)["exit_code"],2)
            files = dict(packet_files)
            files["seal.json"] = encode(dict(seal,plan_version=True))
            self.assertEqual(run_packet(files)["exit_code"],2)
            self.assertEqual(run_packet(after_head="0"*40)["exit_code"],2)

            mutations = []
            mutations.append(("baseline-changed-passes","before","isolated",
                              lambda tree:first_changed(tree).remove(first_changed(tree).find("failure"))))
            for tag in ("error","skipped"):
                def replace_failure(tree,tag=tag):
                    tc = first_changed(tree)
                    tc.remove(tc.find("failure"))
                    ET.SubElement(tc,tag)
                mutations.append(("baseline-"+tag,"before","isolated",replace_failure))
            mutations.append(("baseline-preserved-fails","before","isolated",
                              lambda tree:ET.SubElement(first_preserved(tree),"failure")))
            for tag in ("failure","skipped","error"):
                mutations.append(("repair-"+tag,"after","isolated",lambda tree,tag=tag:ET.SubElement(next(tree.iter("testcase")),tag)))
            mutations.append(("control-fails","after","controls-isolated",
                              lambda tree:ET.SubElement(next(tree.iter("testcase")),"failure")))
            mutations.append(("control-missing","after","controls-isolated",
                              lambda tree:tree.remove(next(tree.iter("testcase")))))
            for label,stage,group,change in mutations:
                with self.subTest(status=label):
                    report = run_packet(alter_case(stage,group,change))
                    self.assertEqual(report["exit_code"],1)
                    self.assertEqual(report["baseline" if stage=="before" else "repair"]["verdict"],"FAIL")
                    self.assertEqual(report["repair" if stage=="before" else "baseline"]["verdict"],"PASS")
            for group,index,binary_map in (
                    ("C",1,{}),("C",0,{"bet-grade":"b"*64}),
                    ("real-beta",1,{}),("real-beta",0,{"bet-grade":"b"*64}),
                    ("rocq-check",0,{}),("isolated",0,{"bet-grade":"b"*64}),
                    ("real-beta",1,{"bet-grade":"0"*64}),("C",1,{"bet-grade":"b"*64,"formal-oracle":"a"*64,"extra":"c"*64})):
                files = alter_case("before",group,lambda tree,index=index,binary_map=binary_map:
                                   change_payload(list(tree.iter("testcase"))[index],"binary_sha256",binary_map))
                with self.subTest(binary_group=group,index=index,map=binary_map):
                    report = run_packet(files)
                    self.assertEqual((report["exit_code"],report["baseline"]["verdict"],report["repair"]["verdict"]),(1,"FAIL","PASS"))
            for key,value in (("producer_sha","0"*40),("consumer_sha","0"*40),("harness_sha256","0"*64),
                              ("schema_version",True),("observations",[])):
                files = alter_case("after","isolated",lambda tree,key=key,value=value:
                                   change_payload(next(tree.iter("testcase")),key,value))
                self.assertEqual(run_packet(files)["exit_code"],1)
            wrong_values = alter_case("after","isolated",lambda tree:
                                      change_payload(next(tree.iter("testcase")),"observations",{"value":999}))
            wrong_report = run_packet(wrong_values)
            self.assertEqual((wrong_report["exit_code"],wrong_report["baseline"]["verdict"],
                              wrong_report["repair"]["verdict"]),(1,"PASS","FAIL"))
            self.assertEqual(len(wrong_report["repair"]["resolution"]["mismatch_groups"]),1)
            files = alter_case("after","isolated",lambda tree:next(tree.iter("testcase")).set("name","unrelated"))
            self.assertEqual(run_packet(files)["exit_code"],1)
            for fault in ("missing","duplicate","colliding","extra","supplement-subset"):
                def population_fault(tree,fault=fault):
                    suite = tree.find("testsuite")
                    tcs = list(tree.iter("testcase"))
                    if fault=="missing":
                        suite.remove(tcs[0])
                    elif fault=="duplicate":
                        suite.append(copy.deepcopy(tcs[0]))
                    elif fault=="colliding":
                        first = json.loads(tcs[0].find("./properties/property").get("value"))["case_id"]
                        change_payload(tcs[1],"case_id",first)
                    elif fault=="extra":
                        change_payload(tcs[0],"case_id","inert/test_extra.py::test_extra[unknown]")
                    else:
                        kept = 0
                        for tc in tcs:
                            cid = json.loads(tc.find("./properties/property").get("value"))["case_id"]
                            if "[supplement-" in cid:
                                kept += 1
                                if kept>79:
                                    suite.remove(tc)
                with self.subTest(population=fault):
                    self.assertEqual(run_packet(alter_case("after","isolated",population_fault))["exit_code"],1)
            # Malformed XML/JSON is a read error, not a semantic pass or an intended assertion.
            for raw in (b"<broken",b"<testsuite/>"):
                files = dict(packet_files)
                files[junit_paths["before","C"]] = raw
                self.assertEqual(run_packet(files)["exit_code"],2)
            for value in ('{"schema_version":1,"schema_version":1}', '{"x":NaN}'):
                files = alter_case("before","C",lambda tree,value=value:
                                   next(tree.iter("testcase")).find("./properties/property").set("value",value))
                self.assertEqual(run_packet(files)["exit_code"],2)
            # A 79-ID typed subset cannot stand in for the entire 683-ID supplement.
            files,kept = dict(packet_files),0
            for group in ("C","isolated","real-beta","rocq-check"):
                name = junit_paths["after",group]
                tree = ET.fromstring(files[name])
                suite = tree.find("testsuite")
                for tc in list(tree.iter("testcase")):
                    cid = json.loads(tc.find("./properties/property").get("value"))["case_id"]
                    if "supplement-" in cid:
                        kept += 1
                        if kept>79:
                            suite.remove(tc)
                files[name] = ET.tostring(tree)
            self.assertEqual(kept,683)
            self.assertEqual(run_packet(files)["exit_code"],1)
            for stage in ("before","after"):
                for group in ("controls-isolated","controls-oracle","controls-bet-grade"):
                    for tag in ("failure","error","skipped"):
                        bad = alter_case(stage,group,lambda tree,tag=tag:ET.SubElement(next(tree.iter("testcase")),tag))
                        self.assertEqual(run_packet(bad)["exit_code"],1)
            # Every fresh checker deciding field is required, even when its exit status is zero.
            resolution = report["repair"]["resolution"]
            for trace in ("", "inert/test_isolated.py:40: KeyError",
                          "inert/test_isolated.py:39: AssertionError",
                          "inert/test_unrelated.py:40: AssertionError"):
                def wrong_failure(tree,trace=trace):
                    first_changed(tree).find("failure").text = trace
                failed = run_packet(alter_case("before","isolated",wrong_failure))
                self.assertEqual((failed["exit_code"],failed["baseline"]["verdict"],failed["repair"]["verdict"]),
                                 (1,"FAIL","PASS"))
            for key,value in (("exit_status",4),("reader_exit_status",3),("table_lint",{"defect":["x"]}),
                              ("mismatch_groups",[{}]),("not_emitted_at_seal3",[{}]),
                              ("unbound_emitted_keys",[{}]),("unobserved_rows",{"supplement-v4":1}),
                              ("binding",{"failures":[{}],"unbound":[]}),
                              ("binding",{"failures":[],"unbound":[{}]}),
                              ("per_section",{"all":{"typed_fields_equal":3681}}),
                              ("per_section",{"all":{"typed_fields_equal":3682,"typed_fields_mismatching":1}}),
                              ("per_section",{"all":{"typed_fields_equal":3682,"typed_fields_not_emitted":1}})):
                with self.subTest(checker_field=key,value=value):
                    self.assertTrue(check._consumer_resolution_findings(dict(resolution,**{key:value})))

    def consumer_seal9_packet(self):
        """Small synthetic transport for profile checks, not retained runtime evidence.

        Authority and resolver integration have their own full-population test above.
        This fixture keeps the real packet reader and stage/status adapter, with one
        inert case per group and a source-only resolver result for those cases.
        """
        check,root = self.check(),self.tmpdir()
        seal = {
            "consumer_head":"466464fc22c1a447ca4c2362054abc0bf194c322",
            "consumer_tree":"bcf6727a7a112ae09d2db038b32a4558866586a4",
            "before_base":"869aa3eda1590419ae48be6fd3fee98eb252e3a2",
            "before_tree":"f1923eb0a5df771687f3c4b896b7171a1aa64e6d",
            "plan_version":23,
            "plan_sha256":"c17fbb638aebe0816e46bab66818203cba32cc3f2afa58a428733287495b2c0d",
            "assertion_fix_authority":"dispatch://BET-2533/comment/8adddae7-8f36-4cd9-b27b-9d9d2cc90e4b",
            "drift_authority":"dispatch://BET-2533/comment/fad0d67d-bac7-4a73-9fb7-b689727907d6",
            "binary_reuse_authority":"dispatch://BET-2533/comment/485cb67d-cd70-44aa-85d9-36c06c5d9e9e",
            "corrected_reuse_authority":"dispatch://BET-2533/comment/9e5f94e1-e153-45ad-8883-f393abdfab9e",
            "harness_sha256":"db7d13c2d6b5a6d6939fac7a6d27e543c766f534b95963e900b88b30b51bb5de",
            "harness_file_count":88,
            "harness_file_map_sha256":"9c7d786a875e4237671b8801f86ac87cddd8a43b3206f23e7c8124e280d3d1d4",
            "changed_harness_files_from_seal8":["bet-grader/tests/test_be_binding_beside_gate.py"],
            "overlay":{
                "tar":{
                    "url":"gs://theorem-build-io/in/BET-2533/overlay-final-seal9-9c7d786a-7f8a2ff5/overlay.tar.gz",
                    "generation":"1796791784337279",
                    "sha256":"bc4c9f559e812124bbfba544d2c3d5a89c15be66ba03e5f5252f7915b465dae1"},
                "manifest":{
                    "url":"gs://theorem-build-io/in/BET-2533/overlay-final-seal9-9c7d786a-7f8a2ff5/overlay-manifest.json",
                    "generation":"1796791784472723",
                    "sha256":"7f8a2ff5debb6d7eaea45dd761e7996e2081a79150087aea2220ecf183cc5ff6"}},
            "binary_source_binding":{
                "approval":"dispatch://BET-2533/comment/485cb67d-cd70-44aa-85d9-36c06c5d9e9e",
                "build_source":{
                    "commit":"a8ada1f9ab20592092ff9fe2b8df3566a89c02fe",
                    "tree":"f766b5ec5d2777a1ae72f517556b971e67f921ab"},
                "execution_source":{
                    "commit":"466464fc22c1a447ca4c2362054abc0bf194c322",
                    "tree":"bcf6727a7a112ae09d2db038b32a4558866586a4"},
                "delta":{
                    "bet-grader/tests/test_be_binding_beside_gate.py":{
                        "build_blob":"efe31d4f519a604349e94b85f8f4bea76108f953",
                        "execution_blob":"1d7e529a14f97bf803ed4491f9c90202f2b11fb8"},
                    "formal/README.md":{
                        "build_blob":"4cd298c26faf6201c8d5fd319834462ef38e9c52",
                        "execution_blob":"c95e8debab1b64bedc4d92bd4d65d294c6d92ab3"}},
                "tracked_worktree_clean":True,
                "source_root":"/legion/workspaces/theorem-labs/grading-tools/bet-2533",
                "equivalence_basis":"Exact reviewed commit/tree objects and complete two-file Git blob delta; "
                                    "--source-root HEAD is the execution commit and its tracked working tree is clean."},
            "source_population":{
                "frozen":2073,"supplement":683,"existing_controls":454,"separate_policy_selections":[8,7]},
            "rendered_jobs":17,
            "runtime_evidence_claimed":False,
            "old_seal8_baseline_status_evidence":"Rejected and preserved unchanged at "
                "dispatch://BET-2533/artifact/paired-evidence-seal8-274af5bd-tgz",
            "new_status_rule":"The same frozen AFTER assertion remains; missing literal keys project to the exact ABSENT "
                              "marker, not null. No observation or expectation changed."}
        after_records = {
            "oracle_main":{
                "url":"gs://theorem-build-io/out/BET-2533/current-a8ada1f9-oracle-kjhuoxa3/"
                      "bet2533-cand-oracle-cpf8z-4z9b8/build-identity.json",
                "generation":"1796790267553553",
                "sha256":"2b8eaf53eacaa5ec9ee9f284e7cc316e66cd0935fc9ab5cc1d51d4de90555687"},
            "bet_grade":{
                "url":"gs://theorem-build-io/out/BET-2533/current-a8ada1f9-lean-kjhuoxa3/"
                      "bet2533-cand-lean-brkr9-lwqfs/build-identity.json",
                "generation":"1796789999444808",
                "sha256":"fab23b7aeb9bd9072df2fb5bb18c041c2f3db7800b666179d2ebb03258744ce3"},
            "rocq_check":{
                "url":"gs://theorem-build-io/out/BET-2533/current-a8ada1f9-lean-kjhuoxa3/"
                      "bet2533-cand-lean-brkr9-lwqfs/build-identity.json",
                "generation":"1796789999444808",
                "sha256":"fab23b7aeb9bd9072df2fb5bb18c041c2f3db7800b666179d2ebb03258744ce3"}}
        nodes = {
            "C":"inert/test_c.py::test_scanner_table_uses_all_three_readers",
            "isolated":"inert/test_isolated.py::test_isolated",
            "real-beta":"inert/test_real.py::test_real",
            "rocq-check":"inert/test_rocq.py::test_rocq"}
        rows = {node+"[inert]":{"node":node,"case":"inert","section":"C" if group=="C" else "A",
                               "observations":{"before":{"value":0},"after":{"value":0}}}
                for group,node in nodes.items()}
        controls = {"inert.test_controls::test_"+group.replace("-","_"):group for group in
                    ("controls-isolated","controls-oracle","controls-bet-grade")}
        population = dict(rows=rows,controls=controls,node_groups={node:g for g,node in nodes.items()},
                          cohorts={cid:"frozen-v4" for cid in rows})
        resolution = dict(reader_exit_status=0,exit_status=0,binding=dict(failures=[],unbound=[]),table_lint={},
                          mismatch_groups=[],not_emitted_at_seal3=[],unbound_emitted_keys=[],unobserved_rows={},
                          per_section={"inert":{"typed_fields_equal":4}})
        for name,value in (
                ("authenticate_consumer_authorities",mock.Mock(return_value={"authority_hashes":{"inert":"0"*64}})),
                ("_consumer_population",mock.Mock(return_value=population)),
                ("_consumer_resolve",mock.Mock(return_value=(resolution,{cid:False for cid in rows}))),
                ("CONSUMER_PROPOSED_COUNTS",{g:1 for g in nodes}),
                ("CONSUMER_CONTROL_COUNTS",{g:1 for g in controls.values()}),
                ("CONSUMER_TYPED_FIELDS",4)):
            patcher = mock.patch.object(check,name,value)
            patcher.start()
            self.addCleanup(patcher.stop)
        files = {"seal.json":json.dumps(seal).encode()}
        for stage in ("before","after"):
            commit,tree = ((seal["before_base"],seal["before_tree"]) if stage=="before" else
                           (seal["consumer_head"],seal["consumer_tree"]))
            source = {"commit":commit,"tree":tree} if stage=="before" else seal["binary_source_binding"]["build_source"]
            binaries = {name:{"sha256":char*64} for name,char in
                        (("oracle_main","a"),("bet_grade","b"),("rocq_check","c"))}
            provenance = {name:dict(source,build_record=copy.deepcopy(after_records[name]) if stage=="after" else
                                   {"url":"gs://inert/"+name+"/build-identity.json","generation":"123","sha256":"d"*64})
                          for name in binaries}
            params = dict(stage=stage,commit=commit,tree=tree,overlay=seal["overlay"],binaries=binaries,
                          binary_provenance=provenance,run_label="final-"+stage+"-seal9-"+commit[:8])
            files[stage+"-params.json"] = json.dumps(params).encode()
            for group,node in nodes.items():
                filename,function = node.split("::")
                suite = ET.Element("testsuite")
                tc = ET.SubElement(suite,"testcase",classname=filename[:-3].replace("/","."),name=function+"[inert]")
                binary_map = ({"bet-grade":"b"*64,"formal-oracle":"a"*64} if group=="C" else
                              {"bet-grade":"b"*64} if group=="real-beta" else
                              {"rocq-check":"c"*64} if group=="rocq-check" else {})
                payload = dict(schema_version=1,case_id=node+"[inert]",producer_sha=F,consumer_sha=commit,
                               harness_sha256=seal["harness_sha256"],binary_sha256=binary_map,observations={"value":0})
                ET.SubElement(ET.SubElement(tc,"properties"),"property",name="scanner_observed",value=json.dumps(payload))
                files["final-"+stage+"-seal9/collected/inert/"+group+".xml"] = ET.tostring(suite)
            for cid,group in controls.items():
                suite = ET.Element("testsuite")
                classname,function = cid.split("::")
                ET.SubElement(suite,"testcase",classname=classname,name=function)
                files["final-"+stage+"-seal9/collected/inert/"+group+".xml"] = ET.tostring(suite)

        def run_packet(changed=None, profile="seal9", **kwargs):
            stream = io.BytesIO()
            with tarfile.open(fileobj=stream,mode="w") as archive:
                for name,raw in (files if changed is None else changed).items():
                    member = tarfile.TarInfo(name)
                    member.size = len(raw)
                    archive.addfile(member,io.BytesIO(raw))
            raw = gzip.compress(stream.getvalue(),mtime=0)
            packet = root/"packet.tgz"
            packet.write_bytes(raw)
            if profile is not None:
                kwargs["profile"] = profile
            return check.validate_consumer_packet(packet,root/"rosters.tgz",root/"supplement.tgz",root/"bundle.tgz",
                                                  packet_sha256=sha256(raw),packet_bytes=len(raw),**kwargs)

        return check,files,run_packet

    def consumer_test_archive(self, members):
        """Build small synthetic archive inputs, never release execution evidence."""
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode="w") as archive:
            for name, raw in members.items():
                member = tarfile.TarInfo(name)
                member.size = len(raw)
                archive.addfile(member, io.BytesIO(raw))
        return gzip.compress(stream.getvalue(), mtime=0)

    def assert_consumer_packet_read_error(self, check, raw):
        """Both public entry points must preserve a report on a read/setup failure."""
        root = self.tmpdir()
        packet = root / "packet.tgz"
        packet.write_bytes(raw)
        direct = check.validate_consumer_packet(
            packet, "inert-rosters", "inert-supplement", "inert-bundle", profile="seal9",
            packet_sha256=sha256(raw), packet_bytes=len(raw), out_dir=root / "direct")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = check.main(["consumer-packet", "--packet", str(packet), "--rosters", "inert-rosters",
                               "--supplement", "inert-supplement", "--bundle", "inert-bundle", "--profile", "seal9",
                               "--packet-sha256", sha256(raw), "--packet-bytes", str(len(raw)), "--out", str(root / "cli")])
        self.assertEqual(code, 2)
        report = json.loads(output.getvalue())
        self.assertEqual(report, direct)
        self.assertEqual(report["exit_code"], 2)
        findings = report["findings"] + report["baseline"]["findings"] + report["repair"]["findings"]
        self.assertTrue(any(finding.startswith("READ ERROR ") for finding in findings), findings)
        for entry in ("direct", "cli"):
            self.assertEqual(json.loads((root / entry / "consumer-packet-report.json").read_text()), report)
        return report

    def test_consumer_corrupt_deflate_read_error(self):
        check, _, _ = self.consumer_seal9_packet()
        member = tarfile.TarInfo("seal.json")
        member.size = 65536
        compressor = zlib.compressobj(wbits=-zlib.MAX_WBITS)
        prefix = compressor.compress(member.tobuf() + b"x" * 32768) + compressor.flush(zlib.Z_FULL_FLUSH)
        # Corruption while skipping this member's remaining payload must not escape TarFile.next as zlib.error.
        raw = b"\x1f\x8b\x08\x00" + b"\x00" * 6 + prefix + b"\x07"
        with self.assertRaisesRegex(check.RecordError, "^unreadable tarball ") as error:
            check._consumer_archive(raw, "inert-corrupt", select=lambda name: True)
        self.assertIsInstance(error.exception.__cause__, zlib.error)
        self.assert_consumer_packet_read_error(check, raw)

    def test_consumer_nested_json_read_error(self):
        check, files, _ = self.consumer_seal9_packet()
        deep_json = b"[" * 100000 + b"0" + b"]" * 100000
        with self.assertRaisesRegex(check.RecordError, "^malformed seal.json: ") as error:
            check._json(deep_json, "seal.json")
        self.assertIsInstance(error.exception.__cause__, RecursionError)
        report = self.assert_consumer_packet_read_error(check, self.consumer_test_archive(dict(files, **{"seal.json": deep_json})))
        self.assertIn("malformed seal.json", report["findings"][0])

    def test_consumer_classify_error_packet_report(self):
        check, files, _ = self.consumer_seal9_packet()
        row = {"section": "N", "node": "inert/test_classify.py::test_literal", "case": "classify-error",
               "observations": {stage: {"value": "unreviewed literal"} for stage in ("before", "after")}}
        binding = {"changed": False, "fields": [{"name": "value", "before": "bound literal", "after": "bound literal"}]}

        class ClassifyReader:
            def classify(self, section, path, value):
                raise AssertionError("inert unreviewed literal")

        def resolve(*args):
            return check._consumer_changed(row, binding, reader=ClassifyReader())

        with self.assertRaises(check.RecordError) as error:
            resolve()
        self.assertIn(row["node"] + "[" + row["case"] + "]", str(error.exception))
        with mock.patch.object(check, "_consumer_resolve", side_effect=resolve):
            self.assert_consumer_packet_read_error(check, self.consumer_test_archive(files))

    def test_consumer_packet_read_error_boundaries(self):
        check, files, _ = self.consumer_seal9_packet()
        raw = self.consumer_test_archive(files)
        for boundary in ("authenticate_consumer_authorities", "_consumer_packet_stage"):
            for exception in (RuntimeError, RecursionError, zlib.error, AssertionError, StopIteration):
                with self.subTest(boundary=boundary, exception=exception.__name__), \
                        mock.patch.object(check, boundary, side_effect=exception("inert boundary failure")):
                    self.assert_consumer_packet_read_error(check, raw)

    def test_consumer_archive_decompressed_caps(self):
        check = self.check()
        self.assertEqual(check.CONSUMER_ARCHIVE_MEMBER_CAP, 64 * 1024 * 1024)
        self.assertEqual(check.CONSUMER_ARCHIVE_TOTAL_CAP, 256 * 1024 * 1024)
        # Reduce the same production limits for small synthetic boundary inputs.
        with mock.patch.object(check, "CONSUMER_ARCHIVE_MEMBER_CAP", 64), \
                mock.patch.object(check, "CONSUMER_ARCHIVE_TOTAL_CAP", 128):
            accepted = {"one": b"x" * 64, "two": b"y" * 64}
            self.assertEqual(check._consumer_archive(self.consumer_test_archive(accepted), "inert-exact",
                                                    select=lambda name: True), accepted)
            with self.assertRaisesRegex(check.RecordError, "^oversize tar member inert-member: one$"):
                check._consumer_archive(self.consumer_test_archive({"one": b"x" * 65}), "inert-member",
                                        select=lambda name: True)
            with self.assertRaisesRegex(check.RecordError, "^oversize selected tar members inert-total$"):
                check._consumer_archive(self.consumer_test_archive(dict(accepted, three=b"z")), "inert-total",
                                        select=lambda name: True)
            with self.assertRaisesRegex(check.RecordError, "^oversize tar member inert-pinned: one$"):
                raw = b"x" * 65
                check._consumer_archive(self.consumer_test_archive({"one": raw}), "inert-pinned",
                                        pins={"one": (len(raw), sha256(raw))})
            selected = dict(accepted, ignored=b"z" * 129)
            self.assertEqual(check._consumer_archive(self.consumer_test_archive(selected), "inert-selected",
                                                    select=lambda name: name != "ignored"), accepted)

    def test_consumer_seal9_profile_packet(self):
        check,files,run_packet = self.consumer_seal9_packet()
        pins = check.CONSUMER_PROFILES["seal9"]
        self.assertEqual((pins["packet_bytes"],pins["packet_sha256"]),
                         (2278291,"1209a2878967886787d93b417c7449a92b8c2f61eb0ddefcea394dc4c5059fd9"))
        self.assertEqual((pins["before_base"],pins["after_head"]),
                         ("869aa3eda1590419ae48be6fd3fee98eb252e3a2","466464fc22c1a447ca4c2362054abc0bf194c322"))
        self.assertEqual(dict(pins["stage_dirs"]),
                         {"baseline":"final-before-seal9/collected/","repair":"final-after-seal9/collected/"})
        for target,key in ((check.CONSUMER_PROFILES,"seal9"),(pins,"packet_bytes"),
                           (pins["seal"]["binary_source_binding"]["delta"],"formal/README.md")):
            with self.subTest(immutable=key),self.assertRaises(TypeError):
                target[key] = None
        self.assertIsInstance(pins["seal"]["changed_harness_files_from_seal8"],tuple)
        destination = self.tmpdir()/"report"
        report = run_packet(out_dir=destination)
        self.assertEqual((report["profile"],report["exit_code"],report["baseline"]["verdict"],report["repair"]["verdict"]),
                         ("seal9",0,"PASS","PASS"))
        self.assertEqual(report["findings"]+report["baseline"]["findings"]+report["repair"]["findings"],[])
        self.assertEqual(json.loads((destination/"consumer-packet-report.json").read_text()),report)
        name = "final-after-seal9/collected/inert/isolated.xml"
        tree = ET.fromstring(files[name])
        ET.SubElement(tree.find("testcase"),"failure",type="AssertionError")
        semantic = run_packet(dict(files,**{name:ET.tostring(tree)}))
        self.assertEqual((semantic["exit_code"],semantic["baseline"]["verdict"],semantic["repair"]["verdict"]),
                         (1,"PASS","FAIL"))
        # Descriptor overrides do not alter the selected seal or provenance rule.
        params = json.loads(files["after-params.json"])
        for name in params["binary_provenance"]:
            params["binary_provenance"][name].update(commit=params["commit"],tree=params["tree"])
        changed = dict(files,**{"after-params.json":json.dumps(params).encode()})
        bad = run_packet(changed,before_base=pins["before_base"],after_head=pins["after_head"])
        self.assertEqual(bad["findings"],["READ ERROR consumer seal9 after binary provenance commit oracle_main"])

    def test_consumer_seal9_provenance_bindings(self):
        check,original,run_packet = self.consumer_seal9_packet()
        record_faults = {"record-sha256":("sha256","0"*64),"record-not-hex":("sha256","g"*64),
                         "record-url":("url","changed"),"record-generation":("generation",123)}
        for stage in ("before","after"):
            for binary in ("oracle_main","bet_grade","rocq_check"):
                for fault in ("commit","tree","execution-head" if stage=="after" else "build-source",
                              "record-sha256","record-not-hex","record-url","record-generation","binary-not-hex"):
                    files = dict(original)
                    member = stage+"-params.json"
                    params = json.loads(files[member])
                    provenance = params["binary_provenance"][binary]
                    if fault in ("commit","tree"):
                        provenance[fault] = "0"*40
                        reason = "binary provenance "+fault+" "+binary
                    elif fault in ("execution-head","build-source"):
                        source = ({"commit":params["commit"],"tree":params["tree"]} if stage=="after" else
                                  json.loads(files["seal.json"])["binary_source_binding"]["build_source"])
                        provenance.update(source)
                        reason = "binary provenance commit "+binary
                    elif fault=="binary-not-hex":
                        params["binaries"][binary]["sha256"] = "g"*64
                        reason = None
                    else:
                        key,value = record_faults[fault]
                        provenance["build_record"][key] = value
                        if fault=="record-not-hex":
                            reason = "build record sha256 "+binary
                        elif key=="generation":
                            reason = "build record generation "+binary
                        else:
                            reason = "after build_record "+binary+"."+key+" binding"
                    files[member] = json.dumps(params).encode()
                    with self.subTest(stage=stage,binary=binary,fault=fault):
                        report = run_packet(files)
                        if stage=="before" and fault in ("record-sha256","record-url"):
                            self.assertEqual(report["exit_code"],0)  # BEFORE records have format checks, not AFTER pins.
                        elif fault=="binary-not-hex":
                            self.assertEqual(report["findings"],["READ ERROR consumer "+stage+" binary sha256 "+binary])
                        else:
                            prefix = "" if reason.startswith("after build_record ") else stage+" "
                            self.assertEqual((report["exit_code"],report["findings"]),
                                             (2,["READ ERROR consumer seal9 "+prefix+reason]))

    def test_consumer_seal9_source_binding_controls(self):
        check,original,run_packet = self.consumer_seal9_packet()
        path = "bet-grader/tests/test_be_binding_beside_gate.py"
        for fault in ("third-path","missing-path","build-blob","execution-blob","clean-false","clean-integer","clean-string",
                      "approval","build-commit","build-tree","execution-commit","execution-tree","source-root","basis",
                      "extra-binding-key"):
            files = dict(original)
            seal = json.loads(files["seal.json"])
            binding = seal["binary_source_binding"]
            suffix = "delta keys"
            if fault=="third-path":
                binding["delta"]["extra.py"] = dict(binding["delta"][path])
            elif fault=="missing-path":
                del binding["delta"]["formal/README.md"]
            elif fault in ("build-blob","execution-blob"):
                key = fault.replace("-","_")
                binding["delta"][path][key] = "0"*40
                suffix = "delta."+path+"."+key+" binding"
            elif fault.startswith("clean-"):
                binding["tracked_worktree_clean"] = {"clean-false":False,"clean-integer":1,"clean-string":"true"}[fault]
                suffix = "tracked_worktree_clean binding"
            elif fault in ("approval","source-root","basis"):
                key = {"approval":"approval","source-root":"source_root","basis":"equivalence_basis"}[fault]
                binding[key] = "changed"
                suffix = key+" binding"
            elif fault=="extra-binding-key":
                binding["extra"] = True
                suffix = "keys"
            else:
                source,key = fault.split("-")
                binding[source+"_source"][key] = "0"*40
                suffix = source+"_source."+key+" binding"
            files["seal.json"] = json.dumps(seal).encode()
            with self.subTest(source_binding=fault):
                report = run_packet(files)
                self.assertEqual((report["exit_code"],report["findings"]),
                                 (2,["READ ERROR consumer seal9 seal.binary_source_binding"+("." if suffix!="keys" else " ")+suffix]))

    def assert_consumer_population_bindings(self,original,run_packet,profile,controls):
        """Mutate population fields using the calling profile test's independent expected paths."""
        for field,value,expected_path in controls:
            files = dict(original)
            seal = json.loads(files["seal.json"])
            seal["source_population"][field] = value
            files["seal.json"] = json.dumps(seal).encode()
            with self.subTest(profile=profile,population=field):
                self.assertEqual(run_packet(files)["findings"],
                                 ["READ ERROR consumer "+profile+" "+expected_path+" binding"])

    def assert_consumer_overlay_bindings(self,original,run_packet,profile,expected_paths):
        """Exercise both overlay objects, keeping expected finding paths in each profile test."""
        for member,expected_path in expected_paths.items():
            for kind in ("tar","manifest"):
                for field in ("sha256","url","generation"):
                    files = dict(original)
                    descriptor = json.loads(files[member])
                    descriptor["overlay"][kind][field] = "0"*64 if field=="sha256" else "changed"
                    files[member] = json.dumps(descriptor).encode()
                    with self.subTest(profile=profile,overlay_member=member,kind=kind,field=field):
                        reason = expected_path.format(kind=kind,field=field)
                        self.assertEqual(run_packet(files)["findings"],
                                         ["READ ERROR consumer "+profile+" "+reason+" binding"])

    def test_consumer_seal9_descriptor_controls(self):
        check,original,run_packet = self.consumer_seal9_packet()
        seal_fields = {
            "consumer_head":"0"*40,"consumer_tree":"0"*40,"before_base":"0"*40,"before_tree":"0"*40,
            "plan_version":23.0,"plan_sha256":"0"*64,"harness_sha256":"0"*64,"harness_file_map_sha256":"0"*64,
            "harness_file_count":87,"changed_harness_files_from_seal8":[],
            "assertion_fix_authority":"changed","drift_authority":"changed","binary_reuse_authority":"changed",
            "corrected_reuse_authority":"changed","rendered_jobs":True,"runtime_evidence_claimed":0,
            "old_seal8_baseline_status_evidence":"changed","new_status_rule":"changed"}
        for field,value in seal_fields.items():
            files = dict(original)
            seal = json.loads(files["seal.json"])
            seal[field] = value
            files["seal.json"] = json.dumps(seal).encode()
            with self.subTest(seal_field=field):
                report = run_packet(files)
                suffix = " list" if field=="changed_harness_files_from_seal8" else " binding"
                self.assertEqual((report["exit_code"],report["findings"]),
                                 (2,["READ ERROR consumer seal9 seal."+field+suffix]))
        self.assert_consumer_population_bindings(original,run_packet,"seal9",(
            ("frozen",0,"seal.source_population.frozen"),
            ("supplement",0,"seal.source_population.supplement"),
            ("existing_controls",0,"seal.source_population.existing_controls"),
            ("separate_policy_selections",[8,8],"seal.source_population.separate_policy_selections[1]")))
        for fault in ("missing-key","extra-key"):
            files = dict(original)
            seal = json.loads(files["seal.json"])
            if fault=="missing-key":
                del seal["rendered_jobs"]
            else:
                seal["extra"] = False
            files["seal.json"] = json.dumps(seal).encode()
            with self.subTest(seal_keys=fault):
                self.assertEqual(run_packet(files)["findings"],["READ ERROR consumer seal9 seal keys"])
        self.assert_consumer_overlay_bindings(original,run_packet,"seal9",{
            "seal.json":"seal.overlay.{kind}.{field}",
            "before-params.json":"before overlay","after-params.json":"after overlay"})
        for stage,field,seal_field in (("before","commit","before_base"),("before","tree","before_tree"),
                                      ("after","commit","consumer_head"),("after","tree","consumer_tree")):
            files = dict(original)
            member = stage+"-params.json"
            params = json.loads(files[member])
            params[field] = "0"*40
            if stage=="before":
                for provenance in params["binary_provenance"].values():
                    provenance[field] = params[field]
            files[member] = json.dumps(params).encode()
            kwargs = {("before_base" if stage=="before" else "after_head"):"0"*40} if field=="commit" else {}
            with self.subTest(params_stage=stage,field=field):
                self.assertEqual(run_packet(files,**kwargs)["findings"],
                                 ["READ ERROR consumer seal9 "+seal_field+" params binding"])

    def test_consumer_seal9_stage_prefixes(self):
        check,original,run_packet = self.consumer_seal9_packet()
        files = {name.replace("-seal9/","-seal8/"):raw for name,raw in original.items()}
        report = run_packet(files)
        self.assertEqual((report["exit_code"],report["findings"]),
                         (2,["READ ERROR consumer baseline requires exactly one C.xml"]))
        for stage,label in (("before","baseline"),("after","repair")):
            name = "final-"+stage+"-seal9/collected/inert/C.xml"
            for fault in ("missing","duplicate"):
                files = dict(original)
                if fault=="missing":
                    del files[name]
                else:
                    files[name.replace("/inert/","/other/")] = files[name]
                with self.subTest(stage=stage,group_xml=fault):
                    self.assertEqual(run_packet(files)["findings"],
                                     ["READ ERROR consumer "+label+" requires exactly one C.xml"])

    def test_consumer_profile_selection(self):
        check,files,run_packet = self.consumer_seal9_packet()
        report = run_packet(profile=None)
        self.assertEqual((report["profile"],report["exit_code"],report["findings"]),
                         ("seal8",2,["READ ERROR consumer before commit/stage binding"]))
        report = run_packet(profile=None,before_base="869aa3eda1590419ae48be6fd3fee98eb252e3a2",
                            after_head="466464fc22c1a447ca4c2362054abc0bf194c322")
        self.assertEqual((report["profile"],report["exit_code"],report["findings"]),
                         ("seal8",2,["READ ERROR consumer after binary provenance oracle_main"]))
        # The same small transport still accepts historical seal8 under the default rules.
        historical = {}
        seal = json.loads(files["seal.json"])
        seal["consumer_head"] = check.CONSUMER_AFTER_HEAD
        seal["overlay"]["tar"]["sha256"] = check.CONSUMER_OVERLAY_SHA256
        members = check.CONSUMER_AUTHORITIES["bundle-v6"]["members"]
        seal.update(supplement_archive_sha256=check.CONSUMER_AUTHORITIES["supplement-v4"]["sha256"],
                    supplement_member_sha256=check.CONSUMER_AUTHORITIES["supplement-v4"]["members"][
                        "proof-supplement-v4/supplement-roster.json"][1],
                    symbols_sha256=members["./checker/symbols.json"][1],
                    unchanged_table_v5_sha256=members["./expectations/expectations.json"][1],
                    checker_sha256=members["./checker/resolve_check.py"][1],
                    leaves_sha256=members["./checker/leaves.json"][1])
        historical["seal.json"] = json.dumps(seal).encode()
        for stage,commit in (("before",check.CONSUMER_BEFORE_BASE),("after",check.CONSUMER_AFTER_HEAD)):
            name = stage+"-params.json"
            params = json.loads(files[name])
            params.update(commit=commit,overlay=seal["overlay"])
            for provenance in params["binary_provenance"].values():
                provenance["commit"] = commit
            historical[name] = json.dumps(params).encode()
            for name,raw in files.items():
                if not name.startswith("final-"+stage+"-seal9/"):
                    continue
                tree = ET.fromstring(raw)
                for prop in tree.iter("property"):
                    payload = json.loads(prop.get("value"))
                    payload["consumer_sha"] = commit
                    prop.set("value",json.dumps(payload))
                historical[name.replace("-seal9/","-seal8/")] = ET.tostring(tree)
        report = run_packet(historical,profile=None)
        self.assertEqual((report["profile"],report["exit_code"],report["baseline"]["verdict"],report["repair"]["verdict"]),
                         ("seal8",0,"PASS","PASS"))
        report = run_packet(profile="unknown")
        self.assertEqual((report["exit_code"],report["findings"]),(2,["READ ERROR unknown consumer profile unknown"]))

    def test_consumer_profile_cli(self):
        check = self.check()
        argv = ["consumer-packet","--packet","p","--rosters","r","--supplement","s","--bundle","b"]
        for selection,profile in (([],"seal8"),(["--profile","seal9"],"seal9"),(["--profile","seal10"],"seal10")):
            for overrides in ([],["--before-base","1"*40,"--after-head","2"*40,
                                  "--packet-sha256","3"*64,"--packet-bytes","123"]):
                with self.subTest(profile=profile,overrides=bool(overrides)),contextlib.redirect_stdout(io.StringIO()):
                    with mock.patch.object(check,"validate_consumer_packet",return_value={"exit_code":0}) as validate:
                        self.assertEqual(check.main(argv+selection+overrides),0)
                    kwargs = validate.call_args.kwargs
                    self.assertEqual(kwargs["profile"],profile)
                    for key,value in (("before_base","1"*40),("after_head","2"*40),
                                      ("packet_sha256","3"*64),("packet_bytes",123)):
                        self.assertEqual(kwargs[key],value if overrides else check._CONSUMER_MISSING)
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr),mock.patch.object(check,"validate_consumer_packet") as validate:
            with self.assertRaises(SystemExit) as error:
                check.main(argv+["--profile","unknown"])
        self.assertEqual(error.exception.code,2)
        self.assertIn("invalid choice: 'unknown'",stderr.getvalue())
        validate.assert_not_called()

    def consumer_seal10_packet(self):
        """Re-describe the seal9 helper's inert transport; no runtime evidence is supplied by this fixture."""
        check,original,run_previous = self.consumer_seal9_packet()
        seal = {
            "consumer_head":"e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786",
            "consumer_tree":"e8357fe533a3a10bb41bcc8685279f7a9519054c",
            "before_base":"869aa3eda1590419ae48be6fd3fee98eb252e3a2",
            "before_tree":"f1923eb0a5df771687f3c4b896b7171a1aa64e6d",
            "plan_version":23,
            "plan_sha256":"c17fbb638aebe0816e46bab66818203cba32cc3f2afa58a428733287495b2c0d",
            "correction_authority":"dispatch://BET-2533/comment/0280af13-acbb-4cb0-ad95-98b8a92e00b6",
            "harness_sha256":"7b1b6a9832971f8fad1b87e2e869dd791d7e988d2adae62a63d12663df053391",
            "harness_file_count":88,
            "harness_file_map_sha256":"8ea5829c2242f07296d38b3e568224dc4f463344fc6c18740f1b43da37b6c131",
            "changed_harness_files_from_seal9":["bet-grader/tests/test_lean_vendor_carried_reuse.py",
                                               "formal/tests/test_scanner_refusal_readers.py",
                                               "grading-tools/tests/scanner_refusal_cases.py"],
            "overlay":{
                "tar":{
                    "url":"gs://theorem-build-io/in/BET-2533/overlay-final-seal10-8ea5829c-00f8674a/overlay.tar.gz",
                    "generation":"1796799303581469",
                    "sha256":"4ae8b0462765b25cb44a47ef9c362666843b361f031cfe8921cb586237b57600"},
                "manifest":{
                    "url":"gs://theorem-build-io/in/BET-2533/overlay-final-seal10-8ea5829c-00f8674a/overlay-manifest.json",
                    "generation":"1796799303703950",
                    "sha256":"00f8674a01742fdd6e1832ab260f7c7736163c80322b5a9db5484f4b00e107d4"}},
            "binary_source_binding":{
                "build_source":{"commit":"e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786",
                                "tree":"e8357fe533a3a10bb41bcc8685279f7a9519054c"},
                "execution_source":{"commit":"e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786",
                                    "tree":"e8357fe533a3a10bb41bcc8685279f7a9519054c"},
                "equivalence_basis":"Identical execution-source and build-source commit/tree."},
            "binary_provenance":{
                "oracle_main":{
                    "commit":"e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786",
                    "tree":"e8357fe533a3a10bb41bcc8685279f7a9519054c",
                    "build_record":{
                        "url":"gs://theorem-build-io/out/BET-2533/current-e6c4ecee-oracle-4cjsaiv2/"
                              "bet2533-cand-oracle-gj6st-9hfjt/build-identity.json",
                        "generation":"1796799940599299",
                        "sha256":"325671ca7bb11a9c39d128ccd42279a1a80471f66edf2622dcf79db1a65cf025"}},
                "bet_grade":{
                    "commit":"e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786",
                    "tree":"e8357fe533a3a10bb41bcc8685279f7a9519054c",
                    "build_record":{
                        "url":"gs://theorem-build-io/out/BET-2533/current-e6c4ecee-lean-4cjsaiv2/"
                              "bet2533-cand-lean-8g8ct-dhgd8/build-identity.json",
                        "generation":"1796799922388069",
                        "sha256":"4c446d85c07a3ddbb1a63ac54a8a93277b69daff74916ea6fcfb530bb33a024b"}},
                "rocq_check":{
                    "commit":"e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786",
                    "tree":"e8357fe533a3a10bb41bcc8685279f7a9519054c",
                    "build_record":{
                        "url":"gs://theorem-build-io/out/BET-2533/current-e6c4ecee-lean-4cjsaiv2/"
                              "bet2533-cand-lean-8g8ct-dhgd8/build-identity.json",
                        "generation":"1796799922388069",
                        "sha256":"4c446d85c07a3ddbb1a63ac54a8a93277b69daff74916ea6fcfb530bb33a024b"}}},
            "corpus_binaries":{
                "bet-grade":{"sha256":"3b382fb0a1024a6092b466dac38c346e18c15ac5a59092fd9378d83f5729ab7e","size":139300992},
                "forbidden-stream":{"sha256":"8170087e108d4ce436e9beeab687486b60779d1baa5d935ad011ed5334004e0a","size":6382632},
                "rocq-check":{"sha256":"bef3ce61134b0145c06a13ab38f6342540a0f17e2a280760df47193b74aca7b6","size":128516824}},
            "source_population":{"frozen":2073,"supplement":683,"existing_controls":454,"separate_policy_selections":[8,7]},
            "rendered_jobs":17,"runtime_evidence_claimed":False,"fresh_kind_B_recording_required":True,
            "earlier_receipts":"All seal9, m02, corpus and review receipts retain their original identities. "
                               "No carry to this correction head is granted by this seal."}
        files = {"seal.json":json.dumps(seal).encode()}
        for stage in ("before","after"):
            member = stage+"-params.json"
            params = json.loads(original[member])
            params.update(overlay=seal["overlay"],run_label="final-"+stage+"-seal10")
            if stage=="after":
                params.update(commit=seal["consumer_head"],tree=seal["consumer_tree"],
                              binary_provenance=copy.deepcopy(seal["binary_provenance"]))
            files[member] = json.dumps(params).encode()
            for name,raw in original.items():
                if not name.startswith("final-"+stage+"-seal9/"):
                    continue
                tree = ET.fromstring(raw)
                for prop in tree.iter("property"):
                    payload = json.loads(prop.get("value"))
                    payload.update(consumer_sha=params["commit"],harness_sha256=seal["harness_sha256"])
                    prop.set("value",json.dumps(payload))
                files[name.replace("-seal9/","-seal10/")] = ET.tostring(tree)

        def run_packet(changed=None,profile="seal10",**kwargs):
            return run_previous(files if changed is None else changed,profile=profile,**kwargs)

        return check,files,run_packet

    def test_consumer_seal10_profile_packet(self):
        check,files,run_packet = self.consumer_seal10_packet()
        pins = check.CONSUMER_PROFILES["seal10"]
        self.assertEqual((pins["packet_bytes"],pins["packet_sha256"]),
                         (2297756,"1f39012a92d29ea2b7dd7b0667bd3ffab56694921ec094574bd0d32b804c3bd6"))
        self.assertEqual((pins["before_base"],pins["after_head"]),
                         ("869aa3eda1590419ae48be6fd3fee98eb252e3a2","e6c4eceec8d9dfc142b70bcab30c2dcc3ca20786"))
        self.assertEqual(dict(pins["stage_dirs"]),
                         {"baseline":"final-before-seal10/collected/","repair":"final-after-seal10/collected/"})
        seal = json.loads(files["seal.json"])
        after = json.loads(files["after-params.json"])
        source = {"commit":after["commit"],"tree":after["tree"]}
        self.assertEqual(seal["binary_source_binding"]["build_source"],source)
        self.assertEqual(seal["binary_source_binding"]["execution_source"],source)
        self.assertEqual(seal["binary_provenance"],after["binary_provenance"])
        for name,provenance in seal["binary_provenance"].items():
            self.assertEqual(dict(pins["after_build_records"][name]),provenance["build_record"])
            self.assertEqual({k:provenance[k] for k in source},source)
        self.assertEqual(seal["binary_provenance"]["bet_grade"]["build_record"],
                         seal["binary_provenance"]["rocq_check"]["build_record"])
        for target,key in ((check.CONSUMER_PROFILES,"seal10"),(pins,"packet_bytes"),
                           (pins["seal"]["binary_provenance"]["bet_grade"]["build_record"],"sha256"),
                           (pins["seal"]["corpus_binaries"]["rocq-check"],"size"),
                           (pins["assertion_sites"]["formal/tests/test_scanner_refusal_readers.py"],
                            "test_scanner_table_uses_all_three_readers")):
            with self.subTest(immutable=key),self.assertRaises(TypeError):
                target[key] = None
        self.assertIsInstance(pins["seal"]["changed_harness_files_from_seal9"],tuple)
        destination = self.tmpdir()/"report"
        report = run_packet(out_dir=destination)
        self.assertEqual((report["profile"],report["exit_code"],report["baseline"]["verdict"],report["repair"]["verdict"]),
                         ("seal10",0,"PASS","PASS"))
        self.assertEqual(report["findings"]+report["baseline"]["findings"]+report["repair"]["findings"],[])
        self.assertEqual(json.loads((destination/"consumer-packet-report.json").read_text()),report)
        root = self.tmpdir()
        raw = self.consumer_test_archive(files)
        packet = root/"packet.tgz"
        packet.write_bytes(raw)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            code = check.main(["consumer-packet","--packet",str(packet),"--rosters","inert","--supplement","inert",
                               "--bundle","inert","--profile","seal10","--packet-sha256",sha256(raw),
                               "--packet-bytes",str(len(raw))])
        self.assertEqual(code,0)
        self.assertEqual(json.loads(output.getvalue()),report)
        name = "final-after-seal10/collected/inert/isolated.xml"
        tree = ET.fromstring(files[name])
        ET.SubElement(tree.find("testcase"),"failure",type="AssertionError")
        failed = run_packet(dict(files,**{name:ET.tostring(tree)}))
        self.assertEqual((failed["exit_code"],failed["baseline"]["verdict"],failed["repair"]["verdict"]),
                         (1,"PASS","FAIL"))

    def test_consumer_seal10_provenance_bindings(self):
        check,original,run_packet = self.consumer_seal10_packet()
        record_faults = {"record-sha256":("sha256","0"*64),"record-not-hex":("sha256","g"*64),
                         "record-url":("url","changed"),"record-empty-url":("url",""),
                         "record-generation":("generation",123),"record-generation-text":("generation","changed")}
        for stage in ("before","after"):
            for binary in ("oracle_main","bet_grade","rocq_check"):
                for fault in ("commit","tree","other-stage","missing-commit","missing-record","non-object-record",
                              "record-sha256","record-not-hex","record-url","record-empty-url",
                              "record-generation","record-generation-text","binary-not-hex"):
                    files = dict(original)
                    member = stage+"-params.json"
                    params = json.loads(files[member])
                    provenance = params["binary_provenance"][binary]
                    if fault in ("commit","tree"):
                        provenance[fault] = "0"*40
                        reason = stage+" binary provenance "+fault+" "+binary
                    elif fault=="other-stage":
                        other = json.loads(files[("after" if stage=="before" else "before")+"-params.json"])
                        provenance.update(commit=other["commit"],tree=other["tree"])
                        reason = stage+" binary provenance commit "+binary
                    elif fault=="missing-commit":
                        del provenance["commit"]
                        reason = stage+" binary provenance commit "+binary
                    elif fault in ("missing-record","non-object-record"):
                        if fault=="missing-record":
                            del provenance["build_record"]
                        else:
                            provenance["build_record"] = []
                        reason = stage+" build record "+binary
                    elif fault=="binary-not-hex":
                        params["binaries"][binary]["sha256"] = "g"*64
                        reason = None
                    else:
                        key,value = record_faults[fault]
                        provenance["build_record"][key] = value
                        if fault=="record-not-hex":
                            reason = stage+" build record sha256 "+binary
                        elif fault=="record-empty-url":
                            reason = stage+" build record url "+binary
                        elif key=="generation":
                            reason = stage+" build record generation "+binary
                        else:
                            reason = "after build_record "+binary+"."+key+" binding"
                    files[member] = json.dumps(params).encode()
                    with self.subTest(stage=stage,binary=binary,fault=fault):
                        report = run_packet(files)
                        if stage=="before" and fault in ("record-sha256","record-url"):
                            self.assertEqual(report["exit_code"],0)  # BEFORE records are format-checked, not AFTER-pinned.
                        elif reason is None:
                            self.assertEqual(report["findings"],["READ ERROR consumer "+stage+" binary sha256 "+binary])
                        else:
                            self.assertEqual((report["exit_code"],report["findings"]),
                                             (2,["READ ERROR consumer seal10 "+reason]))
        for fault in ("seal-record","seal-commit","matching-wrong-records"):
            files = dict(original)
            params,seal = (json.loads(files[n]) for n in ("after-params.json","seal.json"))
            if fault=="seal-record":
                seal["binary_provenance"]["bet_grade"]["build_record"]["sha256"] = "0"*64
                reason = "seal.binary_provenance.bet_grade.build_record.sha256 binding"
            elif fault=="seal-commit":
                seal["binary_provenance"]["bet_grade"]["commit"] = seal["before_base"]
                reason = "seal.binary_provenance.bet_grade.commit binding"
            else:
                for descriptor in (params,seal):
                    descriptor["binary_provenance"]["bet_grade"]["build_record"]["sha256"] = "0"*64
                reason = "after build_record bet_grade.sha256 binding"
            files.update({"after-params.json":json.dumps(params).encode(),"seal.json":json.dumps(seal).encode()})
            with self.subTest(provenance=fault):
                report = run_packet(files)
                self.assertEqual((report["exit_code"],report["findings"]),
                                 (2,["READ ERROR consumer seal10 "+reason]))

    def test_consumer_seal10_source_binding_controls(self):
        check,original,run_packet = self.consumer_seal10_packet()
        for fault in ("build-commit","build-tree","execution-commit","execution-tree","basis","missing-basis",
                      "delta","approval","tracked_worktree_clean","source_root","extra-binding-key"):
            files = dict(original)
            seal = json.loads(files["seal.json"])
            binding = seal["binary_source_binding"]
            reason = "keys"
            if fault in ("build-commit","build-tree","execution-commit","execution-tree"):
                source,key = fault.split("-")
                binding[source+"_source"][key] = "0"*40
                reason = source+"_source."+key+" binding"
            elif fault=="basis":
                binding["equivalence_basis"] = "changed"
                reason = "equivalence_basis binding"
            elif fault=="missing-basis":
                del binding["equivalence_basis"]
            elif fault=="extra-binding-key":
                binding["extra"] = True
            else:
                # seal9's reviewed delta/approval/source-worktree authority cannot authorize this profile.
                binding[fault] = {} if fault=="delta" else True if fault=="tracked_worktree_clean" else "changed"
            files["seal.json"] = json.dumps(seal).encode()
            with self.subTest(source_binding=fault):
                report = run_packet(files)
                self.assertEqual((report["exit_code"],report["findings"]),
                                 (2,["READ ERROR consumer seal10 seal.binary_source_binding"+
                                     (" " if reason=="keys" else ".")+reason]))

    def test_consumer_seal10_descriptor_controls(self):
        check,original,run_packet = self.consumer_seal10_packet()
        seal_fields = {
            "consumer_head":"0"*40,"consumer_tree":"0"*40,"before_base":"0"*40,"before_tree":"0"*40,
            "plan_version":23.0,"plan_sha256":"0"*64,"harness_sha256":"0"*64,"harness_file_map_sha256":"0"*64,
            "harness_file_count":87,"changed_harness_files_from_seal9":[],
            "correction_authority":"changed","rendered_jobs":True,"runtime_evidence_claimed":0,
            "fresh_kind_B_recording_required":1,"earlier_receipts":"changed"}
        for field,value in seal_fields.items():
            files = dict(original)
            seal = json.loads(files["seal.json"])
            seal[field] = value
            files["seal.json"] = json.dumps(seal).encode()
            with self.subTest(seal_field=field):
                suffix = " list" if field=="changed_harness_files_from_seal9" else " binding"
                report = run_packet(files)
                self.assertEqual((report["exit_code"],report["findings"]),
                                 (2,["READ ERROR consumer seal10 seal."+field+suffix]))
        self.assert_consumer_population_bindings(original,run_packet,"seal10",(
            ("frozen",0,"seal.source_population.frozen"),
            ("supplement",0,"seal.source_population.supplement"),
            ("existing_controls",0,"seal.source_population.existing_controls"),
            ("separate_policy_selections",[8,8],"seal.source_population.separate_policy_selections[1]")))
        for fault in ("missing-key","extra-key","assertion_fix_authority","drift_authority",
                      "binary_reuse_authority","corrected_reuse_authority"):
            files = dict(original)
            seal = json.loads(files["seal.json"])
            if fault=="missing-key":
                del seal["fresh_kind_B_recording_required"]
            else:
                seal["extra" if fault=="extra-key" else fault] = "changed"
            files["seal.json"] = json.dumps(seal).encode()
            with self.subTest(seal_keys=fault):
                self.assertEqual(run_packet(files)["findings"],["READ ERROR consumer seal10 seal keys"])
        self.assert_consumer_overlay_bindings(original,run_packet,"seal10",{
            "seal.json":"seal.overlay.{kind}.{field}",
            "before-params.json":"before overlay","after-params.json":"after overlay"})
        for stage,field,seal_field in (("before","commit","before_base"),("before","tree","before_tree"),
                                      ("after","commit","consumer_head"),("after","tree","consumer_tree")):
            files = dict(original)
            member = stage+"-params.json"
            params = json.loads(files[member])
            params[field] = "0"*40
            for provenance in params["binary_provenance"].values():
                provenance[field] = params[field]
            files[member] = json.dumps(params).encode()
            kwargs = {("before_base" if stage=="before" else "after_head"):"0"*40} if field=="commit" else {}
            with self.subTest(params_stage=stage,field=field):
                self.assertEqual(run_packet(files,**kwargs)["findings"],
                                 ["READ ERROR consumer seal10 "+seal_field+" params binding"])

    def test_consumer_seal10_corpus_binary_controls(self):
        check,original,run_packet = self.consumer_seal10_packet()
        for binary in ("bet-grade","forbidden-stream","rocq-check"):
            for fault in ("sha256","size","size-type","missing-name","missing-size","extra-field"):
                files = dict(original)
                seal = json.loads(files["seal.json"])
                corpus = seal["corpus_binaries"]
                if fault=="missing-name":
                    del corpus[binary]
                    reason = " keys"
                elif fault=="missing-size":
                    del corpus[binary]["size"]
                    reason = "."+binary+" keys"
                elif fault=="extra-field":
                    corpus[binary]["extra"] = False
                    reason = "."+binary+" keys"
                else:
                    key = "size" if fault=="size-type" else fault
                    corpus[binary][key] = "0"*64 if key=="sha256" else "123" if fault=="size-type" else 0
                    reason = "."+binary+"."+key+" binding"
                files["seal.json"] = json.dumps(seal).encode()
                with self.subTest(corpus_binary=binary,fault=fault):
                    report = run_packet(files)
                    self.assertEqual((report["exit_code"],report["findings"]),
                                     (2,["READ ERROR consumer seal10 seal.corpus_binaries"+reason]))
        seal = json.loads(original["seal.json"])
        seal["corpus_binaries"]["inert"] = dict(seal["corpus_binaries"]["bet-grade"])
        self.assertEqual(run_packet(dict(original,**{"seal.json":json.dumps(seal).encode()}))["findings"],
                         ["READ ERROR consumer seal10 seal.corpus_binaries keys"])

    def test_consumer_seal10_stage_prefixes(self):
        check,original,run_packet = self.consumer_seal10_packet()
        for foreign in ("seal8","seal9"):
            for stage,label in (("before","baseline"),("after","repair")):
                files = {name.replace("final-"+stage+"-seal10/","final-"+stage+"-"+foreign+"/"):raw
                         for name,raw in original.items()}
                with self.subTest(foreign=foreign,stage=stage):
                    report = run_packet(files)
                    self.assertEqual((report["exit_code"],report["findings"]),
                                     (2,["READ ERROR consumer "+label+" requires exactly one C.xml"]))
        for stage,label in (("before","baseline"),("after","repair")):
            name = "final-"+stage+"-seal10/collected/inert/C.xml"
            for fault in ("missing","duplicate"):
                files = dict(original)
                if fault=="missing":
                    del files[name]
                else:
                    files[name.replace("/inert/","/other/")] = files[name]
                with self.subTest(stage=stage,group_xml=fault):
                    self.assertEqual(run_packet(files)["findings"],
                                     ["READ ERROR consumer "+label+" requires exactly one C.xml"])

    def test_consumer_seal10_profile_selection(self):
        check,files,run_packet = self.consumer_seal10_packet()
        report = run_packet(profile=None)
        self.assertEqual((report["profile"],report["exit_code"],report["findings"]),
                         ("seal8",2,["READ ERROR consumer before commit/stage binding"]))
        pins = check.CONSUMER_PROFILES["seal10"]
        report = run_packet(profile=None,before_base=pins["before_base"],after_head=pins["after_head"])
        self.assertEqual((report["profile"],report["exit_code"],report["findings"]),
                         ("seal8",2,["READ ERROR consumer assertion-source overlay binding"]))
        self.assertEqual(run_packet(profile="seal9")["findings"],["READ ERROR consumer after commit/stage binding"])
        self.assertEqual(run_packet(profile="seal9",after_head=pins["after_head"])["findings"],
                         ["READ ERROR consumer seal9 after binary provenance commit oracle_main"])
        for profile in ("unknown","seal10 ",""):
            with self.subTest(profile=profile):
                report = run_packet(profile=profile)
                self.assertEqual((report["exit_code"],report["findings"]),
                                 (2,["READ ERROR unknown consumer profile "+profile]))
        previous,_,run_previous = self.consumer_seal9_packet()
        self.assertEqual(run_previous(profile="seal10")["findings"],["READ ERROR consumer after commit/stage binding"])
        self.assertEqual(run_previous(profile="seal10",after_head=previous.CONSUMER_PROFILES["seal9"]["after_head"])["findings"],
                         ["READ ERROR consumer seal10 after binary provenance commit oracle_main"])

    def test_consumer_seal10_assertion_sites(self):
        check = self.check()
        readers = "formal/tests/test_scanner_refusal_readers.py"
        reuse = "bet-grader/tests/test_lean_vendor_carried_reuse.py"
        moved = {
            reuse:{"test_bet2522_scanner_refusal_is_not_a_stale_object_recovery":
                   (2576,2584,2585,2586,2587,2588,2589,2590,2593,2594)},
            readers:{"test_scanner_table_rejects_what_it_cannot_prove":(762,763),
                     "test_scanner_table_uses_all_three_readers":(493,512)}}
        pins = check.CONSUMER_PROFILES["seal10"]
        self.assertEqual({path:dict(functions) for path,functions in pins["assertion_sites"].items()},moved)
        message = "test_scanner_refusal_readers.EvidenceError: the Lean parse_coqchk answer has no fatal_library or fatal_constant: []"
        row = {"node":readers+"::test_scanner_table_uses_all_three_readers"}
        for name,profile in check.CONSUMER_PROFILES.items():
            current = name=="seal10"
            self.assertEqual(profile["aggregation_site"],512 if current else 514)
            if not current:
                self.assertEqual(dict(profile["assertion_sites"]),{})
            for path,functions in moved.items():
                for function,new_sites in functions.items():
                    old_sites = check.CONSUMER_AFTER_ASSERTIONS[path][function]
                    intended = new_sites if current else old_sites
                    for line in set(old_sites)|set(new_sites):
                        native = {"failure_traceback":path+":"+str(line)+": AssertionError","failure_type":"AssertionError"}
                        with self.subTest(profile=name,node=function,line=line):
                            self.assertEqual(check._consumer_intended_failure({"node":path+"::"+function},native,profile),
                                             line in intended)
            for line in (493,495,511,512,513,514,515):
                native = {"failure_traceback":readers+":"+str(line)+": EvidenceError","failure_type":"EvidenceError",
                          "failure_message":message}
                with self.subTest(profile=name,aggregation_line=line):
                    self.assertEqual(check._consumer_intended_failure(row,native,profile),
                                     line==(512 if current else 514))
                    self.assertFalse(check._consumer_intended_failure(row,dict(native,failure_type="KeyError"),profile))
                    self.assertFalse(check._consumer_intended_failure(row,dict(native,failure_message="inert setup failure"),profile))
            unchanged = {"node":"bet-grader/tests/test_be_comparator_challenge.py::test_scanner_challenge_refusal_obeys_selected_caller_policy"}
            self.assertTrue(check._consumer_intended_failure(unchanged,
                            {"failure_traceback":"bet-grader/tests/test_be_comparator_challenge.py:728: AssertionError"},profile))
            helper = {"node":reuse+"::test_bet2522_scanner_refusal_is_not_a_stale_object_recovery",
                      "record_change":[{"path":"observations.inert","before":None,"after":"inert"}]}
            for line in (305,306,307,308,309):
                native = {"failure_traceback":"grading-tools/tests/scanner_refusal_cases.py:"+str(line)+": AssertionError"}
                with self.subTest(profile=name,helper_line=line):
                    self.assertEqual(check._consumer_intended_failure(helper,native,profile),line in (306,308))
                    self.assertFalse(check._consumer_intended_failure(dict(helper,record_change=[]),native,profile))
        for line in (512,514):
            native = {"failure_traceback":readers+":"+str(line)+": EvidenceError","failure_message":message}
            self.assertEqual(check._consumer_intended_failure(row,native),line==514)  # No profile inference.

    def test_consumer_seal10_packet_assertion_sites(self):
        check,original,run_packet = self.consumer_seal10_packet()
        population = check._consumer_population.return_value
        resolution,changes = check._consumer_resolve.return_value
        changes = dict(changes)
        nodes = {
            "C":"formal/tests/test_scanner_refusal_readers.py::test_scanner_table_uses_all_three_readers",
            "isolated":"bet-grader/tests/test_lean_vendor_carried_reuse.py::test_bet2522_scanner_refusal_is_not_a_stale_object_recovery"}
        files = dict(original)
        for group,node in nodes.items():
            old = next(cid for cid,row in population["rows"].items() if population["node_groups"][row["node"]]==group)
            row = population["rows"].pop(old)
            del population["node_groups"][row["node"]]
            row["node"] = node
            cid = node+"[inert]"
            population["rows"][cid] = row
            population["node_groups"][node] = group
            population["cohorts"][cid] = population["cohorts"].pop(old)
            del changes[old]
            changes[cid] = True
            filename,function = node.split("::")
            for stage in ("before","after"):
                member = "final-"+stage+"-seal10/collected/inert/"+group+".xml"
                tree = ET.fromstring(files[member])
                tc = tree.find("testcase")
                tc.set("classname",filename[:-3].replace("/","."))
                tc.set("name",function+"[inert]")
                prop = tc.find("./properties/property")
                payload = json.loads(prop.get("value"))
                payload["case_id"] = cid
                prop.set("value",json.dumps(payload))
                files[member] = ET.tostring(tree)
        check._consumer_resolve.return_value = resolution,changes
        for c_line,reuse_line,bad_group in ((512,2587,None),(514,2587,"C"),(512,2598,"isolated")):
            changed = dict(files)
            for group,line,kind in (("C",c_line,"EvidenceError"),("isolated",reuse_line,"AssertionError")):
                member = "final-before-seal10/collected/inert/"+group+".xml"
                tree = ET.fromstring(changed[member])
                failure = ET.SubElement(tree.find("testcase"),"failure",type=kind)
                if group=="C":
                    failure.set("message","the Lean parse_coqchk answer has no fatal_library or fatal_constant: []")
                failure.text = nodes[group].split("::")[0]+":"+str(line)+": "+kind
                changed[member] = ET.tostring(tree)
            with self.subTest(aggregation_line=c_line,reuse_line=reuse_line):
                report = run_packet(changed)
                self.assertEqual((report["exit_code"],report["baseline"]["verdict"],report["repair"]["verdict"]),
                                 (0,"PASS","PASS") if bad_group is None else (1,"FAIL","PASS"))
                self.assertEqual(report["baseline"]["findings"],[] if bad_group is None else
                                 ["consumer baseline unintended failure "+nodes[bad_group]+"[inert]"])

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
        self.core_rule("k3", "validate_published_identity",
                       ("commit-unverified", "tag-wrong-target", "published-tree-not-accepted-c",
                        "published-parents-not-accepted-c"))
        # Published A is compared with the ACCEPTED C that the selected S_acc receipt binds, never a caller's C.
        check, facts, expected = self.check(), self.inert_facts("k3"), self.expected_bindings()
        parents = expected["C_parents"]
        implementer = {"ref": "dispatch://BET-2522/artifact/inert-implementer-suite@v1", "sha256": "0" * 64}
        for row, edit, needle in (
                ("accepted-evidence-missing", lambda f: f.pop("accepted_c"), "published-accepted-c-evidence"),
                ("accepted-evidence-unknown-field", lambda f: f["accepted_c"].update(after_image=True),
                 "published-accepted-c-evidence"),
                ("accepted-implementer-receipt", lambda f: f["accepted_c"].update(whole_suite_receipt=implementer),
                 "published-accepted-c-evidence"),
                ("accepted-receipt-missing", lambda f: f["accepted_c"].pop("whole_suite_receipt"),
                 "published-accepted-c-evidence"),
                ("accepted-other-c", lambda f: f["accepted_c"].update(C=F), "published-accepted-c-evidence"),
                ("accepted-c-relabelled-h", lambda f: f["accepted_c"].update(C=expected["H"]),
                 "published-accepted-c-evidence"),
                ("accepted-other-tree", lambda f: f["accepted_c"].update(C_tree=BT), "published-tree-not-accepted-c"),
                ("accepted-reordered-parents", lambda f: f["accepted_c"].update(C_parents=parents[::-1]),
                 "published-parents-not-accepted-c"),
                ("published-other-tree", lambda f: f["published_identity"].update(tree=BT),
                 "published-tree-not-accepted-c"),
                ("published-one-parent", lambda f: f["published_identity"].update(parents=parents[-1:]),
                 "published-parents-not-accepted-c"),
                ("published-extra-parent", lambda f: f["published_identity"].update(parents=parents + [F]),
                 "published-parents-not-accepted-c")):
            with self.subTest(row=row):
                altered = copy.deepcopy(facts)
                edit(altered)
                self.named_findings(check.validate_published_identity(altered, expected), needle)

    def test_adopter_pointer_boundary(self):
        self.core_rule("k3", "validate_pointer_boundary", ("pointer-written-by-child", "pointer-writer-missing"))

    def test_adoption_handoff(self):
        comment = self.fixture_json("representative/D/D2-release-handoff.json")["comment"]
        self.assertEqual(comment["issue_key"], "BET-2240")
        self.assertIn(B, comment["body"])
        self.assertEqual(len(comment["mentions"]), 2)
        self.core_rule("k3", "validate_adoption_handoff",
                         ("handoff-missing", "handoff-mention-missing", "handoff-release-misbound"))

    def reconciliation_notices(self):
        """INERT completed four-link notice receipts keyed by original child, in the native shapes k3 reads.

        Each receipt holds the current Dispatch comment response (author, mentions, edit/deletion metadata),
        its transport digests, the original and port GitHub PR records, the completion command's record.py
        argv/exit/pre-command inputs, the observation that command consumed and the independent k3 tester
        judgment. None of it is a published notice, observation or judgment. G4-pr27.json predates PR27's
        merge, so the merged sjawhar/rocq#27 record at G is strict synthetic; 999 is an inert port PR number.
        """
        h, a, image = "1" * 40, "4" * 40, "sha256:" + "6" * 64
        observation = {"sha256": sha256(b"INERT positive current-image observation"), "status": "current",
                       "digest": image, "built_from": {"rocq": a}, "authoritative_branch": "main"}
        merged27 = {"baseRefName": "bet-2483/base", "headRefOid": G, "mergeCommit": {"oid": "7" * 40},
                    "mergedAt": "2099-01-01T00:00:00Z", "number": 27, "state": "MERGED",
                    "url": "https://github.com/sjawhar/rocq/pull/27"}
        originals = (("BET-2469", "F", F, 26, self.fixture_json("representative/G/G4-pr26.json")),
                     ("BET-2483", "G", G, 27, merged27))
        notices = {}
        for index, (child, letter, member, number, original) in enumerate(originals, 1):
            claims = [{"subject": member, "relation": "is_commit_of", "object": "sjawhar/rocq#%d" % number},
                      {"subject": h, "relation": "is_commit_of", "object": "sjawhar/rocq#999"},
                      {"subject": h, "relation": "ports", "object": member}]
            block = {"schema_version": 1, letter: member, "H": h, "A": a, "I": image, "claims": claims,
                     "links": [[member, h], [h, a], [a, image]], "separate_original_acceptance_required": True}
            body = ("INERT notice parser input, not a published notice. %s is PR%d's tip; H ports %s.\n"
                    "This notice is evidence, not a pass; %s closes only after its own Verification update "
                    "and BET-790's approval.\n```rocq-release-provenance\n%s\n```\n"
                    % (letter, number, letter, child, json.dumps(block, sort_keys=True)))
            identifier = "00000000-0000-4000-8000-00000000010%d" % index
            writer = {"kind": "session", "id": "inert-merger"}
            comment = {"comment": {"id": identifier, "issue_key": child, "author": dict(writer), "body": body,
                                   "created_at": "2099-01-01T00:00:0%dZ" % index, "edited_at": None,
                                   "deleted_at": None, "deleted_by": None,
                                   "mentions": [{"target": "role:legion-bet-%s-architect" % child.lower(),
                                                 "delivery": "steer", "session_id": "inert-child-architect"},
                                                {"target": "role:legion-bet-bet-790-architect",
                                                 "delivery": "steer", "session_id": "inert-root-architect"}]}}
            digest = sha256(body.encode())
            notices[child] = {
                "comment": comment, "body_sha256": digest,
                "comment_sha256": sha256(json.dumps(comment, sort_keys=True).encode()),
                "original_pr": original,
                "port_pr": {"number": 999, "headRefOid": h, "headRefName": "legion/BET-2522",
                            "url": "https://github.com/sjawhar/rocq/pull/999"},
                "publication": {"argv": ["dispatch", "edit-comment", "--comment",
                                        "dispatch://%s/comment/%s" % (child, identifier),
                                        "--body-file", "/w/in/notice-%s.md" % child],
                                "cwd": "/w", "exit": 0,
                                "stdout": "Edited comment %s on %s.\n" % (identifier, child),
                                "inputs": {"/w/in/notice-%s.md" % child: digest,
                                           "/w/in/current-image.json": observation["sha256"]}},
                "image_observation": copy.deepcopy(observation),
                "semantic_check": {"issue": child, "member_tip": member, "comment_id": identifier,
                                   "body_sha256": digest, "writer": dict(writer),
                                   "image_observation_sha256": observation["sha256"], "H": h, "A": a,
                                   "I": image, "session": "inert-k3-tester",
                                   "author": {"kind": "session", "id": "inert-k3-tester"}, "verdict": "pass"}}
        return notices

    def native_notice_bundle(self, check):
        """Synthetic complete k3 collection for notice authentication/mutation, not a captured publication.

        The context block supplies the unrelated typed item fixtures. Judgments, current notices,
        publication commands and all raw publication/preflight roots have separate native captures.
        """
        root, header = self.native_slice_header(check, "k3")
        facts = self.inert_facts("k3")
        reader = b"INERT k11 reader source\n"
        header["expected"]["reader_sha256"] = sha256(reader)
        facts["proposed_k11"]["reader_sha256"] = sha256(reader)
        for side in ("before", "after"):
            facts["publication"][side]["preflight"]["reader_sha256"] = sha256(reader)
        context = {"comment": {"issue_key": "BET-2522", "body":
            "```rocq-release-slice-context\n" + json.dumps(facts, sort_keys=True) + "\n```"}}
        self.native_slice_capture(check, root, header, "context", json.dumps(context).encode(),
                                  ["dispatch", "api", "--path", "/inert/context"])
        header["evidence"] = {key: dict(capture="context", parser="dispatch-block:rocq-release-slice-context",
                                       pointer="/" + key) for key in facts if key != "reconciliation"}
        notices = {}
        for child, notice in facts["reconciliation"].items():
            identifier = notice["comment"]["comment"]["id"]
            comment = self.native_slice_capture(check, root, header, "comment-" + child,
                json.dumps(notice["comment"]).encode(), ["dispatch", "api", "--path", "/api/v1/comments/" + identifier])
            judgment = copy.deepcopy(notice["semantic_check"])
            author = judgment.pop("author")  # This field belongs to native /comment/author, never the body block.
            native = {"comment": {"id": identifier + "-judgment", "issue_key": "BET-2522", "author": author,
                "deleted_at": None, "body": "```rocq-release-notice-judgment\n" + json.dumps(judgment) + "\n```"}}
            semantic = self.native_slice_capture(check, root, header, "judgment-" + child, json.dumps(native).encode(),
                ["dispatch", "api", "--path", "/api/v1/comments/" + identifier + "-judgment"])
            semantic["parser"] = "notice-judgment"
            inputs = {"/w/in/notice-%s.md" % child: notice["comment"]["comment"]["body"].encode(),
                      "/w/in/current-image.json": b"INERT positive current-image observation"}
            pub = self.native_slice_capture(check, root, header, "publication-" + child,
                notice["publication"]["stdout"].encode(), notice["publication"]["argv"], inputs=inputs)
            pub["parser"] = "notice-publication"
            row = {key: dict(capture="context", parser="dispatch-block:rocq-release-slice-context",
                              pointer="/reconciliation/" + child + "/" + key) for key in notice
                   if key not in ("comment", "semantic_check", "publication", "original_pr", "port_pr")}
            for field in ("original_pr", "port_pr"):
                row[field] = self.native_slice_capture(check, root, header, field + "-" + child,
                    json.dumps(notice[field]).encode(), ["gh", "pr", "view", str(notice[field]["number"]),
                                                         "--repo", "sjawhar/rocq", "--json", "number,headRefOid,headRefName,state"])
            row.update(comment=comment, semantic_check=semantic, publication=pub)
            notices[child] = row
        header["evidence"]["reconciliation"] = notices
        expected = header["expected"]
        parents = expected["C_parents"]
        values = {
            "commit": dict(sha=expected["A"], tree={"sha": expected["C_tree"]},
                           parents=[{"sha": parent} for parent in parents], verification={"verified": True}),
            "tag": dict(sha="f" * 40, object={"type": "commit", "sha": expected["A"]},
                        verification={"verified": False, "reason": "unsigned"}),
            "tag_refs": [{"ref": "refs/tags/" + expected["release_tag"], "object": {"type": "tag", "sha": "f" * 40}}],
            "branch": {"ref": "refs/heads/" + expected["release_branch"], "object": {"sha": expected["A"]}}}
        for name, value in values.items():
            self.native_slice_capture(check, root, header, name, json.dumps(value).encode(),
                                      ["gh", "api", "repos/sjawhar/rocq/git/" + name])
            header["raw"][name] = name
        request = facts["publication"]["after"]["api"]["request"]
        self.native_slice_capture(check, root, header, "api-create", json.dumps(values["commit"]).encode(),
            ["gh", "api", "repos/sjawhar/rocq/git/commits", "--method", "POST", "--input", "/w/api-request.json"],
            inputs={"/w/api-request.json": json.dumps(request).encode()}, create=True)
        header["raw"]["api_create"] = "api-create"
        self.native_slice_capture(check, root, header, "proposed", b"PASS\n",
            ["python3", "/kit/bet790_reads.py", "k11", "--children", "children.txt", "--closed", "BET-2522",
             "--results-file", "BET-2522=proposed.json"], inputs={"/kit/bet790_reads.py": reader})
        header["raw"]["proposed_k11"] = "proposed"
        return self.finish_native_slice(check, root, header), header, sha256(reader)

    def test_notice_native_authority(self):
        check = self.check()
        path, header, pin = self.native_notice_bundle(check)
        with mock.patch.object(check, "V60_SHA256", pin):
            self.assertEqual(check.validate_bundle(path, "k3"), [])
            child = "BET-2483"
            selector = header["evidence"]["reconciliation"][child]["semantic_check"]["capture"]
            native = check._mutable_capture(path.parent, header, selector)
            claimed = check.capture_leaf(native, "dispatch-block:rocq-release-notice-judgment")
            for author in ({"kind": "session", "id": "inert-merger"},
                           {"kind": "session", "id": "inert-other-tester"}, {"kind": "user", "id": "inert-k3-tester"}, None):
                with self.subTest(native_author=author):
                    # Change ONLY native author metadata; the body still claims the expected tester session.
                    check.plant_capture_leaf(native, "json", "/comment/author", author)
                    check._refresh_copy(path.parent, header, path)
                    self.assertEqual(check.capture_leaf(check._mutable_capture(path.parent, header, selector),
                                                       "dispatch-block:rocq-release-notice-judgment"), claimed)
                    self.named_findings(check.validate_bundle(path, "k3"), "reconciliation-tester " + child)
                    native = check._mutable_capture(path.parent, header, selector)
            check.plant_capture_leaf(native, "json", "/comment/author", {"kind": "session", "id": "inert-k3-tester"})
            check._refresh_copy(path.parent, header, path)
            self.assertEqual(check.validate_bundle(path, "k3"), [])
            with self.subTest(control="claimed-author-in-judgment-body"):
                forged = dict(claimed, author={"kind": "session", "id": "inert-k3-tester"})
                native = check._mutable_capture(path.parent, header, selector)
                check.plant_capture_leaf(native, "dispatch-block:rocq-release-notice-judgment", "", forged)
                check._refresh_copy(path.parent, header, path)
                with self.assertRaisesRegex(check.RecordError, "author is native metadata"):
                    check.validate_bundle(path, "k3")
                check.plant_capture_leaf(native, "dispatch-block:rocq-release-notice-judgment", "", claimed)
                check._refresh_copy(path.parent, header, path)
            with self.subTest(control="unrelated-dispatch-read-native-publication"):
                selected = header["evidence"]["reconciliation"][child]["publication"]["capture"]
                publication = check._mutable_capture(path.parent, header, selected)
                check.plant_capture_leaf(publication, "notice-publication", "/argv",
                                         ["dispatch", "read", "--issue", child])
                check._refresh_copy(path.parent, header, path)
                self.named_findings(check.validate_bundle(path, "k3"), "reconciliation-publication " + child)

    def test_notice_publication_binding(self):
        check = self.check()
        facts, expected = self.inert_facts("k3"), self.expected_bindings()
        child = "BET-2469"
        notice = facts["reconciliation"][child]
        comment = notice["comment"]["comment"]
        for name, edit, needle in (
                ("unrelated-dispatch-read", lambda p: p.update(argv=["dispatch", "read", "--issue", child]),
                 "reconciliation-publication"),
                ("wrong-comment", lambda p: p["argv"].__setitem__(3, "dispatch://BET-2469/comment/inert-other"),
                 "reconciliation-publication"),
                ("wrong-child", lambda p: p["argv"].__setitem__(3, "dispatch://BET-2483/comment/" + comment["id"]),
                 "reconciliation-publication"),
                ("unselected-body-with-same-inputs", lambda p: p["argv"].__setitem__(-1, "/w/in/other-body.md"),
                 "reconciliation-notice-changed"),
                ("stdin-with-no-retained-body", lambda p: p["argv"].__setitem__(-1, "-"),
                 "reconciliation-publication"),
                ("two-body-flags", lambda p: p["argv"].extend(["--body-file", "/w/in/notice-BET-2469.md"]),
                 "reconciliation-publication"),
                ("returned-other-comment", lambda p: p.update(stdout="Edited comment inert-other on BET-2469.\n"),
                 "reconciliation-publication"),
                ("returned-other-issue", lambda p: p.update(stdout="Edited comment %s on BET-2483.\n" % comment["id"]),
                 "reconciliation-publication"),
                ("no-returned-identity", lambda p: p.update(stdout="ok\n"), "reconciliation-publication")):
            with self.subTest(publication=name):
                altered = copy.deepcopy(facts)
                edit(altered["reconciliation"][child]["publication"])
                self.named_findings(check.validate_original_issue_reconciliation(altered, expected), needle + " " + child)
        posted = copy.deepcopy(facts)
        publication = posted["reconciliation"][child]["publication"]
        publication.update(argv=["dispatch", "comment", "--issue", child, "--body-file", "/w/in/notice-BET-2469.md"],
                           stdout="Posted comment %s\n" % comment["id"])
        self.assertEqual(check.validate_original_issue_reconciliation(posted, expected), [])

    def test_notice_missing_semantic_native_control(self):
        check = self.check()
        source, header, pin = self.native_notice_bundle(check)
        original = source.read_bytes()
        out = self.tmpdir() / "missing-semantic"
        invocations = []
        def in_process_validator(argv, destination, inputs=()):
            # Run the real CLI and full native collector in this process, so the test-only reader pin is local.
            # The retained envelope is a synthetic unit-test transport, not a claim of a production subprocess.
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = check.main(argv[2:])
            self.transport(destination, output.getvalue().encode(), exit_code=code, argv=argv)
            invocations.append((argv, code, output.getvalue()))
            return code
        with mock.patch.object(check, "V60_SHA256", pin), \
                mock.patch.object(check, "run_validator", side_effect=in_process_validator):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                status = check.main(["mutate", "--check", "k3", "--case", "reconciliation-second-semantic-missing",
                                     "--bundle", str(source), "--out", str(out)])
        self.assertEqual([code for _, code, _ in invocations], [0, 1], output.getvalue())
        self.assertEqual(status, 1, output.getvalue())
        self.assertIn("reconciliation-semantic-missing BET-2483", (out / "stdout.txt").read_text())
        self.assertNotIn("unexpected/unconsumed capture", output.getvalue())
        self.assertFalse((out / "preparation.json").exists(), output.getvalue())
        planted = json.loads((out / "bundle" / source.name).read_text())
        self.assertNotIn("semantic_check", planted["evidence"]["reconciliation"]["BET-2483"])
        self.assertNotIn("judgment-BET-2483", planted["records"])
        self.assertNotIn("judgment-BET-2483", planted["input_paths"])
        self.assertEqual(source.read_bytes(), original)

    def test_original_issue_reconciliation(self):
        check = self.check()
        facts, expected = self.inert_facts("k3"), self.expected_bindings()
        original = copy.deepcopy(facts)
        validate = check.validate_original_issue_reconciliation
        pattern = r"```rocq-release-provenance\n(.*?)\n```"

        def block_of(notice):
            return json.loads(re.search(pattern, notice["comment"]["comment"]["body"], re.S).group(1))

        def own(findings, child):
            """Findings that invalidate this child's own receipt ('<code> <child>: <detail>')."""
            return [f for f in findings if re.match(r"\S+ %s:" % child, f)]

        with self.subTest(row="original-F-pr26-and-G-pr27-with-port-H-own-pr"):
            self.assertEqual(set(facts["reconciliation"]), {"BET-2469", "BET-2483"})
            for child, member, number in (("BET-2469", F, 26), ("BET-2483", G, 27)):
                notice = facts["reconciliation"][child]
                # Proper original-PR mentions stay legal; H ports the original and is a commit of its own PR.
                self.assertIn({"subject": member, "relation": "is_commit_of", "object": "sjawhar/rocq#%d" % number},
                              block_of(notice)["claims"])
                self.assertIn("PR%d" % number, notice["comment"]["comment"]["body"])
                self.assertNotEqual(notice["comment"]["comment"]["author"]["id"], expected["k3_tester_session"])
            self.assertNotEqual(*(facts["reconciliation"][c]["comment"]["comment"]["id"] for c in ("BET-2469", "BET-2483")))
            self.assertEqual(validate(facts, expected), [])
            self.assertEqual(check.validate_evidence_facts("k3", facts, expected), [])
        for row, child, number in (("port-H-labelled-pr26", "BET-2469", 26), ("port-H-labelled-pr27", "BET-2483", 27)):
            with self.subTest(row=row):
                altered = check.plant_fault("k3", "reconciliation-port-labelled-pr%d" % number, facts)
                self.assertEqual(facts, original)
                notice, before_notice = altered["reconciliation"][child], original["reconciliation"][child]
                before, block = block_of(before_notice), block_of(notice)
                forbidden = {"subject": expected["H"], "relation": "is_commit_of", "object": "sjawhar/rocq#%d" % number}
                self.assertNotIn(forbidden, before["claims"])
                self.assertEqual(block["claims"], before["claims"] + [forbidden])
                self.assertEqual({k: v for k, v in block.items() if k != "claims"},
                                 {k: v for k, v in before.items() if k != "claims"})
                for field in ("original_pr", "port_pr", "image_observation"):
                    self.assertEqual(notice[field], before_notice[field])
                self.assertEqual(notice["comment"]["comment"]["mentions"], before_notice["comment"]["comment"]["mentions"])
                # Rebound digests isolate the forbidden relation, rather than a stale transport/current-body receipt.
                digest = sha256(notice["comment"]["comment"]["body"].encode())
                self.assertEqual((notice["body_sha256"], notice["semantic_check"]["body_sha256"]), (digest, digest))
                self.assertIn(digest, notice["publication"]["inputs"].values())
                self.assertEqual(notice["comment_sha256"], sha256(json.dumps(notice["comment"], sort_keys=True).encode()))
                other = "BET-2483" if child == "BET-2469" else "BET-2469"
                self.assertEqual(altered["reconciliation"][other], original["reconciliation"][other])
                findings = validate(altered, expected)
                self.assertEqual([f.split(":")[0] for f in own(findings, child)], ["port-labelled-original-pr " + child])
                self.assertEqual(own(findings, other), [])
        with self.subTest(row="reconciliation-missing-bet2483"):
            altered = check.plant_fault("k3", "reconciliation-missing-bet2483", facts)
            self.assertEqual(altered["reconciliation"], {"BET-2469": original["reconciliation"]["BET-2469"]})
            self.assertEqual([f.split(":")[0] for f in validate(altered, expected)], ["reconciliation-missing BET-2483"])
        # Second-notice controls preserve BET-2469's notice: only BET-2483's receipt fails, and k3 still fails.
        for case in RECONCILIATION_CONTROLS[4:]:
            with self.subTest(row=case):
                altered = check.plant_fault("k3", case, facts)
                self.assertEqual(altered["reconciliation"]["BET-2469"], original["reconciliation"]["BET-2469"])
                findings = validate(altered, expected)
                self.named_findings(findings, CONTROL_FINDINGS[case])
                self.assertEqual(own(findings, "BET-2469"), [])
                self.named_findings(check.validate_evidence_facts("k3", altered, expected), CONTROL_FINDINGS[case])
        # The completion's own pre-command input and native authorship; the other notice stays valid.
        for case in NOTICE_INPUT_CONTROLS:
            with self.subTest(row=case):
                altered = check.plant_fault("k3", case, facts)
                self.assertEqual(altered["reconciliation"]["BET-2483"], original["reconciliation"]["BET-2483"])
                findings = validate(altered, expected)
                self.assertEqual([f.split(":")[0] for f in own(findings, "BET-2469")], [CONTROL_FINDINGS[case]])
                self.assertEqual(own(findings, "BET-2483"), [])

        def reblock(edit):
            def change(notice):
                block = block_of(notice)
                edit(block)
                body = notice["comment"]["comment"]["body"]
                match = re.search(pattern, body, re.S)
                check._rebind_notice(notice, body[:match.start(1)] + json.dumps(block, sort_keys=True) + body[match.end(1):])
            return change

        def recomment(edit):
            def change(notice):
                edit(notice["comment"]["comment"])
                check._rebind_notice(notice)
            return change

        h, a, image = expected["H"], expected["A"], expected["I"]
        historical27 = self.fixture_json("representative/G/G4-pr27.json")
        self.assertEqual((historical27["state"], historical27["headRefOid"]), ("OPEN", "5b915f43bd201e54d48afa91c59c973746bb759e"))
        # Each class of each receipt field fails exactly that child's receipt with its own code.
        rows = (
            ("receipt-none", "BET-2483", lambda n: None, "reconciliation-missing"),
            ("receipt-not-a-record", "BET-2483", lambda n: [n], "reconciliation-missing"),
            ("unknown-receipt-field-after-image", "BET-2469", lambda n: n.update(after_image=True), "reconciliation-malformed"),
            ("transport-digest-missing", "BET-2469", lambda n: n.pop("comment_sha256"), "reconciliation-malformed"),
            ("stale-body-digest", "BET-2469", lambda n: n.update(body_sha256="0" * 64), "reconciliation-body-authentication"),
            ("stale-comment-digest", "BET-2469", lambda n: n.update(comment_sha256="0" * 64), "reconciliation-body-authentication"),
            ("comment-missing", "BET-2469", lambda n: n.update(comment={}), "reconciliation-missing"),
            ("notice-on-other-issue", "BET-2469", recomment(lambda c: c.update(issue_key="BET-2522")), "reconciliation-wrong-child"),
            ("deleted-by-author", "BET-2469", recomment(lambda c: c.update(deleted_at="2099-01-02T00:00:00Z",
                                                                           deleted_by=dict(c["author"]))), "reconciliation-notice-deleted"),
            ("role-mention-missing", "BET-2469", recomment(lambda c: c["mentions"].pop(0)), "reconciliation-mentions"),
            ("role-mention-of-other-child", "BET-2469", recomment(lambda c: c["mentions"][0].update(
                target="role:legion-bet-bet-2483-architect")), "reconciliation-mentions"),
            ("role-mention-duplicated", "BET-2469", recomment(lambda c: c["mentions"].append(dict(c["mentions"][1]))),
             "reconciliation-mentions"),
            ("role-mentions-absent", "BET-2483", recomment(lambda c: c.pop("mentions")), "reconciliation-mentions"),
            ("writer-not-a-session", "BET-2469", recomment(lambda c: c["author"].update(kind="user")), "reconciliation-writer"),
            ("writer-missing", "BET-2469", recomment(lambda c: c.pop("author")), "reconciliation-writer"),
            ("second-provenance-block", "BET-2469", lambda n: check._rebind_notice(n, n["comment"]["comment"]["body"] +
                "```rocq-release-provenance\n{}\n```\n"), "reconciliation-provenance"),
            ("provenance-not-json", "BET-2469", lambda n: check._rebind_notice(n, re.sub(pattern, "```rocq-release-provenance\n{\n```",
                n["comment"]["comment"]["body"], flags=re.S)), "reconciliation-provenance"),
            ("provenance-version-bool", "BET-2469", reblock(lambda b: b.update(schema_version=True)), "reconciliation-provenance"),
            ("provenance-version-2", "BET-2469", reblock(lambda b: b.update(schema_version=2)), "reconciliation-provenance"),
            ("provenance-unknown-field", "BET-2469", reblock(lambda b: b.update(after_image=True)), "reconciliation-provenance"),
            ("provenance-member-of-other-child", "BET-2483", reblock(lambda b: b.update(G=F)), "reconciliation-wrong-child"),
            ("source-only-notice-without-I", "BET-2469", reblock(lambda b: b.update(I=None, links=b["links"][:2])),
             "reconciliation-wrong-notice"),
            ("other-I", "BET-2469", reblock(lambda b: b.update(I="sha256:" + "7" * 64)), "reconciliation-chain"),
            ("other-A", "BET-2483", reblock(lambda b: b.update(A=B)), "reconciliation-chain"),
            ("links-reordered", "BET-2469", reblock(lambda b: b["links"].reverse()), "reconciliation-chain"),
            ("links-skip-A", "BET-2483", reblock(lambda b: b.update(links=[[G, h], [h, image]])), "reconciliation-chain"),
            ("required-ports-claim-missing", "BET-2469", reblock(lambda b: b["claims"].pop()), "reconciliation-claims"),
            ("original-pr-claim-missing", "BET-2483", reblock(lambda b: b["claims"].pop(0)), "reconciliation-claims"),
            ("claim-duplicated", "BET-2469", reblock(lambda b: b["claims"].append(dict(b["claims"][0]))), "reconciliation-claims"),
            ("port-claimed-for-other-original", "BET-2469", reblock(lambda b: b["claims"][2].update(object=G)),
             "reconciliation-claims"),
            ("port-labelled-other-child-pr", "BET-2469", reblock(lambda b: b["claims"].append(
                {"subject": h, "relation": "is_commit_of", "object": "sjawhar/rocq#27"})), "port-labelled-original-pr"),
            ("closure-limit-waived", "BET-2483", reblock(lambda b: b.update(separate_original_acceptance_required=False)),
             "original-reconciliation-waived"),
            ("original-pr-not-merged", "BET-2469", lambda n: n["original_pr"].update(state="OPEN"), "reconciliation-original-pr"),
            ("historical-open-pr27", "BET-2483", lambda n: n.update(original_pr=copy.deepcopy(historical27)),
             "reconciliation-original-pr"),
            ("port-pr-is-an-original", "BET-2469", lambda n: n["port_pr"].update(number=26), "reconciliation-port-pr"),
            ("port-pr-other-head", "BET-2483", lambda n: n["port_pr"].update(headRefOid=G), "reconciliation-port-pr"),
            ("port-pr-branch-not-read", "BET-2469", lambda n: n["port_pr"].pop("headRefName"), "reconciliation-port-pr"),
            ("publication-missing", "BET-2469", lambda n: n.update(publication=None), "reconciliation-publication"),
            ("publication-not-dispatch", "BET-2469", lambda n: n["publication"].update(argv=["python3", "facts.py"]),
             "reconciliation-publication"),
            ("publication-failed", "BET-2483", lambda n: n["publication"].update(exit=1), "reconciliation-publication"),
            ("published-other-body", "BET-2469", lambda n: n["publication"]["inputs"].update(
                {"/w/in/notice-BET-2469.md": "0" * 64}), "reconciliation-notice-changed"),
            ("observation-flag-only", "BET-2469", lambda n: n.update(image_observation={"after_image": True}),
             "notice-image-input-missing"),
            ("observation-unknown-field", "BET-2469", lambda n: n["image_observation"].update(after_image=True),
             "notice-image-input-missing"),
            ("observation-other-branch", "BET-2469", lambda n: n["image_observation"].update(authoritative_branch="trial"),
             "notice-image-input-wrong"),
            ("judgment-not-a-record", "BET-2469", lambda n: n.update(semantic_check="pass"), "reconciliation-semantic-missing"),
            ("one-judgment-for-two-issues", "BET-2483", lambda n: n["semantic_check"].update(issue=["BET-2469", "BET-2483"]),
             "reconciliation-wrong-child"),
            ("judgment-other-member", "BET-2483", lambda n: n["semantic_check"].update(member_tip=F), "reconciliation-wrong-child"),
            ("judgment-unknown-field", "BET-2469", lambda n: n["semantic_check"].update(after_image=True),
             "reconciliation-semantic-malformed"),
            ("judgment-fail-verdict", "BET-2469", lambda n: n["semantic_check"].update(verdict="fail"),
             "reconciliation-semantic-verdict"),
            ("judgment-other-tester", "BET-2469", lambda n: n["semantic_check"].update(
                session="inert-other-session", author={"kind": "session", "id": "inert-other-session"}), "reconciliation-tester"),
            ("judgment-author-not-native-session", "BET-2469", lambda n: n["semantic_check"]["author"].update(kind="user"),
             "reconciliation-tester"),
            ("judgment-claims-other-writer", "BET-2469", lambda n: n["semantic_check"].update(
                writer={"kind": "session", "id": "inert-other-writer"}), "reconciliation-writer"),
            ("judgment-other-observation", "BET-2469", lambda n: n["semantic_check"].update(image_observation_sha256="0" * 64),
             "notice-image-input-wrong"),
            ("judgment-other-H", "BET-2483", lambda n: n["semantic_check"].update(H=G), "reconciliation-chain"))
        for row, child, edit, code in rows:
            with self.subTest(decision=row):
                altered = copy.deepcopy(facts)
                result = edit(altered["reconciliation"][child])
                if row in ("receipt-none", "receipt-not-a-record"):
                    altered["reconciliation"][child] = result
                findings = validate(altered, expected)
                self.named_findings(findings, code + " " + child)
                other = "BET-2483" if child == "BET-2469" else "BET-2469"
                self.assertEqual(own(findings, other), [], findings)
        for row, edit, needle in (
                ("legacy-scalar-receipt", lambda f: f.update(reconciliation=copy.deepcopy(f["reconciliation"]["BET-2469"])),
                 "reconciliation-missing BET-2483"),
                ("receipts-not-a-mapping", lambda f: f.update(reconciliation=list(f["reconciliation"].values())),
                 "reconciliation-missing BET-2469"),
                ("unexpected-third-child", lambda f: f["reconciliation"].update(
                    {"BET-2522": copy.deepcopy(f["reconciliation"]["BET-2469"])}), "reconciliation-unexpected BET-2522"),
                ("both-receipts-name-one-notice", lambda f: f["reconciliation"].update(
                    {"BET-2483": copy.deepcopy(f["reconciliation"]["BET-2469"])}), "reconciliation-wrong-notice BET-2483")):
            with self.subTest(roster=row):
                altered = copy.deepcopy(facts)
                edit(altered)
                self.named_findings(validate(altered, expected), needle)
        for row, binding, needle in (("tester-binding-absent", None, "reconciliation-tester BET-2469"),
                                     ("tester-is-the-merger", "inert-merger", "notice-self-judged BET-2469"),
                                     ("port-H-is-original-F", F, "reconciliation-chain BET-2469")):
            with self.subTest(expected=row):
                bound = copy.deepcopy(expected)
                if row == "port-H-is-original-F":
                    bound["H"] = binding
                elif binding is None:
                    del bound["k3_tester_session"]
                else:
                    bound["k3_tester_session"] = binding
                self.named_findings(validate(facts, bound), needle)
        self.core_controls("k3", RECONCILIATION_CONTROLS + NOTICE_INPUT_CONTROLS)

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
                  # Separate requirements: each original child closes only after its own acceptance.
                  "original_reconciliation_required": {"BET-2469": True, "BET-2483": True}}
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
            # Separate source/release-only notices for both original children are posted at publication.
            record["handoffs"] = {"BET-2240": "00000000-0000-4000-8000-000000000002",
                                    "BET-2469": "00000000-0000-4000-8000-000000000003",
                                    "BET-2483": "00000000-0000-4000-8000-000000000004"}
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
        check = self.check()
        request = copy.deepcopy(after["api"]["request"])
        request["message"] += '\nINERT raw text {"braces":"are not typed placeholders"}'
        root = self.tmpdir()
        body = root / "request.json"
        body.write_text(json.dumps(request))
        # INERT request-parser input with an authentic but unrelated API response.
        # The request must come from --input/argv, never from this response.
        directory = self.transport(root / "capture", self.fixture_bytes("representative/G/G1-commit.json"),
            argv=["gh", "api", "repos/theorem-labs/rocq/git/commits", "--method", "POST", "--input", str(body)],
            inputs={str(body):sha256(body.read_bytes())})
        capture = check.capture_from_record(directory, input_paths={str(body):body})
        self.assertEqual(check.publisher_request(capture), request)
        self.assertEqual(check.capture_leaf(capture, "request-json", "/tree"), request["tree"])
        original = body.read_bytes()
        copied = root / "request-copy.json"
        copied.write_bytes(original)
        capture = check.capture_from_record(directory, input_paths={str(body):copied})
        check.plant_capture_leaf(capture, "request-json", "/tree", F)
        observed = check.publisher_request(check.capture_from_record(directory, input_paths={str(body):copied}))
        self.assertEqual(observed["tree"], F)
        self.assertEqual(body.read_bytes(), original)
        self.assertEqual({k:v for k,v in observed.items() if k != "tree"},
                         {k:v for k,v in request.items() if k != "tree"})
        arguments = ["gh", "api", "repos/theorem-labs/rocq/git/commits", "-f", "tree=" + request["tree"],
                     "-f", "message=" + request["message"]]
        for parent in request["parents"]:
            arguments += ["-f", "parents[]=" + parent]
        directory = self.transport(root / "argv-request", self.fixture_bytes("representative/G/G1-commit.json"), argv=arguments)
        self.assertEqual(check.publisher_request(check.capture_from_record(directory)), request)
        with self.assertRaisesRegex(check.RecordError, "authenticated request input"):
            check.publisher_request(check.capture_from_record(root / "capture"))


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
        # Native k3 closes at M or a qualifying source descendant (explicit M ancestry and branch currency),
        # never at H or flat A. The descendant receipt is a strict synthetic record of that declared shape.
        descendant = "d" * 40
        qualifying = dict(self.closing_receipt(), commit=descendant,
                          merge_ancestry={"ancestor": "3" * 40, "descendant": descendant, "is_ancestor": True},
                          branch_currency={"branch": "bet-2522/base", "head": descendant, "current": True})
        with self.subTest(row="qualifying-descendant"):
            altered = copy.deepcopy(after)
            altered["closing_result"] = copy.deepcopy(qualifying)
            self.assert_publication(before, altered)
        for row, edit in (
                ("source-head-not-merge", lambda r: r.update(commit="1" * 40)),
                ("descendant-without-ancestry", lambda r: r.pop("merge_ancestry")),
                ("descendant-of-other-merge", lambda r: r["merge_ancestry"].update(ancestor="1" * 40)),
                ("descendant-not-an-ancestor", lambda r: r["merge_ancestry"].update(is_ancestor=False)),
                ("descendant-branch-not-current", lambda r: r["branch_currency"].update(current=False)),
                ("descendant-currency-other-head", lambda r: r["branch_currency"].update(head="3" * 40)),
                ("descendant-currency-missing", lambda r: r.pop("branch_currency")),
                ("flat-A-with-ancestry-claim", lambda r: r.update(commit="4" * 40, merge_ancestry=dict(
                    r["merge_ancestry"], descendant="4" * 40), branch_currency=dict(r["branch_currency"], head="4" * 40))),
                ("negative-verdict", lambda r: r.update(verdict="fail"))):
            with self.subTest(row=row):
                altered = copy.deepcopy(after)
                altered["closing_result"] = copy.deepcopy(qualifying)
                edit(altered["closing_result"])
                self.assert_publication(before, altered, "closing-result-commit")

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
        # Both original children keep their own separate requirement; a scalar flag records neither.
        for row, value, needle in (
                ("scalar-flag", True, "original-reconciliation-waived"),
                ("bet2483-requirement-dropped", {"BET-2469": True}, "original-reconciliation-waived BET-2483"),
                ("bet2483-requirement-waived", {"BET-2469": True, "BET-2483": False},
                 "original-reconciliation-waived BET-2483"),
                ("bet2469-requirement-not-boolean", {"BET-2469": 1, "BET-2483": True},
                 "original-reconciliation-waived BET-2469"),
                ("unexpected-child-requirement", {"BET-2469": True, "BET-2483": True, "BET-2522": True},
                 "original-reconciliation-waived BET-2522")):
            with self.subTest(requirement=row):
                altered = copy.deepcopy(after)
                altered["original_reconciliation_required"] = value
                self.assert_publication(before, altered, needle)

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
        with self.subTest(row="complete-control-set"):
            expected = set(delivery_controls())
            self.assertEqual(len(expected), 46)
            actual = list(check.delivery_control_ids())
            self.assertEqual((len(actual), len(set(actual))), (46, 46))
            self.assertEqual(set(actual), expected)
            self.assertEqual(check._known_cases("k4"), expected)
            # No optional branch and no 38-control roster remain.
            with self.assertRaises(TypeError):
                check.delivery_control_ids(False)
        rows = self.register_rows(check)
        with self.subTest(row="pinned-protected-snapshot"):
            self.assertEqual(check.REGISTER_SHA256, REGISTER_SHA256)
            self.assertEqual(check.DELIVERY_PROTECTED, {r["row_id"]: r for r in rows})
            # Plan v40 lines 1515-1517: Owner BET-790 and Fixed '\u2014' on all three rows; Kind other on both
            # BET-2469 rows and grading on the BET-2483 crafted row, unchanged from v1240 through v1268.
            for row, kind in zip(rows, ("other", "other", "grading")):
                self.assertEqual({c: row["cells"][c] for c in ("Kind", "Owner", "Fixed")},
                                 {"Kind": " %s " % kind, "Owner": " BET-790 ", "Fixed": " \u2014 "})
                self.assertIn(DELIVERY_MARKER + ".", row["cells"]["Fix"])
                self.assertIn("Legion child dispatch://" + row["primary"], row["cells"]["Fix"])
        with self.subTest(row="snapshot-provenance"):
            entry = manifest_rows()[NO_REAL_CAPTURE["register-public"][0]]
            self.assertEqual(entry["source"], "dispatch://BET-783/spec@v1268")
            self.assertIn("full private source sha256 %s (1026401 bytes" % REGISTER_SHA256, entry["provenance"])
        with self.subTest(row="historical-v1240-is-not-the-protected-source"):
            entry = manifest_rows()["register/spec-v1240-rows.md"]
            self.assertIn("full private source sha256 " + V1240_REGISTER_SHA256, entry["provenance"])
            historical = check.delivery_snapshot(self.fixture_text("register/spec-v1240-rows.md"), DELIVERY_ROWS)
            for old, new in zip(historical, rows):
                self.assertEqual({c: old["cells"][c] for c in ("Kind", "Owner", "Fixed")},
                                 {c: new["cells"][c] for c in ("Kind", "Owner", "Fixed")})
            # Its crafted Fix cell has no delivery marker, so the historical snapshot cannot pass the roster.
            self.named_findings(check.delivery_row_findings(historical), DELIVERY_ROWS[2][0] + " delivery marker")
        for removed in DELIVERY_ROWS:
            with self.subTest(row="protected-pin-population", removed=removed[0]):
                pins = {row_id: cells for row_id, cells in check.DELIVERY_PINNED_CELLS.items() if row_id != removed[0]}
                with mock.patch.object(check, "DELIVERY_PINNED_CELLS", pins):
                    with self.assertRaisesRegex(check.RecordError, "^register protected pin population$"):
                        check.delivery_protected_snapshot()
        with self.subTest(row="protected-pin-population", extra="inert-unselected-row"):
            pins = dict(check.DELIVERY_PINNED_CELLS, **{"inert-unselected-row": dict(Kind="other", Owner="BET-790",
                                                                                        Fixed="\u2014")})
            with mock.patch.object(check, "DELIVERY_PINNED_CELLS", pins):
                with self.assertRaisesRegex(check.RecordError, "^register protected pin population$"):
                    check.delivery_protected_snapshot()
        with self.subTest(row="protected-row-roster-growth"):
            grown = DELIVERY_ROWS + (("inert-fourth-row", "inert-defect-cell", "inert-fix-cell", "BET-2469"),)
            with mock.patch.object(check, "DELIVERY_ROWS", grown):
                with self.assertRaisesRegex(check.RecordError, "^register selected row population$"):
                    check.delivery_protected_snapshot()
        facts, bindings = self.inert_facts("k4"), self.expected_bindings()
        self.assertNotIn("protected_rows", facts["delivery"])
        for field in ("Kind", "Owner", "Fixed"):
            for supplied in ("omitted", "empty", "caller-altered"):
                with self.subTest(row="caller-cannot-supply-protected-cells", cell=field, protected_rows=supplied):
                    altered = copy.deepcopy(facts)
                    altered["delivery"]["rows"][0]["cells"][field] += " "
                    if supplied == "empty":
                        altered["delivery"]["protected_rows"] = []
                    elif supplied == "caller-altered":
                        altered["delivery"]["protected_rows"] = copy.deepcopy(altered["delivery"]["rows"])
                    self.named_findings(check.validate_delivery_rows(altered, bindings),
                                        "changed-%s-%s" % (field.lower(), DELIVERY_ROWS[0][0]))
        with self.subTest(row="selected-row-without-pinned-entry"):
            unknown = dict(copy.deepcopy(rows[0]), row_id="inert-unknown-row")
            self.named_findings(check.delivery_row_findings(rows + [unknown]),
                                "inert-unknown-row has no pinned protected entry")
        self.assertEqual(check.delivery_row_findings(rows), [])
        # N-1, N and N+1 of the exact three-row roster: a duplicate never stands in for a missing row.
        for row, altered, needle in (
                ("missing-cyclic", rows[1:], DELIVERY_ROWS[0][0]),
                ("missing-unsafe", [rows[0], rows[2]], DELIVERY_ROWS[1][0]),
                ("missing-crafted", rows[:2], DELIVERY_ROWS[2][0]),
                ("empty", [], DELIVERY_ROWS[0][0]),
                ("duplicate-row", rows + rows[:1], DELIVERY_ROWS[0][0]),
                ("duplicate-replaces-missing", rows[:2] + rows[:1], DELIVERY_ROWS[2][0])):
            with self.subTest(row=row):
                self.named_findings(check.delivery_row_findings(altered), needle)
        self.core_rule("k4", "validate_delivery_rows", ("duplicate-row", "unexpected-row"))
        raw_cases = set(COMMON_FAILURE_ROWS) - {"short-count"}
        self.core_controls("k4", [c for c in delivery_controls() if c not in raw_cases])

    def test_delivery_preserved_fields(self):
        check = self.check()
        rows = self.register_rows(check)
        for i, row in enumerate(rows):
            self.assertEqual(row["cells"]["Owner"].strip(), "BET-790")
            self.assertEqual(row["cells"]["Kind"].strip(), "grading" if i == 2 else "other")
            self.assertEqual(row["cells"]["Fixed"].strip(), "\u2014")
        for i in range(len(rows)):
            for field in ("Kind", "Owner", "Fixed"):
                for value in (lambda cell: cell + " ", lambda cell: " ",
                              lambda cell: cell.replace("\u2014", "-") if "\u2014" in cell else cell.swapcase()):
                    with self.subTest(row=rows[i]["row_id"], cell=field, changed=value(rows[i]["cells"][field])):
                        altered = copy.deepcopy(rows)
                        # Whitespace and case are protected too: these are byte-preservation rules.
                        altered[i]["cells"][field] = value(altered[i]["cells"][field])
                        self.assertNotEqual(altered, rows)
                        self.named_findings(check.delivery_row_findings(altered), rows[i]["row_id"], field)
        self.core_controls("k4", tuple("%s-%s" % (case, r[0]) for r in DELIVERY_ROWS
                                        for case in ("changed-kind", "changed-owner", "changed-fixed")))

    def test_delivery_reader_identity(self):
        check = self.check()
        self.assertEqual(sha256(self.fixture_bytes("preedit/delivery-children.txt")), DELIVERY_SHA256)
        document = {"issue": "BET-783", "artifact": "spec", "version": 1268, "snapshot_sha256": REGISTER_SHA256}
        self.assertEqual(check.delivery_identity_findings(K7_SHA256, DELIVERY_SHA256, document), [])
        # A later unrelated register version is the live document; its protected cells stay row-checked.
        self.assertEqual(check.delivery_identity_findings(K7_SHA256, DELIVERY_SHA256, dict(document, version=1269)), [])
        for row, reader, delivery, doc in (
                ("reader-digest", V60_SHA256, DELIVERY_SHA256, document),
                ("reader-digest-v61", V61_SHA256, DELIVERY_SHA256, document),
                ("input-digest", K7_SHA256, V60_SHA256, document),
                ("document-identity", K7_SHA256, DELIVERY_SHA256, dict(document, issue="BET-790")),
                ("document-artifact", K7_SHA256, DELIVERY_SHA256, dict(document, artifact="plan")),
                ("document-version-before-snapshot", K7_SHA256, DELIVERY_SHA256, dict(document, version=1267)),
                ("document-version-v1240", K7_SHA256, DELIVERY_SHA256, dict(document, version=1240)),
                ("document-version-missing", K7_SHA256, DELIVERY_SHA256, dict(document, version=None)),
                ("document-version-bool", K7_SHA256, DELIVERY_SHA256, dict(document, version=True)),
                ("document-version-text", K7_SHA256, DELIVERY_SHA256, dict(document, version="1268")),
                ("historical-v1240-snapshot", K7_SHA256, DELIVERY_SHA256,
                 dict(document, snapshot_sha256=V1240_REGISTER_SHA256)),
                ("protected-snapshot-mismatch", K7_SHA256, DELIVERY_SHA256, dict(document, snapshot_sha256=V60_SHA256))):
            with self.subTest(row=row):
                self.named_findings(check.delivery_identity_findings(reader, delivery, doc),
                                    row if row in ("reader-digest", "input-digest") else
                                    "reader-digest" if row == "reader-digest-v61" else "document-identity")
        self.core_controls("k4", ("reader-digest", "input-digest", "document-identity"))

    def test_delivery_reader_verdict(self):
        check = self.check()
        for case, ((stdout_bytes, stdout_sha), (result_bytes, result_sha), code, last) in K7_READER_OUTPUTS.items():
            with self.subTest(row=case):
                text, result = self.delivery_reader_fixture(case)
                prefix = "delivery-reader/" + case + "/"
                # result.json is a byte copy of the pinned archive member; stdout keeps its full-member provenance.
                raw = self.fixture_bytes(prefix + "result.json")
                self.assertEqual((len(raw), sha256(raw)), (result_bytes, result_sha))
                stdout = self.fixture_bytes(prefix + "stdout.txt")
                entry = manifest_rows()[prefix + "stdout.txt"]
                self.assertIn("full private source sha256 " + stdout_sha, entry["provenance"])
                if (len(stdout), sha256(stdout)) != (stdout_bytes, stdout_sha):
                    self.assertIn("safe-line excerpt", entry["provenance"])
                self.assertEqual(result["returncode"], code)
                self.assertTrue(text.splitlines()[-1].startswith(last))
                accepted, reason = check.delivery_reader_verdict(text, code)
                self.assertEqual(accepted, code == 0, reason)
                if code:
                    self.assertIn(text.splitlines()[-1], reason)
                self.assertEqual(self.fixture_text(prefix + "stderr.txt"), "")
                self.assertIn("invented", result["body_source"])
        for row, stdout, code in (("silent-zero", "", 0), ("zero-without-final-PASS", "PASS\nmore\n", 0),
                                  ("PASS-with-nonzero-exit", "PASS\n", 1), ("PASS-with-read-error-exit", "PASS\n", 2)):
            with self.subTest(row=row):
                self.assertFalse(check.delivery_reader_verdict(stdout, code)[0])
        self.core_controls("k4", ("reader-fail-complete-roster", "reader-read-error"))

    def test_delivery_children_file(self):
        check = self.check()
        three = b"BET-2469\nBET-2483\nBET-2522\n"
        self.assertEqual(check.delivery_children_findings(three), [])
        historical = self.fixture_bytes("preedit/x2-children.txt")
        # The earlier two-child X2 file is historical: it leaves out the carried primary BET-2483.
        self.assertEqual(historical, b"BET-2469\nBET-2522\n")
        for row, data, key in (
                ("children-omits-delivery-child", b"BET-2469\nBET-2483\n", "BET-2522"),
                ("children-omits-cyclic-primary", b"BET-2483\nBET-2522\n", "BET-2469"),
                ("children-omits-crafted-primary", historical, "BET-2483"),
                ("children-extra-key", three + b"BET-9999\n", "BET-9999"),
                ("children-duplicate-key", three + b"BET-2469\n", "BET-2469"),
                ("children-empty", b"", "children"),
                ("children-no-final-LF", three[:-1], "children"),
                ("children-CRLF", three.replace(b"\n", b"\r\n"), "children"),
                ("children-reordered", b"BET-2483\nBET-2469\nBET-2522\n", "children"),
                ("children-blank-line", b"BET-2469\n\nBET-2483\nBET-2522\n", "children"),
                ("children-non-ASCII", "BET-2469\nBET-2483\nBET\u20112522\n".encode(), "children"),
                ("children-not-bytes", three.decode(), "children")):
            with self.subTest(row=row):
                self.named_findings(check.delivery_children_findings(data), key)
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
        # This corrected X2 predates BET-2483's inclusion: it has the native line forms but no BET-2483 read.
        # The three-child X2 of plan v40 line 1018 is not captured yet; nothing here stands in for it.
        self.assertNotIn("BET-2483:", text)
        # Expected gh-pr-list input shapes, not manufactured captures of the original or future port PRs.
        lists = {"BET-2469": [{"number": 26, "headRefName": "legion/BET-2469"}],
                 "BET-2483": [{"number": 27, "headRefName": "legion/BET-2483"}],
                 "BET-2522": self.fixture_json("preedit/x2-corrected/pr-list/stdout.txt")}
        self.assertEqual(lists["BET-2522"], [])
        findings = check.delivery_body_read_findings(text, ["BET-2469", "BET-2483", "BET-2522"], lists)
        self.named_findings(findings, "BET-2522 body-read-no-pr-yet")
        self.named_findings(findings, "BET-2483 body-read-line-missing")
        self.assertFalse([f for f in findings if f.startswith("BET-2469")], findings)
        self.assertEqual(check.delivery_body_read_findings(text, ["BET-2469"], lists), [])
        # The pinned reader indents this line four spaces; keep the whole native line for each mutation.
        line = next(l for l in text.splitlines() if l.lstrip().startswith("BET-2469: reads the body of rocq#26:"))
        # INERT rule input: the authentic line form with only its child key and PR number rebound.
        inert = line.replace("BET-2469: reads the body of rocq#26:", "BET-2483: reads the body of rocq#27:")
        self.assertEqual(check.delivery_body_read_findings(text + inert + "\n", ["BET-2469", "BET-2483"], lists), [])
        for row, altered, child in (
                ("missing", text.replace(line, ""), "BET-2469"), ("second", text + line + "\n", "BET-2469"),
                ("foreign-pr", text.replace("BET-2469: reads the body of rocq#26:",
                                            "BET-2469: reads the body of rocq#27:"), "BET-2469"),
                ("other-child-pr", text + inert.replace("rocq#27:", "rocq#26:") + "\n", "BET-2483"),
                ("via-r7-comment", text.replace(line, "BET-2469: no PR on legion/BET-2469; reads R7 record"), "BET-2469"),
                ("all-closed", text.replace(line, "BET-2469: every PR on legion/BET-2469 closed unmerged"), "BET-2469")):
            with self.subTest(row=row):
                self.named_findings(check.delivery_body_read_findings(altered, ["BET-2469", "BET-2483"], lists), child)
        self.core_controls("k4", ("body-read-no-pr-yet", "body-read-via-r7-comment", "body-read-line-missing"))

    def test_delivery_incomplete_roster(self):
        check = self.check()
        text, result = self.delivery_reader_fixture("selected-delivery-positive")
        self.assertEqual(check.delivery_reader_verdict(text, result["returncode"])[0], True)
        rows = self.register_rows(check)
        for i, missing in enumerate(DELIVERY_ROWS):
            with self.subTest(missing=missing[0]):
                kept = rows[:i] + rows[i + 1:]
                self.named_findings(check.delivery_row_findings(kept), missing[0])
                # The root reader's PASS stays in the record; the child driver still fails the missing row.
                facts = self.inert_facts("k4")
                facts["delivery"]["rows"] = copy.deepcopy(kept)
                self.assertEqual(facts["delivery"]["reader_result"], {"exit": 0, "verdict": "PASS"})
                self.named_findings(check.validate_delivery_rows(facts, self.expected_bindings()),
                                    "incomplete-roster", missing[0])
        self.core_controls("k4", ("incomplete-roster",))

    def test_delivery_marker_classes(self):
        check = self.check()
        rows = self.register_rows(check)
        for i in range(len(rows)):
            for case in K4_ROW_CONTROLS[:5]:
                with self.subTest(row="%s-%s" % (case, rows[i]["row_id"])):
                    altered = copy.deepcopy(rows)
                    cells = altered[i]["cells"]
                    if case == "remove-marker":
                        cells["Fix"] = cells["Fix"].replace(DELIVERY_MARKER, "")
                    elif case == "plain-link":
                        cells["Fix"] = cells["Fix"].replace(DELIVERY_MARKER, "dispatch://BET-2522")
                    elif case == "wrong-column":
                        cells["Fix"] = cells["Fix"].replace(DELIVERY_MARKER, "")
                        cells["Defect"] += DELIVERY_MARKER
                    elif case == "primary-removed":
                        cells["Fix"] = cells["Fix"].replace("Legion child dispatch://" + rows[i]["primary"], "")
                    else:
                        cells["Fix"] = cells["Fix"].replace(DELIVERY_MARKER, "Legion child dispatch://BET-2522")
                    self.assertNotEqual(altered, rows)
                    self.named_findings(check.delivery_row_findings(altered), rows[i]["row_id"])
        facts, bindings = self.inert_facts("k4"), self.expected_bindings()
        for i, row in enumerate(DELIVERY_ROWS):
            for case, edit in (("remove-marker", lambda cells: cells.update(Fix=cells["Fix"].replace(DELIVERY_MARKER, ""))),
                               ("primary-removed", lambda cells: cells.update(
                                   Fix=cells["Fix"].replace("Legion child dispatch://" + row[3], "")))):
                for supplied in ("omitted", "empty"):
                    with self.subTest(row="%s-%s" % (case, row[0]), protected_rows=supplied):
                        altered = copy.deepcopy(facts)
                        edit(altered["delivery"]["rows"][i]["cells"])
                        if supplied == "empty":
                            altered["delivery"]["protected_rows"] = []
                        self.named_findings(check.validate_delivery_rows(altered, bindings), "%s-%s" % (case, row[0]))
        self.core_controls("k4", tuple("%s-%s" % (case, r[0]) for r in DELIVERY_ROWS for case in K4_ROW_CONTROLS[:5]))

    def test_normal_child_still_primary(self):
        check = self.check()
        rows = self.register_rows(check)
        for child in ("BET-2469", "BET-2483"):
            with self.subTest(primary=child):
                self.assertEqual(check.normal_child_primary_findings(rows, child), [])
                altered = copy.deepcopy(rows)
                for row in altered:
                    row["cells"]["Fix"] = row["cells"]["Fix"].replace("Legion child dispatch://" + child,
                                                                    "Release delivery dispatch://" + child)
                self.named_findings(check.normal_child_primary_findings(altered, child), child)
                # validate_delivery_rows applies the primary-own-row rule to both carried primaries.
                facts = self.inert_facts("k4")
                facts["delivery"]["rows"] = altered
                self.named_findings(check.validate_delivery_rows(facts, self.expected_bindings()),
                                    child + " normal-child-delivery-only")
        self.core_controls("k4", ("normal-child-delivery-only",))

    # Reader-slice fixtures below are INERT native transports, not runtime observations.
    def reader_capture(self, argv, stdout=b"", inputs=None, outputs=None, code=0, binding=None):
        inputs = {} if inputs is None else inputs
        outputs = dict(outputs or {}, **{"stdout.txt": stdout, "stderr.txt": b""})
        return dict(record=dict(argv=argv, cwd="/INERT/test-suite", exit=code,
                    inputs={p: sha256(v) for p, v in inputs.items()},
                    inputs_after={p: sha256(v) for p, v in inputs.items()},
                    files={p: dict(bytes=len(v), sha256=sha256(v)) for p, v in outputs.items()}),
                    inputs=inputs, outputs=outputs, stdout=stdout, stderr=b"", output="stdout.txt",
                    bindings=binding or {}, purpose="candidate")

    def reader_rehash(self, capture):
        capture["record"]["inputs"] = {p: sha256(v) for p, v in capture["inputs"].items()}
        capture["record"]["inputs_after"] = dict(capture["record"]["inputs"])
        capture["outputs"]["stdout.txt"] = capture["stdout"]
        capture["outputs"]["stderr.txt"] = capture["stderr"]
        capture["record"]["files"] = {p: dict(bytes=len(v), sha256=sha256(v))
                                    for p, v in capture["outputs"].items()}

    def reader_reference_header(self, check):
        _, base = self.build_profile_bundle(role="baseline")
        _, head = self.build_profile_bundle(profiles=("focused-developer",))
        identity = base["identities"]["baseline"]
        identity["build_profiles"]["focused-developer"]["build_identity_record"] = "baseline-build"
        # The imported B pin is the measured focused build: its phase binaries equal the profile's (kit merge_references).
        identity["binary_sha256"] = copy.deepcopy(identity["build_profiles"]["focused-developer"]["binary_sha256"])
        header = copy.deepcopy(head)
        header["identities"]["baseline"] = identity
        header["executions"]["baseline"] = {}
        bindings = {}
        for number, key in enumerate(sorted(check.crafted_reference_keys())):
            reference, native = "B-reference-%d" % number, "C-native-%d" % number
            header["executions"]["baseline"][key] = [reference]
            header["executions"]["candidate"][key] = [native, reference]
            for identifier in (reference, native):
                binding = check._profile_expectation(identity if identifier == reference else
                          header["identities"]["candidate"], "baseline" if identifier == reference else "candidate",
                          "focused-developer")
                bindings[identifier] = binding
                relative = "INERT-import/" + identifier + "/build-identity.json"
                header["records"][identifier] = dict(path="INERT-import/" + identifier, kind="execution",
                                                     bindings=relative, output="stdout.txt")
                header["input_paths"][identifier] = {"/w/out/build-identity.json": relative}
                header["files"][relative] = dict(bytes=1, sha256="1" * 64)
        header["records"]["baseline-build"] = dict(path="INERT-import/build", kind="execution",
            bindings="INERT-import/build-input.json", output="stdout.txt")
        header["input_paths"]["baseline-build"] = {"/w/out/build-input.json": "INERT-import/build-input.json"}
        header["files"]["INERT-import/build-input.json"] = dict(bytes=1, sha256="1" * 64)
        return header, bindings

    def test_candidate_reference_layout_decision_table(self):
        check = self.check()
        header, bindings = self.reader_reference_header(check)
        self.assertTrue(check.candidate_reference_layout(header))
        self.assertEqual(set(check.bundle_identities(header)), {"baseline", "candidate"})
        for key, ids in header["executions"]["baseline"].items():
            self.assertEqual(check.crafted_reference_phase(header, bindings, key, ids[0], "candidate"), "baseline")
        key = sorted(check.crafted_reference_keys())[0]
        reference = header["executions"]["baseline"][key][0]
        controls = (
            ("other-key", lambda h: h["executions"]["baseline"].update({"crafted/O1-empty-j1": [reference]})),
            ("extra-baseline", lambda h: h["executions"]["baseline"].update({"UNIT/UT1": [reference]})),
            ("empty", lambda h: h["executions"].update(baseline={})),
            ("wrong-type", lambda h: h["executions"].update(baseline=[])),
            ("duplicate", lambda h: h["executions"]["baseline"][key].append(reference)),
            ("order", lambda h: h["executions"]["candidate"][key].reverse()),
            ("full-profile", lambda h: h["stages"].update(baseline=dict(h["stages"]["candidate"]))),
            ("mutants", lambda h: h.update(mutant_runs={})),
            ("missing-import", lambda h: h["records"].pop(reference)),
            ("missing-path", lambda h: h["input_paths"].pop(reference)),
            ("missing-build", lambda h: h["records"].pop("baseline-build")),
            ("wrong-build-selector", lambda h: h["identities"]["baseline"]["build_profiles"]["focused-developer"]
                                               .update(build_identity_record="other-build")),
            ("missing-identity", lambda h: h["identities"]["baseline"].pop("source_sha256")),
            ("extra-profile", lambda h: h["identities"]["baseline"]["build_profiles"].update(
                {"release-install": copy.deepcopy(h["identities"]["baseline"]["build_profiles"]["focused-developer"])})),
        )
        for state, mutate in controls:
            with self.subTest(state=state):
                changed = copy.deepcopy(header)
                mutate(changed)
                with self.assertRaisesRegex(check.RecordError, "candidate B reference"):
                    check.bundle_identities(changed)
        wrong = copy.deepcopy(bindings)
        wrong[reference]["binary_sha256"]["rocqchk"] = "0" * 64
        with self.assertRaisesRegex(check.RecordError, "B reference capture binding"):
            check.crafted_reference_phase(header, wrong, key, reference, "candidate")
        pair = copy.deepcopy(header)
        pair["scope"] = "pair"
        self.assertEqual(check.crafted_reference_phase(pair, bindings, key, reference, "candidate"), "baseline")

    def test_candidate_reference_exact_build_input(self):
        check = self.check()
        header, bindings = self.reader_reference_header(check)
        measured = json.dumps(next(iter(bindings.values())), sort_keys=True).encode()
        captures = {"baseline-build": self.reader_capture(["INERT-build"], outputs={"build-identity.json": measured})}
        for ids in header["executions"]["baseline"].values():
            captures[ids[0]] = self.reader_capture(["INERT-reference"],
                inputs={"/w/out/build-identity.json": measured})
        check.authenticate_candidate_references(header, captures)
        first = next(iter(header["executions"]["baseline"].values()))[0]
        for state in ("absent", "duplicate", "different-build", "tampered"):
            with self.subTest(state=state):
                changed = copy.deepcopy(captures)
                capture = changed[first]
                if state == "absent":
                    capture["inputs"] = {}
                elif state == "duplicate":
                    capture["inputs"]["/another/build-identity.json"] = measured
                else:
                    capture["inputs"]["/w/out/build-identity.json"] = measured + b"\n"
                if state != "tampered":
                    self.reader_rehash(capture)
                with self.assertRaisesRegex(check.RecordError, "candidate B reference"):
                    check.authenticate_candidate_references(header, changed)

    def reader_external_records(self, check):
        source, executable = b"INERT source, not the approved source", b"INERT generated reader"
        root = "/INERT/vo-relevance"
        files = ["/INERT/_build/install/default/lib/rocq/theories/" + path for path in VO_RELEVANCE_FILES]
        inputs = {root + "/vo_relevance.ml": source, "/INERT/vendor/vo_relevance.ml": source}
        query = self.reader_capture(["ocamlfind", "query", "rocq-runtime.checklib"],
            b"/INERT/_build/install/default/lib/rocq-runtime/checklib\n")
        compile = self.reader_capture(["ocamlfind", "ocamlopt", "-thread", "-O3", "-package",
            "rocq-runtime.kernel,rocq-runtime.checklib,unix", "-linkpkg", root + "/vo_relevance.ml",
            "-o", root + "/vo_relevance"], inputs=copy.deepcopy(inputs), outputs={"vo_relevance": executable})
        run_inputs = dict(inputs, **{root + "/vo_relevance": executable})
        run_inputs.update({path: ("INERT " + path).encode() for path in files})
        stdout = "".join("FILE\t%s\t1\t0\tok\n" % path for path in files).encode()
        run = self.reader_capture([root + "/vo_relevance", *files], stdout, run_inputs)
        return [run, query, compile], sha256(source)

    def test_external_whole_run_decision_table(self):
        check = self.check()
        self.assertEqual(check.VO_RELEVANCE_SOURCE_SHA256,
                         "ac01a8d8aa90c51e9b7725a026dc4d53b82e2c8feb313a64d0be2445e7b5ffa0")
        records, source_pin = self.reader_external_records(check)
        with mock.patch.object(check, "VO_RELEVANCE_SOURCE_SHA256", source_pin):
            self.assertEqual(check.external_run_findings(records), [])
            for case in VO_RELEVANCE_FILES:
                self.assertTrue(check._raw_row("EXT/" + case, records)[0])
            for state in ("missing-row", "extra-row", "wrong-order", "ERROR-stdout", "ERROR-stderr",
                          "nonzero", "wrong-source", "compile-failure", "missing-query", "duplicate-compile",
                          "changed-vo", "reader-mismatch"):
                with self.subTest(state=state):
                    changed = copy.deepcopy(records)
                    lines = changed[0]["stdout"].splitlines(keepends=True)
                    if state == "missing-row":
                        lines.pop()
                    elif state == "extra-row":
                        lines.append(lines[-1])
                    elif state == "wrong-order":
                        lines[0], lines[1] = lines[1], lines[0]
                    elif state == "ERROR-stdout":
                        lines.append(b"ERROR\tINERT failure\n")
                    elif state == "ERROR-stderr":
                        changed[0]["stderr"] = b"ERROR\tINERT failure\n"
                    elif state == "nonzero":
                        changed[0]["record"]["exit"] = 1
                    elif state == "wrong-source":
                        changed[0]["inputs"]["/INERT/vo-relevance/vo_relevance.ml"] += b"\n"
                    elif state == "compile-failure":
                        changed[2]["record"]["exit"] = 2
                    elif state == "missing-query":
                        changed.pop(1)
                    elif state == "duplicate-compile":
                        changed.append(copy.deepcopy(changed[2]))
                    elif state == "changed-vo":
                        changed[0]["inputs"][changed[0]["record"]["argv"][1]] += b"\n"
                    else:
                        changed[0]["inputs"]["/INERT/vo-relevance/vo_relevance"] += b"\n"
                    changed[0]["stdout"] = b"".join(lines)
                    setup = []
                    self.assertTrue(check.external_run_findings(changed, setup_errors=setup))
                    if state in ("compile-failure", "missing-query", "duplicate-compile"):
                        self.assertTrue(setup)

    def reader_support_records(self, check, script):
        """INERT shell retention and declared transports; authentic per-case captures do not exist here."""
        roster = [r for r in self.fixture_json("audited-reaching-map/misc-support-roster.json")["rows"]
                  if r["script"] == script]
        lines = ["==========> TESTING misc/" + script + ".sh <=========="]
        retained, invocations, table = {}, [], ["ordinal\tscript\tid\tkind\texit\tlog\targv\tverdict_file"]
        counts = collections.Counter()
        for ordinal, row in enumerate(roster, 1):
            key = "SUPPORT/" + script + "/" + row["id"]
            expected = row["expected"]
            fixed = row["kind"] == "fixed-log policy assertion"
            honest = script == "rocqchk_private_include" and row["id"].startswith("honest/")
            code = 1 if expected.get("outcome") == "refuse" or script == "rocqchk_name_library" else 0
            raw = ((expected.get("diagnostic_regex") or "") + "\n").encode()
            argv = ["rocqchk", "-o", "-bytecode-compiler", "yes", "-R", "/INERT/fixtures", "PI",
                    "-norec", "PI." + (row["id"].split("/")[-1] if honest else "Ctl")]
            if script == "rocqchk_name_parts":
                lines += ["CASE " + row["id"] + " observed=" + expected["reading"] +
                          " exit=0 verdict=absent first-fatal=- last-fatal=- trace=-",
                          "  row=" + expected["rule"] + " blocks=0", "RESULT " + row["id"] + " ok"]
            elif script == "rocqchk_private_include" and not honest:
                lines.append("case " + row["id"].split("/")[-1] + ": " +
                             ("accepted" if code == 0 else "refused: " + expected["diagnostic_regex"]))
            elif script == "rocqchk_name_library":
                probes = self.fixture_text("native-support/rocqchk_name_library-probes.log.txt")
                start = probes.index("--- " + row["id"] + ":")
                end = probes.index("\n", probes.index("RESULT " + row["id"] + ":", start))
                lines.append(probes[start:end])
                code = 1
                raw = ('Fatal Error: ' + expected["message"] + "\n").encode()
                argv = ["rocqchk", "-o", "BadNames.zqxlib"]
                if row["id"].endswith("-vmon"):
                    argv += ["-bytecode-compiler", "yes"]
            elif script == "rocqchk_admitted_summary":
                sections = expected["assertions"]
                raw = b""
                for name, value in sections.items():
                    if name == "admitted_libraries_section":
                        continue
                    title = {"unsafe_fixpoints": "Constants/Inductives relying on unsafe (co)fixpoints",
                             "admitted_libraries": "Libraries admitted without checking",
                             "indices_not_mattering": "Inductives relying on indices not mattering"}[name]
                    raw += ("* " + title + (": <none>\n" if value == "<none>" else
                            "\n" + "".join("    " + item + "\n" for item in value))).encode()
            prefix = "retention/" + script + "/records/" + str(ordinal) + "/"
            retained[prefix + "raw.log"] = raw
            retained[prefix + "log-state.txt"] = b"present\n"
            retained[prefix + "cwd.txt"] = b"/INERT/test-suite\n"
            retained[prefix + "exit.txt"] = (str(code) + "\n").encode()
            if not fixed:
                retained[prefix + "argv.nul"] = ("\0".join(argv) + "\0").encode()
                for phase in (("compiler", "checker") if honest else ("checker",)):
                    declaration = json.dumps(dict(key=key, phase=phase)).encode()
                    actual = (["rocq", "c", "-R", "/INERT/fixtures", "PI",
                               "/INERT/fixtures/" + row["id"].split("/")[-1] + ".v"]
                              if phase == "compiler" else argv)
                    invocations.append(self.reader_capture(actual, b"" if phase == "compiler" else raw,
                        inputs={"/INERT/" + str(ordinal) + phase + "/support-case.json": declaration,
                                "/INERT/fixtures/Ctl.vo": b"INERT fixture"},
                        outputs={"support-case.json": declaration}, code=0 if phase == "compiler" else code))
            table.append("\t".join(map(str, (ordinal, script, row["id"], row["kind"], code,
                         "records/%d/raw.log" % ordinal, "-" if fixed else "records/%d/argv.nul" % ordinal, "-"))))
            counts[row["kind"]] += 1
        lines += ["==========> SUCCESS <==========", "    misc/" + script + ".sh ... Ok"]
        log = ("\n".join(lines) + "\n").encode()
        root = "retention/" + script + "/"
        retained[root + "records.tsv"] = ("\n".join(table) + "\n").encode()
        retained[root + "summary.txt"] = ("script\t" + script + "\ntotal\t" + str(len(roster)) + "\n" +
            "".join(kind + "\t" + str(counts[kind]) + "\n" for kind in
                    ("fixed-log policy assertion", "checker target assertion", "honest checker setup/control", "honest-twin")) +
            "exit\t0\n").encode()
        retained[root + "fixtures.sha256"] = b""
        retained[script + ".log"] = log
        made = self.reader_capture(["make", "-j1", "-W", "misc/" + script + ".sh", "misc/" + script + ".log"],
                                   outputs=retained)
        logged = self.reader_capture(["cat", "misc/" + script + ".log"], log,
                                     inputs={"/INERT/test-suite/misc/" + script + ".log": log})
        report = self.reader_capture(["make", "-j1", "report", "PRINT_LOGS=1"])
        return [made, report, logged, *invocations], roster

    def test_native_support_projection_decision_tables(self):
        check = self.check()
        for script in SUPPORT_SCRIPTS:
            records, roster = self.reader_support_records(check, script)
            with self.subTest(script=script, state="positive"):
                projected = check.native_support_projection(records, "candidate", scripts=(script,))
                self.assertEqual(len(projected["assertions"]), len(roster))
                self.assertTrue(all(row["status"] == "ok" for row in projected["assertions"]), projected)
                cache = {("native-support", "candidate"): projected}
                for row in roster:
                    self.assertTrue(check._raw_row("SUPPORT/" + script + "/" + row["id"], records, cache)[0])
            for state in ("missing-case", "duplicate", "wrong-status-column", "wrong-key", "other-script-log",
                          "missing-checker", "duplicate-checker", "mirror-mismatch", "tampered-record",
                          "missing-sidecar", "missing-tool"):
                with self.subTest(script=script, state=state):
                    changed = copy.deepcopy(records)
                    root = "retention/" + script + "/"
                    sidecars = changed[0]["outputs"]
                    table = sidecars[root + "records.tsv"].decode().splitlines()
                    if state == "missing-case":
                        table.pop()
                    elif state == "duplicate":
                        table.append(table[-1])
                    elif state == "wrong-status-column":
                        cols = table[-1].split("\t")
                        cols[4] = "status-ok"
                        table[-1] = "\t".join(cols)
                    elif state == "wrong-key":
                        cols = table[-1].split("\t")
                        cols[2] = "INERT-unknown"
                        table[-1] = "\t".join(cols)
                    elif state == "other-script-log":
                        changed[2]["stdout"] = b"==========> TESTING misc/another.sh <==========\n"
                        self.reader_rehash(changed[2])
                    elif state == "missing-checker":
                        changed.pop()
                    elif state == "duplicate-checker":
                        changed.append(copy.deepcopy(changed[-1]))
                    elif state == "mirror-mismatch":
                        changed[-1]["inputs"]["/INERT/fixtures/Ctl.vo"] += b"changed"
                    elif state == "tampered-record":
                        changed[-1]["record"]["exit"] = 9
                    elif state == "missing-sidecar":
                        sidecars.pop(root + "summary.txt")
                    else:
                        changed[-1]["record"]["exit"] = 127
                    sidecars[root + "records.tsv"] = ("\n".join(table) + "\n").encode()
                    self.reader_rehash(changed[0])
                    with self.assertRaises(check.RecordError):
                        check.native_support_projection(changed, "candidate", scripts=(script,))

    def test_native_support_case_lines_are_not_aggregate_success(self):
        check = self.check()
        for script in ("rocqchk_name_parts", "rocqchk_private_include", "rocqchk_name_library"):
            records, roster = self.reader_support_records(check, script)
            prefix = {"rocqchk_name_parts": "RESULT ", "rocqchk_private_include": "case ",
                      "rocqchk_name_library": "RESULT "}[script]
            raw = records[2]["stdout"].decode().splitlines(keepends=True)
            index = next(i for i, line in enumerate(raw) if line.startswith(prefix))
            for state in ("missing", "duplicate", "failed"):
                changed = copy.deepcopy(records)
                lines = list(raw)
                if state == "missing":
                    lines.pop(index)
                elif state == "duplicate":
                    lines.insert(index, lines[index])
                else:
                    lines[index] = prefix + "INERT failed case\n"
                changed[2]["stdout"] = "".join(lines).encode()
                original = next(iter(changed[2]["inputs"]))
                changed[2]["inputs"][original] = changed[2]["stdout"]
                changed[0]["outputs"][script + ".log"] = changed[2]["stdout"]
                for capture in (changed[0], changed[2]):
                    self.reader_rehash(capture)
                with self.subTest(script=script, state=state):
                    result = check.native_support_projection(changed, "candidate", scripts=(script,))
                    self.assertTrue(any(row["status"] == "fail" for row in result["assertions"]))

    def reader_grade_capture(self, check):
        row, patch = "rocqchk-alias-label", b"INERT committed patch\n"
        patch_path = "/INERT/source/dev/ci/forge/" + row + "/unfix.patch"
        blob = hashlib.sha1(b"blob " + str(len(patch)).encode() + b"\0" + patch).hexdigest()
        files = {"dev/ci/forge/" + row + "/unfix.patch":
                 dict(mode="100644", blob=blob, bytes=len(patch), sha256=sha256(patch))}
        tree = check._full_suite_tree(files, True)
        # Candidate role: the source manifest carries C's 38 ordered parents, as the normal identity does.
        parents = self.k1_bindings()["C_parents"]
        raw_commit = ("tree " + tree + "\n" + "".join("parent " + p + "\n" for p in parents) +
                      "\nINERT source commit\n").encode()
        commit = hashlib.sha1(b"commit " + str(len(raw_commit)).encode() + b"\0" + raw_commit).hexdigest()
        source = dict(schema_version=1, kind="source", commit=commit, tree=tree, parents=list(parents),
                      raw_commit=base64.b64encode(raw_commit).decode(), files=files, file_count=1,
                      archive=dict(bytes=1, sha256="a" * 64))
        normal = self.k1_bindings()
        normal.update(C=commit, C_tree=tree, source_sha256="a" * 64)
        normal["build_profile"] = "focused-developer"
        _, profile_header = self.build_profile_bundle(profiles=("focused-developer",))
        profile = profile_header["identities"]["candidate"]["build_profiles"]["focused-developer"]
        normal.update(recipe_source=profile["recipe_source"], runtime_identity=profile["runtime_identity"])
        tested = json.dumps(normal, sort_keys=True).encode()
        manifests = {}
        for role in ("tested", "reverted"):
            binaries = normal["binary_sha256"] if role == "tested" else {
                name: sha256(("INERT reverted " + name).encode()) for name in normal["binary_sha256"]}
            entries = {"bin/" + name: dict(kind="file", bytes=1, sha256=digest)
                       for name, digest in binaries.items()}
            entries["lib/coq/theories/Init/Prelude.vo"] = dict(kind="file", bytes=1, sha256="3" * 64)
            manifests[role] = dict(schema_version=1, root="/INERT/" + role + "/_build/install/default", files=entries)
        raw_manifests = {role: json.dumps(value, sort_keys=True).encode() for role, value in manifests.items()}
        reverted = dict(normal, binary_sha256={name: entry["sha256"] for name, entry in manifests["reverted"]["files"].items()
                                               if name.startswith("bin/") for name in [name.removeprefix("bin/")]},
                        patch_sha256=sha256(patch), tested_build_identity_sha256=sha256(tested),
                        install_tree_sha256=sha256(raw_manifests["reverted"]), job_uid="INERT-reverted-job")
        # Names select original absolute pre-command input paths, not current local files.
        provenance = dict(schema_version=1, row=row, patch_sha256=sha256(patch), patch_input=patch_path,
            source_manifest_input="/INERT/source.json", tested_build_identity_record="/INERT/tested/build-identity.json",
            reverted_build_identity_record="/INERT/reverted/build-identity.json",
            tested_install_manifest="/INERT/tested/install.json", reverted_install_manifest="/INERT/reverted/install.json",
            tested_install_sha256=sha256(raw_manifests["tested"]), reverted_install_sha256=sha256(raw_manifests["reverted"]),
            patch_apply_capture="/INERT/reverted/apply", reverted_build_capture="/INERT/reverted/build")
        inputs = {patch_path: patch, provenance["source_manifest_input"]: json.dumps(source).encode(),
                  provenance["tested_build_identity_record"]: tested,
                  provenance["reverted_build_identity_record"]: json.dumps(reverted, sort_keys=True).encode()}
        inputs.update({provenance[role + "_install_manifest"]: raw_manifests[role] for role in manifests})
        for name, argv in (("patch_apply_capture", ["git", "apply", patch_path]),
                           ("reverted_build_capture", ["bash", "-c",
                            '. "$1/treebuild.sh"; tb_build "$W/out/build.log"', "treebuild", "/INERT/kit"])):
            directory = self.transport(self.tmpdir() / "INERT-stage", b"", argv=argv,
                inputs={patch_path: sha256(patch), provenance["tested_build_identity_record"]: sha256(tested)})
            for path in directory.iterdir():
                inputs[provenance[name] + "/" + path.name] = path.read_bytes()
        inputs["/INERT/grade-composition.json"] = json.dumps(provenance, sort_keys=True).encode()
        stdout = ("\n".join("forge " + row + ": " + label + " exit=" + code for label, code in
                  (("reverted-chk Control", "0"), ("reverted-chk Forge", "0"), ("control", "0"),
                   ("base-chk", "1 error=Module typing error"))) + "\n").encode()
        inputs["/INERT/source/dev/ci/forge/" + row + "/error"] = b"Module typing error\n"
        capture = self.reader_capture(["bash", "dev/ci/forge-check.sh", "dev/ci/forge/" + row,
            manifests["reverted"]["root"], manifests["tested"]["root"]], stdout, inputs=inputs, binding=normal)
        return row, capture, provenance

    def test_grade_composition_authentication_decision_table(self):
        check = self.check()
        row, capture, provenance = self.reader_grade_capture(check)
        self.assertEqual(check.grade_composition_findings(row, capture), [])
        self.assertTrue(check._raw_row("GRADE/" + row, [capture])[0])
        for field in provenance:
            for state in ("absent", "empty", "wrong-type", "contradictory"):
                with self.subTest(field=field, state=state):
                    changed = copy.deepcopy(capture)
                    doc = dict(provenance)
                    if state == "absent":
                        doc.pop(field)
                    else:
                        doc[field] = "" if state == "empty" else [] if state == "wrong-type" else "INERT-wrong"
                    changed["inputs"]["/INERT/grade-composition.json"] = json.dumps(doc).encode()
                    self.reader_rehash(changed)
                    self.assertTrue(check.grade_composition_findings(row, changed))
        for field in ("patch_input", "source_manifest_input", "tested_build_identity_record",
                      "reverted_build_identity_record", "tested_install_manifest", "reverted_install_manifest"):
            for state in ("missing-input", "tampered-input"):
                changed = copy.deepcopy(capture)
                if state == "missing-input":
                    changed["inputs"].pop(provenance[field])
                    self.reader_rehash(changed)
                else:
                    changed["inputs"][provenance[field]] += b"\n"
                with self.subTest(field=field, state=state):
                    self.assertTrue(check.grade_composition_findings(row, changed))
        for field in ("patch_sha256", "tested_build_identity_sha256", "install_tree_sha256", "job_uid",
                      "binary_sha256", "source_sha256"):
            changed = copy.deepcopy(capture)
            identity = json.loads(changed["inputs"][provenance["reverted_build_identity_record"]])
            identity.pop(field)
            changed["inputs"][provenance["reverted_build_identity_record"]] = json.dumps(identity).encode()
            self.reader_rehash(changed)
            with self.subTest(reverted_field=field):
                self.assertTrue(check.grade_composition_findings(row, changed))
        for stage in ("patch_apply_capture", "reverted_build_capture"):
            changed = copy.deepcopy(capture)
            native = json.loads(changed["inputs"][provenance[stage] + "/record.json"])
            native["exit"] = 2
            status = b"2\n"
            native["files"]["status.txt"].update(bytes=len(status), sha256=sha256(status))
            changed["inputs"][provenance[stage] + "/status.txt"] = status
            changed["inputs"][provenance[stage] + "/record.json"] = json.dumps(native).encode()
            self.reader_rehash(changed)
            setup = []
            self.assertTrue(check.grade_composition_findings(row, changed, setup_errors=setup))
            self.assertTrue(setup)
        changed = copy.deepcopy(capture)
        changed["inputs"]["/INERT/duplicate/grade-composition.json"] = changed["inputs"]["/INERT/grade-composition.json"]
        self.reader_rehash(changed)
        self.assertTrue(check.grade_composition_findings(row, changed))


if __name__ == "__main__":
    unittest.main()
