# /// script
# requires-python = ">=3.11"
# dependencies = ["fitdecode==0.11.0"]
# ///
import argparse
import datetime as dt
import hashlib
import importlib.metadata
import io
import json
import math
import os
import sys
from dataclasses import dataclass
from pathlib import Path

import fitdecode

VERSION = 1
UTC = dt.UTC
METRICS = {"power": "W", "heart_rate": "bpm", "cadence": "rpm"}
FIT_UNITS = {
    **METRICS,
    "power": "watts",
    "fractional_cadence": "rpm",
    "cadence256": "rpm",
}
EVIDENCE = {"observed", "rider_confirmed", "source_reported", "inferred"}


def finite(value, label):
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
    ):
        raise ValueError(f"{label} must be a finite number")
    return float(value)


def timestamp(value):
    if isinstance(value, str):
        value = dt.datetime.fromisoformat(value)
    if not isinstance(value, dt.datetime) or value.utcoffset() != dt.timedelta(0):
        raise ValueError("timestamps must be explicit UTC datetimes")
    return value.timestamp()


def utc(seconds):
    return dt.datetime.fromtimestamp(seconds, UTC).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class Sample:
    time: float
    power: float | None
    heart_rate: float | None
    cadence: float | None

    def __post_init__(self):
        finite(self.time, "sample time")
        for key in METRICS:
            value = getattr(self, key)
            if value is not None and finite(value, key) < 0:
                raise ValueError(f"{key} must be nonnegative or missing")


@dataclass(frozen=True)
class TimerEvent:
    time: float
    running: bool

    def __post_init__(self):
        finite(self.time, "timer time")
        if type(self.running) is not bool:
            raise ValueError("timer state must be boolean")


@dataclass(frozen=True)
class Activity:
    samples: tuple[Sample, ...]
    timers: tuple[TimerEvent, ...]

    def __post_init__(self):
        if (
            type(self.samples) is not tuple
            or len(self.samples) < 2
            or not all(isinstance(s, Sample) for s in self.samples)
        ):
            raise ValueError(
                "activity requires at least two validated samples in an immutable tuple"
            )
        if any(b.time <= a.time for a, b in zip(self.samples, self.samples[1:])):
            raise ValueError("duplicate or out-of-order record timestamps")
        if type(self.timers) is not tuple or not all(
            isinstance(e, TimerEvent) for e in self.timers
        ):
            raise ValueError(
                "activity requires validated timer events in an immutable tuple"
            )
        running = False
        previous = -math.inf
        for event in self.timers:
            if event.time < previous or event.running == running:
                raise ValueError(
                    "out-of-order or contradictory timer events; first event must start"
                )
            previous, running = event.time, event.running


@dataclass(frozen=True)
class Policy:
    max_gap_seconds: float

    def __post_init__(self):
        if finite(self.max_gap_seconds, "max gap seconds") <= 0:
            raise ValueError("max gap seconds must be positive")


@dataclass(frozen=True)
class Interval:
    name: str
    start: float
    end: float
    purpose: str
    purpose_evidence: str
    timing_evidence: str
    note: str

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("interval name must not be blank")
        if finite(self.end, "interval end") <= finite(self.start, "interval start"):
            raise ValueError("interval end must follow start")
        if self.purpose not in {"race", "cooldown", "warmup", "other"}:
            raise ValueError("unsupported interval purpose")
        if (
            self.purpose_evidence not in EVIDENCE
            or self.timing_evidence not in EVIDENCE
        ):
            raise ValueError("unsupported interval evidence label")
        if not isinstance(self.note, str) or not self.note.strip():
            raise ValueError("interval evidence note must not be blank")


def resolve_fields(fields):
    result = {}
    units = {}
    for field in fields:
        name, value = field.name, field.value
        if field.field_def is not None and field.field_def.is_dev:
            if name in FIT_UNITS or name in {"timestamp", "event", "event_type"}:
                raise ValueError(f"developer field cannot supply standard {name}")
            name = f"developer:{field.field_def.dev_data_index}:{field.def_num}:{name}"
        if name in FIT_UNITS and value is not None and field.units != FIT_UNITS[name]:
            raise ValueError(f"{name}: expected {FIT_UNITS[name]}, got {field.units}")
        if (
            name in result
            and value is not None
            and result[name] is not None
            and (result[name] != value or units[name] != field.units)
        ):
            raise ValueError(f"conflicting populated field: {name}")
        if value is not None or name not in result:
            result[name], units[name] = value, field.units
    return result


