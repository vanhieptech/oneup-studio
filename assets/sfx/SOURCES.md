---
title: "Nguồn SFX (chỉ dùng CC0 hoặc Mixkit, theo luật 22)"
date: 2026-10-12
source: "oneup-studio (soạn trong repo)"
id: sfx-sources
type: log
status: living
updated: 2026-11-29
tags: [sfx, license]
---
# Nguồn SFX (chỉ dùng CC0 hoặc Mixkit, theo luật 22)
| File | Nguồn (URL) | License | Ngày tải |
|---|---|---|---|
| pop / ding / whoosh (clip-01 final) | Tự tổng hợp bằng ffmpeg lavfi (sine / anoisesrc), công thức trong `pipeline/scripts/build-final.py` → `SFX` | Tự tạo, không có bên thứ ba (tương đương CC0) | 2026-10-13 |
| whoosh-soft / swish / ambience (DL-042, clip-01 v2) | Tự tổng hợp bằng ffmpeg lavfi (anoisesrc pink/white/brown + bandpass/lowpass), công thức trong `pipeline/scripts/build-final.py` → `SFX` | Tự tạo, không có bên thứ ba (tương đương CC0) | 2026-10-14 |
| tick / click / snap / pen / stamp / rise (DL-043, accent SFX) | Tự tổng hợp bằng ffmpeg lavfi (sine / anoisesrc / aevalsrc), công thức trong `pipeline/scripts/build-final.py` → `SFX.update` | Tự tạo, không có bên thứ ba (tương đương CC0) | 2026-10-14 |
| room-tone.wav (DL-095, Value-First) | **Gate Hiệp:** thu ~10s im lặng phòng thật → `assets/sfx/room-tone.wav`. Khi chưa có, `audio_utils.make_room_tone` / `build-final` dùng pink/brown lavfi fallback (−55 dB bed). | Thu mộc Hiệp (không bên thứ ba) | (chờ thu) |
