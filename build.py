"""Builds index.html (one self-contained file) from src/. Run: python3 build.py"""
import base64, re, pathlib
root = pathlib.Path(__file__).parent
s = (root / "src/page.src.html").read_text(encoding="utf-8")
b64 = lambda p: base64.b64encode((root / p).read_bytes()).decode()
face = ("@font-face{font-family:Fredoka;font-weight:300 700;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}\n"
        "@font-face{font-family:Lexend;font-weight:100 900;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}\n"
        ) % (b64("fonts/fredoka-latin-wght-normal.woff2"), b64("fonts/lexend-latin-wght-normal.woff2"))
# the source keeps a Google Fonts link for quick previews; the build swaps it for embedded fonts
s, n = re.subn(r'<link rel="preconnect"[^>]*>\n<link href="https://fonts.googleapis.com[^>]*>\n', "", s)
assert n == 1, "font link not found"
s = s.replace("<style>\n/* Layout idea", "<style>\n" + face + "/* Layout idea", 1)
assert "/*WEIGHTS*/" in s and "/*RECO*/" in s
s = s.replace("/*WEIGHTS*/", (root / "src/weights.json").read_text()).replace("/*RECO*/", (root / "src/reco.js").read_text(encoding="utf-8"))
(root / "index.html").write_text(s, encoding="utf-8")
print("index.html", len(s), "bytes")
