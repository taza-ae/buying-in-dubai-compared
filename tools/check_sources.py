"""Re-read every official source and report records whose proof is gone.

    python3 tools/check_sources.py            all places
    python3 tools/check_sources.py dubai      one place
    python3 tools/check_sources.py --save DIR keep the text of each page read in DIR

For each source it fetches the page, turns it into plain text and looks for every phrase in its `check` list and
for the `quote` of every record that cites it first. A missing phrase means the page changed: read it, then
update the record (new version with effective_from) or the phrase. Pages that refuse scripts are listed, never
forced. Uses only the standard library. Code MIT.
"""
import html
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Mozilla/5.0 (compatible; taza-source-check/1.0; +https://taza.ae/)"


def text_of(raw):
    t = raw.decode("utf-8", "ignore")
    t = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t).replace(" ", " "))


def norm(s):
    # compare without spaces or table bars: pages split text across tags and cells in different ways
    for a, b in (("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"')):
        s = s.replace(a, b)
    return re.sub(r"[\s|\u00a0\u200b]+", "", s)


def fetch(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.read()
    except Exception:
        # some servers refuse Python's TLS settings; curl, where present, gets the same public page
        import subprocess
        out = subprocess.run(["curl", "-sfL", "-m", "40", "-A", UA, url], capture_output=True)
        if out.returncode or not out.stdout:
            raise
        return out.stdout


PDFKIT = """import PDFKit
let d = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1]))!
var t = ""; for i in 0..<d.pageCount { t += (d.page(at: i)?.string ?? "") + "\\n" }
print(t)
"""


def pdf_text(raw):
    # pdftotext where installed, else PDFKit on a Mac; None when neither is there
    import shutil
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        pdf = os.path.join(tmp, "doc.pdf")
        open(pdf, "wb").write(raw)
        if shutil.which("pdftotext"):
            out = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True)
        elif shutil.which("swift"):
            code = os.path.join(tmp, "pdf.swift")
            open(code, "w").write(PDFKIT)
            out = subprocess.run(["swift", code, pdf], capture_output=True)
        else:
            return None
        return out.stdout.decode("utf-8", "ignore") if out.returncode == 0 else None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    save = sys.argv[sys.argv.index("--save") + 1] if "--save" in sys.argv else None
    if save:
        args = [a for a in args if a != save]
        os.makedirs(save, exist_ok=True)
    folder = os.path.join(ROOT, "data", "places")
    bad = 0
    for name in sorted(os.listdir(folder)):
        p = json.load(open(os.path.join(folder, name), encoding="utf-8"))
        if args and p["place"] not in args:
            continue
        for sid, s in p["sources"].items():
            if s.get("manual"):
                print(f"MANUAL {p['place']}/{sid}: read by hand, see the record notes")
                continue
            phrases = list(s.get("check", []))
            phrases += [r["quote"] for r in p["records"] if r["sources"] and r["sources"][0]["id"] == sid]
            try:
                raw = fetch(s["url"])
            except Exception as e:  # refused, moved or offline: report, never force
                print(f"FETCH  {p['place']}/{sid}: {e}")
                bad += 1
                continue
            if s["url"].lower().endswith(".pdf") or raw[:4] == b"%PDF":
                text = pdf_text(raw)
                if text is None:
                    print(f"PDF    {p['place']}/{sid}: fetched; no PDF reader here, check the phrases by hand")
                    continue
                body = norm(text)
            elif s.get("rendered"):
                print(f"BROWSER {p['place']}/{sid}: the page builds its text in a browser; open it and look for: "
                      + " | ".join(phrases))
                continue
            else:
                body = norm(text_of(raw))
            if save:
                open(os.path.join(save, f"{p['place']}__{sid}.txt"), "w", encoding="utf-8").write(body)
            missing = [x for x in phrases if norm(html.unescape(x)) not in body]
            if missing:
                bad += 1
                print(f"CHANGED {p['place']}/{sid}: " + " | ".join(missing))
            else:
                print(f"ok     {p['place']}/{sid}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
