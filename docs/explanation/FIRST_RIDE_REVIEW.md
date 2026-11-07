# First recorded-ride review

## Deliverable

Produce a useful private review of one approved completed activity. Add a pacing plan when an upcoming event/route and sufficient rider context are supplied. No live bridge, simulator, account login or cloud service is required.

## Inputs to request

1. An explicit path to one activity outside this checkout, with permission to read it. FIT, TCX, GPX or a structured export are candidates; the extension does not guarantee usable fields.
2. The rider's question or objective, if available: pacing consistency, a difficult climb, repeated surges, recovery or another specific concern.
3. For a pre-race plan: a supplied event/route description or snapshot, expected duration/timing format and relevant effort guidance. Preserve numeric route IDs and lead-in semantics when supplied. A reliable recent threshold/effort estimate is useful but must not be fabricated from one ride.

Do not search personal directories for an activity, download account data, or assume files used by another project are approved here. A ride review can proceed without the event details; label the pre-race plan pending.

## Read-only intake

- Identify the actual format, decoder provenance and available record/session/lap fields before selecting the smallest implementation.
- Record timestamp coverage, units, missing values, duplicate/out-of-order records, pauses, sampling intervals and elapsed versus moving time where supported.
- Inspect power, cadence, heart rate, speed, altitude and position independently. Missing power means no power-based analysis; HR alone does not recover watts.
- Keep raw bytes unchanged. Keep input paths, file hashes, private metrics, coordinates and the generated report outside Git. Use synthetic fixtures for published tests.

