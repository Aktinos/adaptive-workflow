"""Measure selected boxes in a trusted, self-contained HTML mockup. Python 3.9+."""
import argparse
import hashlib
import html
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile


def browser():
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    candidates = [Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")]
    for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        if os.environ.get(key):
            for app in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
                candidates.append(Path(os.environ[key]) / app)
    return next((str(p) for p in candidates if p.is_file()), None)


SCRIPT = """
onload = () => {
 const frame = document.querySelector("iframe"), d = frame.contentDocument;
 const root = d.documentElement, width = root.clientWidth, height = frame.clientHeight;
 const emit = x => document.getElementById("metrics").textContent = JSON.stringify(x);
 let els;
 try {
   const selectors = frame.dataset.select.split(",").map(x=>x.trim());
   const missing = selectors.filter(x=>!d.querySelector(x));
   if (missing.length) return emit({error:"unmatched selectors: "+missing.join(", ")});
   els = [...d.querySelectorAll(frame.dataset.select)];
 }
 catch { return emit({error:"invalid selector"}); }
 if (!els.length || els.length > 100) return emit({error:"select 1 to 100 elements"});
 const boxes = [], flags = [];
 if (root.scrollWidth > width) flags.push("horizontal scroll");
 els.forEach((e,i) => {
   const r = e.getBoundingClientRect(), s = getComputedStyle(e);
   if (!r.width || !r.height || s.visibility !== "visible" || +s.opacity === 0)
     flags.push("hidden or empty "+i);
   if (r.left < -0.1 || r.right > width+0.1 || r.top < -0.1 || r.bottom > height+0.1)
     flags.push("outside first viewport "+i);
   if (e.clientWidth && (e.scrollWidth > e.clientWidth+1 || e.scrollHeight > e.clientHeight+1))
     flags.push("content exceeds box "+i);
   for (let j=0;j<i;j++) {
     if (els[j].contains(e) || e.contains(els[j])) continue;
     const q = els[j].getBoundingClientRect();
     if (Math.min(q.right,r.right)-Math.max(q.left,r.left) > 0.1 &&
         Math.min(q.bottom,r.bottom)-Math.max(q.top,r.top) > 0.1)
       flags.push("overlap "+j+" "+i);
   }
   boxes.push({tag:e.tagName, ltrb:[r.left,r.top,r.right,r.bottom].map(Math.round), font:s.fontSize});
 });
 emit({viewport:[width,height],page:[root.scrollWidth,root.scrollHeight],flags,boxes});
};
"""


def measure(source, width, height, select, screenshot=None):
    if not (100 <= width <= 4096 and 100 <= height <= 4096):
        raise ValueError("viewport must be 100..4096 CSS pixels per side")
    if re.search(r"<(?:base|iframe|object|embed|frame|meta\b[^>]*http-equiv)\b", source, re.I):
        raise ValueError("use a standalone mockup without embeds, base or HTTP metadata")
    exe = browser()
    if not exe:
        raise RuntimeError("local Chrome, Edge or Chromium not found")
    nonce = secrets.token_hex(16)
    policy = f"default-src 'none'; style-src 'unsafe-inline'; img-src data:; script-src 'nonce-{nonce}'; form-action 'none'; base-uri 'none'"
    doc = (
        '<!doctype html><meta charset=utf-8>'
        f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
        '<style>body{margin:0}iframe{display:block;border:0}</style>'
        f'<iframe sandbox="allow-same-origin" width="{width}" height="{height}" '
        f'data-select="{html.escape(select)}" srcdoc="{html.escape(source)}"></iframe>'
        f'<pre id="metrics" hidden></pre><script nonce="{nonce}">{SCRIPT}</script>'
    )
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        page = folder / "measure.html"
        page.write_text(doc, encoding="utf8")
        cmd = [exe, "--headless=new", "--disable-extensions", "--no-first-run",
               "--disable-background-networking", "--hide-scrollbars", "--force-device-scale-factor=1",
               f"--window-size={width},{height}", "--user-data-dir=" + str(folder / "profile")]
        capture = folder / "preview.png"
        if screenshot:
            cmd.append("--screenshot=" + str(capture))
        proc = subprocess.run(cmd + ["--dump-dom", page.as_uri()], capture_output=True, timeout=30)
        match = re.search(r'<pre id="metrics"[^>]*>([^<]+)</pre>', proc.stdout.decode("utf8", "replace"))
        if proc.returncode or not match:
            raise RuntimeError("no browser measurements returned")
        result = json.loads(html.unescape(match.group(1)))
        if "error" in result:
            raise ValueError(result["error"])
        if result["viewport"] != [width, height]:
            raise RuntimeError("unexpected viewport")
        result["source"] = hashlib.sha256(source.encode()).hexdigest()[:12]
        result["mode"] = "static boxes only, no page JS or external resources"
        if screenshot:
            data = capture.read_bytes()
            if not data.startswith(b"\x89PNG"):
                raise RuntimeError("no PNG returned")
            with Path(screenshot).open("xb") as out:
                out.write(data)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("width", type=int)
    parser.add_argument("height", type=int)
    parser.add_argument("--select", required=True, help="comma-separated simple CSS selectors, all must match")
    parser.add_argument("--screenshot", type=Path, help="new PNG file, never overwrites")
    args = parser.parse_args()
    try:
        if args.screenshot and args.screenshot.suffix.lower() != ".png":
            raise ValueError("use a new .png filename")
        if args.file.suffix.lower() not in (".html", ".htm") or args.file.stat().st_size > 2_000_000:
            raise ValueError("expected a local HTML file up to 2 MB")
        print(json.dumps(measure(args.file.read_text("utf-8-sig"), args.width, args.height,
                                 args.select, args.screenshot)))
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"Not measured: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
