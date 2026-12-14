#!/usr/bin/env python3
"""
check_documents.py — check every PDF document on the site against the one standard.

Run from the repository root, where the documents are built:

    python3 check_documents.py

The standard (every document):
  - A4 paper
  - a title in the file properties, and "Vinotheca" as the author
  - the rights line at the foot of every page
  - no retired name anywhere in the text
  - nothing printed in the outer margin (a table or line that runs past the page)
  - reachable: at least one page of the site links to it
and, for the site as a whole, no link to a document that is not there.

A document listed in EXCEPTIONS is reported and does not fail the check.
Needs pypdf (pip install pypdf). The margin check also needs pdftoppm (poppler)
and Pillow; without them it is skipped and the script says so.

Exit status 0 when every document passes, 1 otherwise.
"""
import glob, os, re, shutil, subprocess, sys, tempfile

try:
    from pypdf import PdfReader
except ImportError:
    sys.exit("pypdf is needed: pip install pypdf")

ROOT = os.path.dirname(os.path.abspath(__file__))
RIGHTS = "All rights reserved"
A4 = (595.276, 841.89)
RETIRED = ["TasteRank Explorer", "codexvini", "Research Project", "Personal Codex"]
EXCEPTIONS = {
    "chronicle/codex-vinitorum/docs/about.pdf": "waits for the conversion of Codex Vinitorum",
    "chronicle/codex-vinitorum/docs/signals.pdf": "waits for the conversion of Codex Vinitorum",
}
SIDE_IN, FOOT_IN, DPI = 0.40, 0.22, 40      # the outer band that must stay empty


def margin_ink(path, rotations):
    """Pages with anything printed in the outer margin band, or None if not checkable.
    A page turned for a wide table is turned back first, so its foot is at the foot."""
    try:
        from PIL import Image
    except ImportError:
        return None
    if not shutil.which("pdftoppm"):
        return None
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-r", str(DPI), "-gray", "-png", path, os.path.join(tmp, "p")],
                       check=True, capture_output=True)
        for n, f in enumerate(sorted(glob.glob(os.path.join(tmp, "p-*.png"))), 1):
            im = Image.open(f).convert("L")
            if rotations[n - 1] % 360:
                im = im.rotate(rotations[n - 1], expand=True)
            w, h = im.size
            side, foot = int(SIDE_IN * DPI), int(FOOT_IN * DPI)
            bands = [im.crop((0, 0, side, h)), im.crop((w - side, 0, w, h)),
                     im.crop((0, 0, w, foot)), im.crop((0, h - foot, w, h))]
            if any(b.getextrema()[0] < 140 for b in bands):
                bad.append(n)
    return bad


def linked_documents():
    """Every .pdf the site's pages and scripts point to, as repository paths."""
    found, missing = set(), []
    names = {os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "**", "*.pdf"), recursive=True)}
    for src in glob.glob(os.path.join(ROOT, "**", "*"), recursive=True):
        if not src.endswith((".html", ".js")) or not os.path.isfile(src):
            continue
        text = open(src, encoding="utf-8", errors="ignore").read()
        for ref in set(re.findall(r"[\"'(`]([^\"'()`\s]*?\.pdf)", text)):
            if ref.startswith("http"):
                continue
            if "${" in ref:                      # a built tool composes the address; match by name
                found.add(os.path.basename(ref))
                if os.path.basename(ref) not in names:
                    missing.append((os.path.relpath(src, ROOT), ref))
                continue
            target = ref.lstrip("/") if ref.startswith("/") else os.path.normpath(
                os.path.join(os.path.dirname(os.path.relpath(src, ROOT)), ref))
            found.add(os.path.basename(target))
            if not os.path.exists(os.path.join(ROOT, target)):
                missing.append((os.path.relpath(src, ROOT), ref))
    return found, missing


def check(path):
    problems = []
    reader = PdfReader(path)
    pages = reader.pages
    for n, page in enumerate(pages, 1):
        w, h = float(page.mediabox.width), float(page.mediabox.height)
        if abs(w - A4[0]) > 1 or abs(h - A4[1]) > 1:
            problems.append("not A4 (page %d is %.0f x %.0f points)" % (n, w, h))
            break
    info = reader.metadata or {}
    if not (info.get("/Title") or "").strip():
        problems.append("no title in the file properties")
    if (info.get("/Author") or "").strip() != "Vinotheca":
        problems.append("author in the file properties is %r, not 'Vinotheca'" % (info.get("/Author") or ""))
    texts = [(p.extract_text() or "") for p in pages]
    without = [n for n, t in enumerate(texts, 1) if RIGHTS not in re.sub(r"\s+", " ", t)]
    if without:
        problems.append("no rights line on %d of %d pages (first: page %d)" % (len(without), len(pages), without[0]))
    whole = re.sub(r"\s+", " ", " ".join(texts))
    for name in RETIRED:
        if name.lower() in whole.lower():
            problems.append("retired name in the text: %s" % name)
    ink = margin_ink(path, [int(p.get("/Rotate") or 0) for p in pages])
    if ink:
        problems.append("something is printed in the outer margin on page %s" % ", ".join(map(str, ink[:6])))
    return problems, ink is None


def main():
    docs = sorted(glob.glob(os.path.join(ROOT, "**", "*.pdf"), recursive=True))
    linked, missing = linked_documents()
    failed, excepted, skipped_margin = 0, 0, False
    for path in docs:
        rel = os.path.relpath(path, ROOT)
        problems, no_margin = check(path)
        skipped_margin |= no_margin
        if os.path.basename(path) not in linked:
            problems.append("no page of the site links to it")
        if rel in EXCEPTIONS:
            excepted += 1
            print("EXCEPTION  %s  (%s)" % (rel, EXCEPTIONS[rel]))
            continue
        if problems:
            failed += 1
            print("FAIL       %s" % rel)
            for p in problems:
                print("             - %s" % p)
        else:
            print("ok         %s" % rel)
    for src, ref in missing:
        failed += 1
        print("FAIL       %s links to a document that is not there: %s" % (src, ref))
    if skipped_margin:
        print("note: the margin check was skipped (it needs pdftoppm and Pillow)")
    doc_fail = failed - len(missing)
    print("%d documents: %d pass, %d known exceptions, %d fail; %d broken links" % (
        len(docs), len(docs) - excepted - doc_fail, excepted, doc_fail, len(missing)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
