"""Render fig2_framework.svg to a print-resolution PNG (MF-63).

The figure is placed 7.8 cm wide in the review (build_full_review.py), so 300 dpi needs >= 921 px across.
A headless Chromium browser (Edge or Chrome) screenshots the SVG at 2x: 1280 px, about 417 dpi at that width.
Qt's SVG renderer was tried first and dropped the arrowheads and the Times font, so a browser is used.
Run from the project root: python review/render_fig2.py
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SVG, PNG = HERE / "fig2_framework.svg", HERE / "fig2_framework.png"
W, H, SCALE = 640, 678, 2  # the SVG's width/height attributes
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "google-chrome", "chromium", "msedge",
]
exe = next((b for b in BROWSERS if Path(b).exists() or shutil.which(b)), None)
assert exe, "no Edge or Chrome found; install one or add its path to BROWSERS"

with tempfile.TemporaryDirectory() as tmp:
    shot = Path(tmp) / "fig2.png"
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--force-device-scale-factor={SCALE}",
                    f"--window-size={W},{H}", "--default-background-color=FFFFFFFF", f"--user-data-dir={tmp}",
                    f"--screenshot={shot}", SVG.as_uri()], check=True, capture_output=True, timeout=120)
    im = Image.open(shot).convert("RGB")
    assert im.size == (W * SCALE, H * SCALE) and im.size[0] >= 921, im.size
    im.save(PNG, dpi=(300, 300))
print("saved", PNG, im.size)
