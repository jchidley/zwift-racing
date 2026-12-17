# Open Tasks

The current objective is one find–plan–review workflow, with a useful personal
race selector plus bounded comparisons
against **`v0.3.0`**. [Status](STATUS.md) owns current results; the
[baseline/experiment record](docs/project-history/RECENCY_BASELINE_2026-11-03.md)
owns the original frozen B0/R1 comparison. The
[recency evidence note](docs/explanation/RECENCY_EVIDENCE.md) records the expanded
comparison and open interpretation: recent evidence is insufficient for a strong
signal either way. R1 stays experimental; retaining B0 does not close research.

## Immediate plan — recent-performance relevance

- [ ] Resolve the remaining source-coverage gap: a race-labelled activity in the
  expanded period is absent from the supported results export. The two previously
  missing later results and EVR geometry are now reconciled in private copies;
  normal history is unchanged. Preserve exact seconds and avoid duplicate results.
- [ ] Record unchanged B0/R1 predictions before new races, using identical geometry
  and earlier history. Accumulate source-qualified outcomes without tuning to the
  seven inspected results. Keep frozen and refreshed-data runs separate; report
  geometry qualifications and missing-source coverage independently of model
  unavailability. Do not treat inconclusive evidence as rejection or validation of
  recency weighting, current-form adjustment or B0's existing policy.
- [ ] Before another recency/current-form candidate, specify its mechanism and
  evaluation protocol. Address a concrete limitation rather than tune inspected
  races to perfection. Preserve cross-course estimates, source/rider boundaries,
  honest sparse support and unknown durations. A separate current-form adjustment
  remains open; useful baseline acceptance does not cancel research.
- [ ] Keep error, duration-window inclusion/exclusion and prediction availability
  visible in comparisons. Do not promote R1 automatically or add a category fallback.

## Correctness and validation

- [ ] Require populated accuracy qualification to distinguish zero usable samples
  from measured success. Keep the legacy category regression separate from personal
  chronological evaluation. Any future acceptance threshold must identify units
  and cohort; older percentage wording remains unresolved, not silently redefined.
- [ ] Resolve explicit CLI duration/tolerance/days values equal to defaults being
  replaced by configuration preferences.
- [ ] Isolate config/cache tests that mutate process-wide cwd/environment. Reduce
  live-service dependence in CLI tests without weakening production-adapter tests.
- [ ] Consider one immutable estimate per event if independent filter/display reads
  cause a demonstrated discrepancy; it is not implemented today.
- [ ] Select the applicable stage distance in multi-stage descriptions rather than
  taking the first matching distance.
- [ ] Resolve repository-wide formatting/Clippy debt without suppressing gates.
- [ ] Review tracked credential-bearing/personal-data artifacts before any publication;
  no credential rotation or Git-history rewriting is authorized by cleanup.

## Component limits outside the immediate model work

- Client-cache freshness is not established by file time; verify selected sources
  when updating the installed game's route data.
- Optional OCR has unresolved parsing/snapshot/model prerequisites and ignored tests.
  Do not replace golden data or swallow failures to claim support. It is not a
  prerequisite for race selection; coaching review does not require it; sensor acquisition and control remain external.

Superseded task inventories, 2025 requirements and old audits are retained in Git
at `v0.3.0`, not a parallel active backlog. Their removal from the working tree does
not certify all historical findings fixed or turn untriaged ideas into requirements.

## Planning and review work inherited from Coach

### Standards adoption

