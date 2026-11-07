import datetime as dt
import importlib.util
import json
import math
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/analysis/ride_review/review.py"
spec = importlib.util.spec_from_file_location("ride_review", SCRIPT)
r = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r
spec.loader.exec_module(r)
BASE = dt.datetime(2026, 1, 1, tzinfo=dt.UTC).timestamp()
FIT_BASE = int(BASE - dt.datetime(1989, 12, 31, tzinfo=dt.UTC).timestamp())


def crc(data):
    result = 0
    for byte in data:
        result ^= byte
        for _ in range(8):
            result = (result >> 1) ^ (0xA001 if result & 1 else 0)
    return result


def definition(local, global_number, fields):
    return (
        bytes([0x40 | local, 0, 0])
        + struct.pack("<HB", global_number, len(fields))
        + bytes(x for field in fields for x in field)
    )


def fit_bytes(samples, timers=(), elapsed=10, timer=11):
    data = definition(0, 20, [(253, 4, 0x86), (7, 2, 0x84), (3, 1, 2), (4, 1, 2)])
    data += definition(1, 21, [(253, 4, 0x86), (0, 1, 0), (1, 1, 0)])
    data += definition(2, 18, [(7, 4, 0x86), (8, 4, 0x86)])
    for second, power, hr, cadence in samples:
        data += bytes([0]) + struct.pack(
            "<IHBB",
            FIT_BASE + second,
            65535 if power is None else power,
            255 if hr is None else hr,
            255 if cadence is None else cadence,
        )
    for second, kind in timers:
        data += bytes([1]) + struct.pack("<IBB", FIT_BASE + second, 0, kind)
    data += bytes([2]) + struct.pack("<II", elapsed * 1000, timer * 1000)
    header = struct.pack("<BBHI4s", 14, 0x10, 100, len(data), b".FIT")
    header += struct.pack("<H", crc(header))
    body = header + data
    return body + struct.pack("<H", crc(body))


def sample(t, power, hr=120, cadence=60):
    return r.Sample(t, power, hr, cadence)


def interval(a, b, name="race", purpose="race", evidence="observed"):
    return r.Interval(
        name,
        a,
        b,
        purpose,
        evidence,
        "inferred",
        "Synthetic boundary, not official timing",
    )


def field(name, value, units=None):
    return SimpleNamespace(name=name, value=value, units=units, field_def=None)