def resolve_cadence(values):
    cadence = values.get("cadence")
    fraction = values.get("fractional_cadence")
    precise = values.get("cadence256")
    for name, value in (
        ("cadence", cadence),
        ("fractional_cadence", fraction),
        ("cadence256", precise),
    ):
        if value is not None and finite(value, name) < 0:
            raise ValueError(f"{name} must be nonnegative")
    if fraction is not None:
        if cadence is None or fraction >= 1:
            raise ValueError(
                "fractional cadence requires base cadence and a fraction below 1 rpm"
            )
        combined = cadence + fraction
    else:
        combined = cadence
    if precise is None:
        return combined
    if combined is not None:
        agrees = (
            precise == combined
            if fraction is not None
            else math.floor(precise) == cadence
        )
        if not agrees:
            raise ValueError("conflicting standard cadence representations")
    return precise


def decode(data):
    samples, timers, summaries = [], [], []
    with fitdecode.FitReader(
        io.BytesIO(data),
        check_crc=fitdecode.CrcCheck.RAISE,
        error_handling=fitdecode.ErrorHandling.RAISE,
    ) as reader:
        for message in reader:
            if not isinstance(message, fitdecode.FitDataMessage):
                continue
            if message.name not in {"record", "event", "session", "lap", "activity"}:
                continue
            values = resolve_fields(message.fields)
            if message.name == "record":
                samples.append(
                    Sample(
                        timestamp(values.get("timestamp")),
                        values.get("power"),
                        values.get("heart_rate"),
                        resolve_cadence(values),
                    )
                )
            elif message.name == "event" and values.get("event") == "timer":
                kind = values.get("event_type")
                if kind not in {
                    "start",
                    "stop",
                    "stop_all",
                    "stop_disable",
                    "stop_disable_all",
                }:
                    raise ValueError(f"unsupported timer event: {kind}")
                timers.append(
                    TimerEvent(timestamp(values.get("timestamp")), kind == "start")
                )
            elif message.name in {"session", "lap", "activity"}:
                summaries.append(
                    {
                        "message": message.name,
                        "values": {
                            k: values[k]
                            for k in (
                                "timestamp",
                                "start_time",
                                "total_elapsed_time",
                                "total_timer_time",
                                "total_distance",
                                "avg_power",
                                "avg_heart_rate",
                                "avg_cadence",
                            )
                            if k in values
                        },
                    }
                )
    return Activity(tuple(samples), tuple(timers)), summaries


def load_intervals(data):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"duplicate interval JSON key: {key}")
            result[key] = value
        return result

    rows = json.loads(data, object_pairs_hook=pairs)
    if not isinstance(rows, list) or not rows:
        raise ValueError("interval specification must be a nonempty array")
    intervals = []
    keys = {
        "name",
        "start_utc",
        "end_utc",
        "purpose",
        "purpose_evidence",
        "timing_evidence",
        "note",
    }
    for row in rows:
        if not isinstance(row, dict) or set(row) != keys:
            raise ValueError(f"each interval must contain exactly: {sorted(keys)}")
        intervals.append(
            Interval(
                row["name"],
                timestamp(row["start_utc"]),
                timestamp(row["end_utc"]),
                row["purpose"],
                row["purpose_evidence"],
                row["timing_evidence"],
                row["note"],
            )
        )
    if len({i.name for i in intervals}) != len(intervals):
        raise ValueError("interval names must be unique")
    return tuple(intervals)


def running_seconds(activity, start, end):
    if not activity.timers:
        return end - start
    running, cursor, total = False, start, 0.0
    for event in activity.timers:
        if event.time <= start:
            running = event.running
        elif event.time < end:
            if running:
                total += event.time - cursor
            cursor, running = event.time, event.running
        else:
            break
    return total + (end - cursor if running else 0)