For a race with multiple approved sources, use the [race recording integration plan](BRIDGE_AND_MULTI_RIDER_DESIGN.md#race-recording-integration) for bike telemetry, Zwift FIT, Sauce and ZwiftPower identity, timing, coverage and disagreement handling. Do not require those extra sources for a useful FIT-only review.

## Boundary evidence

Record the basis of each phase label and boundary before comparing intervals:

| Evidence | What it establishes | What it does not establish |
|---|---|---|
| Source-reported result duration | The supplied result's timing measure | Its precise placement within another recording |
| Observed effort/context transition | A change in the recorded stream | Finish, fatigue or tactical intent by itself |
| Rider-confirmed purpose | Race/cooldown or other activity context | Subsecond official timing or sensor calibration |
| Inferred timestamp | A hypothesis under stated assumptions | Independently observed race start/finish |

Preserve rider statements with the private review. Confirmation may change the
interpretation, not the raw observations. Keep any missing opening/finish coverage
explicit; never synthesize samples or shift boundaries solely to match a result
average. Separate a recorded racing portion from a fully captured official race.

## Report

1. **Data quality:** present/missing fields, coverage, exclusions, gaps and the time basis used.
2. **Observed effort:** supported time-weighted summaries and selected sustained efforts/surges/recovery intervals, with exact interval boundaries and units.
3. **Interpretation:** what the observations support, plausible alternative explanations and what cannot be concluded.
4. **Practical takeaways:** a few concrete pacing actions tied to evidence, not an invented fatigue model or universal prescription.
5. **Optional event plan:** start/lead-in, terrain-specific effort, recovery opportunities and finish strategy, with explicit rider-capacity and event assumptions. If numerical targets lack support, give qualitative guidance or request the missing evidence.

Examine the effort timeline and relevant intervals before making recommendations from whole-ride averages. Warm-up, main effort, easier riding, renewed effort and final recovery can have different distributions; do not let their combined average alone justify a general pacing or cadence recommendation. Phase labels inferred from power/HR remain provisional interpretations, distinct from rider-confirmed purpose; the recording alone does not establish whether an earlier warm-up was excluded.

Do not equate observed peaks with maximum capacity, identify drafting from speed alone, infer tactical intent, or present a single ride as physiological model validation.

## Acceptance

- The report works with the actual approved fields; unsupported sections are explicitly omitted rather than populated with guessed values.
- Time-weighted metrics account for irregular sampling. Declare gap/interpolation and paused-time policies; do not silently fill missing measurements with zero or carry values across long gaps.
- Duration/effort windows have explicit start/end inclusion rules and adequate coverage. Show sample exclusions and reconcile totals with the selected time basis; do not silently force agreement with device summaries.
- At least representative reported metrics and intervals are independently recomputed from the same declared policy. Synthetic regressions cover missing/zero values, irregular timestamps, gaps and boundary cases once an implementation is selected.
- Every recommendation is traceable to observations or clearly labelled supplied assumptions. State uncertainty rather than promising faster races.
- No personal data or generated private report appears in the Git publication set.

## Adopted standards — 2026-11-03

The owner approved S1–S4 in documentation tranche D1, and clarified S4 and added S5–S8 in documentation tranche D2 on 2026-11-03. These are documented requirements, not evidence of a working implementation or passing checks. This contract owns S1–S4 and S6–S7; the [race-planning and review contract](PACING_AND_RACE_EXPERIMENTS.md#race-planning-and-review-standards--d2) owns S5 and S8.

- **S1 — Independent recorded review:** the activity review is useful without an event plan, bridge, live client or finder changes. Retain the deliverable and ownership boundaries above.
- **S2 — Explicit numerical semantics:** every reported metric uses declared time, coverage, units and missing-data policies. Apply the checklist below before implementation.
- **S3 — Selected examples, limited transfer:** select maintained first-party examples with matching tests for named properties. The historical [BotInput helper](../../tools/historical-coach/gymnasticon_bot_input.cjs) and [tests](../../tools/historical-coach/test_gymnasticon_bot_input.cjs) demonstrate complete-sample validation, an injected clock and exact boundary assertions. They are not a coaching architecture: do not copy radio ranges, the expiry threshold or expired-to-zero semantics into activity analysis. No coaching example exists yet; select the first justified metric implementation with its tests rather than creating a demonstration scaffold.
- **S4 — Evidence and privacy:** distinguish a requirement, an inspected check, an executed result and an accepted outcome. Keep private inputs/reports outside Git. Retained acceptance claims need a date, source checkpoint with relevant dirty-state qualification, named check/result and material limits; retain private supporting evidence only in durable private storage with a safe reference. Ignore rules are a backstop, not proof that a publication set is free of private data. Every consequential recommendation must identify its basis: observed performance, rider-supplied context, configured value, model estimate, research finding or tactical hypothesis. For research, retain source/date or version, inspected access level (full text or abstract), study type and relevant population/context, and what does and does not transfer. Do not require a citation for every routine sentence. A supplied prior-work summary is not newly verified evidence.

### S6 — Demonstrated performance is not calibrated capacity

Keep observed power-duration bests, configured CP/FTP/W′, fitted estimates and prescribed targets distinct. A numerical comparison retains the observation period/source, measurement comparability, duration and calculation policy, whether maximal intent is known, and fresh versus prior-work context where known. Unknown context stays unknown; it is not an excuse to fabricate a maximum.

Do not convert a best effort into a repeatable allowance, cross-ride consistency into within-race repeatability, low late power into proven fatigue, or rider-reported HR experience into a measured physiological threshold. CP (critical power) and FTP (functional threshold power) are related concepts, not interchangeable measurements. Qualitative planning can proceed while maximum capacity remains uncertain.

When implemented, represent observations and model parameters explicitly rather than as one unqualified capacity number. Requirement-derived negative tests should reject or clearly label unsupported conversions; they must not claim to mechanically establish physiological truth.

### S7 — Physiological models are optional, qualified tools

A model may inform a decision only within its documented assumptions and qualification limits. Mathematical correctness and individual predictive validity are separate claims. Before relying on CP/W′ balance or another physiological model, record:

- formulation/version, units, parameter values and provenance;
- fitting data and method, intended use and applicability limits;
- relevant validation and sensitivity to uncertain parameters.

Use demonstrated performance and explicit uncertainty by default when a model is unqualified. A configured W′ (the model's finite-work-above-CP parameter) is not an authoritative remaining-capacity gauge. Do not require a new maximal test merely to begin a conditional race plan. Exploratory plots are allowed when labelled and must not silently become prescriptions.

For implemented models, check calculations with independent expected values, units and boundaries. Separately assess individual usefulness against suitable efforts not merely reused to fit the model. Do not claim that a mathematically correct implementation validates recovery kinetics or predicts an individual's failure time. [Research applicability notes](PACING_AND_RACE_EXPERIMENTS.md#research-basis-and-transfer-limits) explain why these qualifications matter.

No first-party physiological-model or race-plan implementation exists. Keep the BotInput example limited to its named testing properties; select the first justified coaching calculation and its matching tests when a real planning question requires code, not a demonstration model framework.

### Implementation checklist

For the selected activity and first metrics:

1. Declare timestamp ordering, duplicate handling, elapsed/moving time and pause semantics. Preserve units, fractional precision and missing versus zero; reject or explicitly exclude unusable records rather than silently coercing them.
2. Declare sample weighting/interpolation, gap treatment, required coverage and interval endpoint inclusion. Select thresholds from the inspected data and intended metric, not an undocumented universal default.
3. Keep decoding/validation separate from metric calculation through the smallest suitable API. Calculations must consume explicitly validated records and the declared timing/coverage policy, not bypass those semantics through raw decoder fields. Select concrete types and files only after intake.
4. Independently calculate representative expected values and exclusions under that policy. Synthetic positive and negative regressions must cover genuine zero, missing power, irregular timestamps, duplicates/out-of-order records, gaps, pauses and exact interval boundaries. In particular, absent power must not become a zero-power observation or a power-based recommendation.
5. Preserve conflicting timer/elapsed summaries and timestamp spans explicitly rather than forcing agreement. Declare which basis each result uses and record discrepancies and limits.
6. Resolve repeated decoded field names explicitly. A null duplicate must not overwrite a populated value; retain source identity where fields are distinct, and reject or report conflicting populated values rather than silently choosing the last one. Add focused synthetic regressions for these cases.

The maintained FIT interval command now enforces the selected sample/interval
boundary and focused numerical/CLI regressions (bounded E1 scope). Full interpretive
review acceptance, cross-source analysis and D2's model-boundary E2 remain separate;
historical diagnostics remain historical.

## Implementation decision — adopted 2026-11-07

The owner selected **Python managed by uv, with a pinned fitdecode dependency**
for the narrow read-only FIT review tool. The inspected private run used
fitdecode 0.11.0; the maintained script now pins that version in PEP 723 metadata
and requires Python 3.11+, with matching focused tests. The finder remains Rust;
its existing JavaScript prediction evaluator is not migrated. This decision
originally selected a path only. The subsequent bounded PS-E1 implementation now
delivers [explicit FIT interval summaries](../howto/SHARED_LIBRARY_REVIEW.md#read-only-fit-interval-command),
not an automatic or physiological coaching application.

Adoption is new-work-only. Preserve historical scripts, private reports, frozen
inputs and prior interpretation versions unchanged. The first maintained tool
must use synthetic fixtures for its numerical contract, then compare declared-
policy results against an approved private FIT. Differences must be explained,
not hidden by changing timing or replacing reference results.

### Project standards PS1–PS6

These IDs supplement the existing S1–S8 contract, rather than renumbering it.
Documentation tranche D is adopted; bounded FIT interval enforcement is implemented,
while remaining enforcement and migration are separately scoped work in [Tasks](../../TASKS.md#supporting-ride-review-implementation--adopted-direction-enforcement-pending).

| ID / disposition | Adopted constraint | Enforcement status and limit |
|---|---|---|
| PS1 / retain | Preserve finder SQL ownership, pure earlier-only fitting, precise measured seconds and explicit unavailability. | Existing finder APIs/tests are selected examples, not a new full-suite qualification or authority to change the estimator. |
| PS2 / add enforcement | Raw decoding must pass through a validated record boundary before arithmetic; retain source, units, ordering, missing/zero and field-conflict semantics with an explicit timing/coverage policy. | Frozen validated records/activity/policy/intervals are implemented for the FIT command; its calculation entry rejects raw dictionaries. This guards accidental misuse, not deliberate Python runtime tampering. |
| PS3 / clarify and enforce | An analysis interval retains bounds, clock basis, coverage, observed/inferred timing and evidence for its purpose. Result duration, recorded racing portion and cooldown are not interchangeable. | Synthetic race-plus-cooldown, incomplete opening and rider-confirmation tests exercise the FIT path. Confirmation changes interpretation, not sample bytes; tests cannot prove the statement true. |
| PS4 / retain and clarify | Consume owning-project decoded evidence after source-identity checks; preserve admission, loss and clock qualifications. | Human review plus a small manifest check is sufficient initially. Do not create another bike decoder or a speculative shared schema. |
| PS5 / clarify | A final review identifies inputs, calculation/decoder version, numerical policy, checks and reproduction steps. New outputs must not overwrite existing evidence. | Actual CLI input-preservation/collision tests and late-collision/input-change tests cover the FIT command. Exclusive creation is not atomic multi-file publication, conflict resolution or backup. |
| PS6 / align enforcement | Executable gates should follow documented state isolation/concurrency and include the maintained non-Rust contract tests. | CI now uses the tested isolation wrapper and a separate FIT/JavaScript job. Rust gate failures remain explicit; no broad suppression or remote clean-CI claim follows. |

Follow the [selected examples and their limits](../code-truth/PATTERNS.md#selected-first-party-examples).
The maintained FIT interval calculation and matching tests are the selected bounded
example; source validation is not physiological qualification. The private run is
requirements evidence, not code to promote wholesale. Public mutable history/
training structs do not demonstrate construction-time provenance enforcement.

### Tranches and explicit exclusions

- **D — documentation (adopted):** this contract, the shared-library procedure,
  selected examples and affected status/queue entries. No application changes.
- **PS-E1 — bounded FIT enforcement (implemented):** `tools/analysis/ride_review/`
  and synthetic `tests/ride_review/`, with script-pinned dependency/runtime metadata.
  One read-only FIT intake and explicit-interval summary path; no framework or
  automatic race detection. Additional metrics or sources need their own checks.
- **PS-E2 — gate alignment (implemented, remote execution unverified):**
  `.github/workflows/ci.yml` and `docs/howto/TESTING_GUIDE.md` use the shared
  `scripts/validation/isolated-state.sh`, covered by synthetic shell checks.
  FIT/JavaScript checks run independently of known failing Rust gates. This PS-E2
  is distinct from D2's observation/model-boundary E2; live-service, lint and
  external-upload limits remain explicit.
- **M — bounded adoption (exercised):** the November 7 approved FIT's supplied
  racing/cooldown intervals match the frozen declared-policy means and work.
  This is one input qualification, not universal FIT support. New reviews use the
  maintained path where applicable; no frozen report or historical code rewrite.

Acquisition, synchronization, application-database import, physical calibration,
physiological models and finder API/formula migrations are outside this tool.
Hand off qualified observations to the [before-and-after workflow](PACING_AND_RACE_EXPERIMENTS.md#s8--preserve-the-plan-before-evaluating-the-outcome).
A reusable tool is not a prerequisite for a conditional plan.

The phase-aware interpretation, conflicting-time preservation and repeated-field
rules adopted on 2026-11-03 remain in force. November 7 adoption clarifies the
implementation direction; it does not retroactively qualify exploratory checks
as maintained enforcement or full first-review acceptance.
