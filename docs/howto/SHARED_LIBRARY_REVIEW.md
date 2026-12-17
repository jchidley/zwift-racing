# Review an approved shared-library session

## Scope

Interpretive review is agent-assisted. A maintained read-only FIT interval command
now supplies the bounded numerical summaries described below; it is not a coaching
or automatic race-detection application. Follow the
[first-review contract](../explanation/FIRST_RIDE_REVIEW.md) and
[pacing/review standards](../explanation/PACING_AND_RACE_EXPERIMENTS.md#race-planning-and-review-standards--d2).
The FIT command uses Python 3.11+ through uv and pinned fitdecode 0.11.0 under the
[adopted implementation decision](../explanation/FIRST_RIDE_REVIEW.md#implementation-decision--adopted-2026-11-07).
Its synthetic suite qualifies interval arithmetic and CLI preservation, not
physiological interpretation or every FIT producer. Frozen scripts remain evidence.

The FitnessData root README owns the central directory convention. Supply its
machine-local path explicitly: `$HOME/FitnessData` (`/home/jack/FitnessData`) on
this machine, not OneDrive. No cross-project `FITNESS_DATA_ROOT` setting is
implemented. The [evidence library index](../reference/EVIDENCE_LIBRARY.md)
locates the completed original pilot and its run-specific calculation evidence.

## Procedure

1. Confirm the explicit approved activity/result paths, session index and review
   question. Inspect the selected synchronized library/session records before
   requesting another upload; synchronization does not imply that every source is
   present or finalized. Restrict discovery to those approved locations. Do not
   search unrelated personal folders or fetch account data implicitly.
2. Read the session index as navigation, not a machine-readable API. Verify
   selected input hashes against its evidence records before analysis; stop on
   missing bytes or mismatches. An old migration receipt is not a current hash.
3. Create a fresh local output directory on Linux/WSL ext4, outside Git. Read
   approved inputs directly from the library, or use verified local copies where
   processing needs stable offline inputs. Keep caches/intermediates local.
4. Inspect actual fields, units, timing, gaps, missing versus zero, duplicate
   names and timer metadata before selecting the smallest justified calculation.
5. Where another project owns decoding, inspect its versioned report, admission
   rules and timing basis; verify its input hashes against the selected local
   files. Consume its qualified results rather than creating a competing reader.
   Report checks inspected separately from checks rerun. Receipt-time agreement
   is not acquisition synchronization; excluded rows remain excluded.
6. Retain calculation source, decoder versions, exact input identities, declared
   weighting/coverage/interval policies and independent arithmetic checks in
   private run evidence. Include exact reproduction steps and dependency versions;
   run regeneration in a fresh working directory, never in a published snapshot.
   No output may replace an input or existing evidence. Check actual CLI side
   effects when a maintained command is implemented. Do not execute historical
   analysis just because it exists.
7. Produce a new local review. Preserve activity-versus-race timing ambiguity,
   result precision/status, and observation-versus-capacity/tactical distinctions.
   Missing Sauce, bike telemetry or a plan narrows claims; it does not block a
   useful FIT/results review. Where prior evidence overlaps, compare deterministic
   results with the frozen evidence and explain scope/policy differences rather
   than forcing equality. Recheck input hashes after processing.
8. Propose an exact new library destination and finalized artifact list before
   publication. Do not overwrite prior evidence or edit a shared session index
   implicitly. Verify destination hashes and retain original local evidence.

## Race closeout sequence

Stop each recorder using its owner's normal procedure, then check closure and
source health separately. Collect only approved files; distinguish an active or
partial capture from a finalized session. Verify transfer hashes and retain the
originals. A clean close or matching hash does not prove complete acquisition.

Obtain the dated result export and brief rider notes: objective, finish/cooldown,
any warm-up, decisive moments and device problems. Match rider/event identity
before interpreting intervals. Keep result duration, recorded activity span,
recorder lifetime and race-boundary evidence separate. Review does not require
an application-database import; imports retain their own backup/preview procedure.

A session index should link inputs, the current review, rider-confirmed context
and source/check provenance. Publish only the approved final artifact list;
preserve superseded work without leaving several competing current reports.
Synchronization and backup/restore qualification are separate follow-through.

## Read-only FIT interval command

Use Bash from the checkout root. Requires uv; it manages Python 3.11+ and the
script's pinned fitdecode dependency (first run may download them). Inputs stay
unchanged; the command writes one new private JSON file, not a library publication
or database import. Choose an existing private output directory outside Git.
Existing output files, symlinks and input aliases are refused. A write failure can
leave an incomplete new file; no multi-file atomicity or backup is promised.

Supply a JSON array describing explicit UTC intervals. This synthetic example
illustrates the exact required keys; replace its times and notes with approved
activity context, not guessed official boundaries:

```json
[
  {
    "name": "recorded racing portion",
    "start_utc": "2026-01-01T12:00:00Z",
    "end_utc": "2026-01-01T12:40:00Z",
    "purpose": "race",
    "purpose_evidence": "rider_confirmed",
    "timing_evidence": "observed",
    "note": "Purpose confirmed by rider; sampled transition is not official subsecond timing."
  },
  {
    "name": "cooldown",
    "start_utc": "2026-01-01T12:40:00Z",
    "end_utc": "2026-01-01T12:50:00Z",
    "purpose": "cooldown",
    "purpose_evidence": "rider_confirmed",
    "timing_evidence": "observed",
    "note": "Rider-confirmed easier riding after finish."
  }
]
```

Purposes are `race`, `cooldown`, `warmup`, `other`. Evidence labels are `observed`,
`rider_confirmed`, `source_reported`, `inferred`; a nonblank note is required.
Purpose confirmation does not upgrade timestamp precision. Names must be unique;
unknown/duplicate JSON keys are errors. Overlapping intervals are permitted and
reported independently, never silently summed into total race time.

```bash
uv run tools/analysis/ride_review/review.py \
  --fit /absolute/private/activity.fit \
  --intervals /absolute/private/intervals.json \
  --output /absolute/private/new-summary.json \
  --max-gap-seconds 2
```

Select the maximum supported gap from inspected sampling and the intended metric;
`2` is an example for a near-one-second recording, not a universal default.
Success prints the interval count and output path. The report contains input/spec
hashes, decoder/Python/source versions, field quality, original timing summaries,
explicit interval evidence, power/HR/cadence means and covered recorded work.

Numerical policy is left hold on `[sample,next sample)`, clipped to each requested
interval; no extrapolation beyond the final record. Whole adjacent intervals above
the chosen gap limit are excluded, not partially filled. Explicit FIT timer stops
exclude paused time; if no timer events exist, observed elapsed intervals are
assumed active and the report says so. Contradictory/out-of-order timer events and
unsupported timer types fail rather than guessing. Records must be strictly ordered;
missing values remain missing and genuine zero remains included. Negative/nonfinite
selected measurements and conflicting populated duplicate fields fail validation.
CRC and decoder parsing errors fail closed. A null duplicate cannot erase a
populated value. Standard cadence includes `fractional_cadence` when present, or
uses `cadence256`; conflicting precise representations fail. An integer-only
cadence may match the truncated `cadence256` value without discarding its fraction.
An orphan/out-of-range fractional field is rejected, not silently ignored.

Coverage exclusions are disjoint: outside record span, paused time, active long
gaps, then per-field missing values. Reported means use covered seconds, not total
requested duration; inspect each coverage fraction before interpreting them. Empty
power coverage produces null mean/work, not zero. Timer/elapsed summaries remain
source reports even when inconsistent with the record span. No automatic finish,
moving-time, power-duration best, source alignment or physiological estimate is
implemented by this command.

See [focused validation](TESTING_GUIDE.md#fit-interval-review) and the
[selected example](../code-truth/PATTERNS.md#selected-first-party-examples).

## Explicit input selection

From the combined checkout in Bash, use the current local library and replace
the activity/result placeholders with the approved selections. This creates only
a fresh local working directory; it is not a review or a decoder invocation:

```bash
library="$HOME/FitnessData"
fit="$library/<approved-activity-relative-path>"
results="$library/<approved-results-relative-path>"
work="$HOME/.local/share/zwift-race-finder/reviews"
mkdir -p "$work"
out=$(mktemp -d "$work/run-XXXXXXXX")
sha256sum "$fit" "$results"
```

Compare hashes with the selected evidence records, then supply `$fit`, `$results`
and `$out` to the reviewing agent. Choose any parser only after field inspection;
use uv-managed Python if Python is selected. Use the maintained interval command above for its supported metrics. No generic
invocation of a historical private calculation is supported here.

## Boundaries and remaining work

Fitness Bridge owns acquisition, transformations and BLE/ANT+ output; Life Fitness
owns hardware/control. No live recorder location, device or account is changed by
this procedure. Existing Coach-named evidence directories remain valid; do not
rename frozen paths to match the combined repository name.

Completed reviews belong in the library; working state remains local. Local
readability and checksum agreement do not establish independent backup/restore
coverage, race boundaries, calibration or physiological validity. The bounded
tooling and its synthetic checks are implemented; full first-review acceptance
remains open in [TASKS.md](../../TASKS.md#supporting-ride-review-implementation--bounded-command-acceptance-pending).