def summarize(activity, interval, policy):
    if (
        not isinstance(activity, Activity)
        or not isinstance(interval, Interval)
        or not isinstance(policy, Policy)
    ):
        raise TypeError("summarize requires validated Activity, Interval and Policy")
    elapsed = interval.end - interval.start
    result = {
        "name": interval.name,
        "start_utc": utc(interval.start),
        "end_utc": utc(interval.end),
        "clock_basis": "FIT UTC",
        "purpose": interval.purpose,
        "purpose_evidence": interval.purpose_evidence,
        "timing_evidence": interval.timing_evidence,
        "note": interval.note,
        "elapsed_seconds": elapsed,
    }
    covered = {k: 0.0 for k in METRICS}
    integrals = {k: 0.0 for k in METRICS}
    outside = elapsed - max(
        0,
        min(interval.end, activity.samples[-1].time)
        - max(interval.start, activity.samples[0].time),
    )
    paused = gaps = supported = 0.0
    for sample, following in zip(activity.samples, activity.samples[1:]):
        start, end = max(interval.start, sample.time), min(interval.end, following.time)
        if end <= start:
            continue
        active = running_seconds(activity, start, end)
        paused += end - start - active
        if following.time - sample.time > policy.max_gap_seconds:
            gaps += active
            continue
        supported += active
        for key in METRICS:
            value = getattr(sample, key)
            if value is not None:
                covered[key] += active
                integrals[key] += active * value
    result.update(
        outside_recorded_span_seconds=outside,
        paused_seconds=paused,
        gap_seconds=gaps,
        supported_seconds=supported,
    )
    result["metrics"] = {
        key: {
            "unit": METRICS[key],
            "mean": integrals[key] / covered[key] if covered[key] else None,
            "covered_seconds": covered[key],
            "coverage_fraction": covered[key] / elapsed,
            "missing_on_supported_seconds": supported - covered[key],
        }
        for key in METRICS
    }
    result["recorded_work_kj"] = integrals["power"] / 1000 if covered["power"] else None
    return result


def json_default(value):
    if isinstance(value, dt.datetime):
        return value.isoformat()
    raise TypeError(f"unsupported report value: {type(value).__name__}")


def run(fit, specification, output, policy):
    if output.exists() or output.is_symlink():
        raise ValueError("output already exists; choose a new private path")
    data, spec = fit.read_bytes(), specification.read_bytes()
    activity, summaries = decode(data)
    intervals = load_intervals(spec)
    report = {
        "schema_version": VERSION,
        "input": {"path": str(fit.resolve()), "sha256": digest(data)},
        "interval_specification": {
            "path": str(specification.resolve()),
            "sha256": digest(spec),
        },
        "implementation": {
            "source_sha256": digest(Path(__file__).read_bytes()),
            "python": sys.version,
            "fitdecode": importlib.metadata.version("fitdecode"),
        },
        "policy": {
            "weighting": "left hold [sample,next); no final extrapolation",
            "max_gap_seconds": policy.max_gap_seconds,
            "missing": "excluded independently; zero retained",
            "cadence": "standard cadence plus fractional_cadence or cadence256; reject conflicts, integer-only base may match truncated cadence256",
            "timer": "explicit start/stop intervals"
            if activity.timers
            else "no timer events: elapsed observed intervals assumed active",
            "exclusion_order": "outside span, paused, active gap, per-field missing",
            "overlapping_intervals": "reported independently; never sum overlapping totals",
            "race_boundary": "supplied labels, not automatically detected or independently verified",
        },
        "quality": {
            "records": len(activity.samples),
            "first_utc": utc(activity.samples[0].time),
            "last_utc": utc(activity.samples[-1].time),
            "timestamp_span_seconds": activity.samples[-1].time
            - activity.samples[0].time,
            "timer_events": len(activity.timers),
            "max_sample_interval_seconds": max(
                b.time - a.time for a, b in zip(activity.samples, activity.samples[1:])
            ),
            "missing_records": {
                k: sum(getattr(s, k) is None for s in activity.samples) for k in METRICS
            },
            "zero_records": {
                k: sum(getattr(s, k) == 0 for s in activity.samples) for k in METRICS
            },
        },
        "source_summaries": summaries,
        "intervals": [summarize(activity, i, policy) for i in intervals],
    }
    encoded = (
        json.dumps(report, indent=2, default=json_default, allow_nan=False) + "\n"
    ).encode()
    if fit.read_bytes() != data or specification.read_bytes() != spec:
        raise ValueError("input changed during review; no output published")
    fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(encoded)
    return report


def main():
    parser = argparse.ArgumentParser(
        description="Read-only FIT interval summaries; new private JSON output, no race detection or database writes."
    )
    parser.add_argument("--fit", required=True, type=Path)
    parser.add_argument("--intervals", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--max-gap-seconds", required=True, type=float)
    args = parser.parse_args()
    try:
        report = run(
            args.fit, args.intervals, args.output, Policy(args.max_gap_seconds)
        )
    except (ValueError, TypeError, OSError, fitdecode.FitError) as error:
        parser.exit(2, f"review: {error}\n")
    print(f"Wrote {len(report['intervals'])} interval summaries to {args.output}")


if __name__ == "__main__":
    main()
