# Zwift Racing project instructions

## Working root and scope

Run commands and Pi sessions from `/home/jack/git/zwift-racing`, the canonical checkout root. The combined finder/planning/review project retains the `zwift-race-finder` package, executable and state paths. Use `--bin zwift-race-finder` for the main CLI through Cargo. See the [README](README.md) for usage and [OCR setup](tools/ocr/SETUP_GUIDE.md) for optional feature, native library and model prerequisites.

## Commands and validation

Run focused tests first, then the default-feature suite when its network/data prerequisites are appropriate:

```bash
bash scripts/validation/isolated-state.sh cargo test -- --test-threads=1
```

Use the wrapper for tests that can write application state: it isolates HOME/XDG, retains Cargo/Rustup homes, removes inherited ZwiftPower credentials and runs the Rust harness serially. CLI subprocess tests isolate their own environment but several still call the live Zwift API. See the [testing guide](docs/howto/TESTING_GUIDE.md) for focused commands and the [test boundary reference](docs/reference/TEST_SUITE_SUMMARY.md) for what each qualifies.

CI also specifies `cargo fmt -- --check` and `cargo clippy -- -D warnings`; do not auto-format unrelated changes. For documentation-only edits, check changed links, command/flag contracts and `git diff --check`; live searches and a full suite are not required. Do not run deployment, privileged setup or real-data imports merely to validate docs.

## Boundaries

- For any duration-formula change, run the [accuracy regression](docs/howto/TESTING_GUIDE.md#run-the-accuracy-regression), `cargo test --lib test_race_predictions_accuracy -- --nocapture`, before and after on the same approved populated dataset, without inherited credentials, and report MAE. Zero usable comparisons do not qualify accuracy. This is the retained legacy category formula check, not qualification of the experimental personal estimator.
- Use `route_id` (`u32`) as route identity. Route names are display and fallback data, not identifiers; IDs can exceed `i32`.
- Route metadata comes only from selected client cache/extracted client XML; fresh databases have no route seeds. Keep client exports outside Git.
- Historical Racing Score is optional; never infer it from category, current score or other rankings. Preserve measured seconds and event distance/laps separately from base route metadata.
- Never commit credentials or personal rider data, including ZwiftPower session/profile values, Strava tokens, and private race exports.
- Do not modify `archive/`; it contains historical records. Review generated snapshots/golden data and proptest regression files rather than blindly replacing them.
- Back up the database before applying imports/schema upgrades; follow [client route import](docs/howto/CLIENT_ROUTE_DATA.md) and [history import](docs/howto/ZWIFTPOWER_EXPORT_STEPS.md). Client-route `--dry-run` may initialize/migrate the database; measured-history `--dry-run` uses an in-memory copy and leaves the target unchanged.
- Normal searches call the live API; both searches and unknown-route inspection can initialize or migrate SQLite. `--help` exits before that work.
- Preserve the active estimator unless explicitly changing it: fixed time first; supported ordinary races use earlier personal same-route pace or distance/ascent fitting; unsupported personal estimates remain unknown and are excluded from duration matches; do not substitute category speed/elevation. Score selects subgroup geometry, not personal pace. Keep chronological cutoff, source/rider boundaries and experimental accuracy qualification. See `docs/reference/ALGORITHMS.md`.

## Architecture and gotchas

Before substantive changes, read the applicable constraints in [Architecture](docs/reference/ARCHITECTURE.md) and [Algorithms](docs/reference/ALGORITHMS.md), then the relevant [code-truth map](docs/code-truth/README.md). Follow the [selected first-party examples and matching tests](docs/code-truth/PATTERNS.md#selected-first-party-examples) for adapters, pure fitting, estimate consistency and safe imports. These examples cover named patterns, not blanket approval of existing code. Surface a mismatch and propose the smallest justified alternative rather than forcing an abstraction.

- Schema evolution and application SQL belong to `src/database.rs` and its `src/database_history.rs` child. Route lookup prefers direct IDs before aliases.
- Add one known lead-in for subgroup lap-count and route-only geometry, never for an explicit event or subgroup total distance.
- Secrets come only from environment variables. Optional ZwiftPower lookup can run even with `--zwift-score`; see [configuration](docs/reference/CONFIGURATION.md).
- Time trials need a declared duration; the personal estimator is for ordinary races.

## Planning and review

Before substantive coaching work, read the [first-review contract](docs/explanation/FIRST_RIDE_REVIEW.md), including adopted evidence/capacity standards and the implementation checklist. For pacing or before/after review, also read the [planning standards](docs/explanation/PACING_AND_RACE_EXPERIMENTS.md#race-planning-and-review-standards--d2). Interpretation remains agent-assisted; the maintained read-only FIT interval command and focused tests are documented in [shared-library review](docs/howto/SHARED_LIBRARY_REVIEW.md#read-only-fit-interval-command). Do not turn historical diagnostics or private one-off scripts into an application implicitly.

Keep observations, configured/modelled capacity, research and tactical hypotheses distinct. Preserve approved input provenance, missing versus zero, timing/coverage and fractional precision. Select the first justified coaching calculation and matching tests when needed. The [historical helper](tools/historical-coach/gymnasticon_bot_input.cjs) and [tests](tools/historical-coach/test_gymnasticon_bot_input.cjs) demonstrate only complete-sample validation, injected clocks and boundary checks, not radio ranges or expiry-to-zero semantics for activity analysis.

Fitness Bridge owns sensor acquisition, transformation and BLE/ANT+ output; Life Fitness owns hardware and physical control. Recorded review must work without either. Do not run virtual sensor output against public competitive events. Historical diagnostic changes use the radio-free checks in [their guide](tools/historical-coach/README.md); device access, live launches and account use remain separately controlled. Shared-library reviews follow the [explicit-path procedure](docs/howto/SHARED_LIBRARY_REVIEW.md); do not search personal directories or publish private outputs implicitly.

## Documentation ownership

Use the [documentation map](docs/README.md#ownership) to find the owner; keep counts and current work out of startup instructions. Verify implementation details against code and the code-truth map. Keep explanatory prose in maintained docs, not code comments; preserve executable metadata such as CLI help attributes, shebangs and tool directives.
