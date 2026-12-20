#!/usr/bin/env python3
"""perf_log.py - log video results and see what works for THIS channel.

  add   --title T --platform ig|yt|both-ig|both-yt [--date YYYY-MM-DD] [--series S] [--format F]
        [--hook H] [--length SEC] [--views N] [--likes N] [--comments N] [--shares N] [--saves N]
        [--watch-pct P] [--skip-rate P] [--follows N] [--notes TEXT]
        (same title + platform + date updates the existing row; omitted fields keep old values)
  list  [--last N]
  stats [--min-group 2]
  delete --title T --platform P --date D

Default log: ~/.claude/creator-data/performance.csv  (override with --log PATH)
"""
import argparse
import csv
import os
import statistics
import sys
from datetime import date

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FIELDS = ["date", "platform", "title", "series", "format", "hook", "length_s", "views", "likes",
          "comments", "shares", "saves", "watch_pct", "skip_rate", "follows", "notes"]
NUM = ["length_s", "views", "likes", "comments", "shares", "saves", "watch_pct", "skip_rate", "follows"]
DEFAULT_LOG = os.path.join(os.path.expanduser("~"), ".claude", "creator-data", "performance.csv")


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(path, rows):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})
    os.replace(tmp, path)


def num(r, k):
    v = (r.get(k) or "").strip().replace(",", "").rstrip("%")
    try:
        return float(v)
    except ValueError:
        return None


def per_k(r, k):
    v, views = num(r, k), num(r, "views")
    return v * 1000 / views if v is not None and views else None


def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def fmt(x, d=0):
    return "-" if x is None else f"{x:,.{d}f}"


def length_band(r):
    L = num(r, "length_s")
    if L is None:
        return None
    return "<45s" if L < 45 else "45-80s" if L <= 80 else "81-150s" if L <= 150 else ">150s"


def cmd_add(a, path):
    rows = load(path)
    d = a.date or date.today().isoformat()
    new = {"date": d, "platform": a.platform, "title": a.title}
    for k, attr in [("series", "series"), ("format", "format"), ("hook", "hook"), ("length_s", "length"),
                    ("views", "views"), ("likes", "likes"), ("comments", "comments"), ("shares", "shares"),
                    ("saves", "saves"), ("watch_pct", "watch_pct"), ("skip_rate", "skip_rate"),
                    ("follows", "follows"), ("notes", "notes")]:
        v = getattr(a, attr)
        if v is not None:
            new[k] = str(v)
    for r in rows:
        if r["title"].strip().lower() == a.title.strip().lower() and r["platform"] == a.platform and r["date"] == d:
            r.update(new)
            save(path, rows)
            print(f"updated: {d} {a.platform} {a.title}")
            return
    rows.append(new)
    save(path, rows)
    print(f"added: {d} {a.platform} {a.title}  ({len(rows)} rows in {path})")


def cmd_delete(a, path):
    rows = load(path)
    keep = [r for r in rows if not (r["title"].strip().lower() == a.title.strip().lower()
                                    and r["platform"] == a.platform and r["date"] == a.date)]
    if len(keep) == len(rows):
        print("no matching row")
        return
    save(path, keep)
    print(f"deleted {len(rows) - len(keep)} row(s)")


def cmd_list(a, path):
    rows = sorted(load(path), key=lambda r: r["date"])
    if a.last:
        rows = rows[-a.last:]
    if not rows:
        print(f"log is empty ({path})")
        return
    print(f"{'date':10} {'plat':7} {'views':>7} {'shr/1k':>6} {'watch%':>6} {'len':>4}  {'format':16} title")
    for r in rows:
        print(f"{r['date']:10} {r['platform']:7} {fmt(num(r, 'views')):>7} {fmt(per_k(r, 'shares'), 1):>6} "
              f"{fmt(num(r, 'watch_pct')):>6} {fmt(num(r, 'length_s')):>4}  {(r.get('format') or '-')[:16]:16} {r['title']}")


