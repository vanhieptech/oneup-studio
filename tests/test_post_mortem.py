"""Unit tests for pipeline/scripts/post-mortem.py (Markdown VN parse + beat map)."""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))


def _load_post_mortem():
    path = ROOT / "pipeline/scripts/post-mortem.py"
    spec = importlib.util.spec_from_file_location("post_mortem", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


PM = _load_post_mortem()

# Filled _TEMPLATE.md shape (VN labels + drop at second 14).
FIXTURE_MD = """---
title: "Published metrics — clip-08"
date: 2026-11-29
id: published.clip-08
type: log
status: draft
updated: 2026-11-29
tags: [published, tiktok, post-mortem]
---
# Published — clip-08

| Metric | Giá trị |
|---|---|
| Views | 12,345 |
| 3s hold % | 67.5 |
| Drop giây thứ | 14 |
| Saves | 88 |
| Comments | 12 |
| ARC | ARC-042 |
| Archetype (M1–M7) | M1 |
| Hook mechanism | desk_distraction |
| CTA style | cta_peer_split |

Cũng ghi: tụt ở giây thứ 14 khi xem analytics.

## Top comments (3+)
- «Mình cũng hay úp điện thoại xuống bàn rồi quên»
- «Giây 14 đúng lúc mình vuốt tiếp»
- «Lưu lại để nhắc tối nay»
"""


class PostMortemTests(unittest.TestCase):
    def test_parse_md_template_vietnamese_metrics(self):
        with tempfile.TemporaryDirectory() as d:
            pub = Path(d) / "clip-8.md"  # stem without zero-pad → normalize to clip-08
            pub.write_text(FIXTURE_MD, encoding="utf-8")
            m = PM._parse_md_metrics(pub)
            self.assertEqual(m["clip"], "clip-08")
            self.assertEqual(m["views"], 12345.0)
            self.assertEqual(m["hold_3s_pct"], 67.5)
            self.assertEqual(m["drop_second"], 14.0)
            self.assertEqual(m["saves"], 88.0)
            self.assertEqual(m["comments"], 12.0)
            self.assertEqual(m["arc"], "ARC-042")
            self.assertGreaterEqual(len(m["comments_top"]), 3)
            self.assertTrue(any("úp điện thoại" in q for q in m["comments_top"]))

    def test_parse_drop_phrase_tut_o_giay_thu(self):
        with tempfile.TemporaryDirectory() as d:
            pub = Path(d) / "clip-08.md"
            pub.write_text(
                "# x\n\nViews: 100\n3s hold %: 50\ntụt ở giây thứ 14\nLưu: 3\nBình luận: 2\n\n"
                "## Bình luận hay\n- «Câu comment đủ dài để lấy»\n",
                encoding="utf-8",
            )
            m = PM._parse_md_metrics(pub)
            self.assertEqual(m["drop_second"], 14.0)
            self.assertEqual(m["saves"], 3.0)
            self.assertEqual(m["comments"], 2.0)
            self.assertEqual(len(m["comments_top"]), 1)

    def test_beat_at_second_maps_drop_14(self):
        with tempfile.TemporaryDirectory() as d:
            tj = Path(d) / "timing.json"
            tj.write_text(
                json.dumps(
                    {
                        "lines": [
                            {"beat": "b01", "scene": "hook", "say": "mở đầu", "t": 0.0, "dur": 5.0},
                            {
                                "beat": "b03",
                                "scene": "aha",
                                "say": "úp máy xuống bàn",
                                "t": 12.0,
                                "dur": 4.0,
                            },
                            {"beat": "b05", "scene": "cta", "say": "thử tối nay", "t": 20.0, "dur": 3.0},
                        ]
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            beat = PM.beat_at_second(tj, 14.0)
            self.assertIsNotNone(beat)
            self.assertEqual(beat["beat"], "b03")
            self.assertEqual(beat["scene"], "aha")
            self.assertIn("úp máy", beat["say"])

    def test_find_timing_explicit_path(self):
        with tempfile.TemporaryDirectory() as d:
            tj = Path(d) / "timing.json"
            tj.write_text('{"lines":[]}', encoding="utf-8")
            self.assertEqual(PM.find_timing("clip-08", str(tj)), tj)
            self.assertIsNone(PM.find_timing("clip-08", str(Path(d) / "missing.json")))

    def test_main_dry_run_maps_beat(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            pub = d / "clip-08.md"
            pub.write_text(FIXTURE_MD, encoding="utf-8")
            tj = d / "timing.json"
            tj.write_text(
                json.dumps(
                    {
                        "lines": [
                            {
                                "beat": "b03",
                                "scene": "aha",
                                "say": "úp máy xuống bàn",
                                "t": 12.0,
                                "dur": 4.0,
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            rc = PM.main(
                ["--clip", "clip-08", "--published", str(pub), "--timing", str(tj), "--dry-run"]
            )
            self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
