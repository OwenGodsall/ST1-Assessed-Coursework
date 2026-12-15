"""Tests for rig_tests.py and rig_test_report.py against the mock rig.

Run from the project folder:

    .venv\\Scripts\\python.exe -m unittest discover -s src/tests -v

Every run writes to a temporary folder, never to src/spectrometer-data.
"""

import contextlib
import csv
import glob
import io
import os
import shutil
import statistics
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SRC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(SRC / "tests"))

import spectrometer_logger as sl  # noqa: E402
import rig_tests as rt  # noqa: E402
import rig_test_report as report  # noqa: E402
from mock_arduino import MockRig, MockSerial, Operator  # noqa: E402


def run_test(test, rig, outdir, *extra):
    """Run rig_tests.main() against the mock. Returns the exit code and the printed output."""
    argv = [test, *extra, "--port", "MOCK", "--outdir", str(outdir)]
    out = io.StringIO()
    with patch.object(sl.serial, "Serial", return_value=MockSerial(rig)), \
            contextlib.redirect_stdout(out):
        code = rt.main(argv, ask=Operator(rig), clock=lambda: rig.now, sleep=rig.advance)
    return code, out.getvalue()


def summary_of(outdir, test):
    paths = glob.glob(os.path.join(outdir, f"rig-test-{test}-*-summary.csv"))
    assert len(paths) == 1, paths
    with open(paths[0], newline="") as f:
        rows = list(csv.reader(f))
    return rows[1:]          # drop header


def find(rows, section, band="", measure=""):
    hits = [r for r in rows if r[0] == section and (not band or r[1] == band)
            and (not measure or r[2] == measure)]
    return hits


def verdict(rows):
    return find(rows, "verdict", measure="result")[0][3]


def raw_path(outdir, test):
    paths = [p for p in glob.glob(os.path.join(outdir, f"rig-test-{test}-*.csv"))
             if not p.endswith("-summary.csv")]
    assert len(paths) == 1, paths
    return Path(paths[0])


class RigTestCase(unittest.TestCase):
    def setUp(self):
        self.outdir = tempfile.mkdtemp(prefix="rig-test-mock-")
        self.addCleanup(shutil.rmtree, self.outdir, True)


class LeakTests(RigTestCase):
    def test_clean_rig_passes(self):
        code, _ = run_test("leak", MockRig(), self.outdir)
        self.assertEqual(code, 0)
        rows = summary_of(self.outdir, "leak")
        self.assertEqual(verdict(rows), "PASS")
        raw = raw_path(self.outdir, "leak")
        with open(raw, newline="") as f:
            header = next(csv.reader(f))
        self.assertEqual(header, rt.RAW_HEADER)
        self.assertEqual(header[-1], "step")

    def test_torch_leak_of_one_percent_fails_on_core_bands(self):
        code, out = run_test("leak", MockRig(leak_factor=1.01), self.outdir)
        self.assertEqual(code, 0)
        rows = summary_of(self.outdir, "leak")
        self.assertEqual(verdict(rows), "FAIL")
        failures = find(rows, "verdict", measure="failures")[0][3]
        core = [r[1] for r in find(rows, "core") if r[3] == "yes"]
        self.assertTrue(core)
        for band in core:
            self.assertIn(band, failures)
        torch_change = float(find(rows, "pct_change_vs_first", "F2_425", "torch-seams")[0][3])
        self.assertAlmostEqual(torch_change, 1.0, delta=0.1)
        self.assertIn("FAIL", out)

    def test_retry_after_one_sketch_error_still_completes(self):
        code, _ = run_test("leak", MockRig(fail_next=1), self.outdir)
        self.assertEqual(code, 0)
        self.assertEqual(verdict(summary_of(self.outdir, "leak")), "PASS")
        with open(raw_path(self.outdir, "leak"), newline="") as f:
            self.assertEqual(sum(1 for _ in csv.reader(f)) - 1,
                             len(rt.LEAK_STEPS) * rt.LEAK_MEASUREMENTS * 12)


class WarmupTests(RigTestCase):
    def test_clean_rig_settles(self):
        code, _ = run_test("warmup", MockRig(), self.outdir)
        self.assertEqual(code, 0)
        rows = summary_of(self.outdir, "warmup")
        self.assertEqual(verdict(rows), "PASS")
        self.assertNotEqual(find(rows, "settled_s")[0][3], "none")
        self.assertTrue(list((Path(self.outdir) / "plots").glob("rig-test-warmup-*.png")))

    def test_exponential_drift_of_half_percent_settles_in_about_ten_minutes(self):
        # Without reading noise, the 0.5 percent decay with tau 15 min falls inside the
        # 0.1 percent band after roughly 10 minutes, so the rule passes. With the mock's
        # reading noise on, a single reading can still breach the band (see the handover).
        run_test("warmup", MockRig(drift_exp_amp=0.005, drift_tau_s=900.0,
                                   rel_noise=0.0, add_noise=0.0), self.outdir)
        rows = summary_of(self.outdir, "warmup")
        self.assertEqual(verdict(rows), "PASS")
        settled = int(find(rows, "settled_s")[0][3])
        self.assertGreater(settled, 300)
        self.assertLess(settled, 900)

    def test_steady_linear_drift_fails_and_reports_rate(self):
        run_test("warmup", MockRig(drift_lin_pct_per_min=0.1), self.outdir)
        rows = summary_of(self.outdir, "warmup")
        self.assertEqual(verdict(rows), "FAIL")
        self.assertEqual(find(rows, "settled_s")[0][3], "none")
        rates = [abs(float(r[3])) for r in find(rows, "drift_rate_pct_per_min")]
        self.assertAlmostEqual(max(rates), 0.10, delta=0.02)