- [x] Adopt S1–S4 as documentation only (D1, 2026-11-03): independent recorded review, explicit numerical semantics, narrowly selected examples, and qualified/private evidence. See the [contract](docs/explanation/FIRST_RIDE_REVIEW.md#adopted-standards--2026-11-03) and [adoption scope](docs/reference/EVIDENCE_LIBRARY.md#coach-status-pre-consolidation).
- [x] Document D2: clarified S4 and adopted S5–S8, including research applicability limits and the private before/after workflow. See [D2 scope](docs/reference/EVIDENCE_LIBRARY.md#coach-status-pre-consolidation). Documentation adoption is not implementation or physiological acceptance.
- [ ] When an approved implementation needs them, enforce explicit observation/parameter/evidence boundaries and focused positive/negative checks (E2). No physiological-model framework, model runtime or model-validation gate selected. The read-only review runtime is a separate decision.
- [x] Enforce the bounded FIT interval S2/S3 path with frozen validated records,
  timing/coverage policy and evidence-labelled intervals; synthetic numerical and
  actual decoder/CLI regressions exercise the selected E1 requirements. This does
  not complete cross-source interpretation or physiological-model qualification.
- [x] Adopt PS1–PS6 documentation tranche D (2026-11-07): retain finder boundaries,
  select the narrow review runtime, distinguish boundary evidence, consume owning
  decoders and use new-work-only adoption. See the [decision and tranche limits](docs/explanation/FIRST_RIDE_REVIEW.md#implementation-decision--adopted-2026-11-07).
  Documentation adoption does not complete PS-E1/PS-E2 enforcement or migration.

No coaching application exists to migrate (M1/M2); do not refactor historical diagnostics into a coaching framework. Implementation and publication still require their applicable task scope.

### Selected workflow — next race, before and after

Select the event with the existing finder. Follow the [race-planning/review contract](docs/explanation/PACING_AND_RACE_EXPERIMENTS.md#race-planning-and-review-standards--d2).

- [ ] Receive an event link or supplied route/format snapshot and rider objective; confirm relevant rules, timing/lead-in and finish semantics.
- [ ] Prepare and preserve a dated private plan: likely selections and durations, conditional actions, recovery opportunities, fallback, evidence bases and unknowns. Use the supplied GoldenCheetah summary as qualified prior work, not a newly verified or calibrated capacity profile.
- [ ] If stronger claims need it, obtain an explicitly supplied durable private evidence location and verify only the relevant prior-work evidence. Do not rescan the profile automatically; keep predictive claims limited if evidence is unavailable.
- [ ] Prepare the [four-source recording plan](docs/explanation/BRIDGE_AND_MULTI_RIDER_DESIGN.md#race-recording-integration): identify existing bike/Sauce recorder outputs and private destinations, approved preflight, open-ended explicit start/stop and post-race timing alignment; arrange explicit Zwift FIT and ZwiftPower inputs. Confirm present Sauce readiness/entitlement, not merely historical success. Do not build new acquisition here.
- [x] Approve and install the open-ended Sauce launcher/recorder, preserve verified backups, and pass installed non-login preflight and 132 offline Windows recorder tests; see [installation evidence and limits](docs/reference/EVIDENCE_LIBRARY.md#coach-status-pre-consolidation).
- [x] Inspect an actual Sauce capture with usable samples and a normal stop-file
  result (2026-11-07). This does not independently establish the terminal key
  mechanism or complete official race coverage.
- [ ] Reconcile exact race-opening coverage using approved FIT/Sauce/result evidence;
  retain rider-confirmed finish/cooldown separately from subsecond timing.
- [x] Match the approved November 7 FIT/Sauce/result identities, inspect coverage,
  and check an exploratory Sauce/FIT alignment on held-out data. Consume Life
  Fitness's versioned bike analysis after matching FIT, chunk-prefix and closure
  hashes; see [current evidence limits](STATUS.md#recorded-race-workflow-follow-through--2026-11-07).
- [ ] Establish acquisition-time bike/FIT alignment only if a concrete review
  question requires it. Existing receipt-window comparisons retain their limits;
  do not duplicate Life Fitness's decoder or its Reporting 11/06B backlog.
- [ ] After the race, compare the preserved plan with supported effort/tactical evidence and the supplied dated ZwiftPower result/status. Reconcile boundaries and disagreements; separate measurements, adherence and uncertain explanations. Missing sources narrow claims but do not block FIT-only review; optional video or immediate notes may help.
- [x] Retain the November 7 review, inputs/check provenance and rider-confirmed
  cooldown privately; publish only a scoped status summary here. See the review
  closeout below. No pre-race plan was supplied for that review.
- [ ] For the next planned race, preserve its pre-race plan and later assessment
  together. A completed unplanned review does not satisfy plan-versus-outcome
  assessment, and one result does not prove a strategy caused improvement.

Tool development, a maximal test and model calibration are not prerequisites for the first conditional plan. Numerical model work needs a separate justified task; do not change configured CP/FTP/W′ merely because a planning workflow uses them.

### Shared-library consumption

- [x] Document and test the explicit-path, agent-assisted FIT/ZwiftPower procedure against the approved November 5 library session, with a new local review and private provenance; see [pilot scope and limits](docs/reference/EVIDENCE_LIBRARY.md#coach-status-pre-consolidation).
- [x] Publish the separate approved Coach pilot allowlist without overwriting the
  frozen review or changing the shared session manifest; see the
  [local-library follow-through](#local-evidence-library-follow-through).

This pilot does not implement a maintained review command, select the application runtime or close the synthetic-validation gates below.

### Local evidence-library follow-through

- [x] Verify current home-backup inclusion and recovery (2026-11-07): snapshot
  `3a0451e2` restored all 344 current FitnessData files into fresh ext4 staging,
  with matching SHA-256 and exact file set. This qualifies local recovery only,
  not an independent external replica. No OneDrive sync/pinning work is required.
- [x] Publish the approved Finder (19-file) and Coach (8-file) pilot allowlists
  under the current local library root, verify source/destination hashes and retain
  separate receipts (2026-11-07). Root library navigation links the new runs;
  frozen session indexes and original proposals remain unchanged.
- [x] Inspect Fitness Bridge recording support: its production bridge has no
  maintained recorder/output-path option to configure (2026-11-07). Do not build
  one implicitly or treat synthetic fixtures/private trial evidence as a recorder.
- [x] Select host-local source/collector paths for approved manual collection and
  exercise missing-files-only transfers, with stopped-session and checksum checks
  (2026-11-07). Private machine/session details stay with the library evidence.
- [ ] Retain a repeatable manual collection receipt/conflict policy, explicitly
  handle the retained interrupted-transfer temporary file, and verify new inputs
  in the existing backup/recovery process. Scheduling remains optional/deferred;
  no sync service is implied by successful manual transfers.
- [x] Publish Life Fitness direct-host and `bikectl` native-home defaults with
  existing legacy/binary lifecycle semantics (`c47b60e`, 2026-11-07), including
  isolated-path tests and local recording/sync guidance.
- [x] Reconcile the Life Fitness checkout/client-adoption follow-up through owning
  commits `74dfb7a` and `8fcb73d`: clean canonical checkout inspected, installation
  and subsequent normal recording/Finish documented. Physical release and general
  reliability remain outside that qualification; no live operation was repeated.
- [x] Audit the exact migration originals and supplied pilot dependencies
  (2026-11-07): all 250 originals still match inventory hashes; five pilot evidence
  files retain historical path references. Preserve these sources and frozen paths.
  This bounded audit does not prove every consumer portable; no deletion or source
  retirement is approved, and the obsolete Coach checkout stays archived.

### November 7 review closeout

- [x] Publish the approved 22 final review/source/check/index artifacts plus receipt,
  including rider-confirmed cooldown and owning bike reports; synchronize all 23
  files with matching SHA-256 hashes, without overwrite/deletion (2026-11-07).
  See [publication evidence](STATUS.md#recorded-race-workflow-follow-through--2026-11-07).
- [ ] Resolve the tactical context around disappearance of positive source draft;
  observations alone do not establish a group split or causal pacing mistake.
- [ ] Evaluate a supplied frozen prediction if available; otherwise explicitly
  label an earlier-only replay retrospective. Do not import the result or tune
  the active estimator implicitly.

### Supporting ride-review implementation — bounded command, acceptance pending

Contract: [FIRST_RIDE_REVIEW.md](docs/explanation/FIRST_RIDE_REVIEW.md).

The initial approved-path intake, field/time inspection and exploratory
recommendations preceded the maintained command. See the
[pre-consolidation evidence limits](docs/reference/EVIDENCE_LIBRARY.md#coach-status-pre-consolidation)
and the [maintained command qualification](STATUS.md#maintained-fit-interval-command--2026-11-07).
Neither establishes full first-review acceptance.

- [x] Select Python/uv with pinned fitdecode for a narrow read-only FIT review
  command, leaving Rust finder/JavaScript evaluator unchanged. Dependency/runtime
  declarations are not installed or mechanically enforced by this decision.
- [x] PS-E1: implement the read-only FIT intake/explicit-interval command in
  `tools/analysis/ride_review/review.py` with synthetic `tests/ride_review/`.
  Power/HR/cadence/work, explicit coverage, units, missing/zero, duplicate fields,
  timer pauses, interval evidence and CLI preservation/collision checks are covered.
  Synthetic racing/cooldown and approved private FIT comparisons passed; see
  [implementation qualification](STATUS.md#maintained-fit-interval-command--2026-11-07).
  No automatic finish, sustained-best search or cross-source alignment is included.
- [x] PS-E2: align CI test/coverage commands with the tested HOME/XDG isolation
  wrapper and serial Rust harness policy; add independent FIT/JavaScript contract
  checks. Static/actionlint and local wrapper/numerical checks passed. Strict Rust
  gates remain failing as recorded in [CI closeout](STATUS.md#ci-alignment-closeout--2026-11-07);
  no GitHub workflow/coverage/upload pass is claimed. This is gate alignment,
  distinct from D2's model-boundary E2.
- [x] M: compare the approved November 7 FIT racing/cooldown intervals against
  frozen declared-policy results; means, covered duration and work match. Use the
  maintained path for new supported interval summaries. Frozen scripts/reports,
  finder APIs, formula and history remain unchanged; one FIT is not broad support.
- [ ] Retain full first-review acceptance evidence outside Git, with a safe summary
  here. The pilot's bounded review and input/check provenance, the maintained
  FIT command and its synthetic checks do not establish broader interpretive
  acceptance, automatic race boundaries, cross-source alignment or physiological
  validity.
- [x] Reproduce the maintained interval metrics with hand-derived synthetic
  expectations and frozen independent arithmetic for the approved private FIT.
  Checks cover the selected power/HR/cadence/work scope, not all future metrics.
- [x] Add synthetic positive/negative regressions for missing/zero, irregular
  sampling, gaps/pauses, duplicate/out-of-order timestamps, conflicting populated
  fields, developer-field identity and exact interval endpoints for the FIT path.

Use only explicitly approved inputs; prior approval of one file does not authorize searching personal folders, fetching account data or selecting additional activities.

### Later controlled experiments

- [ ] Select one concrete strategy question and effort constraint after the recorded-review workflow is useful.
- [ ] Agree the smallest coach-to-Fitness-Bridge input/status contract only when a live experiment needs it; do not duplicate acquisition or profile encoders.
- [ ] Qualify one native Windows client input/telemetry path, then repeat a fixed baseline with recorded settings and timing boundaries.
- [ ] Compare bounded pacing strategies; separate measured outcomes from unverified fatigue/physics assumptions.
- [ ] Distinguish fixed replay benchmarks from responsive opponents and verify actual drafting effects.
- [ ] Add a second independent native Windows client only for a concrete unanswered question. Container runners, accelerated/headless execution and mixed-version clients remain deferred.
