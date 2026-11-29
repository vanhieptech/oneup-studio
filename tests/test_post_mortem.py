"""Tests for post-mortem audience loop (Value-First / DL-095)."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load():
    path = ROOT / "pipeline/scripts/post-mortem.py"
    spec = importlib.util.spec_from_file_location("post_mortem", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


PM = _load()


class PostMortemTests(unittest.TestCase):
    def test_parse_md_metrics(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "clip-08.md"
            p.write_text(
                "# Published\n\nViews: 12,400\n3s hold %: 71\nDrop giây thứ: 18\n"
                "Saves: 90\nComments: 12\n\n## Top comments\n"
                "- «úp máy rồi vẫn liếc thiệt»\n- «cắm sạc ngoài phòng hay»\n",
                encoding="utf-8",
            )
            m = PM._parse_md_metrics(p)
            self.assertEqual(m["views"], 12400.0)
            self.assertEqual(m["hold_3s_pct"], 71.0)
            self.assertEqual(m["drop_second"], 18.0)
            self.assertEqual(m["saves"], 90.0)
            self.assertGreaterEqual(len(m["comments_top"]), 2)

    def test_beat_at_second(self):
        with tempfile.TemporaryDirectory() as td:
            tj = Path(td) / "timing.json"
            tj.write_text(
                json.dumps({
                    "lines": [
                        {"beat": "clip-08.b02", "scene": "b02", "t": 10.0, "dur": 4.0, "say": "dip"},
                        {"beat": "clip-08.b03", "scene": "b03", "t": 16.0, "dur": 5.0, "say": "bridge"},
                    ]
                }),
                encoding="utf-8",
            )
            row = PM.beat_at_second(tj, 18.0)
            self.assertEqual(row["scene"], "b03")


if __name__ == "__main__":
    unittest.main()