class ReseatTests(RigTestCase):
    def sd_row(self, rows):
        """The handling SD: median across the qualifying core bands."""
        return float(next(r for r in rows if r[0] == "handling_sd" and r[2].startswith("median"))[3])

    # The reported handling SD should equal the SD of the reinsertion offsets the mock drew.
    # Five sets give a noisy SD (about 35 percent either way), so the oracle is the drawn
    # offsets, not the nominal reinsertion_sd.

    def check_against_offsets(self, sd_setting):
        """Run the test; check the reported SD and verdict against the offsets actually drawn."""
        rig = MockRig(reinsertion_sd=sd_setting)
        run_test("reseat", rig, self.outdir, "--label", "red dye")
        rows = summary_of(self.outdir, "reseat")
        self.assertEqual(len(rig.offsets), rt.RESEAT_SETS)   # one reinsertion per set
        drawn_sd = statistics.stdev(rig.offsets)
        self.assertAlmostEqual(self.sd_row(rows), drawn_sd, delta=0.0008)
        expected = "PASS" if drawn_sd < rt.RESEAT_MAX_SD_A else "FAIL"
        self.assertEqual(verdict(rows), expected)
        return drawn_sd

    def test_clean_rig_passes(self):
        self.assertLess(self.check_against_offsets(0.0005), rt.RESEAT_MAX_SD_A)

    def test_reinsertion_noise_of_0_003_is_reported_against_the_limit(self):
        self.check_against_offsets(0.003)

    def test_reinsertion_noise_far_above_limit_fails(self):
        self.assertGreater(self.check_against_offsets(0.02), rt.RESEAT_MAX_SD_A)

    def test_refill_mode_is_recorded(self):
        run_test("reseat", MockRig(), self.outdir, "--label", "red dye", "--refill")
        rows = summary_of(self.outdir, "reseat")
        self.assertEqual(find(rows, "mode")[0][3], "refill")
        with open(raw_path(self.outdir, "reseat"), newline="") as f:
            kinds = {r["kind"] for r in csv.DictReader(f)}
        self.assertEqual(kinds, {"reseat-refill"})


class RangeTests(RigTestCase):
    def test_clean_rig_recommends_4x_and_fy_saturates_at_8x(self):
        code, _ = run_test("range", MockRig(), self.outdir, "--sample-label", "red dye")
        self.assertEqual(code, 0)
        rows = summary_of(self.outdir, "range")
        self.assertEqual(verdict(rows), "RECOMMEND 4x")
        self.assertIn("FY_555", find(rows, "saturated_on_water", measure="8x")[0][3])
        self.assertEqual(find(rows, "saturated_on_water", measure="4x")[0][3], "none")

    def test_fy_saturating_at_4x_moves_recommendation_to_2x(self):
        run_test("range", MockRig(light_scale=1.9), self.outdir)
        self.assertEqual(verdict(summary_of(self.outdir, "range")), "RECOMMEND 2x")

    def test_instrument_returned_to_4x(self):
        rig = MockRig()
        run_test("range", rig, self.outdir)
        self.assertEqual(rig.int_idx, 2)   # 4x is index 2 in the sketch


class ReportTests(RigTestCase):
    def test_report_reproduces_every_summary(self):
        run_test("leak", MockRig(), self.outdir)
        run_test("warmup", MockRig(), self.outdir)
        run_test("reseat", MockRig(), self.outdir, "--label", "red dye")
        run_test("range", MockRig(), self.outdir, "--sample-label", "red dye")
        for test in ("leak", "warmup", "reseat", "range"):
            with self.subTest(test=test), contextlib.redirect_stdout(io.StringIO()) as out:
                ok = report.check(raw_path(self.outdir, test))
            self.assertTrue(ok, out.getvalue())
            self.assertIn("identical", out.getvalue())

    def test_report_rejects_a_non_raw_file(self):
        bad = Path(self.outdir) / "notes.csv"
        bad.write_text("x\n")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(report.check(bad))


class HelpTests(unittest.TestCase):
    def test_help_prints_session_order(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            rt.build_parser().parse_args(["--help"])
        self.assertIn("range first", out.getvalue())


if __name__ == "__main__":
    unittest.main()
