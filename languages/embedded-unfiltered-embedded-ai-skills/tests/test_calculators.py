import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills" / "engineering-calculators" / "scripts" / "calculate.py"
)


class CalculatorTests(unittest.TestCase):
    def command(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            capture_output=True, text=True, timeout=10,
        )

    def result(self, *args):
        process = self.command(*args)
        self.assertEqual(process.returncode, 0, process.stderr)
        return json.loads(process.stdout)

    def test_integer_uart_divisor_minimizes_frequency_error(self):
        result = self.result("uart", "--clock-hz", 120, "--baud", 8, "--oversample", 8,
                             "--max-divisor", 10, "--max-error-ppm", 65000)
        self.assertEqual(result["divisor"], 2)
        self.assertEqual(result["actual_baud"], 7.5)
        self.assertEqual(result["error_ppm"], -62500)
        self.assertTrue(result["within_budget"])

    def test_fractional_uart_divisor_and_budget(self):
        result = self.result("uart", "--clock-hz", 48000000, "--baud", 115200,
                             "--oversample", 16, "--max-divisor", 4095,
                             "--divisor-step-denominator", 16, "--max-error-ppm", 300)
        self.assertEqual(result["divisor"], 26.0625)
        self.assertFalse(result["within_budget"])

    def test_timer_exact_tie_favors_resolution(self):
        result = self.result("timer", "--clock-hz", 48000000, "--frequency-hz", 1000,
                             "--max-prescaler", 65535, "--max-arr", 65535, "--duty-percent", 25)
        self.assertEqual(result["prescaler"], 0)
        self.assertEqual(result["arr"], 47999)
        self.assertEqual(result["compare_ticks"], 12000)
        self.assertEqual(result["actual_duty_percent"], 25)

    def test_timer_nonexact_global_optimum(self):
        result = self.result("timer", "--clock-hz", 312, "--frequency-hz", 13,
                             "--max-prescaler", 3, "--max-arr", 6, "--duty-percent", 100)
        self.assertEqual(result["prescaler"], 3)
        self.assertEqual(result["arr"], 5)
        self.assertTrue(result["full_period_compare"])
        # Compare against a brute-force reference for an inexact target.
        result = self.result("timer", "--clock-hz", 312, "--frequency-hz", 14,
                             "--max-prescaler", 3, "--max-arr", 6)
        observed = abs(result["frequency_hz"] - 14)
        reference = min(abs(312 / (p * t) - 14) for p in range(1, 5) for t in range(1, 8))
        self.assertAlmostEqual(observed, reference)

    def test_out_of_range_timer(self):
        process = self.command("timer", "--clock-hz", 100, "--frequency-hz", 1,
                               "--max-prescaler", 0, "--max-arr", 9)
        self.assertEqual(process.returncode, 2)
        self.assertIn("below", process.stderr)

    def test_adc_full_scale_and_midpoint(self):
        full = self.result("adc", "--bits", 12, "--reference-v", 3.3, "--input-v", 3.3)
        mid = self.result("adc", "--bits", 12, "--reference-v", 3.3, "--input-v", 1.65)
        self.assertEqual(full["code"], 4095)
        self.assertEqual(full["bin_upper_v"], 3.3)
        self.assertEqual(mid["code"], 2048)
        self.assertAlmostEqual(mid["lsb_v"], 3.3 / 4096)

    def test_i2c_wire_cycles_and_gap(self):
        result = self.result("bus", "i2c", "--clock-hz", 400000, "--payload-bytes", 4,
                             "--overhead-bytes", 3, "--extra-clocks", 1, "--gap-us", 40)
        self.assertEqual(result["clock_cycles_per_transaction"], 64)
        self.assertEqual(result["transaction_s"], 0.0002)
        self.assertEqual(result["payload_bytes_per_s"], 20000)

    def test_spi_wire_cycles(self):
        result = self.result("bus", "spi", "--clock-hz", 8000000, "--payload-bytes", 9,
                             "--overhead-bytes", 1)
        self.assertEqual(result["payload_bytes_per_s"], 900000)

    def test_weighted_current_charge_and_energy(self):
        result = self.result("power", "--state", "100,50", "--state", "9900,0.02",
                             "--voltage-v", 3.6, "--capacity-mah", 1000)
        self.assertEqual(result["cycle_ms"], 10000)
        self.assertAlmostEqual(result["average_ma"], 0.5198)
        self.assertAlmostEqual(result["energy_mj_per_cycle"], 18.7128)
        self.assertAlmostEqual(result["charge_mah_per_cycle"], 5198 / 3_600_000)
        self.assertAlmostEqual(result["ideal_life_h"], 1000 / 0.5198)

    def test_zero_current_lifetime(self):
        result = self.result("power", "--state", "100,0", "--capacity-mah", 1000)
        self.assertIsNone(result["ideal_life_h"])

    def test_loaded_divider(self):
        result = self.result("divider", "--input-v", 3, "--upper-ohm", 1000,
                             "--lower-ohm", 1000, "--load-ohm", 1000)
        self.assertEqual(result, {"output_v": 1, "source_current_ma": 2})

    def test_buffer_rounds_up_and_accounts_for_reserved_space(self):
        result = self.result("buffer", "--burst-bytes", 4, "--rate-bytes-per-s", 25,
                             "--blackout-ms", 60, "--reserved-bytes", 1)
        self.assertEqual(result, {"minimum_usable_bytes": 6, "minimum_allocated_bytes": 7})

    def test_crc_known_vector_and_missing_file_status(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "vector.bin"
            self.assertEqual(self.command("checksum", path).returncode, 1)
            path.write_bytes(b"123456789")
            self.assertEqual(self.result("checksum", path), {"bytes": 9, "crc32": "cbf43926"})

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires POSIX FIFOs")
    def test_file_analysis_rejects_fifos(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input"
            os.mkfifo(path)
            self.assertEqual(self.command("checksum", path).returncode, 2)
            self.assertEqual(self.command("sections", path, path).returncode, 2)

    def test_sections_added_removed_and_missing_total(self):
        with tempfile.TemporaryDirectory() as directory:
            baseline = Path(directory) / "old.size"
            candidate = Path(directory) / "new.size"
            baseline.write_text("old.elf  :\nsection size addr\n.text 13 0\n.debug 2 0\nTotal 15\n")
            candidate.write_text("new.elf  :\nsection size addr\n.text 10 0\n.bss 9 16\nTotal 19\n")
            result = self.result("sections", baseline, candidate)
            self.assertEqual(result["section_delta_bytes"], {".text": -3, ".debug": -2, ".bss": 9})
            self.assertEqual(result["reported_total_delta_bytes"], 4)
            candidate.write_text("new.elf  :\nsection size addr\n.text 10 0\nTotal 11\n")
            self.assertEqual(self.command("sections", baseline, candidate).returncode, 2)

    def test_sections_bounds_and_malformed_records(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.size"
            header = "a.elf:\nsection size addr\n"
            for content, error in (
                ("", "expected one"),
                (header + ".bad nope 0\nTotal 0\n", "invalid decimal"),
                (header + "x" * 65537, "64 KiB"),
                (header + "".join(f"s{i} 0 0\n" for i in range(32769)), "32768 section rows"),
                (header + (" " * 1023 + "\n") * 8200, "8 MiB"),
                (header + "Total 0\nextra\n", "after Total"),
            ):
                with self.subTest(error=error):
                    path.write_text(content)
                    result = self.command("sections", path, path)
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(error, result.stderr)

    def test_invalid_numeric_inputs(self):
        for invalid in ("nan", "-1", "inf", "1e999999", "0e-999999", "1/2"):
            with self.subTest(invalid=invalid):
                process = self.command("adc", "--bits", 8, "--reference-v", 3.3, "--input-v", invalid)
                self.assertEqual(process.returncode, 2)
                self.assertEqual(process.stdout, "")

    def test_help(self):
        self.assertIn("checksum", self.command("--help").stdout)
        self.assertIn("--capacity-mah", self.command("power", "--help").stdout)


if __name__ == "__main__":
    unittest.main()
