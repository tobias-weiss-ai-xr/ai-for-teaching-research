#!/usr/bin/env python3
"""Fetch arXiv PDFs for corpus papers and extract plain text with pypdf.

    python3 scripts/fetch_fulltexts.py --papers papers.yaml --out paper/fulltexts

Writes paper/fulltexts/<arxiv-id>.txt (UTF-8). Existing non-empty texts are
skipped (resume-safe). Also copies the curated genKI fulltext scrape into the
same directory when --extra is given (default on).
"""
import argparse
import re
import shutil
import sys
import time
from pathlib import Path

import yaml

try:
    from pypdf import PdfReader
except ImportError:
    sys.exit("pypdf missing: python3 -m pip install --user pypdf")

REPO = Path(__file__).resolve().parent.parent
ARXIV_RE = re.compile(r"arxiv\.org/(?:abs|pdf)/([0-9]{4}\.[0-9]{4,5})(v[0-9]+)?")
UA = "research-corpus-fulltext/1.0 (mailto:mac@tobias-weiss.org)"


def arxiv_id(url):
    m = ARXIV_RE.search(url or "")
    return m.group(1) if m else None


def main():
    ap = argparse.ArgumentParser(description="Download arXiv fulltexts for the corpus.")
    ap.add_argument("--papers", default="papers.yaml")
    ap.add_argument("--out", default="paper/fulltexts")
    ap.add_argument("--delay", type=float, default=3.0,
                    help="seconds between downloads (arXiv politeness)")
    ap.add_argument("--limit", type=int, help="only first N arXiv papers (testing)")
    ap.add_argument("--force", action="store_true", help="re-download existing texts")
    ap.add_argument("--no-extra", action="store_true",
                    help="skip copying the genKI scrape into the fulltext dir")
    args = ap.parse_args()

    with open(args.papers, encoding="utf-8") as f:
        papers = (yaml.safe_load(f) or {}).get("papers", [])

    ids, seen = [], set()
    for e in papers:
        aid = arxiv_id(e.get("url", ""))
        if aid and aid not in seen:
            seen.add(aid)
            ids.append(aid)
    if args.limit:
        ids = ids[:args.limit]

    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)

    from urllib.request import Request, urlopen

    ok = skip = fail = 0
    for n, aid in enumerate(ids, 1):
        target = outdir / f"{aid}.txt"
        if target.exists() and target.stat().st_size > 500 and not args.force:
            skip += 1
            continue
        pdf = outdir / f"{aid}.pdf"
        try:
            req = Request(f"https://arxiv.org/pdf/{aid}", headers={"User-Agent": UA})
            data = urlopen(req, timeout=90).read()
            pdf.write_bytes(data)
            reader = PdfReader(str(pdf))
            text = "\n\n".join((p.extract_text() or "") for p in reader.pages)
            text = re.sub(r"\n{3,}", "\n\n", text).strip()
            # pypdf can emit lone surrogates from broken PDF glyph maps;
            # they are not valid UTF-8 and would break write_text().
            text = text.encode("utf-8", "replace").decode("utf-8", "replace")
            if len(text) < 500:
                raise ValueError(f"only {len(text)} chars extracted")
            target.write_text(text, encoding="utf-8")
            pdf.unlink(missing_ok=True)
            ok += 1
            print(f"[{n}/{len(ids)}] {aid}: {len(text)} chars", flush=True)
        except Exception as exc:
            fail += 1
            pdf.unlink(missing_ok=True)
            print(f"[{n}/{len(ids)}] {aid}: ERROR {exc}", file=sys.stderr, flush=True)
        if args.delay and n < len(ids):
            time.sleep(args.delay)

    if not args.no_extra:
        src = REPO / "scrapes" / "genki-fuehrerschein-lehre-volltext.md"
        if src.exists():
            dst = outdir / "genki-fuehrerschein-lehre.txt"
            shutil.copyfile(src, dst)
            print(f"copied genKI scrape -> {dst}", flush=True)

    print(f"done: ok={ok} skip={skip} fail={fail} total_ids={len(ids)}", flush=True)


if __name__ == "__main__":
    main()
