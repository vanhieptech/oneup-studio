---
name: lemo-opuscar
description: Phương pháp đạo diễn (treatment, benchmark, câu âm thanh, nhịp, kiểm trước giao) và 99 STYLE.md của thư viện Lemo-Opuscar, dùng làm tham chiếu cho make-video §2Q (chọn hướng hình/nhịp cho beat explainer). Không chạy pipeline phim của upstream.
version: "1.0.0"
metadata:
  author: OneUp Studio
  upstream: https://github.com/lemomo-ai/lemo-opuscar (code MIT, tài liệu CC-BY-NC-4.0)
  tags: [video, direction, styles, reference]
---
# lemo-opuscar (bản OneUp, tham chiếu)

Thư viện nằm ở `resources/refs/lemo-opuscar/` (clone thưa gitignored, commit `439b98af08b04400f8fd8a8dd19cd773c0c96532`: tài liệu gốc, `core/`, `plugin/`, `tools/`, và mỗi style chỉ `STYLE.md` + `style.json` + `DEMO.md`; không có demo media). Bổ sung đầy đủ: `git -C resources/refs/lemo-opuscar sparse-checkout add '/styles/<slug>/demo/'`.

## Vì sao chỉ tham chiếu, không cài plugin
- Plugin (`claude plugin marketplace add lemomo-ai/lemo-opuscar`) gọi `setup.sh` clone về `~/lemo-opuscar` và cài chồng Node/Python/TTS riêng, còn `AGENTS.md` của nó điều khiển cả quy trình (hỏi ngôn ngữ, tự dựng phim bằng canvas). Điều đó xung đột với pipeline `make-video` (luật 48, Chốt, voice VieNeu, tokens thương hiệu). Hiệp muốn một phim quảng bá riêng theo style nào thì cài sau, như ghi chú của motionmaxxing: một lần, không dùng cho clip series.
- **Giấy phép:** code MIT nhưng **mọi `.md` (DIRECTOR/TECHNIQUE/STYLE) là CC-BY-NC-4.0** (`REUSE.toml`). Chỉ đọc để học cách làm, **không chép nguyên văn** STYLE/prompt vào file tracked hay vào sản phẩm đăng. Nếu kênh bật kiếm tiền trực tiếp thì hỏi Hiệp trước khi dựa nặng vào một style (cùng kiểu cảnh báo với F5-TTS).

## Dùng cái gì
1. **`DIRECTOR.md`** (đọc §2–§4, §6–§9, §11): benchmark trước; câu chuyện một chủ thể, một mục tiêu, một bước ngoặt; hook 3 giây; **ba cấu trúc ứng viên rồi mới chọn** (khác cấu trúc, không diễn giải lại); một «native move» ở đỉnh cảm xúc; ít nhất hai quãng gần-im; J-cut/L-cut hai lần; đổi tốc độ rõ (nhanh/chậm/hơi thở); mỗi cú máy có lý do; kiểm trước giao: tự xem, **một vòng sửa**, «không lặp lại demo». Những mục này đã được rút gọn vào make-video §2Q.
2. **`styles/<slug>/STYLE.md`** làm cuốn «sổ nhìn» cho beat explainer, nhưng **qua bộ lọc thương hiệu**: giữ bất biến của style (hình học, chuyển động, luật camera), thay màu/chữ bằng token OneUp (paper `#F7F7F5`, ink `#111111`, accent `#FF5A36`, Be Vietnam Pro).
3. Quy tắc bản đồ §13 (nếu beat có bản đồ): không vẽ biên giới trừ khi chủ đề là biên giới; hiển thị Trung Quốc thì phải đủ lãnh thổ theo bản đồ chuẩn; Đài Loan/Hồng Kông/Ma Cao không liệt kê như quốc gia. Dữ liệu biên giới mặc định không đạt chuẩn này.

## Style hợp / không hợp @hi.oneup (dựa trên đọc `STYLE.md` + `doodle gate`, L-050)
| Nhóm | Style | Ghi chú |
|---|---|---|
| Hợp (đối tượng + hành động + tỉ lệ, gần bảng màu giấy/mực) | `instruction-manual`, `pictogram-motion`, `flat-space-explainer` (đã đọc đầu `STYLE.md`); `precise-mechanism`, `iso-infographic`, `dataviz` (chỉ suy từ tên) | `instruction-manual`: giấy trắng, nét mực, «vàng = mới ở bước này» khớp vai accent. `pictogram-motion`: lưới hình học, bỏ phần khóa theo nhạc. `flat-space-explainer`: zoom tỉ lệ, đổi nền xanh đêm sang token OneUp. Ba style chỉ suy từ tên: đọc `STYLE.md` trước khi chọn |
| Bị `doodle gate` chặn mặc định | `whiteboard` (đã đọc: viết tay từng nét); `sketchnote`, `marker-paper`, `one-line`, `chalkboard`, `stick-explainer` (suy từ tên, đọc để xác nhận) | Dựa vào nét vẽ tay/viết từng nét. Chỉ dùng nếu Hiệp duyệt ngoại lệ theo 4 điều kiện của doodle gate |
| Cần footage thật hoặc nhạc | `caption-news` (footage nền), mọi style khóa theo nhịp nhạc | Kênh không footage, không nhạc nền (rule-21). Chỉ mượn ý «chữ là cú máy chính» |
| Không bàn tới | style vẽ bằng bộ tạo ảnh (✦ trong README upstream) | Cần image generator; ngoài phạm vi |

## Giới hạn
- Không chạy `core/` render/TTS/mux của upstream cho clip series; không sửa `resources/refs/lemo-opuscar/`.
- Style chỉ cho **hướng**; kịch bản, bố cục, nhân vật vẫn do kênh quyết (upstream cũng nói vậy: «STYLE.md bất biến, câu chuyện của bạn»).
