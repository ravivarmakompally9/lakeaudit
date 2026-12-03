"""Fetch a fixed sample of FTL sheets from HMDA's public lakes portal, with a manifest.

    python scripts/fetch_hmda_sheets.py            # resume: files already on disk are kept

Two groups, never pooled silently (`group` column):
  named   lakes already in configs/lakes.yaml, found in HMDA's register
  random  a seeded random draw from the rest of the register, stratified by status

The PDFs go to reference/hmda_ftl/sheets/ (git-ignored; they are HMDA's). What is committed is
reference/hmda_ftl/manifest.csv: register row, source URL, size, sha256, fetch time. The sheet is
the document published on the portal. Its register status (final / preliminary) is recorded, not assumed.
"""
from __future__ import annotations

import csv
import hashlib
import html
import random
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urljoin

import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reference" / "hmda_ftl"
PORTAL = "https://lakes.hmda.gov.in/"
UA = {"User-Agent": "lakeaudit/0.3 (academic research)"}
SEED, N_FINAL, N_PRELIM, PAUSE_S = 20261203, 14, 7, 2.0
MAX_BYTES = 25_000_000
# HMDA LakeID -> (our id, how the match was made). "assumed" = name/village only; confirm on the map.
NAMED = {
    "4809": ("nalla_cheruvu_kukatpally", "name+village"), "3706": ("durgam_cheruvu", "name+village"),
    "4000": ("gurram_cheruvu", "name+village"), "4400": ("mir_alam_tank", "name+village"),
    "3811": ("pedda_cheruvu_ramanthapur", "name+village"), "3804": ("uppal_nalla_cheruvu", "name+village"),
    "2839": ("fox_sagar", "name+village"), "1200/34": ("ameenpur_cheruvu", "assumed"),
    "2735": ("kapra_cheruvu", "assumed"),
}
FIELDS = ["hmda_id", "name", "district", "mandal", "village", "register_status", "preliminary_date", "final_date",
          "group", "lakeaudit_id", "match", "file", "url", "bytes", "sha256", "last_modified", "fetched_utc", "problem"]


def _text(x: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()


def parse_register(page: str) -> list[dict]:
    grid = page[page.index('id="gv_showlakes"'):]
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", grid, re.S)[1:]:
        c = [_text(td) for td in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        target = re.search(r"__doPostBack\('([^']+btn_pros)'", html.unescape(tr))
        if len(c) >= 11 and target:
            rows.append({"hmda_id": c[5], "name": c[4], "district": c[1], "mandal": c[2], "village": c[3],
                         "preliminary_date": c[6], "final_date": c[7],
                         "register_status": "final" if c[7] else "preliminary", "_target": target.group(1)})
    return rows


def choose(rows: list[dict]) -> list[dict]:
    named = [{**r, "group": "named", "lakeaudit_id": NAMED[r["hmda_id"]][0], "match": NAMED[r["hmda_id"]][1]}
             for r in rows if r["hmda_id"] in NAMED]
    ids = [r["hmda_id"] for r in rows]
    pool = [r for r in rows if r["hmda_id"] not in NAMED and ids.count(r["hmda_id"]) == 1]
    rng = random.Random(SEED)
    drawn = []
    for status, n in (("final", N_FINAL), ("preliminary", N_PRELIM)):
        stratum = sorted((r for r in pool if r["register_status"] == status), key=lambda r: r["hmda_id"])
        drawn += [{**r, "group": "random", "lakeaudit_id": "", "match": ""} for r in rng.sample(stratum, n)]
    return named + drawn


def sheet_url(s: requests.Session, page: str, target: str) -> str:
    """Press the row's FTL button and return the address the portal redirects to."""
    form = {k: html.unescape(v) for k, v in re.findall(r'<input type="hidden" name="([^"]+)"[^>]*value="([^"]*)"', page)}
    form.update({"__EVENTTARGET": target, "__EVENTARGUMENT": ""})
    r = s.post(PORTAL, data=form, timeout=180, allow_redirects=False)
    loc = r.headers.get("Location")
    if not loc:
        m = re.search(r"window\.open\('([^']+)'", r.text) or re.search(r'href="([^"]+_FTL\.pdf)"', r.text)
        if not m:
            raise RuntimeError(f"portal gave no link (HTTP {r.status_code}, {len(r.content)} bytes)")
        loc = m.group(1)
    url = urljoin(PORTAL, quote(loc, safe="/:%?=&"))
    url = re.sub(r"^http://lakes\.hmda\.gov\.in/", PORTAL, url)      # the portal redirects to http on the same host
    if not url.startswith(PORTAL):
        raise RuntimeError(f"link leaves the portal: {url}")
    return url


def main() -> None:
    (OUT / "sheets").mkdir(parents=True, exist_ok=True)
    mf = OUT / "manifest.csv"
    old = {r["hmda_id"]: r for r in csv.DictReader(mf.open())} if mf.exists() else {}
    s = requests.Session()
    s.headers.update(UA)
    page = s.get(PORTAL, timeout=180).text
    rows = parse_register(page)
    final = sum(r["register_status"] == "final" for r in rows)
    print(f"register: {len(rows)} rows, {final} final, {len(rows) - final} preliminary only")
    out = []
    for r in choose(rows):
        target = r.pop("_target")
        fn = re.sub(r"[^A-Za-z0-9-]+", "_", r["hmda_id"]) + ".pdf"
        p = OUT / "sheets" / fn
        prev = old.get(r["hmda_id"])
        if prev and not prev["problem"] and p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == prev["sha256"]:
            out.append(prev)
            continue
        rec = {**r, "file": f"sheets/{fn}", "problem": ""}
        try:
            time.sleep(PAUSE_S)
            rec["url"] = sheet_url(s, page, target)
            g = s.get(rec["url"], timeout=180)
            if g.status_code != 200 or not g.content.startswith(b"%PDF"):
                raise RuntimeError(f"not a PDF (HTTP {g.status_code}, {g.headers.get('content-type')})")
            if len(g.content) > MAX_BYTES:
                raise RuntimeError(f"too large ({len(g.content)} bytes)")
            p.write_bytes(g.content)
            rec.update(bytes=len(g.content), sha256=hashlib.sha256(g.content).hexdigest(),
                       last_modified=g.headers.get("last-modified", ""),
                       fetched_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"))
        except Exception as e:                       # a missing sheet is a finding: keep the row, say why
            rec.update(file="", problem=f"{type(e).__name__}: {e}"[:200])
        out.append(rec)
        print(f"{rec['group']:6s} {rec['register_status']:11s} {rec['hmda_id']:14s} {rec['name'][:32]:32s} {rec.get('bytes', '-')!s:>9} {rec['problem']}")
    with mf.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, restval="")
        w.writeheader()
        w.writerows(out)
    ok = [r for r in out if not r["problem"]]
    print(f"{len(ok)} of {len(out)} sheets, {sum(int(r['bytes']) for r in ok) / 1e6:.1f} MB -> {mf}")


if __name__ == "__main__":
    main()