def group_table(rows, keyfn, label, base_views, min_group):
    groups = {}
    for r in rows:
        k = keyfn(r)
        if k:
            groups.setdefault(k, []).append(r)
    if not groups:
        return
    print(f"\n== by {label} ==")
    print(f"{label[:18]:18} {'n':>3} {'med views':>9} {'vs base':>7} {'shares/1k':>9} {'saves/1k':>8} {'watch%':>6}")
    out = []
    for k, rs in groups.items():
        mv = med([num(r, "views") for r in rs])
        out.append((mv or 0, k, rs, mv))
    for _, k, rs, mv in sorted(out, reverse=True):
        ratio = f"{mv / base_views:.1f}x" if mv and base_views else "-"
        flag = "" if len(rs) >= min_group else "  (too few)"
        print(f"{k[:18]:18} {len(rs):>3} {fmt(mv):>9} {ratio:>7} {fmt(med([per_k(r, 'shares') for r in rs]), 1):>9} "
              f"{fmt(med([per_k(r, 'saves') for r in rs]), 1):>8} {fmt(med([num(r, 'watch_pct') for r in rs])):>6}{flag}")


def cmd_stats(a, path):
    rows = load(path)
    if not rows:
        print(f"log is empty ({path}) - add videos with 'add' first")
        return
    for plat in sorted({r["platform"].split("-")[-1] for r in rows}):
        prow = [r for r in rows if r["platform"].split("-")[-1] == plat]
        name = {"ig": "Instagram", "yt": "YouTube"}.get(plat, plat)
        bv = med([num(r, "views") for r in prow])
        print(f"\n######## {name}: {len(prow)} videos ########")
        print(f"baseline (median): views {fmt(bv)}, shares/1k {fmt(med([per_k(r, 'shares') for r in prow]), 1)}, "
              f"saves/1k {fmt(med([per_k(r, 'saves') for r in prow]), 1)}, watch% {fmt(med([num(r, 'watch_pct') for r in prow]))}, "
              f"skip% {fmt(med([num(r, 'skip_rate') for r in prow]))}")
        if bv:
            hits = [r for r in prow if (num(r, "views") or 0) >= 3 * bv]
            flops = [r for r in prow if num(r, "views") is not None and num(r, "views") <= bv / 2]
            if hits:
                print("breakouts (>= 3x median): " + "; ".join(f"{r['title']} ({fmt(num(r, 'views'))})" for r in hits))
            if flops:
                print("under half of median: " + "; ".join(f"{r['title']} ({fmt(num(r, 'views'))})" for r in flops))
        group_table(prow, lambda r: r.get("format"), "format", bv, a.min_group)
        group_table(prow, lambda r: r.get("hook"), "hook", bv, a.min_group)
        group_table(prow, lambda r: r.get("series"), "series", bv, a.min_group)
        group_table(prow, length_band, "length", bv, a.min_group)
    print("\nNote: groups with fewer videos than --min-group are hints, not patterns.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--log", default=DEFAULT_LOG)
    sub = ap.add_subparsers(dest="cmd", required=True)
    ad = sub.add_parser("add")
    ad.add_argument("--title", required=True)
    ad.add_argument("--platform", required=True, choices=["ig", "yt", "both-ig", "both-yt"])
    ad.add_argument("--date")
    for k in ("series", "format", "hook", "notes"):
        ad.add_argument(f"--{k}")
    for k in ("length", "views", "likes", "comments", "shares", "saves", "follows"):
        ad.add_argument(f"--{k}", type=float)
    ad.add_argument("--watch-pct", dest="watch_pct", type=float)
    ad.add_argument("--skip-rate", dest="skip_rate", type=float)
    li = sub.add_parser("list")
    li.add_argument("--last", type=int)
    st = sub.add_parser("stats")
    st.add_argument("--min-group", type=int, default=3)
    de = sub.add_parser("delete")
    de.add_argument("--title", required=True)
    de.add_argument("--platform", required=True)
    de.add_argument("--date", required=True)
    a = ap.parse_args()
    {"add": cmd_add, "list": cmd_list, "stats": cmd_stats, "delete": cmd_delete}[a.cmd](a, a.log)


if __name__ == "__main__":
    main()
