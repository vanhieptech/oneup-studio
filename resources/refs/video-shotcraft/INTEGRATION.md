---
id: refs.video-shotcraft.integration
type: vendor-note
status: active
updated: 2026-12-09
tags: [skill, vendor, video-shotcraft, license, remotion]
---
# video-shotcraft — bản vendored (tập con) + tích hợp OneUp

- Nguồn: https://github.com/Vincentwei1021/video-shotcraft @ `24243efc76d8b73f5d21345f3bd077eb68ad7777` (Apache-2.0, `LICENSE` giữ nguyên, không sửa file upstream).
- **Trong git (tập con nhỏ, ~1 MB):** `references/` (7 tài liệu + 145 thẻ shot `references/shots/**` + `sequences/`), `assets/lib/` (PageCam, ClipCard, DigitRoll, FlashCut, Caption, FlatPanel, VerticalTicker, helpers), `UPSTREAM-SKILL.md` (SKILL.md gốc của upstream, chỉ để tham chiếu, **không** nạp làm skill).
- **Ngoài git (gitignored, ~100 MB):** `resources/refs/video-shotcraft-full/` là clone nông đầy đủ (`demos/` TSX đã chỉnh tham số, `gallery/`, `template/`, `workbench/`, `assets/scripts/`). Thiếu thì: `git clone --depth 1 https://github.com/Vincentwei1021/video-shotcraft.git resources/refs/video-shotcraft-full`. Mỗi thẻ có mục «参考实现» trỏ `demos/<nhóm>/<tên>/*.tsx`: đường dẫn đó nằm trong clone này, **tham số trong demo mới là nguồn sự thật** (cũng là lý do cần clone đầy đủ).
- **Cố ý không vendor:** `publish-upload-post.md` (agent không tự đăng, rule Gate 2), `jianying-export.md`, `workbench.md` (không dùng JianYing/workbench), BGM `assets/audio` (kênh không nhạc, rule-21), `README_*`.
- Skill điểm vào của OneUp: `skills/video-shotcraft/SKILL.md` (viết lại cho repo này, **không** phải bản sao SKILL.md upstream).

## Những gì upstream làm mà OneUp KHÔNG làm theo
| Upstream | OneUp |
|---|---|
| Hỏi chọn 1 trong 3 chế độ (template Ink Press / tự do / đồng sáng tạo) rồi tự chạy cả pipeline 8 giai đoạn | Pipeline vẫn là `skills/make-video` (luật 48). Shotcraft chỉ là **thư viện craft** gọi ở §2Q và Gate 2 |
| Khối «交付收尾»: mời @ tác giả, mời gửi showcase, mời xuất JianYing, mở workbench | Bỏ hẳn. Không nhắc đăng/quảng bá (DL-028), không đăng hộ |
| BGM + beat-sync (`music-beat-sync.md`) | Kênh không nhạc nền (rule-21). Chỉ mượn **ý tưởng đo lại** (onset thực tế vs kế hoạch) qua `pipeline/scripts/onset-check.py` cho SFX/giọng |
| Q1/Q2/Q7–Q10: chụp trang sản phẩm thật, 3D page cam, mock tài liệu | Không áp (không có sản phẩm để chụp; đây là comic + explainer) |
| Remotion promo 16:9 | `video-engine/` 9:16; port thủ công, token màu/chữ lấy từ `brand/brand-tokens.json` |

## Quy tắc port một thẻ vào `video-engine/`
1. Đọc thẻ đầy đủ **và** TSX trong `video-shotcraft-full/demos/...`; ghi vào `final/treatment.md` thẻ nào cho beat nào.
2. Copy component cần dùng vào `video-engine/src/composition/` (không import từ `resources/`), đặt tên theo thẻ; giữ nguyên bảng tham số trừ cột «命门/已知坑» (không hạ).
3. Thay **toàn bộ** màu/chữ/chất liệu bằng token OneUp (paper `#F7F7F5`, ink `#111111`, accent `#FF5A36`, Be Vietnam Pro). Chỉ mượn cấu trúc chuyển động, nhịp và tham số.
4. Giữ nguyên `doodle gate` và `L-050` (đối tượng + hành động + tỉ lệ, không vẽ chữ) của make-video: thẻ nào dựa vào nét vẽ tay bị cấm mặc định.
5. Render deterministic (`mulberry32`, cấm `Date.now()`/`Math.random()`), `npx remotion still` từng beat trước khi render dài.
