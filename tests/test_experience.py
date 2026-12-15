"""Integration tests for the local experience store. Run from the repository root."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (Path(__file__).resolve().parents[1] / "skills" / "adaptive-workflow"
          / "scripts" / "experience.py")
KEY = "preserve-id"
FIELDS = (
    "--kind", "method", "--when", "导入带前导零的标识列", "--action", "按文本读取",
    "--except-if", "需要计算的数值", "--verify", "比较往返结果的长度和内容", "--basis",
)


class ExperienceTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve() / "测试 user"

    def invoke(self, *args):
        return subprocess.run(
            [sys.executable, "-I", "-X", "utf8", str(SCRIPT), *args],
            env={**os.environ, "CODEX_HOME": str(self.home)},
            capture_output=True, encoding="utf-8", timeout=15,
        )

    def ok(self, *args):
        result = self.invoke(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def create(self):
        return self.ok("add", KEY, *FIELDS, "往返检查通过")

    def test_reads_do_not_create_storage(self):
        self.assertEqual(self.ok("list"), [])
        self.assertFalse(self.home.exists())

    def test_cross_process_and_separate_home(self):
        entry = self.create()
        self.assertEqual(entry, self.ok("show", KEY))
        self.assertEqual(self.ok("list", "--match", "标识列")[0]["key"], KEY)
        self.home = self.home.parent / "other"
        self.assertEqual(self.ok("list", "--all"), [])

    def test_duplicate_keys_and_bodies(self):
        first = self.create()
        for key in (KEY, "another-key"):
            result = self.invoke("add", key, *FIELDS, "往返检查通过")
            self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len(self.ok("list")), 1)
        self.assertEqual(self.ok("show", KEY), first)

    def test_reject_obvious_sensitive_or_malformed_fields(self):
        for sample in ("name@example.invalid", "https://example.invalid/",
                       "first\nsecond", "  ", "x" * 161):
            with self.subTest(sample=sample):
                result = self.invoke("add", KEY, *FIELDS, sample)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Invalid", result.stderr)
        self.assertFalse(self.home.exists())

    def test_disable_update_enable_forget(self):
        self.create()
        self.ok("disable", KEY, "--rev", "1")
        self.assertEqual(self.ok("list"), [])
        self.assertFalse(self.ok("list", "--all")[0]["active"])
        edited = self.ok("update", KEY, "--rev", "2", *FIELDS, "补充样本通过")
        self.assertFalse(edited["active"])
        self.assertTrue(self.ok("enable", KEY, "--rev", "3")["active"])
        stale = self.invoke("forget", KEY, "--rev", "1")
        self.assertIn("Revision changed", stale.stderr)
        self.ok("forget", KEY, "--rev", "4")
        self.assertEqual(self.ok("list", "--all"), [])
        self.assertNotEqual(self.invoke("show", KEY).returncode, 0)

    def test_only_one_writer_can_replace_a_revision(self):
        self.create()

        def update(basis):
            return self.invoke("update", KEY, "--rev", "1", *FIELDS, basis)

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(update, ("样本一", "样本二")))
        self.assertEqual(sorted(r.returncode for r in results), [0, 1])
        success = next(r for r in results if not r.returncode)
        failure = next(r for r in results if r.returncode)
        self.assertIn("Revision changed", failure.stderr)
        entry = self.ok("show", KEY)
        self.assertEqual(entry["rev"], 2)
        self.assertEqual(entry, json.loads(success.stdout))


if __name__ == "__main__":
    unittest.main()