class NumericalTests(unittest.TestCase):
    def test_race_and_cooldown_are_separate(self):
        activity = r.Activity(
            tuple(sample(i, 200 if i < 6 else 50) for i in range(11)), ()
        )
        race = r.summarize(activity, interval(0, 6), r.Policy(1))
        cool = r.summarize(
            activity,
            interval(6, 10, "cooldown", "cooldown", "rider_confirmed"),
            r.Policy(1),
        )
        whole = r.summarize(activity, interval(0, 10, "whole", "other"), r.Policy(1))
        self.assertEqual(race["metrics"]["power"]["mean"], 200)
        self.assertEqual(cool["metrics"]["power"]["mean"], 50)
        self.assertEqual(whole["metrics"]["power"]["mean"], 140)
        self.assertEqual(
            race["recorded_work_kj"] + cool["recorded_work_kj"],
            whole["recorded_work_kj"],
        )

    def test_irregular_missing_zero_gap_fractional_bounds(self):
        activity = r.Activity(
            (
                sample(0, 0),
                sample(1, None),
                sample(2.5, 10),
                sample(4, 20),
                sample(8, 30),
            ),
            (),
        )
        result = r.summarize(activity, interval(0, 8), r.Policy(2))
        p = result["metrics"]["power"]
        self.assertEqual(p["mean"], 6)
        self.assertEqual(p["covered_seconds"], 2.5)
        self.assertEqual(p["missing_on_supported_seconds"], 1.5)
        self.assertEqual(result["gap_seconds"], 4)
        self.assertEqual(result["recorded_work_kj"], 0.015)
        self.assertEqual(
            r.summarize(activity, interval(2.75, 3.75), r.Policy(2))["metrics"][
                "power"
            ]["mean"],
            10,
        )

    def test_exclusion_categories_reconcile(self):
        a = r.Activity(
            (sample(1, None), sample(2, 100), sample(6, 200)),
            (r.TimerEvent(1, True), r.TimerEvent(3, False), r.TimerEvent(5, True)),
        )
        v = r.summarize(a, interval(0, 8), r.Policy(2))
        self.assertEqual(v["outside_recorded_span_seconds"], 3)
        self.assertEqual(v["paused_seconds"], 2)
        self.assertEqual(v["gap_seconds"], 2)
        self.assertEqual(v["supported_seconds"], 1)
        self.assertEqual(
            sum(
                v[k]
                for k in [
                    "outside_recorded_span_seconds",
                    "paused_seconds",
                    "gap_seconds",
                    "supported_seconds",
                ]
            ),
            8,
        )
        self.assertIsNone(v["metrics"]["power"]["mean"])
        self.assertEqual(v["metrics"]["heart_rate"]["covered_seconds"], 1)

    def test_no_final_extrapolation_or_opening_fill(self):
        a = r.Activity((sample(1, 100), sample(2, 900)), ())
        v = r.summarize(a, interval(0, 4), r.Policy(1))
        self.assertEqual(v["outside_recorded_span_seconds"], 3)
        self.assertEqual(v["metrics"]["power"]["mean"], 100)
        self.assertEqual(v["metrics"]["power"]["coverage_fraction"], 0.25)

    def test_pause_intersects_sample_interval(self):
        a = r.Activity(
            (sample(0, 100), sample(2, 200), sample(4, 0)),
            (
                r.TimerEvent(0, True),
                r.TimerEvent(1, False),
                r.TimerEvent(3, True),
                r.TimerEvent(4, False),
            ),
        )
        v = r.summarize(a, interval(0, 4), r.Policy(2))
        self.assertEqual(v["paused_seconds"], 2)
        self.assertEqual(v["metrics"]["power"]["mean"], 150)
        self.assertEqual(v["metrics"]["power"]["covered_seconds"], 2)

    def test_all_missing_is_not_zero(self):
        a = r.Activity((sample(0, None), sample(1, None)), ())
        v = r.summarize(a, interval(0, 1), r.Policy(1))
        self.assertIsNone(v["metrics"]["power"]["mean"])
        self.assertIsNone(v["recorded_work_kj"])
        self.assertEqual(v["metrics"]["cadence"]["mean"], 60)

    def test_duplicate_out_of_order_and_raw_records_rejected(self):
        for samples in [
            (sample(1, 0), sample(1, 0)),
            (sample(2, 0), sample(1, 0)),
            ({}, {}),
        ]:
            with self.assertRaises(ValueError):
                r.Activity(samples, ())
        with self.assertRaises(TypeError):
            r.summarize({}, interval(0, 1), r.Policy(1))
        with self.assertRaises(ValueError):
            r.Activity([sample(0, 0), sample(1, 0)], ())

    def test_invalid_quantities_and_policy(self):
        for x in [math.nan, math.inf, -1, True, "10"]:
            with self.assertRaises(ValueError):
                sample(0, x)
        for x in [0, -1, math.nan, True]:
            with self.assertRaises(ValueError):
                r.Policy(x)

    def test_confirmation_changes_label_not_metrics(self):
        a = r.Activity((sample(0, 50), sample(1, 50)), ())
        first = r.summarize(
            a, interval(0, 1, "cool", "cooldown", "inferred"), r.Policy(1)
        )
        second = r.summarize(
            a, interval(0, 1, "cool", "cooldown", "rider_confirmed"), r.Policy(1)
        )
        self.assertEqual(first["metrics"], second["metrics"])
        self.assertEqual(first["timing_evidence"], second["timing_evidence"])
        self.assertNotEqual(first["purpose_evidence"], second["purpose_evidence"])

    def test_timer_order_and_state_rejected(self):
        samples = (sample(0, 0), sample(10, 0))
        for timers in [
            (r.TimerEvent(1, False),),
            (r.TimerEvent(2, True), r.TimerEvent(1, False)),
            (r.TimerEvent(0, True), r.TimerEvent(1, True)),
        ]:
            with self.assertRaises(ValueError):
                r.Activity(samples, timers)

    def test_duplicate_fields_null_and_units(self):
        for fields in [
            [field("power", None, "watts"), field("power", 123, "watts")],
            [field("power", 123, "watts"), field("power", None, "watts")],
        ]:
            self.assertEqual(r.resolve_fields(fields)["power"], 123)
        for fields in [
            [field("power", 1, "watts"), field("power", 2, "watts")],
            [field("power", 1, "kW")],
        ]:
            with self.assertRaises(ValueError):
                r.resolve_fields(fields)
        self.assertEqual(
            r.resolve_fields([field("power", 0, "watts"), field("power", 0, "watts")])[
                "power"
            ],
            0,
        )

    def test_developer_fields_do_not_impersonate_standard_measurements(self):
        dev = field("power", 100, "watts")
        dev.field_def = SimpleNamespace(is_dev=True, dev_data_index=0)
        dev.def_num = 7
        with self.assertRaisesRegex(ValueError, "developer field"):
            r.resolve_fields([dev])
        dev.name = "custom"
        self.assertEqual(r.resolve_fields([dev])["developer:0:7:custom"], 100)

    def test_interval_evidence_and_timestamp_rejected(self):
        with self.assertRaises(ValueError):
            interval(0, 0)
        with self.assertRaises(ValueError):
            interval(0, 1, evidence="verified_truth")
        with self.assertRaises(ValueError):
            r.timestamp("2026-01-01T00:00:00")
        with self.assertRaises(ValueError):
            r.load_intervals(b'[{"name":"a","name":"b"}]')
        with self.assertRaises(ValueError):
            r.load_intervals(b"[]")


class DecoderAndCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.fit = self.root / "activity.fit"
        self.fit.write_bytes(
            fit_bytes(
                [(i, 200 if i < 6 else 50, 120, 60) for i in range(11)],
                [(0, 0), (10, 4)],
            )
        )
        self.intervals = self.root / "intervals.json"
        self.rows = [
            {
                "name": name,
                "start_utc": r.utc(BASE + a),
                "end_utc": r.utc(BASE + b),
                "purpose": name,
                "purpose_evidence": "rider_confirmed",
                "timing_evidence": "observed",
                "note": "Synthetic boundary",
            }
            for name, a, b in [("race", 0, 6), ("cooldown", 6, 10)]
        ]
        self.intervals.write_text(json.dumps(self.rows))
        self.output = self.root / "report.json"

    def invoke(self, output=None):
        env = dict(
            os.environ,
            HOME=str(self.root),
            XDG_DATA_HOME=str(self.root / "data"),
            XDG_CONFIG_HOME=str(self.root / "config"),
            XDG_CACHE_HOME=str(self.root / "cache"),
        )
        return subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--fit",
                str(self.fit),
                "--intervals",
                str(self.intervals),
                "--output",
                str(output or self.output),
                "--max-gap-seconds",
                "2",
            ],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_real_decoder_cli_preserves_inputs_and_summaries(self):
        before = (self.fit.read_bytes(), self.intervals.read_bytes())
        run = self.invoke()
        self.assertEqual(run.returncode, 0, run.stderr)
        report = json.loads(self.output.read_text())
        self.assertEqual(
            [i["metrics"]["power"]["mean"] for i in report["intervals"]], [200, 50]
        )
        self.assertEqual(
            report["source_summaries"][0]["values"]["total_elapsed_time"], 10
        )
        self.assertEqual(
            report["source_summaries"][0]["values"]["total_timer_time"], 11
        )
        self.assertEqual(report["quality"]["timestamp_span_seconds"], 10)
        self.assertEqual(before, (self.fit.read_bytes(), self.intervals.read_bytes()))
        self.assertEqual(self.output.stat().st_mode & 0o777, 0o600)
        self.assertEqual(
            {p.name for p in self.root.iterdir()},
            {"activity.fit", "intervals.json", "report.json"},
        )

    def test_output_collision_and_input_alias_refused(self):
        self.output.write_bytes(b"preserve me")
        self.assertNotEqual(self.invoke().returncode, 0)
        self.assertEqual(self.output.read_bytes(), b"preserve me")
        old = self.fit.read_bytes()
        self.assertNotEqual(self.invoke(self.fit).returncode, 0)
        alias = self.root / "alias"
        alias.symlink_to(self.fit)
        self.assertNotEqual(self.invoke(alias).returncode, 0)
        self.assertEqual(self.fit.read_bytes(), old)

    def test_changed_input_fails_before_output(self):
        original_decode = r.decode

        def mutate(data):
            result = original_decode(data)
            self.intervals.write_text(self.intervals.read_text() + " ")
            return result

        with (
            patch.object(r, "decode", side_effect=mutate),
            self.assertRaisesRegex(ValueError, "input changed"),
        ):
            r.run(self.fit, self.intervals, self.output, r.Policy(2))
        self.assertFalse(self.output.exists())

    def test_exclusive_creation_handles_late_collision(self):
        original_open = os.open

        def collide(path, flags, mode):
            Path(path).write_bytes(b"concurrent writer")
            return original_open(path, flags, mode)

        with (
            patch.object(r.os, "open", side_effect=collide),
            self.assertRaises(FileExistsError),
        ):
            r.run(self.fit, self.intervals, self.output, r.Policy(2))
        self.assertEqual(self.output.read_bytes(), b"concurrent writer")

    def test_duplicate_names_bad_timezone_and_evidence(self):
        for change in [
            {"name": "race"},
            {"start_utc": "2026-01-01T00:00:06"},
            {"timing_evidence": "assumed_true"},
        ]:
            rows = json.loads(self.intervals.read_text())
            rows[1].update(change)
            with self.assertRaises(ValueError):
                r.load_intervals(json.dumps(rows).encode())

    def test_bad_crc_no_output(self):
        data = bytearray(self.fit.read_bytes())
        data[-1] ^= 1
        self.fit.write_bytes(data)
        run = self.invoke()
        self.assertNotEqual(run.returncode, 0)
        self.assertFalse(self.output.exists())
        self.assertIn("CRC", run.stderr)

    def test_actual_decoder_missing_zero_and_duplicate_time(self):
        self.fit.write_bytes(
            fit_bytes([(0, None, None, None), (1, 0, 0, 0), (2, 50, 120, 60)])
        )
        activity, _ = r.decode(self.fit.read_bytes())
        self.assertIsNone(activity.samples[0].power)
        v = r.summarize(activity, interval(BASE, BASE + 2), r.Policy(1))
        self.assertEqual(v["metrics"]["power"]["mean"], 0)
        self.assertEqual(v["metrics"]["power"]["covered_seconds"], 1)
        self.fit.write_bytes(fit_bytes([(0, 0, 0, 0), (0, 0, 0, 0)]))
        self.assertNotEqual(self.invoke().returncode, 0)
        self.assertFalse(self.output.exists())

    def test_bad_spec_and_timer_fail_before_output(self):
        self.rows[0]["unexpected"] = 1
        self.intervals.write_text(json.dumps(self.rows))
        self.assertNotEqual(self.invoke().returncode, 0)
        self.assertFalse(self.output.exists())
        with self.assertRaisesRegex(ValueError, "unsupported timer event"):
            r.decode(fit_bytes([(0, 0, 0, 0), (1, 0, 0, 0)], [(0, 3)]))

    def precision_fit(self, fields, payload):
        data = definition(0, 20, [(253, 4, 0x86), *fields])
        for i in range(2):
            data += bytes([0]) + struct.pack("<I", FIT_BASE + i) + payload
        header = struct.pack("<BBHI4s", 14, 0x10, 100, len(data), b".FIT")
        header += struct.pack("<H", crc(header))
        body = header + data
        return body + struct.pack("<H", crc(body))

    def test_fractional_cadence_is_preserved(self):
        data = self.precision_fit([(4, 1, 2), (53, 1, 2)], bytes([60, 64]))
        activity, _ = r.decode(data)
        result = r.summarize(activity, interval(BASE, BASE + 1), r.Policy(1))
        self.assertEqual(result["metrics"]["cadence"]["mean"], 60.5)

    def test_cadence256_only_and_matching_base(self):
        for fields, payload in [
            ([(52, 2, 0x84)], struct.pack("<H", 15488)),
            ([(4, 1, 2), (52, 2, 0x84)], struct.pack("<BH", 60, 15488)),
            (
                [(4, 1, 2), (53, 1, 2), (52, 2, 0x84)],
                struct.pack("<BBH", 60, 64, 15488),
            ),
        ]:
            activity, _ = r.decode(self.precision_fit(fields, payload))
            self.assertEqual(activity.samples[0].cadence, 60.5)

    def test_conflicting_or_incomplete_cadence_rejected(self):
        for fields, payload in [
            ([(4, 1, 2), (52, 2, 0x84)], struct.pack("<BH", 61, 15488)),
            (
                [(4, 1, 2), (53, 1, 2), (52, 2, 0x84)],
                struct.pack("<BBH", 60, 32, 15488),
            ),
            ([(53, 1, 2)], bytes([64])),
            ([(4, 1, 2), (53, 1, 2)], bytes([60, 128])),
        ]:
            with self.assertRaises(ValueError):
                r.decode(self.precision_fit(fields, payload))

    def test_malformed_definition_fails_closed(self):
        data = self.precision_fit(
            [(7, 2, 0x84), (6, 1, 0x84)], struct.pack("<HB", 100, 1)
        )
        self.fit.write_bytes(data)
        run = self.invoke()
        self.assertNotEqual(run.returncode, 0)
        self.assertFalse(self.output.exists())
        self.assertIn("size", run.stderr.lower())

    def test_decoded_pause_excluded(self):
        activity, _ = r.decode(
            fit_bytes(
                [(i, 100 if i < 2 else 300, 120, 60) for i in range(5)],
                [(0, 0), (1, 1), (3, 0), (4, 4)],
            )
        )
        v = r.summarize(activity, interval(BASE, BASE + 4), r.Policy(1))
        self.assertEqual(v["paused_seconds"], 2)
        self.assertEqual(v["metrics"]["power"]["mean"], 200)


if __name__ == "__main__":
    unittest.main()
