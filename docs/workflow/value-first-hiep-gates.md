---
title: "Value-First — Gate tay Hiệp (room-tone · TikTok · LoRA)"
date: 2026-11-29
source: "oneup-studio (soạn trong repo)"
id: workflow.value-first-hiep-gates
type: guide
status: ready
updated: 2026-11-29
tags: [value-first, gates, voice, publish, DL-095]
---
# Gate tay Hiệp (agent không làm thay)

1. **Room tone:** thu ~10s im lặng phòng → `assets/sfx/room-tone.wav` → cập nhật dòng trong `assets/sfx/SOURCES.md`.
2. **clip-08 voice B (optional):** thu mộc ~90s đúng `script-final.md` →  
   `VOICE_RAW=<path> python3 pipeline/scripts/voice-direct.py --raw … --spec content/archive/clip-08-dien-thoai-up-ban/final/spec.json --prefix c08dir1`
3. **Đăng TikTok:** clip-07 (archive) và/hoặc clip-08 (archive, v2 DL-097) → sau 48h copy `content/published/_TEMPLATE.md` → `content/published/clip-0N.md` →  
   `python3 pipeline/scripts/post-mortem.py --clip clip-0N`
4. **LoRA hiep-oneup-v1:**  
   `python3 pipeline/scripts/lora-collect.py` → review dataset → train Colab Pro → checkpoint vào `$ONEUP_TOOLS_DIR/voices/hiep-oneup-v1/`
