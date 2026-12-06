"""Print tools/resume.html to assets/Abuzer-Ditta-Resume.pdf with headless Chrome."""
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "resume.html"
OUT = ROOT / "assets" / "Abuzer-Ditta-Resume.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

subprocess.run(
    [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--virtual-time-budget=8000",
        f"--print-to-pdf={OUT}",
        SRC.as_uri(),
    ],
    check=True,
    capture_output=True,
)
print(f"wrote {OUT.relative_to(ROOT)}")
