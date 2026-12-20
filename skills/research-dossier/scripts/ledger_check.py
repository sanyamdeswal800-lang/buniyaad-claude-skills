#!/usr/bin/env python3
"""Check a research dossier's claim ledger, and optionally a script against it.

Usage:
  python ledger_check.py dossier.md
  python ledger_check.py dossier.md --script lines.txt

The ledger is the first markdown table in the dossier whose header has these columns
(order free, case ignored):  ID | Claim | Status | Tier | Sources
Optional columns: Type, Safe wording, Note.

Status: verified | partly | unverified | false | disputed
Tier:   the best tier among the sources, T1..T4 (or several, e.g. "T1, T2")
Sources: one or more URLs.

Rules (FAIL = must fix, WARN = fix unless there's a reason):
  FAIL  verified claim with no URL
  FAIL  verified claim backed only by T3/T4 sources
  FAIL  verified number/date claim without a T1 source and without 2 different-domain sources
  FAIL  unknown status
  WARN  verified/partly claim with only one source domain (skipped when a T1 source is listed)
  (plain years like 1951 don't make a claim "numeric"; in --script mode they still need backing)
  WARN  claim marked verified but the note says "unverified" / "claimed" / "reportedly"
--script mode (a line tagged [NOCHECK] or [MYTH] is skipped: the series intro, or a myth quoted to kill it):
  FAIL  a number/year in the script that no verified/partly ledger row contains
  FAIL  a script line that repeats wording of a claim marked false
"""
import argparse
import re
import sys
from urllib.parse import urlparse

STATUSES = {"verified", "partly", "unverified", "false", "disputed"}
URL_RE = re.compile(r"https?://[^\s|)>\]]+")
NUM_RE = re.compile(r"(?<![\w.])(\d[\d,]*(?:\.\d+)?)(\s?(?:%|lakh|crore|million|billion|hazaar|hazar))?", re.I)
HEDGE_RE = re.compile(r"\b(unverified|reportedly|claimed|allegedly|aarop)\b", re.I)


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def parse_ledger(text):
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        header = [c.strip().lower() for c in line.strip().strip("|").split("|")]
        need = {"id", "claim", "status", "tier", "sources"}
        if not need.issubset(set(header)):
            continue
        rows = []
        for row in lines[i + 2:]:
            if not row.strip().startswith("|"):
                break
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            cells += [""] * (len(header) - len(cells))
            rows.append(dict(zip(header, cells)))
        return rows
    return None


def domain(url):
    host = urlparse(url).netloc.lower()
    return host[4:] if host.startswith("www.") else host


def norm_num(s):
    return s.replace(",", "").strip()


def numbers_in(text):
    out = set()
    for m in NUM_RE.finditer(text):
        n = norm_num(m.group(1))
        if len(n.replace(".", "")) >= 2:  # skip single digits like "1 baat"
            out.add(n)
    return out


YEAR_RE = re.compile(r"^(1[6-9]\d\d|20\d\d)$")


def stat_numbers(text):
    """Numbers that look like statistics: drops plain years (1951, 2024)."""
    return {n for n in numbers_in(text) if not YEAR_RE.match(n)}


def check_ledger(rows):
    fails, warns = [], []
    for r in rows:
        cid = r.get("id") or "?"
        status = (r.get("status") or "").lower().strip("* ")
        tiers = set(re.findall(r"T([1-4])", r.get("tier", ""), re.I))
        urls = URL_RE.findall(r.get("sources", ""))
        domains = {domain(u) for u in urls}
        note = r.get("note", "")
        ctype = (r.get("type") or "").lower()
        claim = r.get("claim", "")
        is_numeric = ctype in {"number", "date", "stat"} or bool(stat_numbers(claim))

        if status not in STATUSES:
            fails.append(f"{cid}: unknown status '{r.get('status')}' (use {', '.join(sorted(STATUSES))})")
            continue
        if status == "verified":
            if not urls:
                fails.append(f"{cid}: verified but no source URL")
            elif tiers and tiers.issubset({"3", "4"}):
                fails.append(f"{cid}: verified on T3/T4 only - find a T1 or two T2 sources")
            elif is_numeric and "1" not in tiers and len(domains) < 2:
                fails.append(f"{cid}: number/date needs a T1 source or 2 independent domains (has {len(domains)})")
            if HEDGE_RE.search(note):
                warns.append(f"{cid}: marked verified but note hedges ('{HEDGE_RE.search(note).group(0)}')")
        if urls and len(domains) == 1 and status in {"verified", "partly"} and "1" not in tiers:
            warns.append(f"{cid}: only one source domain ({next(iter(domains))})")
    return fails, warns


def check_script(rows, script_text):
    fails, warns = [], []
    backed = set()
    false_claims = []
    for r in rows:
        status = (r.get("status") or "").lower().strip("* ")
        blob = " ".join([r.get("claim", ""), r.get("safe wording", ""), r.get("note", "")])
        if status in {"verified", "partly"}:
            backed |= numbers_in(blob)
        if status == "false":
            false_claims.append(r)
    for ln, line in enumerate(script_text.splitlines(), 1):
        if re.search(r"\[(NOCHECK|MYTH)\]", line, re.I):
            continue  # series line, or a myth quoted on purpose to kill it
        spoken = re.sub(r"\[[^\]]*\]", "", line)  # ignore [CLIP: ...] markers
        for n in numbers_in(spoken):
            if n not in backed:
                fails.append(f"script line {ln}: '{n}' is not in any verified/partly ledger row -> {spoken.strip()[:70]}")
        for r in false_claims:
            # only numbers that are unique to the false claim (e.g. "90"), not shared years like 1951
            nums = numbers_in(r.get("claim", "")) - backed
            if nums and nums & numbers_in(spoken):
                fails.append(f"script line {ln}: repeats a FALSE claim ({r.get('id')}): {r.get('claim')[:60]}")
    return fails, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dossier")
    ap.add_argument("--script", help="spoken lines .txt to check against the ledger")
    a = ap.parse_args()

    rows = parse_ledger(read(a.dossier))
    if rows is None:
        print("FAIL: no ledger table found (needs columns ID | Claim | Status | Tier | Sources)")
        return 2
    fails, warns = check_ledger(rows)
    if a.script:
        f2, w2 = check_script(rows, read(a.script))
        fails += f2
        warns += w2

    counts = {}
    for r in rows:
        s = (r.get("status") or "?").lower().strip("* ")
        counts[s] = counts.get(s, 0) + 1
    print(f"Ledger: {len(rows)} claims - " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for f in fails:
        print("FAIL", f)
    for w in warns:
        print("WARN", w)
    if not fails and not warns:
        print("PASS: every claim is backed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
