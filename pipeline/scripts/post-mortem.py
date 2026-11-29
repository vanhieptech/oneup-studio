#!/usr/bin/env python3
"""Close the audience feedback loop after a TikTok publish (Value-First sprint).

After ~48h, fill content/published/<clip>.md (or .json) with real metrics, then:

  python3 pipeline/scripts/post-mortem.py --clip clip-08 \\
    [--published content/published/clip-08.md] \\
    [--timing content/clips/clip-08-…/final/timing.json] \\
    [--dry-run]

Steps:
  1. Parse Views / 3s hold % / drop-second / Saves / Comments (+ top comments).
  2. Map drop-second → beat via timing.json (or archive timing).
  3. Run arc_library.sync_published + golden-sync sync-3d.
  4. Append pain quotes into resources/vn-spoken/audience-pain-bank.md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths as P
import arc_library as ARC

PAIN_BANK = P.ROOT / "resources/vn-spoken/audience-pain-bank.md"
PUBLISHED = P.ROOT / "content/published"


def _parse_md_metrics(path: Path) -> dict:
    """Pull key metrics from a published markdown note (flexible labels)."""
    text = path.read_text(encoding="utf-8")
    out: dict = {"path": str(path), "comments_top": []}

    def grab(patterns, cast=float):
        for pat in patterns:
            m = re.search(pat, text, re.I)
            if m:
                raw = m.group(1).replace(",", "").replace("%", "").strip()
                try:
                    return cast(raw)
                except ValueError:
                    return raw
        return None

    # Table cells: "| Views | 12345 |" — capture value after label (not the label row).
    out["views"] = grab([
        r"\|\s*views?\s*\|\s*([\d,.]+)\s*\|",
        r"views?\s*[:|]?\s*([\d,.]+)",
    ], float)
    out["hold_3s_pct"] = grab([
        r"\|\s*3s\s*hold\s*%?\s*\|\s*([\d.]+)\s*%?\s*\|",
        r"3s\s*hold\s*%?\s*[:|]?\s*([\d.]+)",
        r"giữ chân 3s\s*%?\s*[:|]?\s*([\d.]+)",
        r"hold_3s[^0-9]*([\d.]+)",
    ], float)
    out["drop_second"] = grab([
        r"\|\s*drop\s*giây\s*thứ\s*\|\s*(\d+(?:\.\d+)?)\s*\|",
        r"tụt\s+ở\s+giây\s+thứ\s*(\d+(?:\.\d+)?)",
        r"(?:drop|tụt)[^0-9]*(\d+(?:\.\d+)?)\s*s?",
        r"giây thứ\s*(\d+(?:\.\d+)?)",
    ], float)
    out["saves"] = grab([
        r"\|\s*saves?\s*\|\s*([\d,.]+)\s*\|",
        r"\|\s*lưu\s*\|\s*([\d,.]+)\s*\|",
        r"saves?\s*[:|]?\s*([\d,.]+)",
        r"lưu[^0-9]*([\d,.]+)",
    ], float)
    out["comments"] = grab([
        r"\|\s*comments?\s*\|\s*([\d,.]+)\s*\|",
        r"\|\s*bình luận\s*\|\s*([\d,.]+)\s*\|",
        r"comments?\s*[:|]?\s*([\d,.]+)",
        r"bình luận[^0-9]*([\d,.]+)",
    ], float)
    # Top comments: lines starting with `- «` or `- "` after a Comments / Top comments heading
    in_comments = False
    for ln in text.splitlines():
        if re.search(r"comment|bình luận|top comments", ln, re.I) and (
            "##" in ln or "**" in ln or ln.strip().endswith(":")
        ):
            in_comments = True
            continue
        if in_comments:
            if ln.startswith("#") and "comment" not in ln.lower() and "bình luận" not in ln.lower():
                break
            m = re.match(r"^\s*[-*]\s*[«\"“]?(.+?)[»\"”]?\s*$", ln)
            if m and len(m.group(1)) > 8:
                out["comments_top"].append(m.group(1).strip(" «»\"“”"))
            if len(out["comments_top"]) >= 5:
                break
    # front-matter / table ARC
    m = re.search(r"ARC[- ]?(\d{3})", text, re.I)
    if m:
        out["arc"] = f"ARC-{m.group(1)}"
    m = re.search(r"clip[- ]?(\d+)", path.stem, re.I)
    if m:
        out["clip"] = f"clip-{int(m.group(1)):02d}"
    return out


def _parse_json_metrics(path: Path) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(doc, list):
        doc = doc[0] if doc else {}
    return {
        "path": str(path),
        "views": ARC._parse_num(doc.get("views_7d") or doc.get("views")),
        "hold_3s_pct": ARC._parse_pct(doc.get("hold_3s_pct") or doc.get("completion_pct")),
        "drop_second": ARC._parse_num(doc.get("drop_second") or doc.get("drop_at_s")),
        "saves": ARC._parse_num(doc.get("saves")),
        "comments": ARC._parse_num(doc.get("comments")),
        "comments_top": list(doc.get("comments_top") or doc.get("top_comments") or [])[:5],
        "arc": doc.get("arc") or doc.get("ARC"),
        "clip": doc.get("clip"),
        "archetype": doc.get("archetype"),
        "hook_mechanism": doc.get("hook_mechanism"),
        "cta_style": doc.get("cta_style"),
    }


def find_timing(clip: str, timing_arg: str | None) -> Path | None:
    if timing_arg:
        p = Path(timing_arg)
        return p if p.is_file() else None
    for base in (P.ROOT / "content/clips", P.ROOT / "content/archive"):
        if not base.is_dir():
            continue
        for d in sorted(base.glob(f"{clip}*")):
            tj = d / "final" / "timing.json"
            if tj.is_file():
                return tj
    return None


def beat_at_second(timing_path: Path, t: float) -> dict | None:
    data = json.loads(timing_path.read_text(encoding="utf-8"))
    lines = data.get("lines") or []
    best = None
    for row in lines:
        start = float(row.get("t") or row.get("local") or 0)
        dur = float(row.get("dur") or 0)
        end = start + dur
        if start <= t <= end + 0.15:
            best = row
            break
        if best is None or abs(start - t) < abs(float(best.get("t") or best.get("local") or 0) - t):
            best = row
    return best


def append_pain_bank(quotes: list[str], clip: str, dry_run: bool) -> int:
    if not quotes:
        return 0
    today = dt.date.today().isoformat()
    block = [f"\n## From published {clip} ({today})\n"]
    for q in quotes:
        block.append(f"- {q} _(post-mortem {clip})_\n")
    text = "".join(block)
    if dry_run:
        print("pain-bank dry-run:\n" + text)
        return len(quotes)
    PAIN_BANK.parent.mkdir(parents=True, exist_ok=True)
    if not PAIN_BANK.is_file():
        PAIN_BANK.write_text("---\nid: audience-pain-bank\ntype: bank\nstatus: living\nupdated: " + today + "\n---\n# Audience pain bank\n", encoding="utf-8")
    with PAIN_BANK.open("a", encoding="utf-8") as f:
        f.write(text)
    return len(quotes)


def run_syncs(published_dir: Path, dry_run: bool) -> None:
    if dry_run:
        print("skip sync-published / sync-3d (dry-run)")
        return
    subprocess.run(
        [sys.executable, str(P.ROOT / "pipeline/arc_library.py"), "sync-published",
         "--published-dir", str(published_dir)],
        check=False,
    )
    subprocess.run(
        [sys.executable, str(P.SCRIPTS / "golden-sync.py"), "sync-3d",
         "--published-dir", str(published_dir)],
        check=False,
    )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--clip", required=True, help="clip id, e.g. clip-08")
    ap.add_argument("--published", default="", help="path to published .md or .json")
    ap.add_argument("--timing", default="", help="path to timing.json")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    clip = args.clip
    pub = Path(args.published) if args.published else None
    if pub is None:
        for ext in (".md", ".json"):
            cand = PUBLISHED / f"{clip}{ext}"
            if cand.is_file():
                pub = cand
                break
    if pub is None or not pub.is_file():
        print(f"post-mortem: missing published note for {clip} under {PUBLISHED}/", file=sys.stderr)
        print("Create content/published/<clip>.md with Views, 3s hold %, drop second, Saves, Comments + top comments.", file=sys.stderr)
        return 2

    metrics = _parse_json_metrics(pub) if pub.suffix == ".json" else _parse_md_metrics(pub)
    metrics["clip"] = metrics.get("clip") or clip

    report = {
        "clip": metrics["clip"],
        "published": str(pub),
        "views": metrics.get("views"),
        "hold_3s_pct": metrics.get("hold_3s_pct"),
        "drop_second": metrics.get("drop_second"),
        "saves": metrics.get("saves"),
        "comments": metrics.get("comments"),
        "drop_beat": None,
    }

    tj = find_timing(clip, args.timing or None)
    if tj and metrics.get("drop_second") is not None:
        beat = beat_at_second(tj, float(metrics["drop_second"]))
        if beat:
            report["drop_beat"] = {
                "beat": beat.get("beat") or beat.get("scene"),
                "scene": beat.get("scene"),
                "say": beat.get("say") or beat.get("en"),
                "t": beat.get("t") or beat.get("local"),
            }
            report["timing"] = str(tj)

    n = append_pain_bank(list(metrics.get("comments_top") or []), metrics["clip"], args.dry_run)
    report["pain_bank_appended"] = n
    run_syncs(PUBLISHED, args.dry_run)

    out_path = pub.with_name(pub.stem + ".post-mortem.json")
    if not args.dry_run:
        out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report.get("drop_beat"):
        db = report["drop_beat"]
        print(f"\n→ Drop @ {metrics.get('drop_second')}s maps to {db.get('beat')} / {db.get('scene')}: «{db.get('say')}»")
    else:
        print("\n→ No drop_second or timing — fill drop second in published note and re-run.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
