import runpy
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/adaptive-workflow/scripts/layout.py"
module = runpy.run_path(str(SCRIPT))
measure = module["measure"]


class InputTests(unittest.TestCase):
    def test_bad_viewport(self):
        with self.assertRaises(ValueError):
            measure("<p>OK</p>", 0, 800, "p")

    def test_embeds(self):
        for markup in ("<iframe>", "<meta http-equiv='refresh'>", "<base href='/'>"):
            with self.assertRaises(ValueError):
                measure(markup, 320, 680, "p")


@unittest.skipUnless(module["browser"](), "requires local Chromium")
class MeasurementTests(unittest.TestCase):
    def test_overlap_and_recheck(self):
        src = """<style>h1,aside{position:absolute;top:50px;left:10px;width:100px;height:40px;margin:0}</style>
                 <h1>A</h1><aside>B</aside><script>document.querySelector('aside').remove()</script>"""
        before = measure(src, 320, 680, "h1,aside")
        self.assertIn("overlap 0 1", before["flags"])
        after = measure(src + "<style>aside{top:95px}</style>", 320, 680, "h1,aside")
        self.assertFalse(after["flags"])
        self.assertNotEqual(before["source"], after["source"])

    def test_missing_caption(self):
        with self.assertRaisesRegex(ValueError, "unmatched"):
            measure("<h1>Only</h1>", 320, 680, "h1,.label")

    def test_boundaries_and_capture(self):
        src = '<main><div style="width:400px;height:900px">test</div></main>'
        with tempfile.TemporaryDirectory() as folder:
            png = Path(folder) / "view.png"
            result = measure(src, 320, 680, "main,div", png)
            self.assertEqual(result["viewport"], [320, 680])
            self.assertIn("outside first viewport 1", result["flags"])
            self.assertIn("horizontal scroll", result["flags"])
            self.assertNotIn("overlap 0 1", result["flags"])
            original = png.read_bytes()
            self.assertGreater(len(original), 100)
            with self.assertRaises(FileExistsError):
                measure(src, 360, 680, "main", png)
            self.assertEqual(png.read_bytes(), original)
