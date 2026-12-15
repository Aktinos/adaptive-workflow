"""Integration tests for the local experience store. Run from the repository root."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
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

    def invoke(self, *args, script=SCRIPT, overrides=None):
        profile = self.home.parent / "user"
        isolated = dict(HOME=str(profile), USERPROFILE=str(profile),
                        CODEX_HOME=str(self.home),
                        DSH_HOME=str(profile / ".dsh"),
                        CLAUDE_CONFIG_DIR=str(profile / ".claude"))
        return subprocess.run(
            [sys.executable, "-I", "-X", "utf8", str(script), *args],
            env={**os.environ, **isolated, **(overrides or {})},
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

    def test_same_key_in_different_clients(self):
        for client in ("codex", "claude", "dsh", "antigravity"):
            args = ("--client", client)
            self.assertEqual(self.ok(*args, "list"), [])
            self.ok(*args, "add", KEY, *FIELDS, client)
        for client in ("codex", "claude", "dsh", "antigravity"):
            self.assertEqual(self.ok("--client", client, "show", KEY)["basis"], client)

    def test_v2_codex_data_stays_in_place(self):
        prior = self.create()
        self.assertEqual(self.ok("--client", "codex", "show", KEY), prior)
        self.assertEqual(self.ok("--client", "dsh", "list"), [])

    def test_client_directory_overrides(self):
        for client, var in [("codex", "CODEX_HOME"), ("claude", "CLAUDE_CONFIG_DIR"),
                            ("dsh", "DSH_HOME")]:
            location = self.home.parent / f"自定义 {client}"
            cmd = ("--client", client, "where")
            result = self.invoke(*cmd, overrides={var: str(location)})
            self.assertEqual(Path(json.loads(result.stdout)["database"]).parents[1], location)
            self.assertFalse(location.exists())
            self.assertNotEqual(self.invoke(*cmd, overrides={var: "relative"}).returncode, 0)

    def test_installed_skill_directories(self):
        for directory, client in [(".claude", "claude"), (".dsh", "dsh"),
                                  (".gemini/config", "antigravity"),
                                  (".codex", "codex"), (".agents", None)]:
            dest = self.home.parent / directory / "skills" / "adaptive-workflow"
            shutil.copytree(SCRIPT.parents[1], dest)
            script = dest / "scripts" / "experience.py"
            actual = self.invoke("where", script=script)
            if client:
                self.assertEqual(json.loads(actual.stdout), self.ok("--client", client, "where"))
            else:
                self.assertNotEqual(actual.returncode, 0)
                self.assertIn("--client", actual.stderr)
                for name in ("codex", "claude", "dsh", "antigravity"):
                    explicit = self.invoke("--client", name, "where", script=script)
                    self.assertEqual(json.loads(explicit.stdout), self.ok("--client", name, "where"))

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
