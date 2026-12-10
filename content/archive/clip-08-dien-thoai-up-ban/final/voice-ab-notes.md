---
title: "clip-08 voice A/B — VieNeu hiep-* vs direct"
date: 2026-11-29
source: "oneup-studio (soạn trong repo)"
id: clip-08.voice-ab
type: note
status: ready
updated: 2026-11-29
tags: [voice, ab, clip-08, vieneu, DL-095]
---
# clip-08 voice A/B

| Bản | Engine | Prefix | Trạng thái |
|---|---|---|---|
| **A (thắng tạm)** | `voice-vieneu.py` · ref `hiep-{spark,dip,clear,warm}` | `c08vn1` | Đã gen (~56s audio). Listen: `$ONEUP_TOOLS_DIR/voice-work/vieneu-c08vn1/_listen_vieneu.wav`. L-114 còn 2 outlier F0 (b01a, b07a) — chấp nhận ship Ngày 1; refine sau nếu cần. |
| B | `voice-direct.py` thu mộc ~90s | — | **Chờ Hiệp** cung cấp raw WAV/M4A → `VOICE_RAW=… python3 pipeline/scripts/voice-direct.py --raw … --spec …/spec.json --prefix c08dir1`. |

**Quyết định ship:** clip thực dụng M1–M5 → ưu tiên VieNeu theo rule Day 1 / ACTIVE-CHECKLIST. Khi có bản B, nghe lại và có thể đổi `voice_prefix`.

**Export:** `build-final.py … --voice-mode auto` (reuse `c08vn1-*.wav`) → 1080p + 720p.
