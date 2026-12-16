import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "diagnostics"

SCRIPTS = {
    "memory": ("memory-optimization", "memory-report.py"),
    "fault": ("cortex-m-fault-analysis", "fault-registers.py"),
    "firmware": ("firmware-logging", "firmware-log.py"),
    "at": ("quectel-development", "at-log.py"),
    "nmea": ("gnss-development", "nmea-log.py"),
    "yocto": ("yocto-development", "bitbake-log.py"),
    "tasks": ("rtos-debugging", "task-stats.py"),
    "trace": ("firmware-performance", "trace-stats.py"),
}


class DiagnosticTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.work = Path(scratch.name)

    def run_tool(self, name, *options, code=0):
        owner, script = SCRIPTS[name]
        path = ROOT / "skills" / owner / "scripts" / script
        result = subprocess.run([sys.executable, "-B", str(path), *map(str, options), "--json"],
                                cwd=self.work, capture_output=True, text=True, timeout=8)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return json.loads(result.stdout) if not code else result.stderr

    def test_map_regions_wrapped_sections_and_overlap(self):
        data = self.run_tool("memory", "map", FIXTURES / "firmware.map")
        self.assertEqual(data["section_count"], 5)
        self.assertEqual(data["positive_size_unassigned_vma"], 1)
        self.assertEqual(data["regions"][0]["explicit_lma_covered_bytes"], 16)
        self.assertEqual(data["regions"][1]["vma_covered_bytes"], 48)
        self.assertEqual(next(row["line"] for row in data["sections"] if row["name"] == ".bss"), 13)

    def test_map_rejects_alternate_formats(self):
        self.run_tool("memory", "map", FIXTURES / "firmware.log", code=1)

    def test_windows_text_artifacts_match_lf_results(self):
        for tool, command, fixture, options in (
            ("memory", ["map"], "firmware.map", []),
            ("firmware", [], "firmware.log", []),
            ("at", [], "modem.log", []),
            ("nmea", [], "observations.nmea", []),
            ("yocto", [], "bitbake.log", []),
            ("tasks", [], "tasks.csv", ["--cores", "2", "--elapsed-ticks", "500", "--stack-unit", "words"]),
            ("trace", ["latency"], "latency.csv", []),
        ):
            with self.subTest(tool=tool):
                path = self.work / ("captured \u2603 " + fixture)
                lf = (FIXTURES / fixture).read_bytes().replace(b"\r\n", b"\n")
                path.write_bytes(lf)
                expected = self.run_tool(tool, *command, path, *options)
                path.write_bytes(lf.replace(b"\n", b"\r\n"))
                self.assertEqual(self.run_tool(tool, *command, path, *options), expected)

    def test_stack_qualifiers_and_prioritization(self):
        data = self.run_tool("memory", "stack", FIXTURES / "fixture.su", "--limit", 1)
        self.assertEqual(data["qualifiers"], {"static": 1, "dynamic": 1, "dynamic,bounded": 1})
        self.assertEqual(data["functions"][0]["line"], 2)
        self.assertEqual(data["functions"][0]["bytes_reported"], 16)

    def test_stack_rejects_malformed_qualifiers(self):
        source = self.work / "bad.su"
        source.write_text("source.c:30:2:x\t25\tbounded\n")
        self.assertIn("bad.su:1: unsupported GCC qualifier", self.run_tool("memory", "stack", source, code=1))

    def test_elf32_little_endian_and_elf64_big_endian(self):
        for bits in (32, 64):
            with self.subTest(bits=bits):
                elf = self.work / "sample.elf"
                wide = bits == 64
                hsize, entry_size = (64, 56) if wide else (52, 32)
                order = ">" if wide else "<"
                entry = 0x8000000
                ident = b"\x7fELF" + bytes((2 if wide else 1, 2 if wide else 1, 1)) + bytes(9)
                header = struct.pack(order + ("HHIQQQIHHHHHH" if wide else "HHIIIIIHHHHHH"),
                                     2, 40, 1, entry, hsize, 0, 0, hsize, entry_size, 1, 0, 0, 0)
                offset = hsize + entry_size
                program = (struct.pack(">IIQQQQQQ", 1, 5, offset, entry, entry, 4, 8, 4) if wide else
                           struct.pack("<IIIIIIII", 1, offset, entry, entry, 4, 8, 5, 4))
                elf.write_bytes(ident + header + program + bytes(4))
                data = self.run_tool("memory", "elf", elf)
                self.assertEqual(data["class_bits"], bits)
                self.assertEqual(data["load_segments"][0]["header_offset"], hsize)
                self.assertEqual(data["load_segments"][0]["memory_bytes"], 8)
                elf.write_bytes(ident + header + program)
                self.assertIn("PT_LOAD", self.run_tool("memory", "elf", elf, code=1))

    def test_cortex_flags_validity_unknown_and_unsupported_cores(self):
        result = self.run_tool("fault", "--core", "cortex-m4", "--cfsr", "0x8240",
                               "--hfsr", "0x40000000", "--bfar", "0x20001000", "--mmfar", "8")
        self.assertEqual(result["cfsr"]["flags"], ["PRECISERR", "BFARVALID"])
        self.assertEqual(result["cfsr"]["uninterpreted"], "0x00000040")
        self.assertEqual(result["hfsr"]["flags"], ["FORCED"])
        self.assertTrue(result["bfar"]["valid_bit"])
        self.assertFalse(result["mmfar"]["valid_bit"])
        self.run_tool("fault", "--core", "cortex-m0", "--cfsr", "0", code=2)
        self.run_tool("fault", "--core", "cortex-m3", "--cfsr", "0x100000000", code=2)

    def test_firmware_log_location_filter_and_regression(self):
        result = self.run_tool("firmware", FIXTURES / "firmware.log", "--component", "bus")
        self.assertEqual(result["clock_regressions"], 1)
        self.assertEqual(result["matched_levels"], {"WARN": 1, "ERROR": 1})
        self.assertEqual([item["line"] for item in result["evidence"]], [3, 4])
        self.assertNotIn("redacted_message", json.dumps(result))

    def test_at_interleaving_terminal_status_and_redaction(self):
        result = self.run_tool("at", FIXTURES / "modem.log")
        self.assertEqual(result["counts"]["unsolicited_or_response"], 1)
        self.assertEqual(result["counts"]["orphan_result"], 1)
        self.assertEqual(result["evidence"][0], {"line": 6, "kind": "error", "command": "+CPIN", "tx_line": 5})
        self.assertNotIn("redacted", json.dumps(result).replace("modem.log", ""))

    def test_nmea_checksum_and_fix_classes(self):
        result = self.run_tool("nmea", FIXTURES / "observations.nmea", "--verbose")
        self.assertEqual(result["counts"], {"gga_fix_reported": 1, "rmc_valid": 1,
                                           "bad_checksum": 1, "invalid_sentence": 1})
        self.assertEqual(result["evidence"][2]["line"], 3)
        self.assertNotIn("4807", json.dumps(result))

    def test_nmea_proprietary_sentence_is_outside_the_supported_format(self):
        path = self.work / "receiver.log"
        body = "PTEST,1"
        checksum = 0
        for byte in body.encode():
            checksum ^= byte
        path.write_text(f"${body}*{checksum:02X}\n")
        result = self.run_tool("nmea", path)
        self.assertEqual(result["counts"], {"invalid_sentence": 1})

    def test_yocto_separates_compiler_detail_from_task_status(self):
        result = self.run_tool("yocto", FIXTURES / "bitbake.log")
        self.assertEqual(result["recognized_markers"], 4)
        self.assertEqual(result["evidence"]["compiler_error"], [{"line": 4}])
        raw = self.run_tool("yocto", FIXTURES / "bitbake.log", "--raw")
        self.assertEqual(raw["evidence"]["compiler_error"][0]["compiler_location"], "source.c:12:3")
        self.assertEqual(result["evidence"]["task_failed"][0]["line"], 5)
        self.assertEqual(result["evidence"]["task_log_hint"][0]["line"], 3)

    def test_rtos_snapshot_units_and_oversubscribed_counter(self):
        data = self.run_tool("tasks", FIXTURES / "tasks.csv", "--elapsed-ticks", 500, "--cores", 2,
                             "--stack-unit", "words")
        self.assertEqual(data["unaccounted_ticks"], 250)
        self.assertEqual(data["top_cpu"][0]["capacity_percent"], 40)
        self.assertEqual(data["lowest_stack_free"][0]["line"], 3)
        self.run_tool("tasks", FIXTURES / "tasks.csv", "--elapsed-ticks", 500, "--cores", 1,
                      "--stack-unit", "words", code=1)

    def test_map_non_dotted_wrapped_and_unparsed_output_sections(self):
        path = self.work / "custom.map"
        header = "Memory Configuration\nFLASH 0x1000 0x100 xr\nLinker script and memory map\n"
        valid = "vectors 0x1000 0x80\n.text 0x1080 0x10\n .text 0x1080 0x10 src.o\n"
        path.write_text(header + valid)
        result = self.run_tool("memory", "map", path)
        self.assertTrue(result["coverage_complete"])
        self.assertEqual(result["regions"][0]["vma_covered_bytes"], 144)
        path.write_text(header + valid + "overlay\n  0x1040 0x10\n.bad 0x1090 garbage\nquoted/section 0x1090 0x10\n")
        result = self.run_tool("memory", "map", path)
        self.assertFalse(result["coverage_complete"])
        self.assertEqual(result["unparsed_section_lines"], [9, 10])
        self.assertEqual(result["regions"][0]["vma_covered_bytes"], 144)

    def test_rtos_rejects_impossible_single_task_even_with_spare_core_capacity(self):
        path = self.work / "tasks.csv"
        flags = ("--elapsed-ticks", 100, "--cores", 2, "--stack-unit", "words")
        path.write_text("task,runtime_ticks,stack_free\none,175,8\n")
        self.assertIn("wall-clock", self.run_tool("tasks", path, *flags, code=1))
        path.write_text("task,runtime_ticks,stack_free\none,100,8\ntwo,100,8\n")
        self.assertEqual(self.run_tool("tasks", path, *flags)["reported_ticks"], 200)
        path.write_text("task,runtime_ticks,stack_free\none,-1,8\n")
        self.run_tool("tasks", path, *flags, code=1)

    def test_bitbake_default_discards_log_content_in_both_output_modes(self):
        path = self.work / "fake-secrets.log"
        values = ["FAKE_QUERY", "FAKE_PASSWORD", "FAKE_HEADER"]
        path.write_text("ERROR: https://example.invalid/?token=FAKE_QUERY\n"
                        "ERROR: https://user:FAKE_PASSWORD@example.invalid\n"
                        "WARNING: Authorization: Bearer FAKE_HEADER\n"
                        "ERROR: Task (/local/FAKE_PASSWORD.bb:do_fetch) failed\n")
        script = ROOT / "skills/yocto-development/scripts/bitbake-log.py"
        for flags in ([], ["--json"], ["--verbose"], ["--verbose", "--json"]):
            output = subprocess.check_output([sys.executable, script, path, *flags], text=True)
            self.assertEqual(json.loads(output)["recognized_markers"], 4)
            for value in values:
                self.assertNotIn(value, output)
        raw = self.run_tool("yocto", path, "--raw")
        self.assertIn("FAKE_QUERY", json.dumps(raw))

    def test_packet_throughput_does_not_count_duplicates(self):
        data = self.run_tool("trace", "packets", FIXTURES / "packets.csv", "--first-seq", 100,
                             "--sent", 6, "--window-ms", 1000)
        self.assertEqual((data["lost"], data["duplicates"], data["payload_bits_per_second"]), (3, 1, 2400))
        self.assertEqual([evidence["first_missing"] for evidence in data["gap_evidence"]], [100, 102, 105])
        self.assertIsNone(data["gap_evidence"][-1]["next_record_line"])

    def test_packet_unsorted_and_out_of_window_are_rejected(self):
        path = self.work / "packets.csv"
        path.write_text("seq,payload_bytes\n2,1\n0,2\n")
        self.run_tool("trace", "packets", path, "--first-seq", 0, "--sent", 3, "--window-ms", 100, code=1)
        self.run_tool("trace", "packets", path, "--first-seq", 0, "--sent", 2, "--window-ms", 100, code=1)

    def test_latency_exact_rank_and_line(self):
        data = self.run_tool("trace", "latency", FIXTURES / "latency.csv")
        self.assertEqual(data["nearest_rank_us"], {"p50": 50, "p90": 200, "p95": 200, "p99": 200})
        self.assertEqual(data["largest"][0], {"latency_us": 200, "line": 3})
        self.assertEqual(data["mean_us"], 92.5)

    def test_oversize_records_are_rejected(self):
        bad = self.work / "huge.txt"
        bad.write_text("x" * 65537)
        for name in ("firmware", "at", "nmea", "yocto"):
            self.assertIn("exceeds", self.run_tool(name, bad, code=1))

    def test_token_report_tracks_per_skill_and_discovery(self):
        data = subprocess.check_output([sys.executable, "-B", ROOT / "scripts/skill-tokens.py", "--json"],
                                       cwd=self.work, text=True, timeout=8)
        result = json.loads(data)
        self.assertEqual(result["skill_count"], len(json.loads((ROOT / "manifest.json").read_text())["skills"]))
        self.assertEqual(result["discovery_estimate"], sum(skill["discovery"] for skill in result["skills"]))
        self.assertGreater(result["reference_estimate"], 0)


if __name__ == "__main__":
    unittest.main()
